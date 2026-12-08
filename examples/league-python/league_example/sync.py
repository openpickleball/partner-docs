# SPDX-License-Identifier: Apache-2.0
"""Send the league's results to OPEN, in the integration guide's order.

1. Check that OPEN lists the Organizer, verified.
2. Read which platform player IDs a confirmed link resolves.
3. Check the matches not yet recorded, and keep the failures.
4. Submit only the matches the check passed.
5. Read every recorded match's status again.
6. Read the players' ratings.

The state is saved after each step that changes it, so a run that stops
keeps what it learned.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

from league_example.client import OpenClient, Params
from league_example.league import LeagueMatch
from league_example.ratings import Rating
from league_example.store import Failure, FieldError, MatchRecord, PlatformState, fingerprint

logger = logging.getLogger(__name__)

ORGANIZERS = "/api/v1/partner/organizers"
LOOKUP = "/api/v1/partner/ratings/lookup"
CHECK = "/api/v1/partner/matches/bulk/check"
BULK = "/api/v1/partner/matches/bulk"
MATCHES = "/api/v1/partner/matches"
# The most values one request takes: matches in a bulk body, IDs in a
# lookup or a list filter, and items on a page.
BATCH = 100
DUPLICATE_EXTERNAL_ID = "duplicate_external_id"
UNMAPPED_PLAYER = "unmapped_player"
# A voided match's correction can be corrected again. Follow at most this
# many steps.
MAX_CORRECTIONS = 20


class SyncError(Exception):
    """A condition the run cannot go on from."""


class UnexpectedAnswer(SyncError):
    """A success answer that is JSON, but not of the shape the API documents."""


@contextmanager
def reading(path: str) -> Iterator[None]:
    """Read an answer to `path`: a missing field or a wrong type is one clear error."""
    try:
        yield
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise UnexpectedAnswer(
            f"OPEN's answer to {path} did not have the expected shape ({error!r})"
        ) from error


@dataclass
class SyncResult:
    demonstration: bool = True
    links: dict[str, bool] = field(default_factory=dict)
    skipped: list[str] = field(default_factory=list)
    submitted: list[str] = field(default_factory=list)
    recovered: list[str] = field(default_factory=list)
    attention: list[MatchRecord] = field(default_factory=list)
    ratings: list[dict[str, Any]] = field(default_factory=list)


def chunks[T](items: Sequence[T], size: int = BATCH) -> Iterator[Sequence[T]]:
    for start in range(0, len(items), size):
        yield items[start : start + size]


def run(
    client: OpenClient,
    *,
    organizer: str,
    event: str,
    matches: list[LeagueMatch],
    state: PlatformState,
    save: Callable[[], None],
) -> SyncResult:
    result = SyncResult()
    check_organizer(client, organizer)
    player_ids = list(dict.fromkeys(p for m in matches for p in m.players))
    result.links = read_links(client, organizer, player_ids)
    for player_id, linked in result.links.items():
        if not linked:
            logger.warning(
                "%s: no confirmed link resolves it to a shared OPEN player. A match "
                "naming it fails with unmapped_player until the Organizer links it.",
                player_id,
            )

    to_send = []
    for match in matches:
        external_id, payload = match.external_id, match.payload(event)
        record = state.matches.get(external_id)
        if record is not None and record.outcome == "recorded":
            continue
        if record is not None and record.fingerprint == fingerprint(payload):
            if only_unmapped(record.failure) and all(result.links.get(p) for p in match.players):
                logger.info(
                    "%s: the missing link is now confirmed, so it is sent again.", external_id
                )
            else:
                logger.warning(
                    "%s: not sent. It failed before and has not changed: %s",
                    external_id,
                    describe(record.failure),
                )
                result.skipped.append(external_id)
                continue
        to_send.append(payload)

    passed = check(client, to_send, state, result)
    save()
    submit(client, [p for p in to_send if p["external_id"] in passed], state, result)
    save()
    reread(client, [m.external_id for m in matches], state)
    save()
    result.attention = [
        record
        for m in matches
        if (record := state.matches.get(m.external_id)) is not None
        and record.outcome == "recorded"
        and (record.status in ("disputed", "voided") or record.held or record.listed is False)
    ]
    answers = lookup(client, organizer, player_ids)
    result.demonstration = not answers or any(a.get("demonstration", True) for a in answers)
    result.ratings = [item for answer in answers for item in answer["results"]]
    return result


def check_organizer(client: OpenClient, organizer: str) -> None:
    listed = client.get(ORGANIZERS)
    with reading(ORGANIZERS):
        if not isinstance(listed, list):
            raise TypeError("not a list")
        entry = next((o for o in listed if o.get("organizer") == organizer), None)
    if entry is None:
        raise SyncError(
            f"OPEN does not list the Organizer {organizer} for this application: "
            "it must own or grant the application."
        )
    if not entry.get("verified"):
        raise SyncError(f"The Organizer {organizer} is not verified, so no match can be sent.")
    logger.info("Organizer %s is listed (%s) and verified.", organizer, entry.get("relation"))


def lookup(client: OpenClient, organizer: str, player_ids: list[str]) -> list[dict[str, Any]]:
    """Look the IDs up, and check each answer: every rating found has its reliability."""
    answers = []
    for chunk in chunks(player_ids):
        body = {"organizer": organizer, "player": [], "platform_player_id": list(chunk)}
        answer = client.post(LOOKUP, body)
        with reading(LOOKUP):
            for item in answer["results"]:
                _, found = item["platform_player_id"], item["found"]
                if found:
                    for value in item["ratings"].values():
                        Rating.from_api(value)
        answers.append(answer)
    return answers


def read_links(client: OpenClient, organizer: str, player_ids: list[str]) -> dict[str, bool]:
    """Whether a confirmed link of the Organizer resolves each ID to a shared player.

    The ratings lookup is the partner's only read of confirmed links. A
    `found: false` also covers a player OPEN does not share with partners.
    """
    links: dict[str, bool] = {}
    for answer in lookup(client, organizer, player_ids):
        for item in answer["results"]:
            links[item["platform_player_id"]] = bool(item["found"])
    resolved = sum(links.values())
    logger.info("%d of %d platform player IDs resolve to an OPEN player.", resolved, len(links))
    return links


def failure_of(item: dict[str, Any]) -> Failure:
    return Failure(
        code=item["code"],
        message=item["message"],
        errors=[
            FieldError(field=e.get("field"), code=e["code"], message=e["message"])
            for e in item.get("errors", [])
        ],
    )


def only_unmapped(failure: Failure | None) -> bool:
    """Whether a failure was only players without a confirmed link."""
    return (
        failure is not None
        and bool(failure.errors)
        and all(e.code == UNMAPPED_PLAYER for e in failure.errors)
    )


def describe(failure: Failure | None) -> str:
    if failure is None:
        return "no reason kept"
    reasons = "; ".join(f"{e.field} {e.code}: {e.message}" for e in failure.errors)
    return f"{failure.code}, {failure.message}" + (f" ({reasons})" if reasons else "")


def existing_code(item: dict[str, Any]) -> str | None:
    """The OPEN Code of the earlier match when an item failed only as recorded already."""
    errors = item.get("errors", [])
    if errors and all(e["code"] == DUPLICATE_EXTERNAL_ID for e in errors):
        code = errors[0].get("existing_code")
        return code if isinstance(code, str) else None
    return None


def keep_failures(
    failed: list[dict[str, Any]],
    payloads: dict[str, dict[str, Any]],
    state: PlatformState,
    result: SyncResult,
) -> None:
    for item in failed:
        external_id = item.get("external_id")
        if external_id is None or external_id not in payloads:
            # A failure OPEN could not tie to a match: report it and go on.
            logger.error("A match failed without its external_id: %s", describe(failure_of(item)))
            continue
        code = existing_code(item)
        if code is not None:
            logger.info("%s: already recorded as %s. Kept as recorded.", external_id, code)
            state.matches[external_id] = MatchRecord(
                external_id=external_id, outcome="recorded", code=code
            )
            result.recovered.append(external_id)
            continue
        failure = failure_of(item)
        logger.warning("%s: failed, kept with its reasons: %s", external_id, describe(failure))
        state.matches[external_id] = MatchRecord(
            external_id=external_id,
            outcome="failed",
            fingerprint=fingerprint(payloads[external_id]),
            failure=failure,
        )


def check(
    client: OpenClient,
    to_send: list[dict[str, Any]],
    state: PlatformState,
    result: SyncResult,
) -> set[str]:
    """Check the matches. Returns the external IDs that passed."""
    payloads = {p["external_id"]: p for p in to_send}
    passed: set[str] = set()
    for chunk in chunks(to_send):
        answer = client.post(CHECK, {"matches": list(chunk)})
        with reading(CHECK):
            passed.update(item["external_id"] for item in answer["passed"])
            keep_failures(answer["failed"], payloads, state, result)
    if to_send:
        logger.info("Bulk check: %d of %d matches would be recorded.", len(passed), len(to_send))
    return passed


def submit(
    client: OpenClient,
    to_submit: list[dict[str, Any]],
    state: PlatformState,
    result: SyncResult,
) -> None:
    payloads = {p["external_id"]: p for p in to_submit}
    for chunk in chunks(to_submit):
        answer = client.post(BULK, {"matches": list(chunk)})
        with reading(BULK):
            for item in answer["succeeded"]:
                state.matches[item["external_id"]] = MatchRecord(
                    external_id=item["external_id"], outcome="recorded", code=item["code"]
                )
                result.submitted.append(item["external_id"])
            keep_failures(answer["failed"], payloads, state, result)
    if to_submit:
        logger.info("Bulk submit: %d matches recorded.", len(result.submitted))


def reread(client: OpenClient, external_ids: list[str], state: PlatformState) -> None:
    """Read each recorded match's status again, following corrections."""
    recorded = [i for i in external_ids if (r := state.matches.get(i)) and r.outcome == "recorded"]
    rows: dict[str, dict[str, Any]] = {}
    for chunk in chunks(recorded):
        offset = 0
        while True:
            params: Params = [("external_id", i) for i in chunk]
            params += [("limit", BATCH), ("offset", offset)]
            page = client.get(MATCHES, params)
            with reading(MATCHES):
                items = page["items"]
                rows.update({item["code"]: item for item in items})
                offset += len(items)
                if not items or offset >= int(page["count"]):
                    break
    with reading(MATCHES):
        follow_rows(recorded, rows, state)


def follow_rows(recorded: list[str], rows: dict[str, dict[str, Any]], state: PlatformState) -> None:
    """Store each recorded match's listed row, following corrections."""
    for external_id in recorded:
        record = state.matches[external_id]
        row = rows.get(record.code or "")
        for _ in range(MAX_CORRECTIONS):
            if row is None or row["status"] != "voided" or not row.get("correction"):
                break
            follow = rows.get(row["correction"])
            if follow is None:
                break
            logger.info(
                "%s: %s was voided and corrected by %s.",
                external_id,
                row["code"],
                follow["code"],
            )
            row = follow
        if row is None:
            logger.warning("%s: %s is not listed by OPEN.", external_id, record.code)
            record.listed = False
            continue
        record.listed = True
        record.code = row["code"]
        record.status = row["status"]
        record.held = bool(row["held"])
        record.correction = row.get("correction")

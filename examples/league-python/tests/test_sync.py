# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
import logging
from datetime import date

import pytest

from league_example import sync
from league_example.client import OpenClient, Throttled
from league_example.league import LeagueMatch, season
from league_example.store import Failure, FieldError, MatchRecord, PlatformState, fingerprint
from tests.conftest import EVENT, ORGANIZER, FakeOpen, rating

DAY = date(2026, 12, 8)
CHECK = "/api/v1/partner/matches/bulk/check"
BULK = "/api/v1/partner/matches/bulk"
LIST = "/api/v1/partner/matches"
LOOKUP = "/api/v1/partner/ratings/lookup"


def singles(number: int, a: str, b: str) -> LeagueMatch:
    return LeagueMatch(
        external_id=f"example-league-{number}",
        played_on=DAY,
        format="singles",
        team_a=(a,),
        team_b=(b,),
        games=((11, 6),),
    )


def run(
    client: OpenClient, state: PlatformState, matches: list[LeagueMatch] | None = None
) -> sync.SyncResult:
    saves: list[int] = []
    return sync.run(
        client,
        organizer=ORGANIZER,
        event=EVENT,
        matches=season(DAY) if matches is None else matches,
        state=state,
        save=lambda: saves.append(1),
    )


def sent_ids(fake: FakeOpen, path: str) -> list[list[str]]:
    return [
        [m["external_id"] for m in json.loads(r.content)["matches"]]
        for r in fake.sent("POST", path)
    ]


def test_the_season_holds_one_unlinked_player_and_prefixed_ids() -> None:
    matches = season(DAY)
    assert all(m.external_id.startswith("example-league-") for m in matches)
    players = {p for m in matches for p in (*m.team_a, *m.team_b)}
    assert players == {f"sandbox-player-{n}" for n in range(1, 9)} | {"not-linked-player"}
    assert all((DAY - m.played_on).days in (1, 2, 3) for m in matches)


def test_the_payload_follows_the_submission_format() -> None:
    match = singles(1, "sandbox-player-1", "sandbox-player-2")
    assert match.payload(EVENT) == {
        "external_id": "example-league-1",
        "event": EVENT,
        "played_on": "2026-12-08",
        "format": "singles",
        "team_a": [{"platform_player_id": "sandbox-player-1"}],
        "team_b": [{"platform_player_id": "sandbox-player-2"}],
        "games": [{"team_a": 11, "team_b": 6}],
    }


def test_an_organizer_not_listed_stops_the_run(client: OpenClient, fake: FakeOpen) -> None:
    fake.organizers = []
    with pytest.raises(sync.SyncError, match=ORGANIZER):
        run(client, PlatformState())
    assert fake.sent("POST", CHECK) == []


def test_an_unverified_organizer_stops_the_run(client: OpenClient, fake: FakeOpen) -> None:
    fake.organizers[0]["verified"] = False
    with pytest.raises(sync.SyncError, match="verified"):
        run(client, PlatformState())


def test_the_links_are_read_for_every_platform_player_id(
    client: OpenClient, fake: FakeOpen
) -> None:
    result = run(client, PlatformState())
    assert result.links["sandbox-player-1"] is True
    assert result.links["not-linked-player"] is False
    first = json.loads(fake.sent("POST", LOOKUP)[0].content)
    assert first["organizer"] == ORGANIZER
    assert "not-linked-player" in first["platform_player_id"]


def test_a_match_the_check_fails_is_kept_with_its_reasons_and_not_submitted(
    client: OpenClient, fake: FakeOpen
) -> None:
    state = PlatformState()
    run(client, state)
    failed = state.matches["example-league-4"]
    assert failed.outcome == "failed"
    assert failed.failure is not None
    assert failed.failure.code == "validation_error"
    assert [e.code for e in failed.failure.errors] == ["unmapped_player"]
    assert failed.failure.errors[0].field == "body.matches.3.team_b.0"
    assert failed.fingerprint is not None
    assert "example-league-4" not in sent_ids(fake, BULK)[0]


def test_only_the_passes_are_submitted_and_their_codes_kept(
    client: OpenClient, fake: FakeOpen
) -> None:
    state = PlatformState()
    result = run(client, state)
    assert sent_ids(fake, BULK) == [
        ["example-league-1", "example-league-2", "example-league-3", "example-league-5"]
    ]
    assert state.matches["example-league-1"].outcome == "recorded"
    assert state.matches["example-league-1"].code == "M-TEST-0001"
    assert result.submitted == [
        "example-league-1",
        "example-league-2",
        "example-league-3",
        "example-league-5",
    ]


def test_an_external_id_already_recorded_is_marked_recorded_with_its_code(
    client: OpenClient, fake: FakeOpen
) -> None:
    fake.record({"external_id": "example-league-2", "event": EVENT})
    state = PlatformState()
    result = run(client, state)
    assert state.matches["example-league-2"].outcome == "recorded"
    assert state.matches["example-league-2"].code == "M-TEST-0001"
    assert result.recovered == ["example-league-2"]
    assert "example-league-2" not in sent_ids(fake, BULK)[0]


def test_a_match_recorded_between_check_and_submit_is_recovered(
    client: OpenClient, fake: FakeOpen
) -> None:
    fake.raced = {"example-league-3"}
    state = PlatformState()
    result = run(client, state)
    assert state.matches["example-league-3"].outcome == "recorded"
    assert state.matches["example-league-3"].code is not None
    assert result.recovered == ["example-league-3"]


def test_a_failed_match_is_not_sent_again_unchanged(client: OpenClient, fake: FakeOpen) -> None:
    state = PlatformState()
    run(client, state)
    checks = len(fake.sent("POST", CHECK))
    result = run(client, state)
    assert len(fake.sent("POST", CHECK)) == checks
    assert len(fake.sent("POST", BULK)) == 1
    assert result.skipped == ["example-league-4"]


def test_a_changed_failed_match_is_sent_again(client: OpenClient, fake: FakeOpen) -> None:
    state = PlatformState()
    first = [singles(1, "sandbox-player-7", "not-linked-player")]
    run(client, state, first)
    assert state.matches["example-league-1"].outcome == "failed"
    fixed = [singles(1, "sandbox-player-7", "sandbox-player-8")]
    result = run(client, state, fixed)
    assert sent_ids(fake, CHECK)[-1] == ["example-league-1"]
    resent = state.matches["example-league-1"]
    assert resent.outcome == "recorded"
    assert resent.failure is None
    assert result.skipped == []


def test_a_recorded_match_is_never_sent_again(client: OpenClient, fake: FakeOpen) -> None:
    state = PlatformState()
    run(client, state)
    run(client, state)
    assert len(fake.sent("POST", BULK)) == 1


def test_more_than_100_matches_go_in_batches_of_100(client: OpenClient, fake: FakeOpen) -> None:
    matches = [singles(n, "sandbox-player-1", "sandbox-player-2") for n in range(1, 151)]
    state = PlatformState()
    run(client, state, matches)
    assert [len(ids) for ids in sent_ids(fake, CHECK)] == [100, 50]
    assert [len(ids) for ids in sent_ids(fake, BULK)] == [100, 50]
    assert [len(r.url.params.get_list("external_id")) for r in fake.sent("GET", LIST)] == [100, 50]
    assert all(r.outcome == "recorded" and r.status == "confirmed" for r in state.matches.values())


def test_the_status_read_follows_every_page(client: OpenClient, fake: FakeOpen) -> None:
    fake.page_size = 2
    state = PlatformState()
    run(client, state)
    offsets = [r.url.params["offset"] for r in fake.sent("GET", LIST)]
    assert offsets == ["0", "2"]
    assert all(r.url.params["limit"] == "100" for r in fake.sent("GET", LIST))
    assert state.matches["example-league-5"].status == "confirmed"


def test_a_voided_match_is_followed_to_its_correction(client: OpenClient, fake: FakeOpen) -> None:
    state = PlatformState()
    run(client, state)
    correction = fake.correct("example-league-1")
    result = run(client, state)
    record = state.matches["example-league-1"]
    assert (record.code, record.status) == (correction, "confirmed")
    assert result.attention == []


def test_disputed_held_and_voided_matches_need_attention(
    client: OpenClient, fake: FakeOpen
) -> None:
    state = PlatformState()
    run(client, state)
    fake.rows[0]["status"] = "disputed"
    fake.rows[1]["held"] = True
    fake.rows[2]["status"] = "voided"
    result = run(client, state)
    assert [r.external_id for r in result.attention] == [
        "example-league-1",
        "example-league-2",
        "example-league-3",
    ]
    assert state.matches["example-league-2"].held is True


def test_the_ratings_are_read_after_the_matches(client: OpenClient, fake: FakeOpen) -> None:
    result = run(client, PlatformState())
    assert len(fake.sent("POST", LOOKUP)) == 2
    assert fake.requests[-1].url.path == LOOKUP
    by_id = {r["platform_player_id"]: r for r in result.ratings}
    assert by_id["sandbox-player-1"]["found"] is True
    assert by_id["not-linked-player"]["found"] is False


def test_a_stop_keeps_what_was_learned(client: OpenClient, fake: FakeOpen) -> None:
    state = PlatformState()
    saves: list[int] = []
    fake.throttle_on = {BULK: ["1", "1"]}
    with pytest.raises(Throttled):
        sync.run(
            client,
            organizer=ORGANIZER,
            event=EVENT,
            matches=season(DAY),
            state=state,
            save=lambda: saves.append(1),
        )
    assert state.matches["example-league-4"].outcome == "failed"
    assert saves


def test_an_unmapped_failure_is_sent_again_once_the_link_is_confirmed(
    client: OpenClient, fake: FakeOpen, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    state = PlatformState()
    run(client, state)
    fake.linked.add("not-linked-player")
    result = run(client, state)
    assert sent_ids(fake, CHECK)[-1] == ["example-league-4"]
    resent = state.matches["example-league-4"]
    assert resent.outcome == "recorded"
    assert result.skipped == []
    assert "example-league-4: the missing link is now confirmed" in caplog.text


def test_another_unchanged_failure_stays_skipped_when_every_player_resolves(
    client: OpenClient, fake: FakeOpen
) -> None:
    state = PlatformState()
    match = singles(1, "sandbox-player-1", "sandbox-player-2")
    state.matches["example-league-1"] = MatchRecord(
        external_id="example-league-1",
        outcome="failed",
        fingerprint=fingerprint(match.payload(EVENT)),
        failure=Failure(
            code="validation_error",
            message="The request is not valid.",
            errors=[FieldError(field="body.matches.0.games", code="invalid_score", message="No.")],
        ),
    )
    result = run(client, state, [match])
    assert fake.sent("POST", CHECK) == []
    assert result.skipped == ["example-league-1"]


def test_a_recorded_match_open_no_longer_lists_needs_attention(
    client: OpenClient, fake: FakeOpen
) -> None:
    state = PlatformState()
    run(client, state)
    fake.rows.clear()
    result = run(client, state)
    record = state.matches["example-league-1"]
    assert record.listed is False
    assert [r.external_id for r in result.attention] == [
        "example-league-1",
        "example-league-2",
        "example-league-3",
        "example-league-5",
    ]


@pytest.mark.parametrize(
    ("path", "answer"),
    [
        (sync.ORGANIZERS, {"detail": "Not found."}),
        (LOOKUP, [{"results": []}]),
        (CHECK, {"detail": "Not found."}),
        (BULK, {"succeeded": [{"code": "M-TEST-0001"}], "failed": []}),
        (LIST, {"items": "none"}),
    ],
)
def test_an_answer_of_the_wrong_shape_stops_with_one_clear_error(
    client: OpenClient, fake: FakeOpen, path: str, answer: object
) -> None:
    fake.shapes = {path: answer}
    with pytest.raises(sync.UnexpectedAnswer, match=f"answer to {path} did not have"):
        run(client, PlatformState())


def test_a_rating_without_reliability_stops_the_run(client: OpenClient, fake: FakeOpen) -> None:
    unreliable = rating()
    del unreliable["reliability"]
    fake.shapes = {
        LOOKUP: {
            "demonstration": True,
            "results": [
                {
                    "player": None,
                    "platform_player_id": "sandbox-player-1",
                    "found": True,
                    "code": "P-TEST-0001",
                    "profile_url": None,
                    "ratings": {"doubles": unreliable},
                }
            ],
        }
    }
    with pytest.raises(sync.UnexpectedAnswer, match=LOOKUP):
        run(client, PlatformState())

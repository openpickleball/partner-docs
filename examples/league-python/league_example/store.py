# SPDX-License-Identifier: Apache-2.0
"""The league platform's own record of what it sent to OPEN.

A real platform keeps this in its database. The example keeps it in one
JSON file. For each match it keeps the outcome: recorded, with its OPEN
Code and the status last read, or failed, with OPEN's reasons and the
fingerprint of the payload that failed. A failed match is sent again only
when its payload changes, so a match is never resent unchanged.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Literal

Outcome = Literal["recorded", "failed"]


class StateError(Exception):
    """The state file cannot be read."""


class SaveError(Exception):
    """The state file cannot be written."""


@dataclass
class FieldError:
    field: str | None
    code: str
    message: str


@dataclass
class Failure:
    code: str
    message: str
    errors: list[FieldError] = field(default_factory=list)


@dataclass
class MatchRecord:
    external_id: str
    outcome: Outcome
    code: str | None = None
    status: str | None = None
    held: bool | None = None
    correction: str | None = None
    # False when OPEN no longer lists the recorded match, such as after a
    # sandbox reset. None until the status is read.
    listed: bool | None = None
    # For a failed match: what failed, and the payload it failed with.
    fingerprint: str | None = None
    failure: Failure | None = None


@dataclass
class PlatformState:
    # The day the league's results were built from, kept so a later run
    # builds the same payloads.
    season_day: str | None = None
    matches: dict[str, MatchRecord] = field(default_factory=dict)


def fingerprint(payload: dict[str, Any]) -> str:
    """The sha256 of the payload as canonical JSON."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def _record(data: dict[str, Any]) -> MatchRecord:
    failure = data.get("failure")
    return MatchRecord(
        external_id=data["external_id"],
        outcome=data["outcome"],
        code=data.get("code"),
        status=data.get("status"),
        held=data.get("held"),
        correction=data.get("correction"),
        listed=data.get("listed"),
        fingerprint=data.get("fingerprint"),
        failure=None
        if failure is None
        else Failure(
            code=failure["code"],
            message=failure["message"],
            errors=[FieldError(**error) for error in failure.get("errors", [])],
        ),
    )


def load(path: Path) -> PlatformState:
    """Read the state file. A missing file is an empty state."""
    if not path.exists():
        return PlatformState()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        state = PlatformState(
            season_day=data.get("season_day"),
            matches={key: _record(value) for key, value in data.get("matches", {}).items()},
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise StateError(f"The state file {path} cannot be read: {error!r}") from error
    if state.season_day is not None:
        try:
            date.fromisoformat(state.season_day)
        except (TypeError, ValueError) as error:
            raise StateError(f"The state file {path} has no valid season_day.") from error
    if any(r.outcome not in ("recorded", "failed") for r in state.matches.values()):
        raise StateError(f"The state file {path} holds an unknown outcome.")
    return state


def save(path: Path, state: PlatformState) -> None:
    """Write the state file whole, or not at all."""
    text = json.dumps(asdict(state), indent=2, sort_keys=True) + "\n"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    except OSError as error:
        raise SaveError(f"The state file {path} cannot be saved: {error}") from error
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            file.write(text)
        Path(temporary).replace(path)
    except BaseException as error:
        Path(temporary).unlink(missing_ok=True)
        if isinstance(error, OSError):
            raise SaveError(f"The state file {path} cannot be saved: {error}") from error
        raise

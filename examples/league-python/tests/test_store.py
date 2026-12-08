# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import pytest

from league_example.store import (
    Failure,
    FieldError,
    MatchRecord,
    PlatformState,
    StateError,
    fingerprint,
    load,
    save,
)


def test_a_fingerprint_ignores_key_order() -> None:
    assert fingerprint({"a": 1, "b": [1, 2]}) == fingerprint({"b": [1, 2], "a": 1})


def test_a_fingerprint_changes_with_the_payload() -> None:
    assert fingerprint({"a": 1}) != fingerprint({"a": 2})


def test_a_missing_file_is_an_empty_state(tmp_path: Path) -> None:
    state = load(tmp_path / "none.json")
    assert state == PlatformState()


def test_a_state_survives_a_save_and_a_load(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    state = PlatformState(season_day="2026-12-08")
    state.matches["example-league-1"] = MatchRecord(
        external_id="example-league-1",
        outcome="recorded",
        code="M-TEST-0001",
        status="confirmed",
        held=False,
    )
    state.matches["example-league-4"] = MatchRecord(
        external_id="example-league-4",
        outcome="failed",
        fingerprint="abc",
        failure=Failure(
            code="validation_error",
            message="The request is not valid.",
            errors=[
                FieldError(field="body.matches.0.team_b.0", code="unmapped_player", message="x")
            ],
        ),
    )
    save(path, state)
    assert load(path) == state
    assert [p.name for p in tmp_path.iterdir()] == ["state.json"]


def test_a_corrupt_state_file_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    for text in ("{not json", '{"matches": {"x": {"outcome": "recorded"}}}', "[]"):
        path.write_text(text)
        with pytest.raises(StateError, match=str(path)):
            load(path)

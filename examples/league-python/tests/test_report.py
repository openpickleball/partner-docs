# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from typing import Any

import pytest

from league_example.ratings import Rating
from league_example.report import player_lines, rating_line, render
from league_example.store import Failure, FieldError, MatchRecord, PlatformState
from league_example.sync import SyncResult
from tests.conftest import rating


def line(**changes: Any) -> str:
    return rating_line("doubles", Rating.from_api(rating(**changes)))


def test_a_rating_line_holds_its_reliability() -> None:
    text = line(established=True)
    assert text.startswith("doubles 3.569, reliability 13.8 (new)")
    assert "provisional" not in text


def test_a_rating_not_established_is_labeled_provisional() -> None:
    assert "doubles 3.569 (provisional), reliability 13.8 (new)" in line()


def test_a_provisional_update_says_it_may_change() -> None:
    assert "may change" in line(provisional=True)
    assert "may change" not in line(provisional=False)


def test_imported_reliability_is_shown_apart() -> None:
    text = line(imported_reliability=40.0)
    assert "reliability 13.8 (new)" in text
    assert "imported reliability 40.0, shown apart" in text


def test_a_demonstration_rating_says_so() -> None:
    assert "demonstration rating" in line(demonstration=True)
    assert "demonstration" not in line(demonstration=False)


def test_a_rating_without_reliability_is_refused() -> None:
    value = rating()
    del value["reliability"]
    with pytest.raises(ValueError, match="reliability"):
        Rating.from_api(value)


def test_a_player_not_found_prints_no_rating() -> None:
    result = {"platform_player_id": "not-linked-player", "found": False, "ratings": {}}
    lines = player_lines(result)
    assert lines == ["not-linked-player: no rating (not found, or not shared with partners)"]


def test_a_found_player_prints_each_format() -> None:
    result = {
        "platform_player_id": "sandbox-player-1",
        "found": True,
        "code": "P-TEST-0001",
        "ratings": {"doubles": rating(), "singles": rating(rating=3.1, reliability=5.0)},
    }
    lines = player_lines(result)
    assert lines[0] == "sandbox-player-1 (P-TEST-0001):"
    assert lines[1].strip().startswith("singles 3.1 (provisional), reliability 5.0")
    assert lines[2].strip().startswith("doubles 3.569 (provisional), reliability 13.8")


def test_the_report_lists_matches_and_attention() -> None:
    state = PlatformState()
    state.matches["example-league-1"] = MatchRecord(
        external_id="example-league-1", outcome="recorded", code="M-TEST-0001", status="disputed"
    )
    state.matches["example-league-4"] = MatchRecord(
        external_id="example-league-4",
        outcome="failed",
        fingerprint="abc",
        failure=Failure(
            code="validation_error",
            message="The request is not valid.",
            errors=[
                FieldError(field="body.matches.3.team_b.0", code="unmapped_player", message="No.")
            ],
        ),
    )
    result = SyncResult(
        demonstration=True,
        attention=[state.matches["example-league-1"]],
        skipped=["example-league-4"],
    )
    text = render(result, state)
    assert "example-league-1: recorded as M-TEST-0001, disputed" in text
    assert "example-league-4: failed, validation_error" in text
    assert "body.matches.3.team_b.0 unmapped_player" in text
    assert "Needs attention: example-league-1 (disputed)" in text
    assert "demonstration" in text.lower()


def test_a_match_open_no_longer_lists_is_reported() -> None:
    state = PlatformState()
    state.matches["example-league-1"] = MatchRecord(
        external_id="example-league-1",
        outcome="recorded",
        code="M-TEST-0001",
        status="confirmed",
        listed=False,
    )
    result = SyncResult(attention=[state.matches["example-league-1"]])
    text = render(result, state)
    assert "example-league-1: recorded as M-TEST-0001, not listed by OPEN" in text
    assert "Needs attention: example-league-1 (not listed by OPEN)" in text

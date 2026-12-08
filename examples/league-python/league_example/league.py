# SPDX-License-Identifier: Apache-2.0
"""The made-up league's results.

Every player is made up: `sandbox-player-1` to `sandbox-player-8` are the
sandbox seed's platform player IDs, already linked and confirmed for the
sandbox Organizer. `not-linked-player` has no confirmed link, so its match
fails with `unmapped_player`, as the integration guide shows.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any


@dataclass(frozen=True)
class LeagueMatch:
    external_id: str
    played_on: date
    format: str
    team_a: tuple[str, ...]
    team_b: tuple[str, ...]
    games: tuple[tuple[int, int], ...]

    @property
    def players(self) -> tuple[str, ...]:
        return (*self.team_a, *self.team_b)

    def payload(self, event: str) -> dict[str, Any]:
        """The match in OPEN's submission format, version 1."""
        return {
            "external_id": self.external_id,
            "event": event,
            "played_on": self.played_on.isoformat(),
            "format": self.format,
            "team_a": [{"platform_player_id": player} for player in self.team_a],
            "team_b": [{"platform_player_id": player} for player in self.team_b],
            "games": [{"team_a": a, "team_b": b} for a, b in self.games],
        }


def season(day: date) -> list[LeagueMatch]:
    """The league's results, played one to three days before `day`.

    `day` is a UTC date: OPEN refuses a match played in the future, and the
    sandbox Event spans 60 days back.
    """

    def match(
        number: int,
        days_ago: int,
        team_a: tuple[str, ...],
        team_b: tuple[str, ...],
        *games: tuple[int, int],
    ) -> LeagueMatch:
        return LeagueMatch(
            external_id=f"example-league-{number}",
            played_on=day - timedelta(days=days_ago),
            format="singles" if len(team_a) == 1 else "doubles",
            team_a=team_a,
            team_b=team_b,
            games=games,
        )

    p = [f"sandbox-player-{n}" for n in range(1, 9)]
    return [
        match(1, 3, (p[0],), (p[1],), (11, 6), (11, 9)),
        match(2, 3, (p[2], p[3]), (p[4], p[5]), (11, 4), (8, 11), (11, 7)),
        match(3, 2, (p[6], p[7]), (p[0], p[1]), (11, 9), (11, 13), (11, 3)),
        match(4, 2, (p[6],), ("not-linked-player",), (11, 5), (11, 2)),
        match(5, 1, (p[3],), (p[7],), (11, 7), (6, 11), (11, 9)),
    ]

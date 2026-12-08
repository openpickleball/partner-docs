# SPDX-License-Identifier: Apache-2.0
"""The run's report: each match's outcome and each player's ratings.

The OPEN standard requires any app that shows an OPEN rating to show its
reliability next to it. `rating_line` is the one place a rating becomes
text, and a rating cannot be built without its reliability.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from league_example.store import PlatformState
from league_example.sync import SyncResult, describe

# Official formats, in the order they are shown.
FORMATS = ("singles", "doubles")
DEMONSTRATION_NOTICE = (
    "No OPEN rating is live. Every rating below is a demonstration rating: "
    "do not show it to players as an OPEN rating."
)


@dataclass(frozen=True)
class Rating:
    rating: float
    reliability: float
    reliability_level: str
    established: bool
    provisional: bool
    demonstration: bool
    imported_reliability: float | None = None

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> Rating:
        """Read a rating. One without its reliability is refused."""
        for name in ("rating", "reliability", "reliability_level"):
            if data.get(name) is None:
                raise ValueError(f"A rating without {name} cannot be shown.")
        imported = data.get("imported_reliability")
        return cls(
            rating=float(data["rating"]),
            reliability=float(data["reliability"]),
            reliability_level=str(data["reliability_level"]),
            established=bool(data.get("established", False)),
            provisional=bool(data.get("provisional", True)),
            demonstration=bool(data.get("demonstration", True)),
            imported_reliability=None if imported is None else float(imported),
        )


def rating_line(format_name: str, rating: Rating) -> str:
    """One rating, with its reliability in the same line."""
    label = "" if rating.established else " (provisional)"
    text = (
        f"{format_name} {rating.rating}{label}, "
        f"reliability {rating.reliability} ({rating.reliability_level})"
    )
    if rating.provisional:
        text += ", may change at the next full replay"
    if rating.imported_reliability is not None:
        text += f"; imported reliability {rating.imported_reliability}, shown apart"
    if rating.demonstration:
        text += " [demonstration rating]"
    return text


def player_lines(result: dict[str, Any]) -> list[str]:
    """A lookup result: no rating for a player not found."""
    name = result.get("platform_player_id") or result.get("player")
    if not result.get("found"):
        return [f"{name}: no rating (not found, or not shared with partners)"]
    ratings = result.get("ratings") or {}
    lines = [f"{name} ({result.get('code')}):"]
    shown = [f for f in FORMATS if f in ratings]
    lines += [f"  {rating_line(f, Rating.from_api(ratings[f]))}" for f in shown]
    if not shown:
        lines.append("  no rating yet")
    return lines


def match_line(external_id: str, state: PlatformState) -> str:
    record = state.matches[external_id]
    if record.outcome == "failed":
        return f"{external_id}: failed, {describe(record.failure)}"
    if record.listed is False:
        return f"{external_id}: recorded as {record.code}, not listed by OPEN"
    held = ", held" if record.held else ""
    return f"{external_id}: recorded as {record.code}, {record.status or 'status not read'}{held}"


def render(result: SyncResult, state: PlatformState) -> str:
    lines = ["Matches:"]
    lines += [f"  {match_line(i, state)}" for i in sorted(state.matches, key=_number)]
    if result.skipped:
        lines.append(f"Not sent again, unchanged since they failed: {', '.join(result.skipped)}")
    for record in result.attention:
        if record.listed is False:
            reason = "not listed by OPEN"
        else:
            reasons = [record.status or ""] + (["held"] if record.held else [])
            reason = ", ".join(r for r in reasons if r and r != "confirmed")
        lines.append(f"Needs attention: {record.external_id} ({reason})")
    lines.append("")
    lines.append("Ratings:")
    if result.demonstration:
        lines.append(f"  {DEMONSTRATION_NOTICE}")
    for item in result.ratings:
        lines += [f"  {line}" for line in player_lines(item)]
    return "\n".join(lines)


def _number(external_id: str) -> tuple[int, str]:
    tail = external_id.rsplit("-", 1)[-1]
    return (int(tail) if tail.isdigit() else 0, external_id)

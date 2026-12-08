# SPDX-License-Identifier: Apache-2.0
"""A rating as OPEN serves it. A rating cannot be read without its reliability."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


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

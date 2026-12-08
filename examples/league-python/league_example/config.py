# SPDX-License-Identifier: Apache-2.0
"""The five values the program needs, read from the environment only."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

DEFAULT_BASE_URL = "http://localhost:8000"
REQUIRED = ("OPEN_CLIENT_ID", "OPEN_CLIENT_SECRET", "OPEN_ORGANIZER", "OPEN_EVENT")


class ConfigError(Exception):
    """A value the program needs is not set."""


@dataclass(frozen=True)
class Config:
    base_url: str
    client_id: str
    # Kept out of the repr, so a log line or a traceback never shows it.
    client_secret: str = field(repr=False)
    organizer: str
    event: str


def from_env(env: Mapping[str, str]) -> Config:
    """Read the values setup printed. A missing or blank one is named."""
    missing = [name for name in REQUIRED if not env.get(name, "").strip()]
    if missing:
        raise ConfigError(f"Set these environment variables: {', '.join(missing)}.")
    base_url = env.get("OPEN_BASE_URL", "").strip() or DEFAULT_BASE_URL
    return Config(
        base_url=base_url.rstrip("/"),
        client_id=env["OPEN_CLIENT_ID"].strip(),
        client_secret=env["OPEN_CLIENT_SECRET"].strip(),
        organizer=env["OPEN_ORGANIZER"].strip(),
        event=env["OPEN_EVENT"].strip(),
    )

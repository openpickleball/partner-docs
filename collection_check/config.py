# SPDX-License-Identifier: Apache-2.0
"""Read collection.toml: the backend release the collection is checked against."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from builder.config import ConfigError, tag_key

COMMIT = re.compile(r"[0-9a-f]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")
IMAGE = re.compile(r"ghcr\.io/openpickleball/backend:([0-9a-f]{40})@sha256:[0-9a-f]{64}")


@dataclass(frozen=True)
class ReleasePin:
    tag: str
    commit: str
    image: str
    compose_sha256: str

    @property
    def compose_url(self) -> str:
        return (
            "https://raw.githubusercontent.com/openpickleball/backend/"
            f"{self.commit}/sandbox/compose.yaml"
        )


def load(path: Path) -> ReleasePin:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    try:
        release = data["release"]
        pin = ReleasePin(
            tag=release["tag"],
            commit=release["commit"],
            image=release["image"],
            compose_sha256=release["compose_sha256"],
        )
    except (KeyError, TypeError) as error:
        raise ConfigError(f"{path.name} is missing {error}") from error
    tag_key(pin.tag)
    if not isinstance(pin.commit, str) or COMMIT.fullmatch(pin.commit) is None:
        raise ConfigError("release.commit must be a full 40-character commit SHA.")
    image = IMAGE.fullmatch(pin.image) if isinstance(pin.image, str) else None
    if image is None:
        raise ConfigError(
            "release.image must be ghcr.io/openpickleball/backend:<commit>@sha256:<digest>."
        )
    if image.group(1) != pin.commit:
        raise ConfigError("release.image must be tagged with release.commit.")
    if not isinstance(pin.compose_sha256, str) or SHA256.fullmatch(pin.compose_sha256) is None:
        raise ConfigError("release.compose_sha256 is not a sha256.")
    return pin

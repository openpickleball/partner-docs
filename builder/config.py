# SPDX-License-Identifier: Apache-2.0
"""Read site.toml: the guides switch, the API releases, and the verifier pin."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

TAG = re.compile(r"v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
SHA256 = re.compile(r"[0-9a-f]{64}")


class ConfigError(Exception):
    """site.toml is missing a value or holds one the build refuses."""


@dataclass(frozen=True)
class VerifierPin:
    version: str
    sha256: dict[str, str]


@dataclass(frozen=True)
class SiteConfig:
    publish_guides: bool
    releases: tuple[str, ...]
    verifier: VerifierPin


def tag_key(tag: str) -> tuple[int, int, int]:
    """Sort key for a vX.Y.Z tag."""
    match = TAG.fullmatch(tag)
    if match is None:
        raise ConfigError(f"Not a release tag of the form vX.Y.Z: {tag!r}")
    major, minor, patch = (int(part) for part in match.groups())
    return major, minor, patch


def load(path: Path) -> SiteConfig:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    try:
        publish = data["guides"]["publish"]
        releases = data["api"]["releases"]
        version = data["slsa_verifier"]["version"]
        sha256 = data["slsa_verifier"]["sha256"]
    except KeyError as error:
        raise ConfigError(f"{path.name} is missing {error}") from error
    if not isinstance(publish, bool):
        raise ConfigError("guides.publish must be true or false.")
    if not isinstance(releases, list) or not all(isinstance(t, str) for t in releases):
        raise ConfigError("api.releases must be a list of tags.")
    for tag in releases:
        tag_key(tag)
    if len(set(releases)) != len(releases):
        raise ConfigError("api.releases lists a tag twice.")
    if not isinstance(version, str) or TAG.fullmatch(version) is None:
        raise ConfigError("slsa_verifier.version must be a vX.Y.Z tag.")
    if not isinstance(sha256, dict) or not sha256:
        raise ConfigError("slsa_verifier.sha256 must map platforms to checksums.")
    for platform, digest in sha256.items():
        if not isinstance(digest, str) or SHA256.fullmatch(digest) is None:
            raise ConfigError(f"slsa_verifier.sha256.{platform} is not a sha256.")
    ordered = tuple(sorted(releases, key=tag_key, reverse=True))
    return SiteConfig(
        publish_guides=publish,
        releases=ordered,
        verifier=VerifierPin(version=version, sha256=dict(sha256)),
    )

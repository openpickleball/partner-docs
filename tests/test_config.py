# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from pathlib import Path

import pytest

from builder import config

ROOT = Path(__file__).resolve().parent.parent
DIGEST = "0" * 64


def write(tmp_path: Path, guides: str = "false", releases: str = "[]") -> Path:
    path = tmp_path / "site.toml"
    path.write_text(
        f"[guides]\npublish = {guides}\n[api]\nreleases = {releases}\n"
        f'[slsa_verifier]\nversion = "v2.7.1"\n[slsa_verifier.sha256]\nlinux-amd64 = "{DIGEST}"\n',
        encoding="utf-8",
    )
    return path


def test_committed_config_holds_the_guides() -> None:
    cfg = config.load(ROOT / "site.toml")
    assert cfg.publish_guides is False
    assert set(cfg.verifier.sha256) == {
        "linux-amd64",
        "linux-arm64",
        "darwin-amd64",
        "darwin-arm64",
    }


def test_releases_sort_newest_first(tmp_path: Path) -> None:
    cfg = config.load(write(tmp_path, releases='["v0.2.0", "v0.10.0", "v0.9.1"]'))
    assert cfg.releases == ("v0.10.0", "v0.9.1", "v0.2.0")


@pytest.mark.parametrize(
    "releases",
    ['["0.2.0"]', '["v0.2"]', '["v0.2.0-rc.1"]', '["v0.2.0; rm"]', '["v1.0.0", "v1.0.0"]'],
)
def test_bad_releases_are_refused(tmp_path: Path, releases: str) -> None:
    with pytest.raises(config.ConfigError):
        config.load(write(tmp_path, releases=releases))


def test_guides_switch_must_be_a_boolean(tmp_path: Path) -> None:
    with pytest.raises(config.ConfigError):
        config.load(write(tmp_path, guides='"yes"'))

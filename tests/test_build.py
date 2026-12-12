# SPDX-License-Identifier: Apache-2.0
"""Build the real site, with no release listed, as the build command does."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

from builder import config

ROOT = Path(__file__).resolve().parent.parent


def test_build_publishes_the_listed_releases_and_follows_the_switch() -> None:
    subprocess.run([sys.executable, "-m", "builder"], cwd=ROOT, check=True)
    site = ROOT / "site"
    cfg = config.load(ROOT / "site.toml")
    overview = (site / "api" / "index.html").read_text()
    if cfg.releases:
        # Each listed release was verified, then published with its bundle.
        assert "The latest release is" in overview
        for tag in cfg.releases:
            for name in ("index.html", "openapi.json", "openapi.sigstore.json"):
                assert (site / "api" / tag / name).exists(), (tag, name)
    else:
        assert "No API release published yet." in overview
    assert "Page not found" in (site / "404.html").read_text()
    assert (site / "guides").exists() is cfg.publish_guides
    assert "https://partner.openpb.org/api/" in (site / "llms.txt").read_text()


def test_build_publishes_the_submission_format_outside_the_guides() -> None:
    subprocess.run([sys.executable, "-m", "builder"], cwd=ROOT, check=True)
    site = ROOT / "site"
    assert (site / "submission-format" / "index.html").exists()
    url = "https://partner.openpb.org/submission-format/"
    assert url in (site / "llms.txt").read_text()
    full = (site / "llms-full.txt").read_text()
    assert f"<!-- Source: {url} -->" in full
    assert "GET /api/v1/partner/organizers" in full


def test_build_publishes_the_error_codes_outside_the_guides() -> None:
    subprocess.run([sys.executable, "-m", "builder"], cwd=ROOT, check=True)
    site = ROOT / "site"
    assert (site / "error-codes" / "index.html").exists()
    url = "https://partner.openpb.org/error-codes/"
    assert url in (site / "llms.txt").read_text()
    full = (site / "llms-full.txt").read_text()
    assert f"<!-- Source: {url} -->" in full
    assert "Codes are stable within `/api/v1/`." in full
    assert "`insufficient_scope`" in full


def build_copy(tmp_path: Path, *, publish: bool) -> Path:
    """Build a copy of the site with the guides switch set to publish."""
    for name in ("builder", "pages", "overrides"):
        shutil.copytree(ROOT / name, tmp_path / name, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(ROOT / "mkdocs.yml", tmp_path / "mkdocs.yml")
    toml = (ROOT / "site.toml").read_text()
    toml, count = re.subn(
        r"^publish = (true|false)$", f"publish = {str(publish).lower()}", toml, flags=re.M
    )
    assert count == 1
    (tmp_path / "site.toml").write_text(toml)
    subprocess.run([sys.executable, "-m", "builder"], cwd=tmp_path, check=True)
    return tmp_path / "site"


def test_build_with_the_guides_held(tmp_path: Path) -> None:
    site = build_copy(tmp_path, publish=False)
    assert not (site / "guides").exists()
    for name in ("llms.txt", "llms-full.txt", "search.json", "sitemap.xml"):
        text = (site / name).read_text()
        assert "guides/" not in text, name
        assert "The partner sandbox" not in text, name
    assert (site / "submission-format" / "index.html").exists()


def test_build_with_the_guides_published(tmp_path: Path) -> None:
    site = build_copy(tmp_path, publish=True)
    assert (site / "guides" / "sandbox" / "index.html").exists()
    assert (site / "submission-format" / "index.html").exists()
    llms = (site / "llms.txt").read_text()
    assert "https://partner.openpb.org/guides/sandbox/" in llms
    assert "https://partner.openpb.org/submission-format/" in llms


GUIDE_LINKS = [
    f"guides/{name}/" for name in ("integration", "account-linking", "sandbox", "agent-skill")
]


def test_the_home_page_links_every_guide_when_published(tmp_path: Path) -> None:
    site = build_copy(tmp_path, publish=True)
    home = (site / "index.html").read_text()
    article = home[home.index("<article") : home.index("</article>")]
    assert [link for link in GUIDE_LINKS if f'href="{link}"' not in article] == []
    assert "published here later" not in home
    for name in ("index.html", "llms.txt", "llms-full.txt"):
        assert "guides:" not in (site / name).read_text(), name


def test_the_home_page_has_no_guide_section_when_held(tmp_path: Path) -> None:
    site = build_copy(tmp_path, publish=False)
    home = (site / "index.html").read_text()
    assert 'id="what-is-here"' in home
    assert 'id="guides"' not in home
    assert "published here later" not in home
    for name in ("index.html", "llms.txt", "llms-full.txt"):
        text = (site / name).read_text()
        assert "guides/" not in text, name
        assert "guides:" not in text, name

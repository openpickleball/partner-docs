# SPDX-License-Identifier: Apache-2.0
"""Build the real site, with no release listed, as the build command does."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_build_without_a_release_holds_the_guides() -> None:
    subprocess.run([sys.executable, "-m", "builder"], cwd=ROOT, check=True)
    site = ROOT / "site"
    assert "No API release published yet." in (site / "api" / "index.html").read_text()
    assert "Page not found" in (site / "404.html").read_text()
    assert not (site / "guides").exists()
    for name in ("llms.txt", "llms-full.txt", "search.json", "sitemap.xml"):
        text = (site / name).read_text()
        assert "submission-format" not in text, name
        assert "Submission format" not in text, name
    assert "https://partner.openpb.org/api/" in (site / "llms.txt").read_text()

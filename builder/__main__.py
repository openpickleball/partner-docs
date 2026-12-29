# SPDX-License-Identifier: Apache-2.0
"""Build the partner docs site into site/.

Run it from the repository root:

    uv run python -m builder

It reads site.toml, stages the published pages in build/docs, fetches
and verifies each listed backend release's OpenAPI document, renders one
reference page per release, runs a strict Zensical build, marks each
email address in the pages so that the host leaves it readable, and
writes /llms.txt and /llms-full.txt into site/.
"""

from __future__ import annotations

import logging
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from builder import config, emails, openapi_markdown, pages, releases

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
SITE = ROOT / "site"
TEMPLATES = Path(__file__).resolve().parent / "templates"


def api_pages(cfg: config.SiteConfig, docs: Path) -> None:
    api = docs / "api"
    api.mkdir(parents=True, exist_ok=True)
    if not cfg.releases:
        shutil.copyfile(TEMPLATES / "no-release.md", api / "index.md")
        return
    binary = releases.verifier(cfg.verifier, releases.VERIFIER_CACHE)
    for tag in cfg.releases:
        document = releases.fetch(tag, BUILD / "releases", binary)
        folder = api / tag
        folder.mkdir()
        for name in (releases.DOCUMENT, releases.ATTESTATION):
            shutil.copyfile(BUILD / "releases" / tag / name, folder / name)
        markdown = openapi_markdown.render(document, tag)
        (folder / "index.md").write_text(markdown, encoding="utf-8")
    versions = "\n".join(f"- [{tag}]({tag}/index.md)" for tag in cfg.releases)
    overview = (
        (TEMPLATES / "overview.md")
        .read_text(encoding="utf-8")
        .format(latest=cfg.releases[0], versions=versions)
    )
    (api / "index.md").write_text(overview, encoding="utf-8")


def build() -> None:
    cfg = config.load(ROOT / "site.toml")
    if BUILD.exists():
        shutil.rmtree(BUILD)
    BUILD.mkdir()
    docs = BUILD / "docs"
    pages.stage(ROOT / "pages", docs, publish_guides=cfg.publish_guides)
    if (docs / "api").exists():
        raise pages.PageError("pages/api/ is generated. Do not add pages there.")
    api_pages(cfg, docs)
    generated = ROOT / "build.mkdocs.yml"
    paths = pages.write_config(
        ROOT / "mkdocs.yml",
        generated,
        docs_dir="build/docs",
        publish_guides=cfg.publish_guides,
        releases=cfg.releases,
    )
    pages.check_nav(docs, paths)
    published = [pages.read_page(docs, path) for path in paths]

    if SITE.exists():
        shutil.rmtree(SITE)
    subprocess.run(
        [sys.executable, "-m", "zensical", "build", "--strict", "--clean", "-f", str(generated)],
        check=True,
        cwd=ROOT,
    )
    emails.keep_site_readable(SITE)

    site_config = yaml.safe_load(generated.read_text(encoding="utf-8"))
    name = site_config["site_name"]
    summary = site_config["site_description"]
    site_url = site_config["site_url"]
    (SITE / "llms.txt").write_text(
        pages.llms_index(name, summary, site_url, published), encoding="utf-8"
    )
    (SITE / "llms-full.txt").write_text(
        pages.llms_full(name, summary, site_url, published), encoding="utf-8"
    )
    if not (SITE / "404.html").exists():
        raise pages.PageError("The build wrote no 404.html.")


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        build()
    except (
        config.ConfigError,
        releases.ReleaseError,
        pages.PageError,
        subprocess.CalledProcessError,
    ) as error:
        logging.getLogger(__name__).error("Build failed: %s", error)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

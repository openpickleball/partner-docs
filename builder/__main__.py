# SPDX-License-Identifier: Apache-2.0
"""Build the partner docs site into site/.

Run it from the repository root:

    uv run python -m builder

It reads site.toml, stages the published pages in build/docs, fetches
and verifies each listed backend release's OpenAPI document, renders one
reference page per release, runs a strict Zensical build, marks each
email address in the pages so that the host leaves it readable, and
writes /llms.txt and /llms-full.txt into site/. Of the reference,
/llms-full.txt holds only the latest release's partner operations.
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


def api_pages(cfg: config.SiteConfig, docs: Path, site_url: str) -> pages.Page | None:
    """Write the reference into docs/api. Return the section for /llms-full.txt."""
    api = docs / "api"
    api.mkdir(parents=True, exist_ok=True)
    if not cfg.releases:
        shutil.copyfile(TEMPLATES / "no-release.md", api / "index.md")
        return None
    binary = releases.verifier(cfg.verifier, releases.VERIFIER_CACHE)
    documents = {tag: releases.fetch(tag, BUILD / "releases", binary) for tag in cfg.releases}
    for tag, document in documents.items():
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
    latest = cfg.releases[0]
    return pages.Page(
        path=f"api/{latest}/index.md",
        title=f"API reference {latest}: partner operations",
        description="The operations a partner uses.",
        body=openapi_markdown.render_partner(documents[latest], cfg.releases, f"{site_url}api/"),
    )


def build() -> None:
    cfg = config.load(ROOT / "site.toml")
    site_config = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
    site_url = site_config["site_url"]
    if BUILD.exists():
        shutil.rmtree(BUILD)
    BUILD.mkdir()
    docs = BUILD / "docs"
    pages.stage(ROOT / "pages", docs, publish_guides=cfg.publish_guides)
    if (docs / "api").exists():
        raise pages.PageError("pages/api/ is generated. Do not add pages there.")
    reference = api_pages(cfg, docs, site_url)
    generated = ROOT / "build.mkdocs.yml"
    paths = pages.write_config(
        ROOT / "mkdocs.yml",
        generated,
        docs_dir="build/docs",
        publish_guides=cfg.publish_guides,
        releases=cfg.releases,
    )
    pages.check_nav(docs, paths)
    # The llms files link each release's page, and do not list it as a page.
    release_pages = {f"api/{tag}/index.md" for tag in cfg.releases}
    published = [pages.read_page(docs, path) for path in paths if path not in release_pages]
    notice = pages.status_notice((ROOT / "overrides" / "main.html").read_text(encoding="utf-8"))
    skills = pages.skill_links(ROOT / "skills")

    if SITE.exists():
        shutil.rmtree(SITE)
    subprocess.run(
        [sys.executable, "-m", "zensical", "build", "--strict", "--clean", "-f", str(generated)],
        check=True,
        cwd=ROOT,
    )
    emails.keep_site_readable(SITE)

    name = site_config["site_name"]
    summary = site_config["site_description"]
    index = pages.llms_index(
        name,
        summary,
        site_url,
        published,
        notice=notice,
        releases=cfg.releases,
        skills=skills,
    )
    full = pages.llms_full(name, summary, site_url, published, notice=notice, reference=reference)
    (SITE / "llms.txt").write_text(index, encoding="utf-8")
    (SITE / "llms-full.txt").write_text(full, encoding="utf-8")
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

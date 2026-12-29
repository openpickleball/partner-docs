# SPDX-License-Identifier: Apache-2.0
"""Stage the pages to publish, write the generated config, and the llms files.

The build copies the published pages into one folder, adds the API
reference pages, and runs Zensical on that folder. The pages in /llms.txt
and /llms-full.txt come from the same folder, in navigation order, so text
held out of the site (the guides, and the guide blocks in other pages,
while site.toml holds them) is held out of them too. The status notice,
the skills, TOOLS, and the API reference section do not pass through that
filter, so they must link no guide. The one exception is the text of the
signed API document, which links guides and is published as it is.
"""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

import yaml

GUIDES = "guides"
BLOCK_START = "<!-- guides:start -->"
BLOCK_END = "<!-- guides:end -->"
# A comment that mentions "guide", read one line at a time. On a line that is
# not an exact marker it fails the build, because it may be a mistyped marker.
# One dash is enough to open it here. A comment that misspells "guide" itself
# is not caught.
GUIDE_COMMENT = re.compile(r"<!-(?:(?!-->).)*guide", re.IGNORECASE)
NOTICE_BLOCK = re.compile(r"{% block announce %}(.*?){% endblock %}", re.DOTALL)
# This repository's folders and files on GitHub, as they are on main.
FOLDERS = "https://github.com/openpickleball/partner-docs/tree/main"
RAW = "https://raw.githubusercontent.com/openpickleball/partner-docs/main"


class PageError(Exception):
    """A page is not valid, or the pages and the navigation do not agree."""


@dataclass(frozen=True)
class Page:
    path: str  # relative to the docs folder, with forward slashes
    title: str
    description: str
    body: str


@dataclass(frozen=True)
class Link:
    title: str
    url: str
    description: str


# What /llms.txt lists besides the pages, the API reference, and the skills.
# Link no guide here: the list stays the same while the guides are held. Name no version.
TOOLS = (
    Link(
        "Example league integration",
        f"{FOLDERS}/examples/league-python",
        "a small Python program that submits matches to the sandbox and reads ratings.",
    ),
    Link(
        "Request collection",
        f"{FOLDERS}/collection",
        "the partner API requests as a Bruno collection, for the local sandbox.",
    ),
    Link(
        "Match results CSV template",
        "https://partner.openpb.org/match-results-template.csv",
        "the file an organizer fills in to upload results.",
    ),
    Link(
        "Python client",
        "https://pypi.org/project/openpickleball-client/",
        "typed calls for every partner operation.",
    ),
    Link(
        "TypeScript client",
        "https://www.npmjs.com/package/@openpickleball/client",
        "typed calls for every partner operation.",
    ),
)


def apply_guide_blocks(path: str, text: str, *, publish_guides: bool) -> str:
    """Drop the guide block markers, and the text between them while held."""
    kept: list[str] = []
    in_block = False
    for line in text.splitlines(keepends=True):
        marker = line.strip()
        if marker == BLOCK_START:
            if in_block:
                raise PageError(f"{path} has a {BLOCK_START} inside a guide block.")
            in_block = True
        elif marker == BLOCK_END:
            if not in_block:
                raise PageError(f"{path} has a {BLOCK_END} with no {BLOCK_START}.")
            in_block = False
        elif GUIDE_COMMENT.search(line):
            raise PageError(
                f"{path} has a comment that mentions a guide but is not a marker: {marker!r}. "
                f"Write {BLOCK_START} or {BLOCK_END}, alone on its line."
            )
        elif publish_guides or not in_block:
            kept.append(line)
    if in_block:
        raise PageError(f"{path} has a {BLOCK_START} with no {BLOCK_END}.")
    return "".join(kept)


def stage(pages: Path, docs: Path, *, publish_guides: bool) -> None:
    """Copy the pages to publish into docs, without held guides or guide blocks."""
    if docs.exists():
        shutil.rmtree(docs)

    def ignore(folder: str, names: list[str]) -> set[str]:
        if not publish_guides and Path(folder) == pages:
            return {GUIDES} & set(names)
        return set()

    shutil.copytree(pages, docs, ignore=ignore)
    for page in sorted(docs.rglob("*.md")):
        text = page.read_text(encoding="utf-8")
        path = page.relative_to(docs).as_posix()
        page.write_text(
            apply_guide_blocks(path, text, publish_guides=publish_guides), encoding="utf-8"
        )


def nav_paths(nav: list[Any]) -> list[str]:
    """Every page path in a nav, in order."""
    paths: list[str] = []
    for entry in nav:
        values = entry.values() if isinstance(entry, dict) else [entry]
        for value in values:
            if isinstance(value, list):
                paths += nav_paths(value)
            elif isinstance(value, str) and "://" not in value:
                paths.append(value)
    return paths


def drop_guides(nav: list[Any]) -> list[Any]:
    """The nav without any entry under guides/, and no empty section."""
    kept: list[Any] = []
    for entry in nav:
        if isinstance(entry, dict):
            item: dict[str, Any] = {}
            for title, value in entry.items():
                if isinstance(value, list):
                    inner = drop_guides(value)
                    if inner:
                        item[title] = inner
                elif not (isinstance(value, str) and value.startswith(f"{GUIDES}/")):
                    item[title] = value
            if item:
                kept.append(item)
        elif not (isinstance(entry, str) and entry.startswith(f"{GUIDES}/")):
            kept.append(entry)
    return kept


def with_api_versions(nav: list[Any], releases: tuple[str, ...]) -> list[Any]:
    """Replace the `api/index.md` entry with a section listing each version."""
    section = [{"Overview": "api/index.md"}]
    section += [{tag: f"api/{tag}/index.md"} for tag in releases]
    result: list[Any] = []
    for entry in nav:
        if isinstance(entry, dict) and list(entry.values()) == ["api/index.md"]:
            result.append({next(iter(entry)): section} if releases else entry)
        else:
            result.append(entry)
    return result


def write_config(
    base: Path,
    out: Path,
    *,
    docs_dir: str,
    publish_guides: bool,
    releases: tuple[str, ...],
) -> list[str]:
    """Write the config Zensical builds with. Return the nav's page paths."""
    config = yaml.safe_load(base.read_text(encoding="utf-8"))
    nav = config["nav"]
    if not publish_guides:
        nav = drop_guides(nav)
    config["nav"] = with_api_versions(nav, releases)
    # Zensical reads paths relative to the config file and wants the
    # output inside that folder, so the generated config sits at the root.
    config["docs_dir"] = docs_dir
    config["site_dir"] = "site"
    out.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    return nav_paths(config["nav"])


def check_nav(docs: Path, paths: list[str]) -> None:
    """Fail when a staged page is not in the nav, or a nav entry has no page."""
    staged = {p.relative_to(docs).as_posix() for p in docs.rglob("*.md")}
    missing = sorted(set(paths) - staged)
    if missing:
        raise PageError(f"Nav entries with no page: {', '.join(missing)}")
    unlisted = sorted(staged - set(paths))
    if unlisted:
        raise PageError(f"Pages missing from nav in mkdocs.yml: {', '.join(unlisted)}")


def split_front_matter(text: str) -> tuple[dict[str, Any], str]:
    """A Markdown file's front matter, and the text after it."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.index("\n---\n", 4)
    return yaml.safe_load(text[4:end]) or {}, text[end + 5 :]


def read_page(docs: Path, path: str) -> Page:
    meta, text = split_front_matter((docs / path).read_text(encoding="utf-8"))
    body = text.strip() + "\n"
    title = next(
        (line[2:].split(" {#")[0].strip() for line in body.splitlines() if line.startswith("# ")),
        None,
    )
    description = meta.get("description")
    if not title or not isinstance(description, str) or not description.strip():
        raise PageError(f"{path} needs a `# ` title and a front matter description.")
    return Page(path=path, title=title, description=" ".join(description.split()), body=body)


def url_of(site_url: str, path: str) -> str:
    """The published URL of a page, as Zensical's directory URLs make it."""
    pure = PurePosixPath(path)
    if pure.name == "index.md":
        folder = pure.parent.as_posix()
        return site_url if folder == "." else f"{site_url}{folder}/"
    return f"{site_url}{pure.with_suffix('').as_posix()}/"


def status_notice(template: str) -> str:
    """The status notice in overrides/main.html, on one line."""
    block = NOTICE_BLOCK.search(template)
    notice = " ".join(block[1].split()) if block else ""
    if not notice:
        raise PageError("overrides/main.html has no status notice in its announce block.")
    return notice


def skill_links(folder: Path) -> list[Link]:
    """A link to each skill's SKILL.md, with the name and description it gives itself."""
    links: list[Link] = []
    for file in sorted(folder.glob("*/SKILL.md")):
        path = f"{file.parent.name}/{file.name}"
        meta, _ = split_front_matter(file.read_text(encoding="utf-8"))
        name, description = meta.get("name"), meta.get("description")
        if not name or not description:
            raise PageError(f"{folder.name}/{path} needs a name and a description.")
        links.append(Link(name, f"{RAW}/skills/{path}", " ".join(description.split())))
    return links


def llms_start(name: str, summary: str, site_url: str, notice: str) -> str:
    """What both llms files open with."""
    pilot = f"Read [the pilot]({site_url}#the-pilot) first."
    return f"# {name}\n\n> {summary}\n\n{notice} {pilot}\n"


def llms_index(
    name: str,
    summary: str,
    site_url: str,
    pages: list[Page],
    *,
    notice: str,
    releases: tuple[str, ...],
    skills: list[Link],
) -> str:
    """/llms.txt, in the llmstxt.org format. releases has the latest first."""
    lines = [llms_start(name, summary, site_url, notice), "## Pages", ""]
    for page in pages:
        lines.append(f"- [{page.title}]({url_of(site_url, page.path)}): {page.description}")
    if releases:
        lines += ["", "## API reference", ""]
    for tag in releases:
        which = ", the latest release" if tag == releases[0] else ""
        url = f"{site_url}api/{tag}/"
        lines.append(f"- [API reference {tag}]({url}): every operation in {tag}{which}.")
        lines.append(f"- [openapi.json {tag}]({url}openapi.json): the same, as OpenAPI JSON.")
    lines += ["", "## Tools and examples", ""]
    lines += [f"- [{link.title}]({link.url}): {link.description}" for link in (*skills, *TOOLS)]
    lines += ["", "## Optional", ""]
    lines.append(
        f"- [Full text]({site_url}llms-full.txt): every page under Pages, in one file"
        + (f", and the operations a partner uses in {releases[0]}." if releases else ".")
    )
    return "\n".join(lines) + "\n"


def llms_full(
    name: str,
    summary: str,
    site_url: str,
    pages: list[Page],
    *,
    notice: str,
    reference: Page | None,
) -> str:
    """/llms-full.txt: the full Markdown of the given pages, then the reference."""
    holds = "This file holds the full text of the site's pages."
    if reference:
        holds += (
            " Of the API reference, it holds only the operations a partner uses, "
            "from the latest release. The index links the full reference of each release."
        )
        pages = [*pages, reference]
    index = f"The index of the site is [llms.txt]({site_url}llms.txt)."
    parts = [f"{llms_start(name, summary, site_url, notice)}\n{index} {holds}\n"]
    for page in pages:
        parts.append(f"<!-- Source: {url_of(site_url, page.path)} -->\n\n{page.body}")
    return "\n---\n\n".join(parts)

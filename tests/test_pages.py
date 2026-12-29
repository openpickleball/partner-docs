# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import re
import subprocess
import tomllib
from pathlib import Path

import pytest
import yaml

from builder import pages

ROOT = Path(__file__).resolve().parent.parent

NAV = [
    {"Home": "index.md"},
    {"Guides": [{"Quick start": "guides/quick-start.md"}]},
    {"API reference": "api/index.md"},
]


def test_drop_guides_removes_the_section() -> None:
    assert pages.drop_guides(NAV) == [{"Home": "index.md"}, {"API reference": "api/index.md"}]


def test_api_versions_become_a_section() -> None:
    nav = pages.with_api_versions(NAV, ("v0.2.0", "v0.1.0"))
    assert nav[2] == {
        "API reference": [
            {"Overview": "api/index.md"},
            {"v0.2.0": "api/v0.2.0/index.md"},
            {"v0.1.0": "api/v0.1.0/index.md"},
        ]
    }


def test_no_release_keeps_one_api_page() -> None:
    assert pages.with_api_versions(NAV, ())[2] == {"API reference": "api/index.md"}


@pytest.mark.parametrize("publish", [True, False])
def test_stage_holds_guides_out(tmp_path: Path, publish: bool) -> None:
    source = tmp_path / "pages"
    (source / "guides").mkdir(parents=True)
    (source / "index.md").write_text("x")
    (source / "guides" / "quick-start.md").write_text("x")
    docs = tmp_path / "docs"
    pages.stage(source, docs, publish_guides=publish)
    assert (docs / "index.md").exists()
    assert (docs / "guides" / "quick-start.md").exists() is publish


def stage_home(tmp_path: Path, text: str, *, publish: bool) -> str:
    """Stage one home page and return its staged text."""
    source = tmp_path / "pages"
    source.mkdir()
    (source / "index.md").write_text(text)
    docs = tmp_path / "docs"
    pages.stage(source, docs, publish_guides=publish)
    return (docs / "index.md").read_text()


ONE_BLOCK = "Before.\n<!-- guides:start -->\nA guide.\n<!-- guides:end -->\nAfter.\n"
TWO_BLOCKS = ONE_BLOCK + "<!-- guides:start -->\nMore.\n<!-- guides:end -->\nLast.\n"


@pytest.mark.parametrize(
    ("text", "publish", "staged"),
    [
        (ONE_BLOCK, True, "Before.\nA guide.\nAfter.\n"),
        (ONE_BLOCK, False, "Before.\nAfter.\n"),
        (TWO_BLOCKS, True, "Before.\nA guide.\nAfter.\nMore.\nLast.\n"),
        (TWO_BLOCKS, False, "Before.\nAfter.\nLast.\n"),
    ],
    ids=["one-published", "one-held", "two-published", "two-held"],
)
def test_stage_follows_the_switch_in_guide_blocks(
    tmp_path: Path, text: str, publish: bool, staged: str
) -> None:
    assert stage_home(tmp_path, text, publish=publish) == staged


@pytest.mark.parametrize("publish", [True, False])
@pytest.mark.parametrize(
    "text",
    [
        "<!-- guides:start -->\nA guide.\n",
        "A guide.\n<!-- guides:end -->\n",
        "<!-- guides:start -->\n<!-- guides:start -->\nA guide.\n<!-- guides:end -->\n",
    ],
    ids=["no-end", "no-start", "nested"],
)
def test_stage_fails_on_unbalanced_guide_markers(tmp_path: Path, text: str, publish: bool) -> None:
    with pytest.raises(pages.PageError, match="index.md"):
        stage_home(tmp_path, text, publish=publish)


@pytest.mark.parametrize("publish", [True, False])
@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("<!-- guides: start -->\n", "<!-- guides: end -->\n"),
        ("<!--guides:start-->\n", "<!--guides:end-->\n"),
        ("<!-- guide:start -->\n", "<!-- guide:end -->\n"),
        ("<!-- Guides:Start -->\n", "<!-- Guides:End -->\n"),
        ("See <!-- guides:start -->", "<!-- guides:end --> here.\n"),
    ],
    ids=["space", "no-space", "singular", "capitals", "inline"],
)
def test_stage_fails_on_a_misspelled_guide_marker(
    tmp_path: Path, start: str, end: str, publish: bool
) -> None:
    text = f"Before.\n{start}A guide.\n{end}After.\n"
    with pytest.raises(pages.PageError) as error:
        stage_home(tmp_path, text, publish=publish)
    assert "index.md" in str(error.value)
    assert start.strip() in str(error.value)


@pytest.mark.parametrize("publish", [True, False])
def test_stage_keeps_prose_and_other_comments(tmp_path: Path, publish: bool) -> None:
    text = "The guides start here, and the guides: end there.\n<!-- Start of the list. -->\n"
    assert stage_home(tmp_path, text, publish=publish) == text


@pytest.mark.parametrize("publish", [True, False])
@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("<!--- guides:start --->", "<!--- guides:end --->"),
        ("<!- guides:start ->", "<!- guides:end ->"),
        ("<!-- guides:begin -->", "<!-- guides:finish -->"),
        ("<!-- guides:strat -->", "<!-- guides:edn -->"),
        ("<!-- guides:starts -->", "<!-- guides:ends -->"),
        ("<!-- start guides -->", "<!-- end guides -->"),
        ("<!-- START GUIDES -->", "<!-- END GUIDES -->"),
    ],
    ids=["three-dashes", "one-dash", "synonym", "typo", "plural", "reversed", "capitals"],
)
def test_stage_fails_on_any_other_comment_that_mentions_guide(
    tmp_path: Path, start: str, end: str, publish: bool
) -> None:
    text = f"Before.\n{start}\nA guide.\n{end}\nAfter.\n"
    with pytest.raises(pages.PageError) as error:
        stage_home(tmp_path, text, publish=publish)
    assert "index.md" in str(error.value)
    assert start in str(error.value)


@pytest.mark.parametrize("publish", [True, False])
def test_stage_keeps_a_guide_named_outside_the_comment(tmp_path: Path, publish: bool) -> None:
    text = "The guide <!-- a note --> and the other guide.\n"
    assert stage_home(tmp_path, text, publish=publish) == text


@pytest.mark.parametrize("publish", [True, False])
def test_stage_reads_a_guide_comment_past_a_bare_arrow(tmp_path: Path, publish: bool) -> None:
    """A comment ends at two dashes and an angle bracket, not at one dash."""
    start = "<!-- held -> guides:start -->"
    text = f"Before.\n{start}\nA guide.\n<!-- held -> guides:end -->\nAfter.\n"
    with pytest.raises(pages.PageError) as error:
        stage_home(tmp_path, text, publish=publish)
    assert "index.md" in str(error.value)
    assert start in str(error.value)


def test_every_page_in_pages_is_in_the_nav() -> None:
    nav = yaml.safe_load((ROOT / "mkdocs.yml").read_text())["nav"]
    listed = set(pages.nav_paths(nav)) - {"api/index.md"}
    found = {p.relative_to(ROOT / "pages").as_posix() for p in (ROOT / "pages").rglob("*.md")}
    assert listed == found


def test_every_guide_is_under_guides() -> None:
    nav = yaml.safe_load((ROOT / "mkdocs.yml").read_text())["nav"]
    held = set(pages.nav_paths(nav)) - set(pages.nav_paths(pages.drop_guides(nav)))
    assert held == {
        "guides/quick-start.md",
        "guides/integration.md",
        "guides/account-linking.md",
        "guides/sandbox.md",
        "guides/client-libraries.md",
        "guides/agent-skill.md",
    }


def test_check_nav(tmp_path: Path) -> None:
    (tmp_path / "index.md").write_text("x")
    (tmp_path / "extra.md").write_text("x")
    with pytest.raises(pages.PageError, match="extra.md"):
        pages.check_nav(tmp_path, ["index.md"])
    with pytest.raises(pages.PageError, match="gone.md"):
        pages.check_nav(tmp_path, ["index.md", "extra.md", "gone.md"])


def test_read_page_needs_a_description(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("# A\n\nText.\n")
    with pytest.raises(pages.PageError):
        pages.read_page(tmp_path, "a.md")


@pytest.mark.parametrize(
    ("path", "url"),
    [
        ("index.md", "https://x.test/"),
        ("api/index.md", "https://x.test/api/"),
        ("api/v1.0.0/index.md", "https://x.test/api/v1.0.0/"),
        ("guides/quick-start.md", "https://x.test/guides/quick-start/"),
    ],
)
def test_url_of(path: str, url: str) -> None:
    assert pages.url_of("https://x.test/", path) == url


HOME = pages.Page("index.md", "Home", "The home page.", "# Home\n\nHello.\n")
SKILL = pages.Link("a-skill", "https://x.test/SKILL.md", "Does a thing.")
LLMS_START = (
    "# Site\n\n> A site.\n\nThe notice. Read [the pilot](https://x.test/#the-pilot) first.\n"
)


def llms_index(releases: tuple[str, ...]) -> str:
    return pages.llms_index(
        "Site",
        "A site.",
        "https://x.test/",
        [HOME],
        notice="The notice.",
        releases=releases,
        skills=[SKILL],
    )


def llms_full(reference: pages.Page | None) -> str:
    return pages.llms_full(
        "Site", "A site.", "https://x.test/", [HOME], notice="The notice.", reference=reference
    )


def test_llms_index_lists_the_given_pages_and_skills() -> None:
    index = llms_index(("v2.0.0", "v1.0.0"))
    assert index.startswith(LLMS_START)
    assert "- [Home](https://x.test/): The home page." in index
    assert "- [a-skill](https://x.test/SKILL.md): Does a thing." in index
    for tool in pages.TOOLS:
        assert f"- [{tool.title}]({tool.url}): {tool.description}" in index
    assert "(https://x.test/llms-full.txt)" in index


def test_llms_index_links_each_release_and_names_the_latest() -> None:
    index = llms_index(("v2.0.0", "v1.0.0"))
    for tag in ("v2.0.0", "v1.0.0"):
        assert f"(https://x.test/api/{tag}/)" in index
        assert f"(https://x.test/api/{tag}/openapi.json)" in index
    latest = [line for line in index.splitlines() if "latest" in line]
    assert latest and all("v2.0.0" in line and "v1.0.0" not in line for line in latest)


def test_llms_index_has_no_reference_section_with_no_release() -> None:
    assert "## API reference" in llms_index(("v2.0.0",))
    assert "## API reference" not in llms_index(())


def test_llms_full_holds_the_given_pages_and_the_reference() -> None:
    reference = pages.Page("api/v2.0.0/index.md", "API", "Operations.", "# API\n\nCalls.\n")
    full = llms_full(reference)
    assert full.startswith(LLMS_START)
    assert "(https://x.test/llms.txt)" in full
    assert "<!-- Source: https://x.test/ -->\n\n# Home\n\nHello.\n" in full
    assert full.endswith("<!-- Source: https://x.test/api/v2.0.0/ -->\n\n# API\n\nCalls.\n")
    assert "latest release" in full


def test_llms_full_names_no_release_when_none_is_listed() -> None:
    full = llms_full(None)
    assert full.startswith(LLMS_START)
    assert full.endswith("# Home\n\nHello.\n")
    assert "latest release" not in full


def test_status_notice_is_the_banner_on_one_line() -> None:
    template = "a {% block announce %}\n  One.\n  Two.\n{% endblock %} b"
    assert pages.status_notice(template) == "One. Two."


@pytest.mark.parametrize("template", ["No block.", "{% block announce %}\n{% endblock %}"])
def test_status_notice_fails_without_a_notice(template: str) -> None:
    with pytest.raises(pages.PageError):
        pages.status_notice(template)


def test_skill_links_reads_every_committed_skill() -> None:
    files = sorted((ROOT / "skills").glob("*/SKILL.md"))
    assert files
    links = pages.skill_links(ROOT / "skills")
    raw = "https://raw.githubusercontent.com/openpickleball/partner-docs/main/"
    assert [link.url for link in links] == [f"{raw}{f.relative_to(ROOT)}" for f in files]
    for file, link in zip(files, links, strict=True):
        meta = yaml.safe_load(file.read_text().split("---\n")[1])
        assert (link.title, link.description) == (meta["name"], meta["description"])


def test_skill_links_are_sorted_by_folder(tmp_path: Path) -> None:
    for folder in ("b", "a"):
        (tmp_path / folder).mkdir()
        text = f"---\nname: {folder}\ndescription: Skill {folder}.\n---\n\n# Skill\n"
        (tmp_path / folder / "SKILL.md").write_text(text)
    assert [link.title for link in pages.skill_links(tmp_path)] == ["a", "b"]


@pytest.mark.parametrize("line", ["name: a", "description: Does a thing."])
def test_skill_links_fail_without_a_name_or_description(tmp_path: Path, line: str) -> None:
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "SKILL.md").write_text(f"---\n{line}\n---\n\n# A\n")
    with pytest.raises(pages.PageError, match="a/SKILL.md"):
        pages.skill_links(tmp_path)


def test_the_client_links_are_the_packages_the_guide_installs() -> None:
    guide = (ROOT / "pages" / "guides" / "client-libraries.md").read_text()
    python = re.search(r"^pip install (\S+)$", guide, re.M)
    npm = re.search(r"^npm install (\S+)$", guide, re.M)
    assert python is not None and npm is not None
    urls = {tool.url for tool in pages.TOOLS}
    assert f"https://pypi.org/project/{python[1]}/" in urls
    assert f"https://www.npmjs.com/package/{npm[1]}" in urls


def test_the_guide_names_every_variable_the_example_reads() -> None:
    """A reader following the guide's tip must set the names the example reads."""
    source = (ROOT / "examples" / "league-python" / "league_example" / "config.py").read_text()
    names = set(re.findall(r'"(OPEN_[A-Z_]+)"', source))
    assert names >= {"OPEN_BASE_URL", "OPEN_CLIENT_ID", "OPEN_EVENT"}
    guide = (ROOT / "pages" / "guides" / "integration.md").read_text()
    tip = guide[guide.index('!!! tip "See a whole integration run"') :]
    tip = tip[: tip.index("\n## ")]
    assert [name for name in sorted(names) if name not in tip] == []


def test_the_quick_start_pins_the_release_the_site_is_checked_against() -> None:
    """The page's commands use one commit, which must move with collection.toml."""
    release = tomllib.loads((ROOT / "collection.toml").read_text())["release"]
    page = (ROOT / "pages" / "guides" / "quick-start.md").read_text()
    assert set(re.findall(r"\b[0-9a-f]{40}\b", page)) == {release["commit"]}


# The old words for a pilot rating. The API field `demonstration` is allowed.
OLD_WORDS = re.compile(r"demonstration\s+(?:rating|label)|[(\[]demonstration[)\]]", re.IGNORECASE)


@pytest.mark.parametrize(
    ("text", "old"),
    [
        ("Every rating is a demonstration rating.", True),
        ("Demonstration ratings only", True),
        ("a demonstration\nrating", True),
        ("labeled with a demonstration label", True),
        ("reliability 13.8 (demonstration)", True),
        ("reliability 13.8 (new) [demonstration]", True),
        ("reliability 13.8 (new) [demonstration rating]", True),
        ("a pilot rating (`demonstration: true`)", False),
        ("- `demonstration`: true for a pilot rating", False),
        ("| `PartnerRatingsOut` | `demonstration`, `results` |", False),
        ('{"demonstration": true, "ratings": {}}', False),
        ("res.body.demonstration: eq true", False),
        ("if rating.demonstration:", False),
    ],
)
def test_the_old_words_are_told_from_the_api_field(text: str, old: bool) -> None:
    assert bool(OLD_WORDS.search(text)) is old


# Where a reader or an agent meets OPEN's words about ratings.
READER_PLACES = ("pages", "overrides", "skills", "collection", "examples/league-python")
READER_PLACES += ("README.md", "CONTRIBUTING.md", "CLAUDE.md")


def tracked(*places: str) -> list[str]:
    """The files git tracks in these places, so not a virtual environment."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--", *places], cwd=ROOT, check=True, capture_output=True
    ).stdout.decode()
    return [name for name in listed.split("\0") if name]


def holding(pattern: re.Pattern[str], names: list[str]) -> list[str]:
    """The named files whose text matches the pattern."""
    return [n for n in names if pattern.search((ROOT / n).read_text(errors="ignore"))]


def test_a_rating_is_called_a_pilot_rating() -> None:
    """Readers see "pilot rating". Only the API field is named `demonstration`."""
    files = tracked(*READER_PLACES)
    assert "pages/index.md" in files
    assert holding(OLD_WORDS, files) == []


def test_a_printed_label_reads_as_home_gives_it() -> None:
    """The label is "Pilot rating", capital included. Prose may say "pilot rating"."""
    assert holding(re.compile(r"[(\[]pilot rating[)\]]"), tracked(*READER_PLACES)) == []


# The old instruction to label a rating. The API field `provisional` is allowed.
PROVISIONAL_LABEL = re.compile(
    r"\bas\s+provisional|labeled\s+provisional|\(\s*provisional\s*\)", re.IGNORECASE
)


@pytest.mark.parametrize(
    ("text", "old"),
    [
        ("label the rating as provisional", True),
        ("Labeled\nprovisional when it is not established", True),
        ("doubles 3.569 (Provisional), reliability 13.8", True),
        ("- `provisional`: true means the rating can change", False),
        ('"provisional": false,', False),
        ('Do not show players the word "provisional".', False),
        ("if rating.provisional:", False),
    ],
)
def test_the_provisional_label_is_told_from_the_api_field(text: str, old: bool) -> None:
    assert bool(PROVISIONAL_LABEL.search(text)) is old


def test_no_place_labels_a_rating_provisional() -> None:
    """The label "Pilot rating" and the reliability level already say it."""
    assert holding(PROVISIONAL_LABEL, tracked(*READER_PLACES)) == []


# The status notice. overrides/main.html holds it, and shows it on every page.
STATUS_NOTICE = (
    "No official OPEN rating is live. "
    "Pilot ratings are unofficial and can change. "
    "Confirmed matches sent during the pilot carry over and count toward official ratings. "
    "Sandbox matches never do."
)

# Every other place that repeats the notice, word for word. Add a new one here.
NOTICE_COPIES = [
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "README.md",
    "collection/README.md",
    "examples/league-python/README.md",
    "examples/league-python/league_example/report.py",
    "pages/glossary.md",
    "pages/guides/account-linking.md",
    "pages/guides/agent-skill.md",
    "pages/guides/client-libraries.md",
    "pages/guides/integration.md",
    "pages/guides/quick-start.md",
    "pages/index.md",
    "pages/match-results-csv.md",
    "pages/scopes.md",
    "pages/start-here.md",
    "pages/submitted-matches.md",
    "skills/open-linking-and-webhooks/SKILL.md",
    "skills/open-match-submission/SKILL.md",
    "skills/open-ratings-and-cards/SKILL.md",
]


def one_line(name: str) -> str:
    """A file's text on one line, with the pieces of a split Python string joined."""
    text = (ROOT / name).read_text()
    if name.endswith(".py"):
        text = re.sub(r'"\s*\n\s*"', "", text)
    return " ".join(text.split())


def test_the_banner_is_the_status_notice() -> None:
    template = (ROOT / "overrides" / "main.html").read_text()
    block = re.search(r"{% block announce %}(.*?){% endblock %}", template, re.DOTALL)
    assert block is not None
    assert " ".join(block[1].split()) == STATUS_NOTICE


@pytest.mark.parametrize("name", NOTICE_COPIES)
def test_every_place_repeats_the_banner(name: str) -> None:
    assert STATUS_NOTICE in one_line(name)


def test_the_old_pilot_wording_does_not_come_back() -> None:
    """Pilot matches count, so no place says that a rating is only a test."""
    assert holding(re.compile(r"for\s+testing", re.IGNORECASE), tracked(*READER_PLACES)) == []


def test_the_pilot_month_is_in_one_place() -> None:
    """Home names the month, so a new date is one edit. Plans are records, not pages."""
    files = [name for name in tracked() if not name.startswith("docs/plans/")]
    assert holding(re.compile(r"January\s+2027"), files) == ["pages/index.md"]


def test_the_glossary_is_in_alphabetical_order() -> None:
    text = (ROOT / "pages" / "glossary.md").read_text()
    terms = re.findall(r"^## (.+)$", text, re.MULTILINE)
    assert terms
    assert terms == sorted(terms, key=str.casefold)
    assert len({term.casefold() for term in terms}) == len(terms)


@pytest.mark.parametrize(
    "name",
    ["pages/getting-approved.md", "pages/match-results-csv.md", "pages/submitted-matches.md"],
)
def test_a_plain_page_names_the_trial_period_once(name: str) -> None:
    """These pages say "review period", and name the API's term once. Link targets keep it."""
    text = re.sub(r"\]\([^)]*\)", "]", one_line(name))
    assert re.findall(r"trial(?: period)?", text, re.IGNORECASE) == ["trial period"]

# SPDX-License-Identifier: Apache-2.0
"""Build the real site, with no release listed, as the build command does."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

import pytest

from builder import config, releases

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

    # Each drawing a page shows is at the address the page gives, and an
    # assistant reads its alt text and never its markup.
    shown = {
        page.parent / source
        for page in site.rglob("*.html")
        for source in re.findall(r'<img[^>]* src="([^":]+\.svg)"', page.read_text())
    }
    drawings = [
        path.relative_to(ROOT / "pages")
        for path in (ROOT / "pages").rglob("*.svg")
        if cfg.publish_guides or "guides" not in path.relative_to(ROOT / "pages").parts
    ]
    assert {path.resolve() for path in shown} == {site / path for path in drawings}
    assert all((site / path).exists() for path in drawings)
    assert "<svg" not in (site / "llms-full.txt").read_text()


# Keeps the file small enough for an assistant to read. Raising it is a reviewed
# edit. Look first for text that a partner does not need.
LLMS_FULL_MAX_BYTES = 500_000
SITE_URL = "https://partner.openpb.org/"
REPOSITORY_URL = re.compile(
    r"https://(?:github\.com/openpickleball/partner-docs/(?:tree|blob)"
    r"|raw\.githubusercontent\.com/openpickleball/partner-docs)/main/(.+)"
)


def test_the_llms_files_hold_what_a_partner_needs() -> None:
    cfg = config.load(ROOT / "site.toml")
    if not cfg.releases:
        pytest.skip("There is no partner operations section with no release listed.")
    subprocess.run([sys.executable, "-m", "builder"], cwd=ROOT, check=True)
    site = ROOT / "site"
    index = (site / "llms.txt").read_text()
    full = (site / "llms-full.txt").read_text()
    assert len(full.encode()) <= LLMS_FULL_MAX_BYTES

    template = (ROOT / "overrides" / "main.html").read_text()
    notice = " ".join(template.split("{% block announce %}")[1].split("{% endblock %}")[0].split())
    assert 'id="the-pilot"' in (site / "index.html").read_text()
    for text in (index, full):
        start = text[: text.index("\n## " if text is index else "<!-- Source:")]
        assert notice in start
        assert f"({SITE_URL}#the-pilot)" in start

    # Every page but the release pages, which stay out but for one section.
    latest = cfg.releases[0]
    sources = re.findall(r"^<!-- Source: (\S+) -->$", full, re.M)
    listed = re.findall(r"^- \[[^]]+\]\((\S+?)\): ", index.split("\n## ")[1], re.M)
    pages = {
        SITE_URL + path.relative_to(site).as_posix().removesuffix("index.html")
        for path in site.rglob("index.html")
    } - {f"{SITE_URL}api/{tag}/" for tag in cfg.releases}
    assert set(listed) == pages
    assert sources == [*listed, f"{SITE_URL}api/{latest}/"]

    # The section holds the partner operations of the latest release, and
    # every schema and scheme it links, and no other.
    section = full.split(f"<!-- Source: {SITE_URL}api/{latest}/ -->")[1]
    document = json.loads((site / "api" / latest / "openapi.json").read_text())
    expected = {
        operation["operationId"]
        for item in document["paths"].values()
        for operation in item.values()
        if any("PartnerAuth" in option for option in operation.get("security", []))
        or operation["tags"][0] in ("partner applications", "platform player links")
    }
    assert {"register_partner_application", "request_partner_production_access"} <= expected
    assert set(re.findall(r"^- Operation ID: `(.+)`$", section, re.M)) == expected
    anchors = r"((?:schema|auth)-[^)}]+)"
    headings = re.findall(rf"^### .* \{{#{anchors}\}}$", section, re.M)
    assert set(headings) == set(re.findall(rf"\]\(#{anchors}\)", section))
    for tag in cfg.releases:
        for url in (f"{SITE_URL}api/{tag}/", f"{SITE_URL}api/{tag}/openapi.json"):
            assert f"({url})" in section
            assert f"({url})" in index
    assert f"{latest}, the latest release" in index

    # Each link to this site or this repository leads somewhere.
    for skill in (ROOT / "skills").glob("*/SKILL.md"):
        assert f"/main/{skill.relative_to(ROOT)})" in index
    checked = 0
    for url in re.findall(r"\]\((\S+?)\)", index):
        if url.startswith(SITE_URL):
            path = url.removeprefix(SITE_URL).split("#")[0]
            target = site / path / ("index.html" if not path or path.endswith("/") else "")
        elif match := REPOSITORY_URL.fullmatch(url):
            target = ROOT / match[1]
        else:
            continue
        assert target.exists(), url
        checked += 1
    assert checked > len(listed)


def test_build_keeps_the_verifier_for_the_next_build() -> None:
    """Zensical empties .cache/ on a clean build, so cosign must not be there."""
    cfg = config.load(ROOT / "site.toml")
    if not cfg.releases:
        pytest.skip("The build needs no cosign with no release listed.")
    subprocess.run([sys.executable, "-m", "builder"], cwd=ROOT, check=True)
    binary = releases.VERIFIER_CACHE / cfg.verifier.version / f"cosign-{releases.platform_name()}"
    assert binary.exists()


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
    """Build a copy of the site with the guides switch set to publish.

    With the guides held, the copy lists no release. A release's signed API
    document links the guides, and the site must publish it unchanged, so
    only the site's own pages can be checked for guide links.
    """
    for name in ("builder", "pages", "overrides", "skills"):
        shutil.copytree(ROOT / name, tmp_path / name, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(ROOT / "mkdocs.yml", tmp_path / "mkdocs.yml")
    toml = (ROOT / "site.toml").read_text()
    toml, count = re.subn(
        r"^publish = (true|false)$", f"publish = {str(publish).lower()}", toml, flags=re.M
    )
    assert count == 1
    if not publish:
        toml, count = re.subn(r"^releases = \[.*\]$", "releases = []", toml, flags=re.M)
        assert count == 1
    (tmp_path / "site.toml").write_text(toml)
    # Share cosign, so each copy does not download it again. The build still
    # checks its sha256.
    releases.VERIFIER_CACHE.mkdir(exist_ok=True)
    (tmp_path / releases.VERIFIER_CACHE.name).symlink_to(releases.VERIFIER_CACHE)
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
    f"guides/{name}/"
    for name in ("integration", "account-linking", "sandbox", "client-libraries", "agent-skill")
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


def home_section(site: Path, start: str, end: str) -> str:
    """Return the part of Home's article from one heading's id to another's."""
    home = (site / "index.html").read_text()
    article = home[home.index("<article") : home.index("</article>")]
    first, last = article.find(f'id="{start}"'), article.find(f'id="{end}"')
    assert first != -1, f"Home has no {start} section."
    assert first < last, f"{start} does not come before {end}."
    return article[first:last]


OPTIONS = [
    "Upload a CSV file",
    "Show a rating card",
    "Read ratings",
    "Webhooks",
    "Link accounts",
    "Send matches from your software",
]


def test_the_home_page_compares_every_option(tmp_path: Path) -> None:
    site = build_copy(tmp_path, publish=True)
    section = home_section(site, "compare-the-options", "the-pilot")
    rows = re.findall(r"<tr>\s*<td>(.*?)</td>", section, flags=re.S)
    names = [re.match(r"<strong>(.*?)</strong>", row) for row in rows]
    # A name may link a glossary entry, so compare its text.
    assert [name and re.sub(r"<[^>]+>", "", name.group(1)) for name in names] == OPTIONS


RESOURCE_GUIDES = [
    f"guides/{name}/" for name in ("quick-start", "sandbox", "client-libraries", "agent-skill")
]
RESOURCES = [
    "https://github.com/openpickleball/partner-docs/tree/main/examples/league-python",
    "https://github.com/openpickleball/partner-docs/tree/main/collection",
    "match-results-template.csv",
    "api/",
    "https://partner.openpb.org/llms.txt",
    "https://partner.openpb.org/llms-full.txt",
    "https://status.openpb.org",
    "support/",
]


@pytest.mark.parametrize("publish", [True, False])
def test_the_home_page_links_every_resource(tmp_path: Path, publish: bool) -> None:
    """The guide block markers inside the list must not split it."""
    site = build_copy(tmp_path, publish=publish)
    section = home_section(site, "resources", "the-pilot")
    assert section.count("<ul>") == 1
    items = section[section.index("<ul>") : section.index("</ul>")]
    links = re.findall(r'<a\b[^>]*href="([^"]+)"', items)
    # A link that explains a word is not a resource.
    links = [link for link in links if not link.startswith("glossary/#")]
    assert links == (RESOURCE_GUIDES if publish else []) + RESOURCES
    template = re.search(r'<a\b[^>]*href="match-results-template\.csv"[^>]*>', items)
    assert template is not None
    assert 'download="match-results-template.csv"' in template.group()


@pytest.mark.parametrize("publish", [True, False])
def test_build_publishes_the_match_results_csv_page(tmp_path: Path, publish: bool) -> None:
    site = build_copy(tmp_path, publish=publish)
    assert (site / "match-results-csv" / "index.html").exists()
    url = "https://partner.openpb.org/match-results-csv/"
    assert url in (site / "llms.txt").read_text()
    assert f"<!-- Source: {url} -->" in (site / "llms-full.txt").read_text()
    home = (site / "index.html").read_text()
    article = home[home.index("<article") : home.index("</article>")]
    assert 'href="match-results-csv/"' in article


def test_the_csv_page_shows_each_setup_step_in_its_own_item(tmp_path: Path) -> None:
    """A paragraph inside a step must not swallow the step after it."""
    site = build_copy(tmp_path, publish=True)
    page = (site / "match-results-csv" / "index.html").read_text()
    section = page[page.index('id="before-you-start"') : page.index('id="your-players"')]
    steps = re.findall(r"<li>\s*(?:<p>)?<strong>(.*?)</strong>", section, flags=re.S)
    assert [re.sub(r"<[^>]+>", "", step) for step in steps] == [
        "Create an account.",
        "Create your organizer.",
        "Turn on two-factor sign-in.",
        "Have a club allow your organizer.",
        "Apply for verification.",
        "Create the Event.",
    ]


def test_the_template_link_downloads_the_template(tmp_path: Path) -> None:
    """The strict build does not catch a broken link to a CSV file."""
    site = build_copy(tmp_path, publish=True)
    html = (site / "match-results-csv" / "index.html").read_text()
    links = [tag for tag in re.findall(r"<a\b[^>]*>", html) if ".csv" in tag]
    assert links
    for tag in links:
        assert 'download="match-results-template.csv"' in tag
        href = re.search(r'href="([^"]+)"', tag)
        assert href is not None
        path = urljoin("/match-results-csv/", href.group(1))
        assert path == "/match-results-template.csv"
        served = (site / path.lstrip("/")).read_bytes()
        assert served == (ROOT / "pages" / "match-results-template.csv").read_bytes()


PARTNER_PAGES = {
    "scopes": "Scopes and data shared",
    "limits": "Limits",
    "versioning": "Versioning and changelog",
    "getting-approved": "Getting approved",
    "security": "Security and data handling",
    "submitted-matches": "How OPEN treats submitted matches",
    "support": "Support and status",
}


@pytest.mark.parametrize("publish", [True, False])
def test_build_publishes_the_partner_pages(tmp_path: Path, publish: bool) -> None:
    site = build_copy(tmp_path, publish=publish)
    home = (site / "index.html").read_text()
    article = home[home.index("<article") : home.index("</article>")]
    navigation = home[home.index("<nav") : home.index("<article")]
    llms = (site / "llms.txt").read_text()
    full = (site / "llms-full.txt").read_text()
    for name, title in PARTNER_PAGES.items():
        html = (site / name / "index.html").read_text()
        assert f">{title}" in html, name
        url = f"https://partner.openpb.org/{name}/"
        assert f"[{title}]({url})" in llms, name
        assert f"<!-- Source: {url} -->" in full, name
        assert f'href="{name}/"' in article, name
        assert f'href="./{name}/"' in navigation, name


EMAIL_OFF = "<!--email_off-->"
EMAIL_ON = "<!--/email_off-->"


class EmailReader(HTMLParser):
    """Read one page, and sort its addresses by whether an email_off pair holds them."""

    HIDDEN = ("head", "script", "style", "noscript", "textarea")

    def __init__(self, html: str) -> None:
        super().__init__(convert_charrefs=True)
        self.inside = False
        self.hidden: list[str] = []
        self.wrapped: list[str] = []
        self.bare: list[str] = []
        self.content: list[tuple[object, ...]] = []
        self.feed(html)
        self.close()

    def handle_comment(self, data: str) -> None:
        if data in ("email_off", "/email_off"):
            opens = data == "email_off"
            assert opens is not self.inside, "The email_off comments are not in pairs."
            assert not self.hidden, f"An email_off comment is in {self.hidden}."
            self.inside = opens
        else:
            self.content.append(("comment", data))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.content.append(("start", tag, attrs))
        if tag in self.HIDDEN:
            self.hidden.append(tag)
        href = dict(attrs).get("href") or ""
        if tag == "a" and href.lower().startswith("mailto:"):
            self.sort(href)

    def handle_endtag(self, tag: str) -> None:
        self.content.append(("end", tag))
        if self.hidden and self.hidden[-1] == tag:
            self.hidden.pop()

    def handle_data(self, data: str) -> None:
        if self.content and self.content[-1][0] == "text":
            data_before = self.content.pop()[1]
            self.content.append(("text", f"{data_before}{data}"))
        else:
            self.content.append(("text", data))
        if not self.hidden:
            for address in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]*\w", data):
                self.sort(address)

    def sort(self, address: str) -> None:
        (self.wrapped if self.inside else self.bare).append(address)


def test_every_email_address_is_readable_without_javascript() -> None:
    """The host's edge rewrites an address unless an email_off pair holds it."""
    subprocess.run([sys.executable, "-m", "builder"], cwd=ROOT, check=True)
    site = ROOT / "site"
    pages = {
        str(path.relative_to(site)): path.read_text(encoding="utf-8")
        for path in site.rglob("*.html")
    }
    read = {name: EmailReader(html) for name, html in pages.items()}
    assert {name: page.bare for name, page in read.items() if page.bare} == {}
    assert "security@openpb.org" in read["support/index.html"].wrapped
    if config.load(ROOT / "site.toml").publish_guides:
        # This one is in a highlighted code block.
        assert "security@example.com" in read["guides/integration/index.html"].wrapped

    # The comments are the only addition: none is inside a tag or an attribute.
    for name, html in pages.items():
        plain = html.replace(EMAIL_OFF, "").replace(EMAIL_ON, "")
        assert read[name].content == EmailReader(plain).content, name
    for path in site.rglob("*"):
        if path.is_file() and path.suffix != ".html":
            assert b"email_off" not in path.read_bytes(), path

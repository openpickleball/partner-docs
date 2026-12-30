# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import markdown
import pytest
from card_words import CARDS_OFF

from collection_check import config, skill, skill_flows
from collection_check.__main__ import skill_problems

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "open-match-submission"
SKILLS = [path.parent for path in sorted((ROOT / "skills").glob("*/SKILL.md"))]
EVERY_SKILL = pytest.mark.parametrize("folder", SKILLS, ids=lambda folder: folder.name)
ERROR_CODES = ROOT / "pages" / "error-codes.md"

FRONT = """---
name: demo-skill
description: A made-up skill for tests.
license: Apache-2.0
metadata:
  version: "1.0.0"
  api-release: "v9.9.9"
---

# Demo

Version 1.0.0, checked against OPEN API release v9.9.9.

See [field mapping](references/field-mapping.md) and [errors](references/error-codes.md).

`GET /api/v1/partner/matches/{code}` reads one match.
"""

TOKEN = """```http
POST /oauth/token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=matches:read+matches:write
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer",
 "scope": "matches:read matches:write"}
```
"""

SUBMIT = """```http
POST /api/v1/partner/matches HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"external_id": "demo-1", "event": "E-7K3M-QX9H", "played_on": "2026-01-15", "format": "singles",
 "team_a": [{"platform_player_id": "demo-player-1"}], "team_b": [{"code": "P-7K3M-QX9H"}],
 "games": [{"team_a": 11, "team_b": 4}]}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"code": "M-4F7K-9QX2-HB3D"}
```

```http
GET /api/v1/partner/matches/M-4F7K-9QX2-HB3D HTTP/1.1
Authorization: Bearer <access token>
```
"""

MAPPING = """# Field mapping

| Your platform's data | OPEN field | Required | Notes |
| --- | --- | --- | --- |
| Match ID | `external_id` | yes | x |
| Event | `event` | yes | x |
| Date | `played_on` | yes | x |
| Format | `format` | yes | x |
| Team A | `team_a` | yes | x |
| Team B | `team_b` | yes | x |
| Platform ID | `team_a[].platform_player_id` | no | x |
| OPEN Code | `team_a[].code` | no | x |
| Games | `games` | yes | x |
| Points A | `games[].team_a` | yes | x |
| Points B | `games[].team_b` | yes | x |
| Names | None | no | x |
"""

ERRORS = """# Errors

| Where | Code | Retry? | What to do |
| --- | --- | --- | --- |
| 409 | `duplicate_match` | No. | x |
| field | `unmapped_player` | Only after something changes in OPEN. | x |
| token | `invalid_scope` | Only after you fix the request. | x |
"""

PLAYER = {
    "type": "object",
    "properties": {
        "code": {"anyOf": [{"type": "string"}, {"type": "null"}]},
        "platform_player_id": {"anyOf": [{"type": "string", "minLength": 1}, {"type": "null"}]},
    },
}


@pytest.fixture
def skill_document() -> dict[str, Any]:
    """A small made-up OpenAPI document with two partner match operations."""
    match_in = {
        "type": "object",
        "required": ["external_id", "event", "played_on", "format", "team_a", "team_b", "games"],
        "properties": {
            "external_id": {"type": "string", "minLength": 1},
            "event": {"type": "string"},
            "played_on": {"type": "string", "format": "date"},
            "format": {"enum": ["singles", "doubles"], "type": "string"},
            "team_a": {"type": "array", "items": {"$ref": "#/components/schemas/PlayerRefIn"}},
            "team_b": {"type": "array", "items": {"$ref": "#/components/schemas/PlayerRefIn"}},
            "games": {"type": "array", "items": {"$ref": "#/components/schemas/GameScoreIn"}},
        },
    }
    out = {"type": "object", "required": ["code"], "properties": {"code": {"type": "string"}}}
    json_of = {"application/json": {"schema": {"$ref": "#/components/schemas/MatchOut"}}}
    return {
        "openapi": "3.1.0",
        "info": {"title": "OPEN API", "version": "9.9.9"},
        "paths": {
            "/api/v1/partner/matches": {
                "post": {
                    "security": [{"PartnerAuth": ["matches:write"]}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/MatchSubmissionIn"}
                            }
                        },
                    },
                    "responses": {"201": {"description": "Created", "content": json_of}},
                }
            },
            "/api/v1/partner/matches/{code}": {
                "get": {
                    "security": [{"PartnerAuth": ["matches:read"]}],
                    "responses": {"200": {"description": "OK", "content": json_of}},
                }
            },
            "/api/v1/me/partner-applications": {
                "post": {"security": [{"SessionTokenAuth": []}], "responses": {}}
            },
        },
        "components": {
            "schemas": {
                "MatchSubmissionIn": match_in,
                "MatchOut": out,
                "PlayerRefIn": PLAYER,
                "GameScoreIn": {
                    "type": "object",
                    "required": ["team_a", "team_b"],
                    "properties": {"team_a": {"type": "integer"}, "team_b": {"type": "integer"}},
                },
            }
        },
    }


def make(tmp_path: Path, body: str = TOKEN + SUBMIT, **files: str) -> Path:
    folder = tmp_path / "demo-skill"
    (folder / "references").mkdir(parents=True)
    (folder / "SKILL.md").write_text(FRONT + "\n" + body)
    (folder / "references" / "field-mapping.md").write_text(files.get("mapping", MAPPING))
    (folder / "references" / "error-codes.md").write_text(files.get("errors", ERRORS))
    return folder


def problems_of(folder: Path, document: dict[str, Any]) -> list[str]:
    return (
        skill.check_structure(folder, "v9.9.9")
        + skill.check_requests(folder, document)
        + skill.check_field_mapping(folder / "references" / "field-mapping.md", document)
        + skill.check_error_codes(folder / "references" / "error-codes.md", ERROR_CODES)
    )


def test_a_matching_skill_passes(tmp_path: Path, skill_document: dict[str, Any]) -> None:
    assert problems_of(make(tmp_path), skill_document) == []


def test_the_committed_skill_passes_the_offline_checks() -> None:
    """Structure and error codes; CI checks the requests against the release."""
    pin = config.load(ROOT / "collection.toml")
    assert skill_problems(pin, None) == []


def test_the_skills_are_the_ones_the_site_teaches() -> None:
    assert [folder.name for folder in SKILLS] == [
        "open-linking-and-webhooks",
        "open-match-submission",
        "open-ratings-and-cards",
    ]


@EVERY_SKILL
def test_a_committed_skill_is_checked_against_the_collection_release(folder: Path) -> None:
    pin = config.load(ROOT / "collection.toml")
    meta, body = skill.front_matter((folder / "SKILL.md").read_text())
    assert meta["metadata"]["api-release"] == pin.tag
    assert f"checked against OPEN API release {pin.tag}." in body


def test_the_committed_skill_links_the_example() -> None:
    text = (SKILL / "SKILL.md").read_text()
    assert "https://github.com/openpickleball/partner-docs/tree/main/examples/league-python" in (
        text
    )


def test_the_committed_skill_has_every_code_block_checked() -> None:
    found = skill.messages(SKILL)
    blocks = [
        block
        for path in skill.markdown_files(SKILL)
        for block in skill.blocks(path.read_text(), path.name)
    ]
    assert len(found) == len(blocks) > 10


@EVERY_SKILL
def test_every_code_block_of_a_committed_skill_is_checked(folder: Path) -> None:
    """A block is a request or an answer, or a card tag that `check_structure` reads."""
    blocks = [
        block
        for path in skill.markdown_files(folder)
        for block in skill.blocks(path.read_text(), path.name)
    ]
    cards = [block for block in blocks if block.info == "html"]
    assert len(skill.messages(folder)) + len(cards) == len(blocks) > 5
    assert all(skill_flows.check_card(block) == [] for block in cards)


@pytest.mark.parametrize(
    ("line", "says_so"),
    [
        ("Rating cards are off in production.", True),
        ("Cards are not on yet.", True),
        ("Before cards are on, read the ratings.", True),
        ("OPEN has not turned cards on.", True),
        ('In production, every card says "Rating not available".', True),
        ("Rating cards are not live in production.", True),
        ("Cards aren't on yet.", True),
        ("OPEN has not turned on rating cards.", True),
        ("Cards are on. `sandbox-player-1` starts connected.", False),
        ("Do not put cards on a page that anyone can cache.", False),
        ("Stop asking for the card, and take it off your pages.", False),
    ],
)
def test_a_line_that_says_cards_are_off_is_found(line: str, says_so: bool) -> None:
    assert (CARDS_OFF.search(line) is not None) == says_so


@EVERY_SKILL
def test_a_committed_skill_says_when_cards_are_off_in_the_same_words(folder: Path) -> None:
    """One search for these words finds every line to change when OPEN turns cards on."""
    wrong = [
        f"{path.name}:{number}"
        for path in skill.markdown_files(folder)
        for number, line in enumerate(path.read_text().splitlines(), 1)
        if CARDS_OFF.search(line) and "until OPEN turns rating cards on" not in line
    ]
    assert wrong == []


def answer_to(start: str) -> dict[str, Any]:
    """The JSON body of the answer to the committed skill's one request with this start."""
    found = skill.messages(SKILL)
    [index] = [i for i, item in enumerate(found) if re.match(start, item.start)]
    body = found[index + 1].body
    assert body is not None, f"the answer to {found[index].start} has no body"
    answer = json.loads(body)
    assert isinstance(answer, dict)
    return answer


def test_the_committed_skill_never_marks_a_refused_match_recorded_unread() -> None:
    """OPEN refuses a used `external_id` whatever the match's status, voided included."""
    wrong = [
        f"{path.name}:{number}"
        for path in skill.markdown_files(SKILL)
        for number, line in enumerate(path.read_text().splitlines(), 1)
        if re.search(r"mark (it|the match) recorded", line, re.IGNORECASE)
        or ("duplicate_external_id" in line and not re.search(r"\bstatus\b|\bvoided\b", line))
    ]
    assert wrong == []


def test_the_committed_skill_shows_the_answer_to_a_submission() -> None:
    answer = answer_to(r"POST /api/v1/partner/matches HTTP")
    assert answer["code"] and answer["status"]


def test_the_committed_skill_shows_that_a_correction_answers_with_the_new_match() -> None:
    answer = answer_to(r"PATCH ")
    [corrected] = [
        item.start.split()[1].rsplit("/", 1)[1]
        for item in skill.messages(SKILL)
        if item.start.startswith("PATCH ")
    ]
    assert answer["code"] and answer["status"]
    assert answer["code"] != corrected


def test_the_committed_skill_shows_a_void_with_a_reason() -> None:
    bodies = [
        json.loads(item.body)
        for item in skill.messages(SKILL)
        if item.start.startswith("DELETE ") and item.body
    ]
    assert [body for body in bodies if body.get("reason")], "no DELETE has a reason"


def test_the_committed_skill_never_changes_a_match_it_already_corrected_or_voided() -> None:
    """Read in order: OPEN answers a second correction or void with 409 `conflict`."""
    changed: set[str] = set()
    again = []
    for item in skill.messages(SKILL):
        if item.start.startswith(("PATCH ", "DELETE ")):
            code = item.start.split()[1].rsplit("/", 1)[1]
            if code in changed:
                again.append(f"{item.where}: {item.start}")
            changed.add(code)
    assert changed
    assert again == []


@pytest.mark.parametrize(
    "page",
    [
        "pages/guides/integration.md",
        "pages/guides/client-libraries.md",
        "examples/league-python/README.md",
    ],
)
def test_a_page_that_explains_a_used_external_id_names_the_status(page: str) -> None:
    lines = [
        line for line in (ROOT / page).read_text().splitlines() if "duplicate_external_id" in line
    ]
    assert lines
    assert [line for line in lines if not re.search(r"\bstatus\b", line)] == []


@pytest.mark.parametrize(
    "page", ["pages/guides/integration.md", "skills/open-match-submission/SKILL.md"]
)
def test_a_screen_for_organizers_is_recommended_with_its_actions(page: str) -> None:
    """The section names each operation and status, and is advice, not a condition."""
    heading = "## Give organizers a screen to manage their matches\n"
    _, found, rest = (ROOT / page).read_text().partition(heading)
    assert found, f"{page} has no section about the screen"
    section = rest.split("\n## ", 1)[0]
    needed = [
        "`POST /api/v1/partner/matches/bulk/check`",
        "`POST /api/v1/partner/matches`",
        "`GET /api/v1/partner/matches`",
        "`PATCH /api/v1/partner/matches/{code}`",
        "`DELETE /api/v1/partner/matches/{code}`",
        "`pending`",
        "`confirmed`",
        "`disputed`",
        "`voided`",
        "`held`",
        "strongly recommend",
        "not a condition of production approval",
    ]
    assert [words for words in needed if words not in section] == []


@pytest.mark.parametrize(
    "page", ["pages/guides/integration.md", "skills/open-match-submission/SKILL.md"]
)
def test_the_screen_for_organizers_keeps_the_conditions_of_its_rules(page: str) -> None:
    """A used ID is a match OPEN has, a grant can end, and a trial period needs no dispute."""
    heading = "## Give organizers a screen to manage their matches\n"
    _, found, rest = (ROOT / page).read_text().partition(heading)
    assert found, f"{page} has no section about the screen"
    section = rest.split("\n## ", 1)[0]
    needed = ["`duplicate_external_id`", "acts for", "can dispute"]
    assert [words for words in needed if words not in section] == []


@pytest.mark.parametrize(
    "page", ["pages/guides/integration.md", "skills/open-match-submission/SKILL.md"]
)
def test_the_screen_for_organizers_says_when_a_change_or_a_resend_is_refused(page: str) -> None:
    """A lost grant answers 404, and a fixed match can be too old to send again."""
    heading = "## Give organizers a screen to manage their matches\n"
    _, found, rest = (ROOT / page).read_text().partition(heading)
    assert found, f"{page} has no section about the screen"
    section = rest.split("\n## ", 1)[0]
    [row] = [line for line in section.splitlines() if line.startswith("| See failed matches")]
    missing = []
    if not re.search(r"\b404\b", section):
        missing.append("the 404")
    if "within 30 days of the date played" not in row:
        missing.append("the 30 days in the failed matches row")
    assert missing == []


@pytest.mark.parametrize(
    "page", ["pages/guides/integration.md", "skills/open-match-submission/SKILL.md"]
)
def test_the_screen_for_organizers_compares_a_match_open_already_has(page: str) -> None:
    """After a lost answer, OPEN can hold the match as it was before a fix."""
    heading = "## Give organizers a screen to manage their matches\n"
    _, found, rest = (ROOT / page).read_text().partition(heading)
    assert found, f"{page} has no section about the screen"
    section = rest.split("\n## ", 1)[0]
    [line] = [line for line in section.splitlines() if "`duplicate_external_id`" in line]
    advice = line.split("`duplicate_external_id`", 1)[1]
    needed = ["players", "date", "score"]
    assert [word for word in needed if not re.search(rf"\b{word}\b", advice)] == []


@pytest.mark.parametrize(
    "page", ["pages/guides/integration.md", "skills/open-match-submission/SKILL.md"]
)
def test_the_screen_for_organizers_leaves_a_used_external_id_to_a_person(page: str) -> None:
    """The match OPEN has can be another match, and a correction would void it."""
    heading = "## Give organizers a screen to manage their matches\n"
    _, found, rest = (ROOT / page).read_text().partition(heading)
    assert found, f"{page} has no section about the screen"
    section = rest.split("\n## ", 1)[0]
    [line] = [line for line in section.splitlines() if "`duplicate_external_id`" in line]
    assert "a person decides" in line.split("`duplicate_external_id`", 1)[1]


def heading_ids(page: Path) -> set[str]:
    """The anchors of a page's headings, made with the site's Markdown extensions."""
    reader = markdown.Markdown(extensions=["attr_list", "pymdownx.superfences", "toc"])
    reader.convert(re.sub(r"\A---\n.*?\n---\n", "", page.read_text(), flags=re.DOTALL))
    waiting, ids = list(reader.toc_tokens), set()
    while waiting:
        token = waiting.pop()
        ids.add(token["id"])
        waiting += token["children"]
    return ids


@EVERY_SKILL
def test_a_committed_skill_links_real_pages_and_headings_of_this_site(folder: Path) -> None:
    links = {
        (path.name, link.rstrip(".,;:"))
        for path in skill.markdown_files(folder)
        for link in re.findall(r"https://partner\.openpb\.org[^\s)>\]`]*", path.read_text())
    }
    assert links
    wrong = []
    for name, link in sorted(links):
        parts = urlsplit(link)
        if parts.path == "/llms.txt" or parts.path.startswith("/api/"):  # the build writes them
            continue
        target = parts.path.strip("/")
        page = ROOT / "pages" / f"{target or 'index'}.md"
        if not page.is_file():
            page = ROOT / "pages" / target / "index.md"
        if not page.is_file():
            wrong.append(f"{name}: {link} names no page")
        elif parts.fragment and parts.fragment not in heading_ids(page):
            wrong.append(f"{name}: {link} names no heading of {page.name}")
    assert wrong == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ('"format": "singles"', '"format": "single"', "does not match the schema at format"),
        ("scope=matches:read+matches:write", "scope=matches:write", "does not ask for"),
        ("Bearer <access token>", "Bearer abc123", "needs the partner token"),
        ("201 Created", "200 OK", "answers 200, which the operation does not list"),
        ('{"code": "M-4F7K-9QX2-HB3D"}', '{"kode": "x"}', "'code' is a required property"),
        ("GET /api/v1/partner/matches/M-", "GET /api/v1/partner/match/M-", "no operation GET"),
        ('"<access token>", "expires_in"', '"abc", "expires_in"', "the placeholder"),
        ('Content-Type: application/json\n\n{"external_id"', '\n{"external_id"', "Content-Type"),
        (
            "```http\nGET /api",
            "```bash\nGET /api",
            "a code block is an http block",
        ),
        ("Authorization: Bearer <access token>\n```", "Cookie: a=b\n```", "not cookie"),
    ],
)
def test_a_request_or_answer_that_disagrees_fails(
    tmp_path: Path, skill_document: dict[str, Any], old: str, new: str, problem: str
) -> None:
    body = TOKEN + SUBMIT
    assert old in body
    found = problems_of(make(tmp_path, body.replace(old, new, 1)), skill_document)
    assert any(problem in p for p in found), found


def test_an_unknown_operation_in_the_text_fails(
    tmp_path: Path, skill_document: dict[str, Any]
) -> None:
    body = TOKEN + SUBMIT + "\nThen `DELETE /api/v1/partner/matches/{code}` voids it.\n"
    found = problems_of(make(tmp_path, body), skill_document)
    assert any("names DELETE /api/v1/partner/matches/{code}" in p for p in found), found


def test_a_non_partner_operation_may_be_named_but_not_sent(
    tmp_path: Path, skill_document: dict[str, Any]
) -> None:
    named = TOKEN + SUBMIT + "\nRegister with `POST /api/v1/me/partner-applications`.\n"
    assert problems_of(make(tmp_path, named), skill_document) == []
    sent = named + (
        "\n```http\nPOST /api/v1/me/partner-applications HTTP/1.1\n"
        "Authorization: Bearer <access token>\n```\n"
    )
    found = problems_of(make(tmp_path / "b", sent), skill_document)
    assert any("not a partner operation" in p for p in found), found


def test_the_token_request_is_needed_once(tmp_path: Path, skill_document: dict[str, Any]) -> None:
    found = problems_of(make(tmp_path, SUBMIT), skill_document)
    assert any("token request once, not 0 times" in p for p in found), found
    found = problems_of(make(tmp_path / "b", TOKEN + TOKEN + SUBMIT), skill_document)
    assert any("not 2 times" in p for p in found), found


def test_the_token_request_has_its_fixed_shape(
    tmp_path: Path, skill_document: dict[str, Any]
) -> None:
    body = TOKEN.replace("grant_type=client_credentials", "grant_type=password") + SUBMIT
    found = problems_of(make(tmp_path, body), skill_document)
    assert any("client_credentials" in p for p in found), found


def test_an_answer_needs_a_request(tmp_path: Path, skill_document: dict[str, Any]) -> None:
    body = "```http\nHTTP/1.1 200 OK\n```\n" + TOKEN + SUBMIT
    found = problems_of(make(tmp_path, body), skill_document)
    assert any("must follow the request" in p for p in found), found


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("| Event | `event` | yes | x |\n", "", "the match field event is missing"),
        ("`event` | yes", "`event` | no", "event: Required must be yes"),
        ("`team_a[].code`", "`team_a[].kode`", "team_a[].kode is not a field"),
        ("| Points B | `games[].team_b` | yes | x |\n", "", "games[].team_b is missing"),
        ("| Names | None | no |", "| Names | None | yes |", "not required"),
    ],
)
def test_a_field_mapping_that_disagrees_fails(
    tmp_path: Path, skill_document: dict[str, Any], old: str, new: str, problem: str
) -> None:
    assert old in MAPPING
    folder = make(tmp_path, mapping=MAPPING.replace(old, new))
    found = problems_of(folder, skill_document)
    assert any(problem in p for p in found), found


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("| 409 | `duplicate_match`", "| 422 | `duplicate_match`", "not on the error codes page"),
        ("| field | `unmapped_player`", "| field | `unmapped_playr`", "not on the error codes"),
        ("`invalid_scope` | Only after you fix the request.", "`invalid_scope` | Yes.", "Retry?"),
    ],
)
def test_an_error_code_that_disagrees_with_the_page_fails(
    tmp_path: Path, skill_document: dict[str, Any], old: str, new: str, problem: str
) -> None:
    assert old in ERRORS
    found = problems_of(make(tmp_path, errors=ERRORS.replace(old, new)), skill_document)
    assert any(problem in p for p in found), found


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("name: demo-skill", "name: other-skill", "name must match its folder"),
        ('api-release: "v9.9.9"', 'api-release: "v9.9.8"', "api-release must be v9.9.9"),
        ('version: "1.0.0"', 'version: "1.0.1"', "the text must say"),
        ("license: Apache-2.0", "license: MIT", "license must be Apache-2.0"),
        ("(references/field-mapping.md)", "(../outside.md)", "must name a file in the skill"),
        ("[errors](references/error-codes.md)", "errors", "error-codes.md: SKILL.md must link it"),
    ],
)
def test_a_skill_out_of_format_fails(
    tmp_path: Path, skill_document: dict[str, Any], old: str, new: str, problem: str
) -> None:
    folder = make(tmp_path)
    text = (folder / "SKILL.md").read_text()
    assert old in text
    (folder / "SKILL.md").write_text(text.replace(old, new, 1))
    found = problems_of(folder, skill_document)
    assert any(problem in p for p in found), found


def test_the_error_codes_page_is_read_by_place() -> None:
    places = skill.error_code_places(ERROR_CODES.read_text())
    assert places[("401", "unauthorized")] == "Yes, with a new access token."
    assert places[("field", "unmapped_player")] == "Only after something changes in OPEN."
    assert places[("token", "throttled")] == "Yes, after the `Retry-After` wait."
    assert ("422", "unmapped_player") not in places


def test_an_unclosed_block_is_refused(tmp_path: Path) -> None:
    folder = make(tmp_path, "```http\nGET /x HTTP/1.1\n")
    with pytest.raises(skill.SkillError, match="not closed"):
        skill.messages(folder)


def test_skill_problems_reports_a_missing_skill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from collection_check import __main__ as main

    monkeypatch.setattr(main, "SKILLS", tmp_path)
    pin = config.load(ROOT / "collection.toml")
    assert skill_problems(pin, None) == [f"no skill in {tmp_path.name}/"]


@pytest.mark.parametrize(
    ("extra", "problem"),
    [
        ("- Step\n\n    ```http\n    GET /api/v1/x HTTP/1.1\n    ```\n", "not indented or quoted"),
        ("> ```json\n> {}\n> ```\n", "not indented or quoted"),
        ("Para\n\n    POST /api/v1/partner/nope HTTP/1.1\n", "outside an http block"),
        ('Body:\n\n    {"matches": []}\n', "outside an http block"),
        ("<pre>GET /x</pre>\n", "outside an http block"),
        ('[a](http://example.com "t")\n', "must be https"),
        ("[r]: ../outside.md\n", "must name a file in the skill"),
        ("<http://example.com/x>\n", "must be https"),
        ("See http://example.com.\n", "link with https"),
        ("A 422 `no_such_code` answer.\n", "names 422 no_such_code"),
        ("It fails with the field code `unmaped_player`.\n", "names field unmaped_player"),
        ("Read `/api/v1/partner/nope/{code}`.\n", "names the path /api/v1/partner/nope/{code}"),
        ("Call `PUT` `/api/v1/partner/matches/{code}` to correct.\n", "name an operation only"),
        ("Send a PUT to /api/v1/partner/matches/{code}.\n", "name an operation only"),
        ("Run curl -X POST localhost:8000/x.\n", "name an operation only"),
        ("See https://api.example.org/api/v1/partner/matches.\n", "name an operation only"),
        ('Players are `{"platform_id": "x"}`.\n', "name an operation only"),
        ('<a href="../../outside.md">guide</a>\n', "no HTML"),
        ("It fails with `no_such_code`.\n", "names the code no_such_code"),
        ("It fails with code `made_up_code`.\n", "names the code made_up_code"),
        ("A token request gets 400 `invalid_client`.\n", "names 400 invalid_client"),
    ],
)
def test_text_the_check_cannot_read_fails(
    tmp_path: Path, skill_document: dict[str, Any], extra: str, problem: str
) -> None:
    folder = make(tmp_path, TOKEN + SUBMIT + "\n" + extra)
    found = problems_of(folder, skill_document) + skill.check_error_mentions(folder, ERROR_CODES)
    assert any(problem in p for p in found), found


def test_known_error_codes_in_the_text_pass(tmp_path: Path) -> None:
    extra = "A 409 `duplicate_match`, a 403 `forbidden`, or the field code `unmapped_player`.\n"
    folder = make(tmp_path, TOKEN + SUBMIT + "\n" + extra)
    assert skill.check_error_mentions(folder, ERROR_CODES) == []


def test_a_fence_closes_only_on_its_own_line(tmp_path: Path) -> None:
    text = "```http\nGET /a HTTP/1.1\n```text\nstill inside\n```\n"
    [block] = skill.blocks(text, "x.md")
    assert "still inside" in block.text


def test_a_file_that_is_not_markdown_fails(tmp_path: Path, skill_document: dict[str, Any]) -> None:
    folder = make(tmp_path)
    (folder / "references" / "payload.json").write_text("{}")
    found = problems_of(folder, skill_document)
    assert any("Markdown files only" in p for p in found), found


def test_an_answer_may_show_retry_after(tmp_path: Path, skill_document: dict[str, Any]) -> None:
    body = TOKEN + SUBMIT.replace(
        "HTTP/1.1 201 Created\nContent-Type", "HTTP/1.1 201 Created\nRetry-After: 30\nContent-Type"
    )
    assert problems_of(make(tmp_path, body), skill_document) == []
    body = TOKEN + SUBMIT.replace("HTTP/1.1 201 Created\n", "HTTP/1.1 201 Created\nCookie: a\n")
    found = problems_of(make(tmp_path / "b", body), skill_document)
    assert any("not cookie" in p for p in found), found


@pytest.mark.parametrize("name", ["error-codes.md", "field-mapping.md"])
def test_a_missing_reference_file_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    from collection_check import __main__ as main

    folder = tmp_path / "skills" / "open-match-submission"
    folder.parent.mkdir()

    shutil.copytree(SKILL, folder)
    (folder / "references" / name).unlink()
    text = (folder / "SKILL.md").read_text()
    (folder / "SKILL.md").write_text(text.replace(f"(references/{name})", "(SKILL.md)"))
    monkeypatch.setattr(main, "SKILLS", tmp_path / "skills")
    pin = config.load(ROOT / "collection.toml")
    found = skill_problems(pin, None)
    assert f"open-match-submission/references/{name} is missing" in found, found


def test_a_wrong_reason_phrase_fails(tmp_path: Path, skill_document: dict[str, Any]) -> None:
    body = TOKEN + SUBMIT.replace("201 Created", "201 OK")
    found = problems_of(make(tmp_path, body), skill_document)
    assert any("the reason for 201 is 'Created'" in p for p in found), found


def test_a_field_listed_twice_fails(tmp_path: Path, skill_document: dict[str, Any]) -> None:
    mapping = MAPPING + "| Again | `event` | yes | x |\n"
    found = problems_of(make(tmp_path, mapping=mapping), skill_document)
    assert any("event is listed twice" in p for p in found), found


def test_a_second_table_with_the_same_header_is_refused(
    tmp_path: Path, skill_document: dict[str, Any]
) -> None:
    mapping = MAPPING + "\n" + MAPPING.split("\n", 2)[2]
    folder = make(tmp_path, mapping=mapping)
    with pytest.raises(skill.SkillError, match="keep one table"):
        skill.check_field_mapping(folder / "references" / "field-mapping.md", skill_document)


def test_a_placeholder_in_inline_code_is_not_html(tmp_path: Path) -> None:
    folder = make(tmp_path, TOKEN + SUBMIT + "\nSend `Bearer <access token>`.\n")
    assert not [p for p in skill.check_structure(folder, "v9.9.9") if "HTML" in p]


@pytest.mark.parametrize(
    "line",
    [
        "The token endpoint answers 400 `invalid_scope` when a scope repeats.",
        "A wrong secret gets 401 `invalid_client`.",
        "List up to 100 `external_id` values per request.",
        "A match in its trial period gets `pending`.",
        "Store the match's code `code` with your record.",
    ],
)
def test_ordinary_text_is_not_read_as_an_error_code(tmp_path: Path, line: str) -> None:
    folder = make(tmp_path, TOKEN + SUBMIT + "\n" + line + "\n")
    assert skill.check_error_mentions(folder, ERROR_CODES) == []

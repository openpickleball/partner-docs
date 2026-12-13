# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest

from collection_check import __main__ as command
from collection_check import config, partner_pages

ROOT = Path(__file__).resolve().parent.parent
MATCHES = "/api/v1/partner/matches"
BULK = "/api/v1/partner/matches/bulk"

SCOPES = """# Scopes

| Scope | What it allows |
| --- | --- |
| `matches:read` | Read your matches. |
| `matches:write` | Send matches. |
| `webhooks:manage` | Nothing yet. |

| Operation | Scope | What it does | Returns |
| --- | --- | --- | --- |
| `GET /api/v1/partner/matches` | `matches:read` | Lists matches. | `PagedMatchOut` |
| `POST /api/v1/partner/matches` | `matches:write` | Sends one match. | `MatchOut` |
| `DELETE /api/v1/partner/matches/{code}` | `matches:write` | Voids one. | Nothing |
| `GET /api/v1/partner/organizers` | `matches:write` or `matches:read` | Lists organizers. \
| A list of `OrganizerOut` |
| `POST /api/v1/partner/matches/bulk` | `matches:write` | Sends many. | `MatchOut` |

| Object | Fields |
| --- | --- |
| `PagedMatchOut` | `items`, `count` |
| `MatchOut` | `code`, `team`, `status` |
| `PlayerRefOut` | `code` |
| `OrganizerOut` | `organizer` |
"""

LIMITS = """# Limits

Each application can send 120 API requests a minute and 10,000 a day by default.

| Limit | Default | Backend setting |
| --- | --- | --- |
| API requests a minute | 120 requests | `API_PARTNER_THROTTLE_PER_MINUTE` |
| API requests a day | 10,000 requests | `API_PARTNER_THROTTLE_PER_DAY` |
| OAuth requests a minute | 30 requests | `OAUTH_TOKEN_THROTTLE_PER_MINUTE` |
| OAuth requests a day | 1,000 requests | `OAUTH_TOKEN_THROTTLE_PER_DAY` |
| Access token | 3,600 seconds (one hour) | `OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS` |
| Refresh token | 30 days | `OAUTH_REFRESH_TOKEN_EXPIRE_DAYS` |
| Old client secret | 24 hours | `PARTNER_CLIENT_SECRET_OVERLAP_HOURS` |
| Applications | 5 | `PARTNER_APPLICATIONS_PER_ACCOUNT` |

| Request | What is limited | Default | Most |
| --- | --- | --- | --- |
| `POST /api/v1/partner/matches/bulk` | Matches | None | 100 |
| `GET /api/v1/partner/matches` | Page size | 20 | 100 |
"""

SETTINGS = """
raise RuntimeError("the check must never run this file")
API_PARTNER_THROTTLE_PER_MINUTE = _rate("API_PARTNER_THROTTLE_PER_MINUTE", 120)
API_PARTNER_THROTTLE_PER_DAY = _rate("API_PARTNER_THROTTLE_PER_DAY", 10_000)
OAUTH_TOKEN_THROTTLE_PER_MINUTE = _rate("OAUTH_TOKEN_THROTTLE_PER_MINUTE", 30)
OAUTH_TOKEN_THROTTLE_PER_DAY = _rate("OAUTH_TOKEN_THROTTLE_PER_DAY", 1000)
OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS = _seconds(
    "OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS", 3600, minimum=60, maximum=3600
)
OAUTH_REFRESH_TOKEN_EXPIRE_DAYS = _days("OAUTH_REFRESH_TOKEN_EXPIRE_DAYS", 30)
PARTNER_CLIENT_SECRET_OVERLAP_HOURS = _hours("PARTNER_CLIENT_SECRET_OVERLAP_HOURS", 24)
PARTNER_APPLICATIONS_PER_ACCOUNT = _version("PARTNER_APPLICATIONS_PER_ACCOUNT", 5)
"""


def _ref(name: str) -> dict[str, str]:
    return {"$ref": f"#/components/schemas/{name}"}


def _answer(schema: dict[str, Any]) -> dict[str, Any]:
    return {"content": {"application/json": {"schema": schema}}}


def _operation(scopes: list[str], responses: dict[str, Any], **extra: Any) -> dict[str, Any]:
    """A partner operation that takes any one of the scopes."""
    security = [{"PartnerAuth": [scope]} for scope in scopes]
    refused = {"401": _answer(_ref("ErrorResponse"))}
    return {"security": security, "responses": responses | refused, **extra}


def _object(**properties: Any) -> dict[str, Any]:
    return {"type": "object", "properties": properties}


@pytest.fixture
def document() -> dict[str, Any]:
    """A small made-up document in the shape of the backend's."""
    text = {"type": "string"}
    page = {"in": "query", "name": "limit", "schema": {"default": 20, "maximum": 100}}
    return copy.deepcopy(
        {
            "paths": {
                MATCHES: {
                    "parameters": [],
                    "get": _operation(
                        ["matches:read"],
                        {"200": _answer(_ref("PagedMatchOut"))},
                        parameters=[page],
                    ),
                    "post": _operation(
                        ["matches:write"],
                        {"200": _answer(_ref("MatchOut")), "201": _answer(_ref("MatchOut"))},
                        requestBody=_answer(_ref("MatchIn")),
                    ),
                },
                f"{MATCHES}/{{code}}": {
                    "delete": _operation(["matches:write"], {"204": {"description": "No Content"}})
                },
                "/api/v1/partner/organizers": {
                    "get": _operation(
                        ["matches:write", "matches:read"],
                        {"200": _answer({"type": "array", "items": _ref("OrganizerOut")})},
                    )
                },
                BULK: {
                    "post": _operation(
                        ["matches:write"],
                        {"200": _answer(_ref("MatchOut"))},
                        requestBody=_answer(_ref("BulkIn")),
                    )
                },
                "/api/v1/me/matches": {
                    "get": {
                        "security": [{"SessionAuth": []}],
                        "parameters": [page],
                        "responses": {"200": _answer(_ref("OwnMatchOut"))},
                    }
                },
            },
            "components": {
                "schemas": {
                    "MatchIn": _object(external_id=text),
                    "BulkIn": _object(
                        matches={"type": "array", "items": _ref("MatchIn"), "maxItems": 100}
                    ),
                    "PagedMatchOut": _object(
                        items={"type": "array", "items": _ref("MatchOut")},
                        count={"type": "integer"},
                    ),
                    "MatchOut": _object(
                        code=text,
                        team={"type": "array", "items": _ref("PlayerRefOut")},
                        status=_ref("Status"),
                    ),
                    "PlayerRefOut": _object(code={"anyOf": [text, {"type": "null"}]}),
                    "Status": {"type": "string", "enum": ["pending"]},
                    "OrganizerOut": _object(organizer=text),
                    "OwnMatchOut": _object(secret=text),
                    "ErrorResponse": _object(message=text),
                }
            },
        }
    )


def scopes(document: dict[str, Any], old: str = "", new: str = "") -> list[str]:
    assert old in SCOPES
    return partner_pages.check_scopes(SCOPES.replace(old, new) if old else SCOPES, document)


def limits(
    document: dict[str, Any], old: str = "", new: str = "", settings: str = SETTINGS
) -> list[str]:
    assert old in LIMITS
    page = LIMITS.replace(old, new) if old else LIMITS
    return partner_pages.check_limits(page, document, settings)


def test_matching_pages_pass(document: dict[str, Any]) -> None:
    assert scopes(document) == []
    assert limits(document) == []


def test_fields_may_be_in_any_order(document: dict[str, Any]) -> None:
    assert scopes(document, "`code`, `team`, `status`", "`status`, `code`, `team`") == []


def test_a_missing_operation_fails(document: dict[str, Any]) -> None:
    row = next(line for line in SCOPES.splitlines() if "Voids one" in line)
    assert scopes(document, f"{row}\n") == [
        "the scopes page lacks the operation `DELETE /api/v1/partner/matches/{code}`"
    ]


def test_a_renamed_operation_fails(document: dict[str, Any]) -> None:
    assert scopes(document, "`GET /api/v1/partner/organizers`", "`GET /api/v1/partner/clubs`") == [
        "the scopes page lacks the operation `GET /api/v1/partner/organizers`",
        "`GET /api/v1/partner/clubs` is not a partner operation in the OpenAPI document",
    ]


def test_an_operation_partners_cannot_call_fails(document: dict[str, Any]) -> None:
    row = "| `GET /api/v1/me/matches` | `matches:read` | Lists. | `OwnMatchOut` |\n\n| Object |"
    assert scopes(document, "\n| Object |", row) == [
        "`GET /api/v1/me/matches` is not a partner operation in the OpenAPI document"
    ]


def test_an_operation_listed_twice_fails(document: dict[str, Any]) -> None:
    row = next(line for line in SCOPES.splitlines() if "Voids one" in line)
    assert scopes(document, row, f"{row}\n{row}") == [
        "the 'Operation' table lists `DELETE /api/v1/partner/matches/{code}` twice"
    ]


def test_a_row_that_names_no_operation_fails(document: dict[str, Any]) -> None:
    problems = scopes(document, "`DELETE /api/v1/partner/matches/{code}`", "Void a match")
    assert "row 3 of the 'Operation' table does not name one `METHOD /path`" in problems


def test_a_wrong_scope_fails(document: dict[str, Any]) -> None:
    problems = scopes(document, "| `matches:read` | Lists m", "| `matches:write` | Lists m")
    assert problems == [
        "`GET /api/v1/partner/matches` needs the scope `matches:read`,"
        " but the page says `matches:write`"
    ]


def test_a_lost_choice_of_scope_fails(document: dict[str, Any]) -> None:
    assert scopes(document, "`matches:write` or `matches:read`", "`matches:read`") == [
        "`GET /api/v1/partner/organizers` needs the scope `matches:read` or `matches:write`,"
        " but the page says `matches:read`"
    ]


def test_two_scopes_needed_together_are_not_a_choice(document: dict[str, Any]) -> None:
    organizers = document["paths"]["/api/v1/partner/organizers"]["get"]
    organizers["security"] = [{"PartnerAuth": ["matches:read", "matches:write"]}]
    assert scopes(document) == [
        "`GET /api/v1/partner/organizers` needs the scope `matches:read` and `matches:write`,"
        " but the page says `matches:read` or `matches:write`"
    ]


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        (
            "Lists matches. | `PagedMatchOut`",
            "Lists matches. | `MatchOut`",
            "`GET /api/v1/partner/matches` returns `PagedMatchOut`, but the page says `MatchOut`",
        ),
        (
            "Voids one. | Nothing",
            "Voids one. | `MatchOut`",
            "`DELETE /api/v1/partner/matches/{code}` returns nothing, but the page says `MatchOut`",
        ),
        (
            "Sends one match. | `MatchOut`",
            "Sends one match. | Nothing",
            "`POST /api/v1/partner/matches` returns `MatchOut`, but the page says nothing",
        ),
        (
            "Voids one. | Nothing",
            "Voids one. | The match",
            "row 3 of the 'Operation' table names no object it returns: write `Name` or Nothing",
        ),
    ],
)
def test_a_wrong_answer_fails(document: dict[str, Any], old: str, new: str, problem: str) -> None:
    assert problem in scopes(document, old, new)


def test_a_missing_field_fails(document: dict[str, Any]) -> None:
    assert scopes(document, "`code`, `team`, `status`", "`code`, `team`") == [
        "`MatchOut` lacks the field `status` on the scopes page"
    ]


def test_an_extra_field_fails(document: dict[str, Any]) -> None:
    assert scopes(document, "| `organizer` |", "| `organizer`, `name` |") == [
        "`OrganizerOut` has no field `name` in the OpenAPI document"
    ]


def test_a_missing_object_fails(document: dict[str, Any]) -> None:
    """PlayerRefOut is only reached through another object."""
    assert scopes(document, "| `PlayerRefOut` | `code` |\n") == [
        "the scopes page lacks the object `PlayerRefOut`"
    ]


def test_an_object_partners_never_get_fails(document: dict[str, Any]) -> None:
    assert scopes(document, "| `OrganizerOut` |", "| `OwnMatchOut` |") == [
        "the scopes page lacks the object `OrganizerOut`",
        "no partner operation returns the object `OwnMatchOut`",
    ]


def test_an_unknown_scope_fails(document: dict[str, Any]) -> None:
    row = "| `webhooks:manage` | Nothing yet. |"
    assert scopes(document, row, f"{row}\n| `players:read` | Read players. |") == [
        "no partner operation uses the scope `players:read`"
    ]


@pytest.mark.parametrize("scope", ["matches:read", "webhooks:manage"])
def test_a_missing_scope_fails(document: dict[str, Any], scope: str) -> None:
    row = next(line for line in SCOPES.splitlines() if line.startswith(f"| `{scope}` |"))
    assert scopes(document, f"{row}\n") == [f"the scopes page lacks the scope `{scope}`"]


def test_a_document_with_no_partner_operation_fails() -> None:
    problems = partner_pages.check_scopes(SCOPES, {"paths": {}})
    assert "the OpenAPI document has no partner operation" in problems


@pytest.mark.parametrize("first", ["Scope", "Operation", "Object"])
def test_a_missing_scopes_table_fails(document: dict[str, Any], first: str) -> None:
    assert f"no table with a {first!r} column" in scopes(document, f"\n| {first} |", "\n| Other |")


def test_a_renamed_column_fails(document: dict[str, Any]) -> None:
    assert scopes(document, "| Object | Fields |", "| Object | Values |") == [
        "the 'Object' table has no 'Fields' column"
    ]


def test_an_empty_table_fails(document: dict[str, Any]) -> None:
    rows = LIMITS[LIMITS.index("| `POST") :]
    assert limits(document, rows) == ["the 'Request' table has no rows"]


def test_a_wrong_number_fails(document: dict[str, Any]) -> None:
    assert limits(document, "10,000 requests", "1,000 requests") == [
        "`API_PARTNER_THROTTLE_PER_DAY` is 10000 in the backend, but the limits page says 1000"
    ]


@pytest.mark.parametrize("cell", ["many requests", "120 or 240 requests"])
def test_a_default_without_one_number_fails(document: dict[str, Any], cell: str) -> None:
    assert limits(document, "120 requests", cell) == [
        "row 1 of the 'Limit' table does not show one number"
    ]


def test_a_missing_setting_fails(document: dict[str, Any]) -> None:
    row = "| Applications | 5 | `PARTNER_APPLICATIONS_PER_ACCOUNT` |\n"
    assert limits(document, row) == [
        "the limits page lacks the setting `PARTNER_APPLICATIONS_PER_ACCOUNT`"
    ]


def test_a_limit_row_that_names_no_setting_fails(document: dict[str, Any]) -> None:
    """Otherwise its number would pass unchecked."""
    row = "| Applications | 5 | `PARTNER_APPLICATIONS_PER_ACCOUNT` |"
    assert limits(document, row, f"{row}\n| Body size | 2 | None |") == [
        "row 9 of the 'Limit' table does not name one backend setting"
    ]


def test_a_setting_the_file_does_not_define_fails(document: dict[str, Any]) -> None:
    row = "| Applications | 5 | `PARTNER_APPLICATIONS_PER_ACCOUNT` |"
    assert limits(document, row, f"{row}\n| Other | 5 | `NOT_A_SETTING` |") == [
        "config/settings.py gives `NOT_A_SETTING` no default the check can read"
    ]


@pytest.mark.parametrize(
    "value",
    [
        "5",
        "_version('ANOTHER_NAME', 5)",
        "_version('PARTNER_APPLICATIONS_PER_ACCOUNT', DEFAULT)",
        "_version('PARTNER_APPLICATIONS_PER_ACCOUNT', 5)\nPARTNER_APPLICATIONS_PER_ACCOUNT = 6",
    ],
)
def test_a_setting_that_is_not_one_literal_default_fails(
    document: dict[str, Any], value: str
) -> None:
    old = '_version("PARTNER_APPLICATIONS_PER_ACCOUNT", 5)'
    assert old in SETTINGS
    assert limits(document, settings=SETTINGS.replace(old, value)) == [
        "config/settings.py gives `PARTNER_APPLICATIONS_PER_ACCOUNT` no default the check can read"
    ]


def test_settings_that_are_not_python_fail(document: dict[str, Any]) -> None:
    assert "config/settings.py is not Python the check can read" in limits(
        document, settings="404: Not Found"
    )


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        (
            "| None | 100 |",
            "| None | 50 |",
            "`POST /api/v1/partner/matches/bulk` takes at most 100, but the limits page says 50",
        ),
        (
            "| 20 | 100 |",
            "| 25 | 100 |",
            "`GET /api/v1/partner/matches` has a default of 20, but the limits page says 25",
        ),
        (
            "| 20 | 100 |",
            "| 20 | 200 |",
            "`GET /api/v1/partner/matches` takes at most 100, but the limits page says 200",
        ),
        (
            "| None | 100 |",
            "| 10 | 100 |",
            "`POST /api/v1/partner/matches/bulk` has a default of None,"
            " but the limits page says 10",
        ),
    ],
)
def test_a_wrong_request_size_fails(
    document: dict[str, Any], old: str, new: str, problem: str
) -> None:
    assert limits(document, old, new) == [problem]


LOOKUP = "/api/v1/partner/ratings/lookup"
LOOKUP_ROW = f"| `POST {LOOKUP}` | Codes and IDs in total | None | 100 |\n"


def lookup(document: dict[str, Any], row: str, *, ids: int = 100) -> list[str]:
    """Check the limits page with this row, for a document that has the lookup."""
    document["paths"][LOOKUP] = {
        "post": _operation(
            ["ratings:read"],
            {"200": _answer(_ref("MatchOut"))},
            requestBody=_answer(_ref("LookupIn")),
        )
    }
    values = {"type": "array", "items": {"type": "string"}}
    document["components"]["schemas"]["LookupIn"] = _object(
        player=values | {"maxItems": 100}, platform_player_id=values | {"maxItems": ids}
    )
    return partner_pages.check_limits(LIMITS + row, document, SETTINGS)


def test_the_rating_lookup_limit_is_checked(document: dict[str, Any]) -> None:
    assert lookup(document, LOOKUP_ROW) == []
    assert lookup(document, LOOKUP_ROW.replace("100", "250")) == [
        f"`POST {LOOKUP}` takes at most 100, but the limits page says 250"
    ]
    assert lookup(document, "") == [f"the limits page lacks the request `POST {LOOKUP}`"]


def test_two_rating_lookup_limits_that_differ_fail(document: dict[str, Any]) -> None:
    assert lookup(document, LOOKUP_ROW, ids=50) == [
        f"`POST {LOOKUP}` takes at most 100 or 50, but the limits page says 100"
    ]


def test_wrong_numbers_in_the_intro_fail(document: dict[str, Any]) -> None:
    old = "120 API requests a minute and 10,000 a day"
    assert limits(document, old, "130 API requests a minute and 99,000 a day") == [
        "`API_PARTNER_THROTTLE_PER_MINUTE` is 120 in the backend, but the intro says 130",
        "`API_PARTNER_THROTTLE_PER_DAY` is 10000 in the backend, but the intro says 99000",
    ]


def test_an_intro_without_the_two_numbers_fails(document: dict[str, Any]) -> None:
    assert limits(document, "120 API requests a minute", "many API requests a minute") == [
        "the limits page does not say 'N API requests a minute and N a day' once"
    ]


def test_a_missing_request_row_fails(document: dict[str, Any]) -> None:
    row = "| `GET /api/v1/partner/matches` | Page size | 20 | 100 |\n"
    assert limits(document, row) == [
        "the limits page lacks the request `GET /api/v1/partner/matches`"
    ]


def test_a_request_with_no_size_in_the_document_fails(document: dict[str, Any]) -> None:
    old = "| `GET /api/v1/partner/matches` |"
    row = "| `GET /api/v1/partner/organizers` | Page size | 20 | 100 |\n"
    assert limits(document, old, row + old) == [
        "`GET /api/v1/partner/organizers` has no size limit in the OpenAPI document"
    ]


def test_a_document_that_drops_a_maximum_fails(document: dict[str, Any]) -> None:
    del document["components"]["schemas"]["BulkIn"]["properties"]["matches"]["maxItems"]
    assert limits(document) == [
        "`POST /api/v1/partner/matches/bulk` takes at most None, but the limits page says 100"
    ]


def test_a_link_at_another_tag_fails() -> None:
    base = "https://github.com/openpickleball/backend/blob"
    page = f"[a]({base}/v9.9.9/a.md)\n\n[b]({base}/main/b.md) [c]({base}/v9.9.8/c.md)\n"
    assert partner_pages.check_links(page, "v9.9.9") == [
        "line 3 links a backend file at main, not v9.9.9",
        "line 3 links a backend file at v9.9.8, not v9.9.9",
    ]


def test_a_release_named_at_another_tag_fails() -> None:
    link = "The release [v9.9.8](api/index.md), and [the API reference](api/index.md).\n"
    command_line = "cosign --certificate-identity https://example.org/x.yml@refs/tags/v9.9.7 a.md\n"
    assert partner_pages.check_links(link + command_line, "v9.9.9") == [
        "line 1 names the release v9.9.8, not v9.9.9",
        "line 2 names the release v9.9.7, not v9.9.9",
    ]
    right = (link + command_line).replace("v9.9.8", "v9.9.9").replace("v9.9.7", "v9.9.9")
    assert partner_pages.check_links(right, "v9.9.9") == []


def test_the_real_pages_link_the_pinned_release() -> None:
    pin = config.load(ROOT / "collection.toml")
    assert len(command.PARTNER_PAGES) == 7
    linked = 0
    for path in command.PARTNER_PAGES:
        page = path.read_text(encoding="utf-8")
        linked += page.count("github.com/openpickleball/backend/blob/")
        assert partner_pages.check_links(page, pin.tag) == [], path.name
    assert linked


def test_the_settings_url_is_at_the_pinned_commit() -> None:
    pin = config.load(ROOT / "collection.toml")
    assert pin.settings_url == (
        f"https://raw.githubusercontent.com/openpickleball/backend/{pin.commit}/config/settings.py"
    )


def serve(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, document: dict[str, Any], page: str
) -> None:
    """Run the command on made-up pages, with no network."""
    paths = {name: tmp_path / f"{name}.md" for name in ("scopes", "limits", "support")}
    paths["scopes"].write_text(SCOPES)
    paths["limits"].write_text(LIMITS)
    paths["support"].write_text(page)
    url = config.load(ROOT / "collection.toml").settings_url

    def download(asked: str, dest: Path) -> None:
        assert asked == url
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(SETTINGS)

    monkeypatch.setattr(command, "SCOPES_PAGE", paths["scopes"])
    monkeypatch.setattr(command, "LIMITS_PAGE", paths["limits"])
    monkeypatch.setattr(command, "PARTNER_PAGES", tuple(paths.values()))
    monkeypatch.setattr(command, "WORKDIR", tmp_path / "work")
    monkeypatch.setattr(command.releases, "verifier", lambda *_: tmp_path / "cosign")
    monkeypatch.setattr(command.releases, "fetch", lambda *_: document)
    monkeypatch.setattr(command.releases, "download", download)


def test_the_command_passes_on_matching_pages(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    document: dict[str, Any],
) -> None:
    serve(monkeypatch, tmp_path, document, "# Support\n")
    assert command.main(["pages"]) == 0
    assert "match" in capsys.readouterr().out


def test_the_command_prints_every_problem_and_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    document: dict[str, Any],
) -> None:
    link = "https://github.com/openpickleball/backend/blob/main/a.md"
    serve(monkeypatch, tmp_path, document, f"[a]({link})\n")
    (tmp_path / "scopes.md").write_text(SCOPES.replace("`organizer`", "`name`"))
    (tmp_path / "limits.md").write_text(LIMITS.replace("24 hours", "48 hours"))
    assert command.main(["pages"]) == 1
    tag = config.load(ROOT / "collection.toml").tag
    assert capsys.readouterr().err.splitlines() == [
        "scopes.md: `OrganizerOut` lacks the field `organizer` on the scopes page",
        "scopes.md: `OrganizerOut` has no field `name` in the OpenAPI document",
        "limits.md: `PARTNER_CLIENT_SECRET_OVERLAP_HOURS` is 24 in the backend,"
        " but the limits page says 48",
        f"support.md: line 1 links a backend file at main, not {tag}",
    ]


def test_the_command_fails_when_a_page_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(command, "PARTNER_PAGES", (tmp_path / "support.md",))
    assert command.main(["pages"]) == 1
    assert capsys.readouterr().err == "support.md is missing\n"

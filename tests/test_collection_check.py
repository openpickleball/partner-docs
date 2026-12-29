# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import copy
import subprocess
from pathlib import Path
from typing import Any

import pytest

from builder import config as site_config
from builder.config import ConfigError
from collection_check import bru, config, example, openapi, sandbox

ROOT = Path(__file__).resolve().parent.parent
COLLECTION = ROOT / "collection"
ENVIRONMENT = COLLECTION / "environments" / "sandbox.bru"

TOKEN = """meta {
  name: Get an access token
  type: http
  seq: 1
}

post {
  url: {{base_url}}/oauth/token/
  body: formUrlEncoded
  auth: basic
}

auth:basic {
  username: {{client_id}}
  password: {{client_secret}}
}

body:form-urlencoded {
  grant_type: client_credentials
  scope: matches:read
}

script:post-response {
  bru.setVar("access_token", res.body.access_token);
}

assert {
  res.status: eq 200
}
"""

READ = """meta {
  name: Read one match
  type: http
  seq: 2
}

get {
  url: {{base_url}}/api/v1/partner/matches/{{match}}
  body: none
  auth: bearer
}

auth:bearer {
  token: {{access_token}}
}

assert {
  res.status: eq 200
}
"""


@pytest.fixture
def partner_document(document: dict[str, Any]) -> dict[str, Any]:
    """The made-up document, with a partner operation that takes a body."""
    doc = copy.deepcopy(document)
    op = doc["paths"]["/api/v1/partner/matches/{code}"]["get"]
    op["security"] = [{"PartnerAuth": ["matches:read"]}]
    doc["paths"]["/api/v1/partner/matches/{code}"]["patch"] = {
        "operationId": "update_partner_match",
        "security": [{"PartnerAuth": ["matches:write"]}],
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": ["played_on"],
                        "properties": {
                            "played_on": {"type": "string"},
                            "best_of": {"$ref": "#/components/schemas/BestOf"},
                        },
                    }
                }
            },
        },
        "responses": {"200": {"description": "OK"}},
    }
    return doc


def write(folder: Path, files: dict[str, str]) -> list[bru.Request]:
    for name, text in files.items():
        (folder / name).write_text(text)
    return bru.collection(folder)


ENV = {"base_url", "client_id", "client_secret", "match"}


def test_a_matching_collection_passes(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": READ})
    assert openapi.check(requests, partner_document, ENV) == []


def test_an_unknown_operation_fails(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    read = READ.replace("partner/matches/{{match}}", "partner/games/{{match}}")
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    assert openapi.check(requests, partner_document, ENV) == [
        "02-read.bru: no operation GET /api/v1/partner/games/{{match}} in the OpenAPI document"
    ]


def test_a_method_the_path_lacks_fails(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    read = READ.replace("get {", "delete {")
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    problems = openapi.check(requests, partner_document, ENV)
    assert problems == [
        "02-read.bru: no operation DELETE /api/v1/partner/matches/{{match}} in the OpenAPI document"
    ]


def test_an_undeclared_query_parameter_fails(
    tmp_path: Path, partner_document: dict[str, Any]
) -> None:
    read = READ.replace("{{match}}\n", "{{match}}?expand=all\n").replace(
        "auth:bearer {", "params:query {\n  expand: all\n}\n\nauth:bearer {"
    )
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    assert openapi.check(requests, partner_document, ENV) == [
        "02-read.bru: query parameter 'expand' is not in the operation"
    ]


def test_url_and_params_block_must_agree(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    read = READ.replace("auth:bearer {", "params:query {\n  expand: all\n}\n\nauth:bearer {")
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    problems = openapi.check(requests, partner_document, ENV)
    assert "02-read.bru: the URL's query string and the params:query block disagree" in problems


def test_a_body_the_schema_refuses_fails(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    patch = (
        READ.replace("get {", "patch {")
        .replace("body: none", "body: json")
        .replace(
            "auth:bearer {",
            'body:json {\n  {"played_on": "2026-01-01", "best_of": 2, "colour": "x"}\n}\n\n'
            "auth:bearer {",
        )
    )
    token = TOKEN.replace("scope: matches:read", "scope: matches:read matches:write")
    requests = write(tmp_path, {"01-token.bru": token, "02-patch.bru": patch})
    problems = openapi.check(requests, partner_document, ENV)
    assert len(problems) == 2
    assert problems[0].startswith("02-patch.bru: the body does not match the schema at (root)")
    assert problems[1].startswith("02-patch.bru: the body does not match the schema at best_of")


def test_a_body_with_an_unknown_variable_fails(
    tmp_path: Path, partner_document: dict[str, Any]
) -> None:
    patch = (
        READ.replace("get {", "patch {")
        .replace("body: none", "body: json")
        .replace("auth:bearer {", 'body:json {\n  {"played_on": "{{match}}"}\n}\n\nauth:bearer {')
    )
    token = TOKEN.replace("scope: matches:read", "scope: matches:read matches:write")
    requests = write(tmp_path, {"01-token.bru": token, "02-patch.bru": patch})
    assert openapi.check(requests, partner_document, ENV) == [
        "02-patch.bru: the body uses {{match}}, which has no sample value in the check"
    ]


def test_a_missing_required_body_fails(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    patch = READ.replace("get {", "patch {")
    token = TOKEN.replace("scope: matches:read", "scope: matches:read matches:write")
    requests = write(tmp_path, {"01-token.bru": token, "02-patch.bru": patch})
    assert openapi.check(requests, partner_document, ENV) == [
        "02-patch.bru: the operation needs a request body"
    ]


def test_a_scope_the_token_lacks_fails(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    token = TOKEN.replace("scope: matches:read", "scope: ratings:read")
    requests = write(tmp_path, {"01-token.bru": token, "02-read.bru": READ})
    assert openapi.check(requests, partner_document, ENV) == [
        "02-read.bru: the token request does not ask for matches:read"
    ]


def test_a_status_the_operation_does_not_list_fails(
    tmp_path: Path, partner_document: dict[str, Any]
) -> None:
    read = READ.replace("res.status: eq 200", "res.status: eq 418")
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    assert openapi.check(requests, partner_document, ENV) == [
        "02-read.bru: asserts status 418, which the operation does not list"
    ]


def test_a_variable_used_before_it_is_set_fails(
    tmp_path: Path, partner_document: dict[str, Any]
) -> None:
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": READ})
    problems = openapi.check(requests, partner_document, ENV - {"match"})
    assert problems == ["02-read.bru: uses {{match}} before any environment or request sets it"]


def test_seq_and_file_names_must_agree(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    requests = write(tmp_path, {"01-token.bru": TOKEN, "03-read.bru": READ})
    problems = openapi.check(requests, partner_document, ENV)
    assert "03-read.bru: the file name must start with its two-digit seq and use kebab case" in (
        problems
    )


def test_an_unknown_block_is_refused(tmp_path: Path) -> None:
    (tmp_path / "01-x.bru").write_text(TOKEN + "\nvars:pre-request {\n  a: b\n}\n")
    with pytest.raises(bru.BruError, match="does not read a 'vars:pre-request' block"):
        bru.collection(tmp_path)


def test_the_collection_reads_in_guide_order() -> None:
    requests = bru.collection(COLLECTION)
    paths = [(r.method, r.url.split("?")[0].removeprefix("{{base_url}}")) for r in requests]
    assert paths == [
        ("POST", "/oauth/token/"),
        ("GET", "/api/v1/partner/players/{{player}}/ratings"),
        ("GET", "/api/v1/partner/ratings"),
        ("POST", "/api/v1/partner/ratings/lookup"),
        ("POST", "/api/v1/partner/matches"),
        ("POST", "/api/v1/partner/matches"),
        ("GET", "/api/v1/partner/matches/{{match_code}}"),
        ("GET", "/api/v1/partner/matches"),
        ("PATCH", "/api/v1/partner/matches/{{match_code}}"),
        ("DELETE", "/api/v1/partner/matches/{{correction_code}}"),
        ("POST", "/api/v1/partner/matches/bulk/check"),
        ("POST", "/api/v1/partner/matches/bulk"),
        ("GET", "/api/v1/partner/matches"),
        ("DELETE", "/api/v1/partner/matches/{{bulk_match_code}}"),
        ("POST", "/oauth/revoke_token/"),
        ("GET", "/api/v1/partner/matches/{{match_code}}"),
    ]


def test_the_environment_holds_placeholders_only() -> None:
    values = {}
    for line in ENVIRONMENT.read_text().splitlines():
        if line.startswith("  "):
            key, value = line.strip().split(": ", 1)
            values[key] = value
    assert values.pop("base_url") == "http://localhost:8000"
    assert set(values) == {"client_id", "client_secret", "organizer", "event", "player"}
    for value in values.values():
        assert value.startswith("<") and value.endswith(">")


def test_the_collection_names_no_secret() -> None:
    text = "\n".join(p.read_text() for p in COLLECTION.rglob("*.bru"))
    assert "secret-published" not in text
    assert "open-sandbox-client" not in text


def test_collection_toml_loads_and_follows_the_site() -> None:
    pin = config.load(ROOT / "collection.toml")
    assert pin.compose_url.endswith(f"/{pin.commit}/sandbox/compose.yaml")
    site = site_config.load(ROOT / "site.toml")
    if site.releases:
        assert pin.tag == site.releases[0], "collection.toml must name the latest API release"


def test_collection_toml_refuses_an_image_from_another_commit(tmp_path: Path) -> None:
    text = (ROOT / "collection.toml").read_text()
    pin = config.load(ROOT / "collection.toml")
    path = tmp_path / "collection.toml"
    path.write_text(text.replace(f'commit = "{pin.commit}"', f'commit = "{"a" * 40}"'))
    with pytest.raises(ConfigError, match="tagged with release.commit"):
        config.load(path)


def test_collection_toml_names_the_csv_files_at_the_commit() -> None:
    pin = config.load(ROOT / "collection.toml")
    base = f"https://raw.githubusercontent.com/openpickleball/backend/{pin.commit}/docs"
    assert pin.csv_format_url == f"{base}/csv-format.md"
    assert pin.csv_template_url == f"{base}/csv-results-template.csv"


@pytest.mark.parametrize("name", ["compose_sha256", "csv_format_sha256"])
def test_collection_toml_refuses_a_bad_sha256(tmp_path: Path, name: str) -> None:
    text = (ROOT / "collection.toml").read_text()
    pin = config.load(ROOT / "collection.toml")
    path = tmp_path / "collection.toml"
    path.write_text(text.replace(f'{name} = "{getattr(pin, name)}"', f'{name} = "abc"'))
    with pytest.raises(ConfigError, match=f"{name} is not a sha256"):
        config.load(path)


SETUP_LOG = """Seeded the OPEN partner sandbox.
Base URL:       http://localhost:8000
client_id:      made-up-client
client_secret:  made-up-secret
Organizer code: G-7K3M-QX9H
Event code:     E-7K3M-QX9H
Players (platform player ID, OPEN Code, made-up name):
  sandbox-player-1  P-7K3M-QX9H  Avery Example
  sandbox-player-10 P-4N8D-2VQB  Morgan Quietly
"""


def test_setup_values_reads_the_log() -> None:
    assert sandbox.setup_values(SETUP_LOG) == {
        "client_id": "made-up-client",
        "client_secret": "made-up-secret",
        "organizer": "G-7K3M-QX9H",
        "event": "E-7K3M-QX9H",
        "player": "P-7K3M-QX9H",
    }


def test_setup_values_refuses_a_log_without_a_value() -> None:
    with pytest.raises(sandbox.SandboxError, match="0 values for event"):
        sandbox.setup_values(SETUP_LOG.replace("Event code", "Event"))


def with_list(document: dict[str, Any]) -> dict[str, Any]:
    """Add a list operation with a bounded limit, an enum, and either-scope security."""
    doc = copy.deepcopy(document)
    doc["paths"]["/api/v1/partner/matches"] = {
        "get": {
            "operationId": "list_partner_matches",
            "security": [
                {"PartnerAuth": ["matches:write"]},
                {"PartnerAuth": ["matches:read"]},
            ],
            "parameters": [
                {
                    "name": "limit",
                    "in": "query",
                    "schema": {"type": "integer", "maximum": 100, "minimum": 1},
                },
                {
                    "name": "status",
                    "in": "query",
                    "schema": {"anyOf": [{"enum": ["confirmed", "voided"]}, {"type": "null"}]},
                },
                {
                    "name": "external_id",
                    "in": "query",
                    "schema": {
                        "anyOf": [
                            {"type": "array", "items": {"type": "string", "maxLength": 8}},
                            {"type": "null"},
                        ]
                    },
                },
            ],
            "responses": {"200": {"description": "OK"}},
        }
    }
    return doc


def listing(query: str) -> str:
    params = "\n".join(f"  {k}: {v}" for k, v in (pair.split("=") for pair in query.split("&")))
    return READ.replace("partner/matches/{{match}}", f"partner/matches?{query}").replace(
        "auth:bearer {", f"params:query {{\n{params}\n}}\n\nauth:bearer {{"
    )


def test_query_values_are_checked(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    doc = with_list(partner_document)
    ok = write(
        tmp_path,
        {"01-token.bru": TOKEN, "02-list.bru": listing("limit=100&external_id=a&external_id=b")},
    )
    assert openapi.check(ok, doc, ENV) == []
    for query, message in [
        ("limit=500", "query parameter 'limit' does not match its schema"),
        ("status=bogus", "query parameter 'status' does not match its schema"),
        ("limit=1&limit=2", "query parameter 'limit' is sent more than once"),
        ("external_id=toolongvalue", "query parameter 'external_id' does not match its schema"),
    ]:
        requests = write(tmp_path, {"01-token.bru": TOKEN, "02-list.bru": listing(query)})
        problems = openapi.check(requests, doc, ENV)
        assert len(problems) == 1 and problems[0].startswith(f"02-list.bru: {message}"), problems


def test_either_scope_is_enough(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-list.bru": listing("limit=1")})
    assert openapi.check(requests, with_list(partner_document), ENV) == []


def test_a_trailing_slash_fails(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    read = READ.replace("{{match}}\n", "{{match}}/\n")
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    assert openapi.check(requests, partner_document, ENV) == [
        "02-read.bru: no operation GET /api/v1/partner/matches/{{match}}/ in the OpenAPI document"
    ]


def test_a_date_format_is_checked(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    doc = copy.deepcopy(partner_document)
    patch_op = doc["paths"]["/api/v1/partner/matches/{code}"]["patch"]
    patch_op["requestBody"]["content"]["application/json"]["schema"]["properties"]["played_on"][
        "format"
    ] = "date"
    patch = (
        READ.replace("get {", "patch {")
        .replace("body: none", "body: json")
        .replace("auth:bearer {", 'body:json {\n  {"played_on": "not-a-date"}\n}\n\nauth:bearer {')
    )
    token = TOKEN.replace("scope: matches:read", "scope: matches:read matches:write")
    requests = write(tmp_path, {"01-token.bru": token, "02-patch.bru": patch})
    problems = openapi.check(requests, doc, ENV)
    assert problems == [
        "02-patch.bru: the body does not match the schema at played_on:"
        " 'not-a-date' is not a 'date'"
    ]


def test_a_script_may_only_keep_values(tmp_path: Path) -> None:
    read = READ.replace(
        "assert {", 'script:pre-request {\n  req.setUrl("http://example.com/");\n}\n\nassert {'
    )
    (tmp_path / "02-read.bru").write_text(read)
    with pytest.raises(bru.BruError, match="does not allow this script line"):
        bru.collection(tmp_path)


def test_a_script_must_not_replace_the_token(
    tmp_path: Path, partner_document: dict[str, Any]
) -> None:
    read = READ.replace(
        "assert {",
        'script:pre-request {\n  bru.setVar("access_token", res.body.code);\n}\n\nassert {',
    )
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    assert openapi.check(requests, partner_document, ENV) == [
        "02-read.bru: a script must not set {{access_token}}"
    ]


def test_a_pre_request_value_counts_for_its_own_request(
    tmp_path: Path, partner_document: dict[str, Any]
) -> None:
    read = READ.replace("{{match}}", "{{day}}").replace(
        "assert {",
        'script:pre-request {\n  bru.setVar("day", new Date().toISOString().slice(0, 10));\n}'
        "\n\nassert {",
    )
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    assert openapi.check(requests, partner_document, ENV) == []


def test_a_request_in_a_subfolder_is_refused(tmp_path: Path) -> None:
    (tmp_path / "extra").mkdir()
    (tmp_path / "extra" / "01-x.bru").write_text(TOKEN)
    with pytest.raises(bru.BruError, match="only the top level holds requests"):
        bru.collection(tmp_path)


def test_oauth_requests_are_checked_strictly(
    tmp_path: Path, partner_document: dict[str, Any]
) -> None:
    token = TOKEN.replace("res.status: eq 200", "res.status: eq 599").replace(
        "username: {{client_id}}", "username: {{match}}"
    )
    requests = write(tmp_path, {"01-token.bru": token, "02-read.bru": READ})
    assert openapi.check(requests, partner_document, ENV) == [
        "01-token.bru: /oauth/token/ authenticates with HTTP Basic,"
        " {{client_id}}:{{client_secret}}",
        "01-token.bru: asserts status 599, which /oauth/token/ does not answer",
    ]


def test_only_one_token_request(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    second = TOKEN.replace("seq: 1", "seq: 3")
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": READ, "03-token.bru": second})
    problems = openapi.check(requests, partner_document, ENV)
    assert problems == ["the first request, and only it, must get the access token"]


@pytest.mark.parametrize(
    "line",
    ['  "url": https://example.invalid/x', "  url:https://example.invalid/x: y", '  "auth": none'],
)
def test_a_second_method_key_is_refused(tmp_path: Path, line: str) -> None:
    (tmp_path / "02-read.bru").write_text(
        READ.replace("  auth: bearer\n", f"  auth: bearer\n{line}\n")
    )
    with pytest.raises(bru.BruError):
        bru.collection(tmp_path)


def test_a_dot_segment_fails(tmp_path: Path, partner_document: dict[str, Any]) -> None:
    read = READ.replace("matches/{{match}}", "matches/%2E%2E/{{match}}")
    requests = write(tmp_path, {"01-token.bru": TOKEN, "02-read.bru": read})
    problems = openapi.check(requests, partner_document, ENV)
    assert problems[0].startswith("02-read.bru: no operation GET")


def test_an_unnamed_variable_is_refused(tmp_path: Path) -> None:
    (tmp_path / "02-read.bru").write_text(READ.replace("{{match}}", "{{process.env.HOME}}"))
    with pytest.raises(bru.BruError, match="only named variables"):
        bru.collection(tmp_path)


def recorded(number: int) -> dict[str, Any]:
    return {
        "external_id": f"example-league-{number}",
        "outcome": "recorded",
        "code": f"M-7K3M-QX9H-{number:04d}",
        "status": "confirmed",
        "held": False,
        "correction": None,
        "fingerprint": None,
        "failure": None,
    }


def example_state() -> dict[str, Any]:
    matches = {f"example-league-{n}": recorded(n) for n in (1, 2, 3, 5)}
    matches["example-league-4"] = {
        "external_id": "example-league-4",
        "outcome": "failed",
        "code": None,
        "status": None,
        "held": None,
        "correction": None,
        "fingerprint": "0" * 64,
        "failure": {
            "code": "validation_error",
            "message": "The request is not valid.",
            "errors": [
                {
                    "field": "body.matches.3.team_b.0",
                    "code": "unmapped_player",
                    "message": "No confirmed mapping links this platform player ID.",
                }
            ],
        },
    }
    return {"season_day": "2026-12-08", "matches": matches}


RUN_1 = """INFO Got a new access token, valid for 60 seconds.
WARNING example-league-4: failed, kept with its reasons: validation_error
INFO OPEN answered 429: waiting 41 seconds as Retry-After asks.
Ratings:
  sandbox-player-1 (P-7K3M-QX9H):
    doubles 3.569, reliability 13.8 (new) [Pilot rating]
"""
RUN_2 = """INFO Got a new access token, valid for 60 seconds.
WARNING example-league-4: not sent. It failed before and has not changed: validation_error
Ratings:
  sandbox-player-1 (P-7K3M-QX9H):
    doubles 3.569, reliability 13.8 (new) [Pilot rating]
"""


def test_example_runs_that_follow_the_rules_pass() -> None:
    assert example.check_runs(example_state(), RUN_1, RUN_2) == []


def test_example_a_failed_match_without_unmapped_player_fails() -> None:
    state = example_state()
    state["matches"]["example-league-4"]["failure"]["errors"][0]["code"] = "invalid"
    assert any("unmapped_player" in p for p in example.check_runs(state, RUN_1, RUN_2))


def test_example_a_match_not_recorded_fails() -> None:
    state = example_state()
    del state["matches"]["example-league-2"]
    assert any("example-league-2" in p for p in example.check_runs(state, RUN_1, RUN_2))


def test_example_a_second_run_that_resends_the_failed_match_fails() -> None:
    second = RUN_2.replace("not sent", "sent")
    assert any("skip" in p for p in example.check_runs(example_state(), RUN_1, second))


def test_example_runs_without_a_429_wait_fail() -> None:
    first = RUN_1.replace("OPEN answered 429", "OPEN answered")
    assert any("429" in p for p in example.check_runs(example_state(), first, RUN_2))


def test_example_a_rating_without_reliability_fails() -> None:
    second = RUN_2.replace(", reliability 13.8 (new)", "")
    assert any("reliability" in p for p in example.check_runs(example_state(), RUN_1, second))


SANDBOX_CHECK = """Sandbox check for open-sandbox-client
[pass] Submitted matches of its own: 4.
[not yet] Saw a 409 duplicate_match: 0.
[pass] Handled a 429: 2 seen, and the request after the latest wait waited for Retry-After.
[pass] Got a new token after an earlier one expired.
This report is advisory.
"""


def test_example_sandbox_check_passes_with_both_lines() -> None:
    assert example.check_sandbox_report(SANDBOX_CHECK) == []


def test_example_sandbox_check_fails_without_the_429_line() -> None:
    report = SANDBOX_CHECK.replace("[pass] Handled", "[not yet] Handled")
    assert example.check_sandbox_report(report) == ["sandbox_check did not pass: Handled a 429"]


def test_example_limits_reach_compose(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[list[str], dict[str, str]]] = []

    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append((command, kwargs["env"]))
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(sandbox.subprocess, "run", fake_run)
    sandbox._compose(
        Path("compose.yaml"), "made-up-image", "up", project=example.PROJECT, env=example.LIMITS
    )
    command, env = calls[0]
    assert command[:6] == ["docker", "compose", "-f", "compose.yaml", "-p", example.PROJECT]
    assert env["OPEN_SANDBOX_IMAGE"] == "made-up-image"
    assert env["API_PARTNER_THROTTLE_PER_MINUTE"] == "4"
    assert env["OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS"] == "60"
    assert example.PROJECT != sandbox.PROJECT


@pytest.mark.parametrize("word", ["provisional", "Provisional"])
def test_example_a_run_that_prints_provisional_fails(word: str) -> None:
    first = RUN_1 + f"    singles 3.1, reliability 5.0 (new), {word} [Pilot rating]\n"
    problems = example.check_runs(example_state(), first, RUN_2)
    assert problems == ['Run 1 printed the word "provisional", which players should not see.']


def test_example_the_old_label_before_the_reliability_fails() -> None:
    second = RUN_2.replace("3.569,", "3.569 (provisional),")
    problems = example.check_runs(example_state(), RUN_1, second)
    assert "Run 2 printed a rating without its reliability: doubles 3.569" in problems
    assert 'Run 2 printed the word "provisional", which players should not see.' in problems


def test_example_environment_holds_the_five_values() -> None:
    values = sandbox.setup_values(SETUP_LOG)
    env = example.example_env(values, {"PATH": "/bin", "VIRTUAL_ENV": "/elsewhere"})
    assert env["OPEN_BASE_URL"] == "http://localhost:8000"
    assert env["OPEN_CLIENT_ID"] == "made-up-client"
    assert env["OPEN_CLIENT_SECRET"] == "made-up-secret"
    assert env["OPEN_ORGANIZER"] == "G-7K3M-QX9H"
    assert env["OPEN_EVENT"] == "E-7K3M-QX9H"
    assert env["PATH"] == "/bin"
    assert "VIRTUAL_ENV" not in env


def test_example_any_rating_line_without_reliability_fails() -> None:
    second = RUN_2 + "    singles 3.1 [Pilot rating]\n"
    problems = example.check_runs(example_state(), RUN_1, second)
    assert problems == ["Run 2 printed a rating without its reliability: singles 3.1"]

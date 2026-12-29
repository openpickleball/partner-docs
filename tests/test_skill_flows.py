# SPDX-License-Identifier: Apache-2.0
"""The blocks only some skills show: Log in with OPEN, webhooks, and card tags.

One good made-up skill shows every flow. Each test breaks one value of it.
"""

from __future__ import annotations

import base64
import copy
import hashlib
import hmac
import re
import shutil
from pathlib import Path
from typing import Any

import pytest
from test_skill import ERROR_CODES, ERRORS, SKILL, TOKEN

from collection_check import __main__ as main
from collection_check import config, skill, skill_flows

ROOT = Path(__file__).resolve().parent.parent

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

See [errors](references/error-codes.md).

The example's key is the text `made-up-secret-for-this-example!`. Its secret is `whsec_`, then the
base64 of the key.

"""

CLIENT = TOKEN.replace("matches:read+matches:write", "ratings:read+webhooks:manage").replace(
    "matches:read matches:write", "ratings:read webhooks:manage"
)

# The pair of RFC 7636, appendix B.
VERIFIER = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"
CHALLENGE = "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM"

AUTHORIZE = f"""```http
GET /oauth/authorize/?response_type=code&client_id=<client_id>&redirect_uri=https%3A%2F%2Fleague.example%2Fopen%2Fcallback&scope=profile%3Aread%20ratings%3Aread&state=<state>&code_challenge={CHALLENGE}&code_challenge_method=S256 HTTP/1.1
Host: app.openpb.org
```
"""  # noqa: E501

BACK = """
```http
GET /open/callback?code=<code>&state=<state>&iss=https%3A%2F%2Fapp.openpb.org HTTP/1.1
Host: league.example
```
"""

PLAYER_ANSWER = """
```http
HTTP/1.1 200 OK
Content-Type: application/json

{"access_token": "<player access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "profile:read ratings:read", "refresh_token": "<refresh token>"}
```
"""  # noqa: E501

EXCHANGE = f"""
```http
POST /oauth/token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code&code=<code>&redirect_uri=https%3A%2F%2Fleague.example%2Fopen%2Fcallback&code_verifier={VERIFIER}
```
{PLAYER_ANSWER}"""  # noqa: E501

REFRESH = f"""
```http
POST /oauth/token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

grant_type=refresh_token&refresh_token=<refresh token>
```
{PLAYER_ANSWER}"""

ME = """
```http
GET /api/v1/me HTTP/1.1
Authorization: Bearer <player access token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"player": "P-7K3M-QX9H"}
```
"""

REVOKE = """
```http
POST /oauth/revoke_token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

token=<refresh token>&token_type_hint=refresh_token
```

```http
HTTP/1.1 200 OK
```
"""

LINKING = AUTHORIZE + BACK + EXCHANGE + REFRESH + ME + REVOKE

CARDS = """
```http
POST /api/v1/rating-cards HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"players": ["P-7K3M-QX9H"]}
```

```html
<script src="https://api.openpb.org/embed/v2/card.js" async></script>
<open-rating-card card="<card value>"></open-rating-card>
<open-rating-card card="<card value>" theme="dark" size="full"></open-rating-card>
```
"""

REGISTER = """
```http
POST /api/v1/partner/webhooks HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"url": "https://league.example/open/webhook", "events": ["rating.updated"]}
```
"""

EVENT_ID = "0b8f1c52-6a53-4c0e-9d0a-3f6f1d1b7a11"
EVENT = (
    f'{{"id": "{EVENT_ID}", "type": "rating.updated", "version": 2,'
    ' "created_at": "2026-01-15T18:00:00Z", "data": {"player": "P-7K3M-QX9H", "rating": 3.56}}'
)


def signature(body: str, event_id: str = EVENT_ID, timestamp: str = "1768500000") -> str:
    signed = f"{event_id}.{timestamp}.{body}".encode()
    digest = hmac.new(b"made-up-secret-for-this-example!", signed, hashlib.sha256).digest()
    return "v1," + base64.b64encode(digest).decode()


def delivery(body: str = EVENT, signed: str | None = None) -> str:
    return f"""
```http
POST /open/webhook HTTP/1.1
Host: league.example
Content-Type: application/json
webhook-id: {EVENT_ID}
webhook-timestamp: 1768500000
webhook-signature: {signed or signature(body)}

{body}
```

```http
HTTP/1.1 204 No Content
```
"""


WEBHOOKS_PAGE = """# Webhook endpoints

```json
{
  "id": "0b8f1c52-6a53-4c0e-9d0a-3f6f1d1b7a11",
  "type": "rating.updated",
  "version": 2,
  "created_at": "2026-01-15T18:00:00Z",
  "data": {"player": "P-Z06Z-RMX0", "rating": 3.5}
}
```

OPEN makes a signature from `{webhook-id}.{webhook-timestamp}.{body}`.
"""

ALL = CLIENT + LINKING + CARDS + REGISTER + delivery()


@pytest.fixture
def flow_document() -> dict[str, Any]:
    """A small made-up OpenAPI document with the operations the flows use."""
    ok = {"200": {"description": "OK", "content": {"application/json": {"schema": {}}}}}

    def body(**properties: Any) -> dict[str, Any]:
        schema = {"type": "object", "required": list(properties), "properties": properties}
        return {"required": True, "content": {"application/json": {"schema": schema}}}

    words = {"type": "array", "items": {"type": "string"}}
    return {
        "paths": {
            "/api/v1/me": {
                "get": {"security": [{"PartnerAuth": ["profile:read"]}], "responses": ok}
            },
            "/api/v1/me/eligibility": {
                "get": {"security": [{"PartnerAuth": ["eligibility:read"]}], "responses": ok}
            },
            "/api/v1/rating-cards": {
                "post": {
                    "security": [{"PartnerAuth": ["ratings:read"]}],
                    "requestBody": body(players=words),
                    "responses": ok,
                }
            },
            "/api/v1/partner/webhooks": {
                "post": {
                    "security": [{"PartnerAuth": ["webhooks:manage"]}],
                    "requestBody": body(url={"type": "string"}, events=words),
                    "responses": ok,
                }
            },
            "/api/v1/accounts/me/agreements": {
                "get": {
                    "security": [{"SessionTokenAuth": []}],
                    "responses": {
                        "403": {"description": "Code `mfa_required`: x. `agreements_required`: y."}
                    },
                }
            },
        }
    }


def make(tmp_path: Path, body: str) -> Path:
    folder = tmp_path / "demo-skill"
    (folder / "references").mkdir(parents=True)
    (folder / "SKILL.md").write_text(FRONT + body)
    (folder / "references" / "error-codes.md").write_text(ERRORS)
    return folder


def problems_of(
    folder: Path, document: dict[str, Any], webhooks: str | None = WEBHOOKS_PAGE
) -> list[str]:
    return skill.check_structure(folder, "v9.9.9") + skill.check_requests(
        folder, document, webhooks
    )


def test_a_skill_with_every_flow_passes(tmp_path: Path, flow_document: dict[str, Any]) -> None:
    assert problems_of(make(tmp_path, ALL), flow_document) == []


BASIC_LINE = "Authorization: Basic <base64 of client_id:client_secret>\n"


@pytest.mark.parametrize(
    ("block", "old", "new", "problem"),
    [
        # The authorize request.
        (AUTHORIZE, "Host: app.openpb.org", "Host: api.openpb.org", "Host: app.openpb.org"),
        (AUTHORIZE, "Host: app.openpb.org\n", "", "Host: app.openpb.org"),
        (AUTHORIZE, "\nHost", "\nAuthorization: Bearer <access token>\nHost", "not authorization"),
        (AUTHORIZE, "GET /oauth", "POST /oauth", "the authorize request is a GET"),
        (AUTHORIZE, "response_type=code", "response_type=token", "response_type is code"),
        (AUTHORIZE, "client_id=<client_id>", "client_id=abc", "client_id is <client_id>"),
        (AUTHORIZE, "code_challenge_method=S256", "code_challenge_method=plain", "is S256"),
        (AUTHORIZE, "&code_challenge_method=S256", "", "each once"),
        (AUTHORIZE, "&state=<state>", "", "each once"),
        (AUTHORIZE, "&state=<state>", "&state=<state>&state=<state>", "each once"),
        (AUTHORIZE, "&state=<state>", "&state=<state>&prompt=consent", "each once"),
        (AUTHORIZE, "https%3A%2F%2Fleague", "http%3A%2F%2Fleague", "redirect_uri is an https URL"),
        (AUTHORIZE, "ratings%3Aread", "matches%3Awrite", "a player's token never holds"),
        (AUTHORIZE, "%20ratings%3Aread", "%20profile%3Aread", "names each scope once"),
        (AUTHORIZE, "%20ratings", "+ratings", "percent-encode"),
        (AUTHORIZE, "https%3A%2F%2F", "https://", "percent-encode"),
        (AUTHORIZE, "cM&", "cN&", "the S256 of the exchange's code_verifier"),
        # The redirect back.
        (BACK, "state=<state>", "state=<other>", "the state the authorize request sent"),
        (BACK, "app.openpb.org", "api.openpb.org", "iss is https://app.openpb.org"),
        (BACK, "&iss=https%3A%2F%2Fapp.openpb.org", "", "has code, state, iss, each once"),
        (BACK, "code=<code>", "code=abc", "code is <code>"),
        (BACK, "/open/callback", "/open/other", "no operation GET /open/other"),
        (BACK, "Host: league.example", "Host: other.example", "Host: league.example"),
        # The exchange.
        (EXCHANGE, "&code=<code>", "&code=abc", "code is <code>"),
        (EXCHANGE, "&code_verifier=" + VERIFIER, "", "each once"),
        (EXCHANGE, "=" + VERIFIER, "=short", "a code_verifier is 43 to 128"),
        (EXCHANGE, "%2Fcallback", "%2Fother", "the redirect_uri of the authorize request"),
        (EXCHANGE, "grant_type=authorization_code", "grant_type=password", "client_credentials"),
        (EXCHANGE, "&code=<code>", "&code=<code>&client_secret=x", "each once"),
        (EXCHANGE, BASIC_LINE, "", "authenticates with"),
        (EXCHANGE, '"<player access token>"', '"<access token>"', "<player access token>"),
        (EXCHANGE, ', "refresh_token": "<refresh token>"', "", "a token answer has exactly"),
        (EXCHANGE, '"profile:read ratings:read"', '"profile:read"', "the answer's scope"),
        # The refresh.
        (REFRESH, "=<refresh token>", "=abc", "refresh_token is <refresh token>"),
        (REFRESH, "=<refresh token>", "=<refresh token>&scope=profile:read", "each once"),
        (REFRESH, '"refresh_token": "<refresh token>"', '"refresh_token": "x"', "<refresh token>"),
        # The player's token.
        (ME, "<player access token>", "<access token>", "needs the player's token"),
        (ME, "Bearer <player access token>", "Bearer abc", "needs the player's token"),
        (ME, "/api/v1/me ", "/api/v1/me/eligibility ", "does not ask for eligibility:read"),
        (CARDS, "Bearer <access token>", "Bearer <player access token>", "refuses a player's"),
        # Revoking.
        (REVOKE, "token=<refresh token>", "token=abc", "the revoke request sends token"),
        (REVOKE, "hint=refresh_token", "hint=access_token", "token_type_hint is refresh_token"),
        (REVOKE, "&token_type_hint", "&hint", "the revoke request sends token"),
        (REVOKE, BASIC_LINE, "", "authenticates with"),
        (REVOKE, "POST /oauth", "GET /oauth", "the revoke request is a POST"),
        (REVOKE, "200 OK", "204 No Content", "answers 200 with no body"),
        (REVOKE, "200 OK\n", "200 OK\n\n{}\n", "answers 200 with no body"),
        # The card tag.
        (CARDS, "embed/v2", "embed/v1", "an html block shows only"),
        (CARDS, "api.openpb.org", "league.example", "an html block shows only"),
        (CARDS, " async", ' async type="module"', "an html block shows only"),
        (CARDS, '="<card value>"></open-rating-card>', '="<card value>">', "an html block shows"),
        (CARDS, 'card="<card value>">', 'card="<access token>">', "an html block shows only"),
        (CARDS, 'theme="dark"', 'theme="black"', "an html block shows only"),
        (CARDS, 'size="full"', 'size="big"', "an html block shows only"),
        (CARDS, "```html\n", "```html\n<p>A rating</p>\n", "an html block shows only"),
        (
            CARDS,
            "```html",
            "```js",
            "a code block is an http block",
        ),
        # A blank first copy of a field, and a URL that no parser takes.
        (REFRESH, "&refresh_token=", "&refresh_token=&refresh_token=", "each field once"),
        (REVOKE, "\ntoken=", "\ntoken=&token=", "each field once"),
        (AUTHORIZE, "%2Fleague.example", "%2F%5Bleague", "SKILL.md:34: the redirect_uri is an"),
        # The delivery.
        (delivery(), "timestamp: 1768500000", "timestamp: \u0661768500000", "whole seconds"),
        (delivery(), "webhook-id: 0b", "webhook-id: 1b", "webhook-id is the body's id"),
        (delivery(), "timestamp: 1768500000", "timestamp: 1768500000.5", "whole seconds"),
        (delivery(), "timestamp: 1768500000", "timestamp: 1768500001", "the signature is not"),
        (delivery(), '"rating": 3.56', '"rating": 3.57', "the signature is not"),
        (delivery(), "webhook-signature: v1,", "webhook-signature: v2,", "the signature is not"),
        (delivery(), "webhook-timestamp: 1768500000\n", "", "webhook-timestamp"),
        (delivery(), "\nHost", "\nAuthorization: Bearer <access token>\nHost", "not authorization"),
        (delivery(), "Host: league.example\n", "", "Host: league.example"),
        (delivery(), "application/json", "text/plain", "Content-Type: application/json"),
        (delivery(), "/open/webhook", "/open/other", "no operation POST /open/other"),
        (delivery(), "204 No Content", "401 Unauthorized", "a 2xx with no body"),
        (delivery(), "204 No Content\n", "200 OK\n\n{}\n", "a 2xx with no body"),
    ],
)
def test_a_flow_that_disagrees_fails(
    tmp_path: Path,
    flow_document: dict[str, Any],
    block: str,
    old: str,
    new: str,
    problem: str,
) -> None:
    assert old in block
    assert ALL.count(block) == 1
    body = ALL.replace(block, block.replace(old, new, 1))
    found = problems_of(make(tmp_path, body), flow_document)
    assert any(problem in p for p in found), found


@pytest.mark.parametrize(
    ("event", "problem"),
    [
        (EVENT.replace('"version": 2', '"version": 1'), "version is 2"),
        (EVENT.replace(', "rating": 3.56', ""), "data has exactly player, rating"),
        (EVENT.replace("}}", '}, "test": true}'), "an event has exactly"),
        (EVENT.replace("rating.updated", "rating.removed"), "no example of rating.removed"),
        (EVENT.replace(', "data"', ',\n "data"'), "on one line"),
        ("[]", "an event is a JSON object"),
        ("{", "not JSON"),
    ],
)
def test_a_signed_event_unlike_the_backends_example_fails(
    tmp_path: Path, flow_document: dict[str, Any], event: str, problem: str
) -> None:
    body = ALL.replace(delivery(), delivery(event))
    found = problems_of(make(tmp_path, body), flow_document)
    assert any(problem in p for p in found), found


RATING_PAGE = WEBHOOKS_PAGE.replace(
    '"rating": 3.5}', '"rating": 3.5, "provisional": true, "old_rating": 3, "match": null}'
)
RATING_EVENT = EVENT.replace(
    '"rating": 3.56}', '"rating": 3.56, "provisional": true, "old_rating": 3.5, "match": null}'
)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('"rating": 3.56', '"rating": 4'),
        ('"rating": 3.56', '"rating": null'),
        ('"provisional": true', '"provisional": null'),
        ('"old_rating": 3.5', '"old_rating": null'),
        ('"match": null', '"match": "M-7XK2-M9D3-T6QZ"'),
    ],
)
def test_an_event_may_have_any_value_of_the_right_type(
    tmp_path: Path, flow_document: dict[str, Any], old: str, new: str
) -> None:
    assert old in RATING_EVENT
    body = ALL.replace(delivery(), delivery(RATING_EVENT.replace(old, new)))
    assert problems_of(make(tmp_path, body), flow_document, RATING_PAGE) == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ('"rating": 3.56', '"rating": "3.56"', "rating is a number"),
        ('"rating": 3.56', '"rating": true', "rating is a number"),
        ('"provisional": true', '"provisional": 1', "provisional is a boolean"),
        ('"player": "P-7K3M-QX9H"', '"player": null', "player is a string"),
        ('"match": null', '"match": 7', "match is a string"),
        ('"created_at": "2026-01-15T18:00:00Z"', '"created_at": 1768500000', "created_at is a"),
        ('"version": 2', '"version": 1, "version": 2', "version is there twice"),
        ('"rating": 3.56', '"rating": 1, "rating": 3.56', "rating is there twice"),
    ],
)
def test_an_event_with_a_wrong_type_or_a_repeated_key_fails(
    tmp_path: Path, flow_document: dict[str, Any], old: str, new: str, problem: str
) -> None:
    assert old in RATING_EVENT
    body = ALL.replace(delivery(), delivery(RATING_EVENT.replace(old, new)))
    found = problems_of(make(tmp_path, body), flow_document, RATING_PAGE)
    assert any(problem in p for p in found), found


@pytest.mark.parametrize(
    ("page", "problem"),
    [
        (None, "needs the backend's webhook documentation"),
        (WEBHOOKS_PAGE.replace("{webhook-timestamp}.", ""), "no longer states the signed text"),
        ("`{webhook-id}.{webhook-timestamp}.{body}`", "no example of rating.updated"),
    ],
)
def test_a_delivery_needs_the_backends_page(
    tmp_path: Path, flow_document: dict[str, Any], page: str | None, problem: str
) -> None:
    found = problems_of(make(tmp_path, ALL), flow_document, page)
    assert any(problem in p for p in found), found


@pytest.mark.parametrize("words", ["`made-up-secret-for-this-example!`", "`whsec_`", "base64"])
def test_a_delivery_needs_its_key_in_the_text(
    tmp_path: Path, flow_document: dict[str, Any], words: str
) -> None:
    folder = make(tmp_path, ALL)
    path = folder / "SKILL.md"
    assert words in FRONT
    path.write_text(path.read_text().replace(words, "x"))
    found = problems_of(folder, flow_document)
    assert any("say that the example's key is the text" in p for p in found), found


@pytest.mark.parametrize(
    ("block", "problem"),
    [
        (AUTHORIZE, "the authorize request at most once"),
        (EXCHANGE, "the authorization_code request at most once"),
        (REFRESH, "the refresh_token request at most once"),
        (CLIENT, "the token request once, not 2 times"),
    ],
)
def test_a_flow_shown_twice_fails(
    tmp_path: Path, flow_document: dict[str, Any], block: str, problem: str
) -> None:
    found = problems_of(make(tmp_path, ALL + block), flow_document)
    assert any(problem in p for p in found), found


@pytest.mark.parametrize(
    ("body", "problem"),
    [
        (CLIENT + EXCHANGE, "show the authorize request"),
        (CLIENT + REFRESH, "show the authorize request"),
        (CLIENT + AUTHORIZE, "show the authorization_code request"),
        (CLIENT + ME, "the authorize request does not ask for profile:read"),
        (LINKING, "the token request once, not 0 times"),
        (CLIENT + delivery(), "no operation POST /open/webhook"),
        (CLIENT + BACK, "no operation GET /open/callback"),
    ],
)
def test_half_a_flow_fails(
    tmp_path: Path, flow_document: dict[str, Any], body: str, problem: str
) -> None:
    found = problems_of(make(tmp_path, body), flow_document)
    assert any(problem in p for p in found), found


@pytest.mark.parametrize("request_block", [AUTHORIZE, BACK])
def test_a_browser_request_shows_no_answer(
    tmp_path: Path, flow_document: dict[str, Any], request_block: str
) -> None:
    body = ALL.replace(request_block, request_block + "\n```http\nHTTP/1.1 302 Found\n```\n")
    found = problems_of(make(tmp_path, body), flow_document)
    assert any("show no answer" in p for p in found), found


def test_a_partner_path_never_hides_an_operation(
    tmp_path: Path, flow_document: dict[str, Any]
) -> None:
    """A webhook URL with an operation's path does not move that operation out of the check."""
    register = REGISTER.replace("/open/webhook", "/api/v1/rating-cards")
    cards = CARDS.replace("Bearer <access token>", "Bearer abc")
    found = problems_of(make(tmp_path, CLIENT + register + cards), flow_document)
    assert any("needs the partner token" in p for p in found), found


def test_a_whole_signing_secret_fails(tmp_path: Path) -> None:
    secret = "whsec_" + base64.b64encode(b"x" * 32).decode()
    folder = make(tmp_path, CLIENT + f"\nThe secret is `{secret}`.\n")
    found = skill.check_structure(folder, "v9.9.9")
    assert any("never write a whole signing secret" in p for p in found), found


def test_the_sandbox_name_of_your_machine_may_use_http(tmp_path: Path) -> None:
    text = "\nRegister `http://host.docker.internal:<port>/open`.\n"
    assert skill.check_structure(make(tmp_path, CLIENT + text), "v9.9.9") == []
    wrong = make(tmp_path / "b", CLIENT + "\nRegister `http://host.docker.internal.example/x`.\n")
    assert any("link with https" in p for p in skill.check_structure(wrong, "v9.9.9"))


# The account codes.


def test_the_two_account_codes_may_be_named(tmp_path: Path, flow_document: dict[str, Any]) -> None:
    text = "\nA 403 `mfa_required`, then a 403 `agreements_required`.\n"
    folder = make(tmp_path, CLIENT + text)
    assert skill.check_error_mentions(folder, ERROR_CODES) == []
    assert skill.check_account_codes(folder, flow_document) == []


@pytest.mark.parametrize(
    "text", ["403 `reauthentication_required`", "401 `mfa_required`", "409 `agreements_required`"]
)
def test_no_other_account_code_may_be_named(tmp_path: Path, text: str) -> None:
    folder = make(tmp_path, CLIENT + f"\nA {text}.\n")
    found = skill.check_error_mentions(folder, ERROR_CODES)
    assert any("not on the error codes page" in p for p in found), found


@pytest.mark.parametrize("change", ["description", "security"])
def test_an_account_code_no_session_operation_answers_fails(
    tmp_path: Path, flow_document: dict[str, Any], change: str
) -> None:
    document = copy.deepcopy(flow_document)
    operation = document["paths"]["/api/v1/accounts/me/agreements"]["get"]
    if change == "description":
        operation["responses"]["403"]["description"] = "Code `mfa_required`: x."
    else:
        operation["security"] = [{"PartnerAuth": ["ratings:read"]}]
    folder = make(tmp_path, CLIENT + "\nA 403 `agreements_required`.\n")
    found = skill.check_account_codes(folder, document)
    assert any("agreements_required" in p for p in found), found


# The same closed forms, in a copy of the match submission skill.


@pytest.fixture
def match_copy(tmp_path: Path) -> Path:
    folder = tmp_path / "skills" / SKILL.name
    shutil.copytree(SKILL, folder)
    return folder


PLAYER_MATCHES = """
```http
GET /api/v1/partner/matches/M-4F7K-9QX2-HB3D HTTP/1.1
Authorization: Bearer <player access token>
```
"""


@pytest.mark.parametrize(
    ("block", "problem"),
    [
        (EXCHANGE, "show the authorize request"),
        (PLAYER_MATCHES, "the authorize request does not ask for matches:read"),
        (AUTHORIZE.replace("S256 HTTP", "plain HTTP") + EXCHANGE, "code_challenge_method is S256"),
        (AUTHORIZE.replace("profile%3Aread", "matches%3Aread"), "a player's token never holds"),
        (AUTHORIZE + EXCHANGE + PLAYER_MATCHES, "does not ask for matches:read"),
        ("\n```html\n<b>4.0</b>\n```\n", "an html block shows only"),
        (CARDS[CARDS.index("```html") :].replace("<card value>", "<access token>"), "an html"),
    ],
)
def test_the_match_skill_gets_the_same_closed_forms(
    match_copy: Path, block: str, problem: str
) -> None:
    document: dict[str, Any] = {
        "paths": {
            "/api/v1/partner/matches/{code}": {
                "get": {
                    "security": [{"PartnerAuth": ["matches:read"]}],
                    "responses": {"200": {"description": "OK"}},
                }
            }
        }
    }

    def found() -> set[str]:
        return {
            # Without the line, which the added block does not move.
            re.sub(r":\d+:", ":", p)
            for p in skill.check_structure(match_copy, "v0.3.0")
            + skill.check_requests(match_copy, document)
        }

    before = found()
    path = match_copy / "SKILL.md"
    path.write_text(path.read_text() + block)
    assert any(problem in p for p in found() - before), found() - before


# Which reference files a skill needs.


def skill_problems_of(monkeypatch: pytest.MonkeyPatch, folder: Path) -> list[str]:
    monkeypatch.setattr(main, "SKILLS", folder.parent)
    return main.skill_problems(config.load(ROOT / "collection.toml"), None)


def test_a_skill_that_sends_no_match_needs_no_field_mapping(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = skill_problems_of(monkeypatch, make(tmp_path, ALL))
    assert not any("field-mapping" in p for p in found), found


def test_a_skill_that_sends_only_batches_needs_the_field_mapping(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bulk = '\n```http\nPOST /api/v1/partner/matches/bulk HTTP/1.1\n\n{"matches": []}\n```\n'
    found = skill_problems_of(monkeypatch, make(tmp_path, CLIENT + bulk))
    assert "demo-skill/references/field-mapping.md is missing" in found


def test_every_skill_needs_its_error_codes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    folder = make(tmp_path, ALL)
    (folder / "references" / "error-codes.md").unlink()
    assert "demo-skill/references/error-codes.md is missing" in skill_problems_of(
        monkeypatch, folder
    )


def test_the_pin_names_the_webhook_page() -> None:
    pin = config.load(ROOT / "collection.toml")
    assert pin.webhooks_url.endswith(f"/{pin.commit}/docs/partners/webhooks.md")


def test_the_example_key_has_the_length_of_a_real_one() -> None:
    assert len(skill_flows.EXAMPLE_KEY) == 32

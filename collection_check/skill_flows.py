# SPDX-License-Identifier: Apache-2.0
"""Check the blocks a skill shows that are not in the OpenAPI document.

The OAuth endpoints, the redirect back to the partner, a webhook delivery,
and the rating card's tag each have one closed form here. A block that
differs from its form is a problem, so nothing is shown that nothing checks.
collection_check.skill reads the blocks and calls these.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from urllib.parse import SplitResult, parse_qsl, quote, unquote, urlsplit

if TYPE_CHECKING:
    from collection_check.skill import Block, Message

BASIC = "Basic <base64 of client_id:client_secret>"
FORM = "application/x-www-form-urlencoded"
JSON_TYPE = "application/json"
ACCESS_TOKEN = "<access token>"
PLAYER_TOKEN = "<player access token>"
REFRESH_TOKEN = "<refresh token>"

AUTHORIZE_PATH = "/oauth/authorize/"
# The player's browser goes to the OPEN app's host, which is also the issuer.
APP_HOST = "app.openpb.org"
ISSUER = f"https://{APP_HOST}"
# What a player's token may hold.
PLAYER_SCOPES = {"profile:read", "ratings:read", "eligibility:read"}
AUTHORIZE_FIELDS = {
    "response_type": "code",
    "client_id": "<client_id>",
    "redirect_uri": None,
    "scope": None,
    "state": None,
    "code_challenge": None,
    "code_challenge_method": "S256",
}
# Each grant's form fields, with the only value each may have, or None.
GRANTS: dict[str, dict[str, str | None]] = {
    "client_credentials": {"scope": None},
    "authorization_code": {"code": "<code>", "redirect_uri": None, "code_verifier": None},
    "refresh_token": {"refresh_token": REFRESH_TOKEN},
}
CODE_VERIFIER = re.compile(r"[A-Za-z0-9._~-]{43,128}")

# The key of the one signed example, 32 made-up bytes. Its `whsec_` form is
# never written down: secret scanners take it for a real secret.
EXAMPLE_KEY = b"made-up-secret-for-this-example!"
WHOLE_SECRET = re.compile(r"whsec_[A-Za-z0-9+/=]{8,}")
SIGNED_FORM = "{webhook-id}.{webhook-timestamp}.{body}"
DELIVERY_HEADERS = ("webhook-id", "webhook-timestamp", "webhook-signature")
# The data fields the backend's page says can be null, for the one event with
# such fields that the page has an example of. It has none of match.updated.
NULLABLE = {
    "rating.updated": {
        "old_rating",
        "old_reliability",
        "rating",
        "reliability",
        "reliability_level",
        "provisional",
        "established",
        "match",
    }
}
JSON_FENCE = re.compile(r"^```json\n(.*?)^```", re.MULTILINE | re.DOTALL)

CARD_SCRIPT = '<script src="https://api.openpb.org/embed/v2/card.js" async></script>'
CARD_TAG = re.compile(
    r'<open-rating-card card="<card value>"(?: theme="(?:auto|light|dark)")?'
    r'(?: size="(?:compact|full)")?></open-rating-card>'
)


@dataclass(frozen=True)
class Shown:
    """What the skill's blocks show that its other blocks must agree with."""

    client_scopes: frozenset[str]
    authorize: dict[str, str]
    exchange: dict[str, str]
    webhooks: dict[str, str]
    """The path of each webhook URL the skill registers, with its host."""

    @property
    def player_scopes(self) -> frozenset[str]:
        return frozenset(self.authorize.get("scope", "").split())

    @property
    def redirect(self) -> tuple[str, str]:
        """The path and host of the redirect URI."""
        parts = _split(self.authorize.get("redirect_uri", ""))
        return parts.path, parts.netloc


def _split(url: str) -> SplitResult:
    """The parts of a URL, all empty when it is malformed."""
    try:
        return urlsplit(url)
    except ValueError:
        return SplitResult("", "", "", "", "")


def form(item: Message) -> dict[str, str]:
    return dict(parse_qsl(item.body or "", keep_blank_values=True))


def _query(query: str) -> list[tuple[str, str]]:
    pairs = [part.partition("=") for part in query.split("&")]
    return [(key, unquote(value)) for key, _, value in pairs]


def shown(requests: list[tuple[str, str, str, Message]], token_path: str) -> Shown:
    """Read the requests, each as (method, path, query, message)."""
    client: frozenset[str] = frozenset()
    authorize: dict[str, str] = {}
    exchange: dict[str, str] = {}
    webhooks: dict[str, str] = {}
    for method, path, query, item in requests:
        fields = form(item) if path == token_path else {}
        if fields.get("grant_type") == "client_credentials":
            client = client or frozenset(fields.get("scope", "").split())
        elif fields.get("grant_type") == "authorization_code":
            exchange = exchange or fields
        elif path == AUTHORIZE_PATH:
            authorize = authorize or dict(_query(query))
        elif (method, path) == ("POST", "/api/v1/partner/webhooks"):
            try:
                url = urlsplit(json.loads(item.body or "")["url"])
            except (ValueError, KeyError, TypeError, AttributeError):
                continue  # The schema check reports the body.
            webhooks[url.path] = url.netloc
    return Shown(client, authorize, exchange, webhooks)


def _fixed(fields: dict[str, str], want: dict[str, str | None]) -> list[str]:
    return [
        f"{name} is {value}"
        for name, value in want.items()
        if value is not None and name in fields and fields[name] != value
    ]


def _check_client_form(item: Message, method: str, query: str, name: str) -> list[str]:
    """What the token and the revoke request share."""
    problems = []
    if method != "POST":
        problems.append(f"the {name} request is a POST")
    if query:
        problems.append(f"the {name} request takes no query string")
    if item.headers.get("authorization") != BASIC:
        problems.append(f"the {name} request authenticates with Authorization: {BASIC}")
    if item.headers.get("content-type") != FORM:
        problems.append(f"the {name} request sends Content-Type: {FORM}")
    try:
        pairs = parse_qsl(item.body or "", keep_blank_values=True, strict_parsing=True)
    except ValueError:
        return [*problems, f"the {name} request's body is not a form"]
    if len(dict(pairs)) != len(pairs):
        problems.append(f"the {name} request sends each field once")
    return problems


def check_token_request(
    item: Message, method: str, query: str, all_shown: Shown, known_scopes: set[str]
) -> list[str]:
    problems = _check_client_form(item, method, query, "token")
    fields = form(item)
    grant = fields.get("grant_type", "")
    if grant not in GRANTS:
        return [*problems, f"the token request uses grant_type {', '.join(GRANTS)}"]
    want = GRANTS[grant]
    if set(fields) != {"grant_type", *want}:
        problems.append(f"the token request sends grant_type and {', '.join(want)}, each once")
    problems += _fixed(fields, want)
    if grant == "client_credentials":
        scopes = fields.get("scope", "").split()
        if not scopes or len(set(scopes)) != len(scopes):
            problems.append("the token request names each scope it needs, once")
        for scope in sorted(set(scopes) - known_scopes):
            problems.append(f"the token request asks for {scope}, which no partner operation uses")
        return problems
    if not all_shown.authorize:
        problems.append("show the authorize request, which this request belongs to")
    elif grant == "authorization_code":
        if CODE_VERIFIER.fullmatch(fields.get("code_verifier", "")) is None:
            problems.append(
                "a code_verifier is 43 to 128 letters, digits, dots, hyphens, underscores,"
                " and tildes"
            )
        if fields.get("redirect_uri") != all_shown.authorize.get("redirect_uri"):
            problems.append("send the redirect_uri of the authorize request")
    return problems


def check_player_token(body: dict[str, Any], all_shown: Shown) -> list[str]:
    """A player's token answer, beyond what every token answer holds."""
    problems = []
    if body["refresh_token"] != REFRESH_TOKEN:
        problems.append(f"the refresh token must be the placeholder {REFRESH_TOKEN}")
    if body["scope"] != all_shown.authorize.get("scope"):
        problems.append("the answer's scope must be the scopes the authorize request named")
    return problems


def check_revoke_request(item: Message, method: str, query: str) -> list[str]:
    problems = _check_client_form(item, method, query, "revoke")
    fields = form(item)
    hints = {
        REFRESH_TOKEN: "refresh_token",
        PLAYER_TOKEN: "access_token",
        ACCESS_TOKEN: "access_token",
    }
    hint = hints.get(fields.get("token", ""))
    if hint is None or not set(fields) <= {"token", "token_type_hint"}:
        problems.append(
            f"the revoke request sends token, one of {', '.join(hints)},"
            " and may send token_type_hint"
        )
    elif fields.get("token_type_hint", hint) != hint:
        problems.append(f"the token_type_hint is {hint} for this token")
    return problems


def check_revoke_answer(item: Message, status: str) -> list[str]:
    if status != "200" or item.body is not None:
        return ["the revoke request answers 200 with no body"]
    return []


def _check_target(query: str, want: dict[str, str | None], name: str) -> list[str]:
    """A query string with exactly these parameters, each percent-encoded one way."""
    problems = []
    pairs = _query(query)
    if len(pairs) != len(want) or {key for key, _ in pairs} != set(want):
        problems.append(f"{name} has {', '.join(want)}, each once")
    canonical = "&".join(f"{key}={quote(value, safe='<>')}" for key, value in pairs)
    if query != canonical:
        problems.append(f"percent-encode each value of {name}, a space as %20")
    return problems + _fixed(dict(pairs), want)


def check_authorize(item: Message, method: str, query: str, all_shown: Shown) -> list[str]:
    name = "the authorize request"
    problems = [] if method == "GET" else [f"{name} is a GET"]
    if item.headers.get("host") != APP_HOST:
        problems.append(f"{name} goes to the OPEN app, Host: {APP_HOST}")
    if item.body is not None:
        problems.append(f"{name} has no body")
    problems += _check_target(query, AUTHORIZE_FIELDS, name)
    fields = dict(_query(query))
    redirect = _split(fields.get("redirect_uri", ""))
    if redirect.scheme != "https" or not redirect.netloc or not redirect.path.strip("/"):
        problems.append("the redirect_uri is an https URL with a path")
    if redirect.query or redirect.fragment:
        problems.append("the redirect_uri has no query and no fragment here")
    scopes = fields.get("scope", "").split(" ")
    if len(set(scopes)) != len(scopes):
        problems.append(f"{name} names each scope once")
    for scope in sorted(set(scopes) - PLAYER_SCOPES):
        problems.append(f"{name} asks for {scope!r}, which a player's token never holds")
    if not fields.get("state"):
        problems.append(f"{name} sends a state")
    if not all_shown.exchange:
        problems.append("show the authorization_code request, which checks the code_challenge")
        return problems
    verifier = all_shown.exchange.get("code_verifier", "")
    digest = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    if fields.get("code_challenge") != challenge:
        problems.append("the code_challenge is not the S256 of the exchange's code_verifier")
    return problems


def check_redirect_back(item: Message, query: str, all_shown: Shown) -> list[str]:
    host = all_shown.redirect[1]
    problems = _check_target(
        query, {"code": "<code>", "state": None, "iss": ISSUER}, "the redirect back"
    )
    if item.headers.get("host") != host:
        problems.append(f"the redirect back goes to your server, Host: {host}")
    if item.body is not None:
        problems.append("the redirect back has no body")
    if dict(_query(query)).get("state") != all_shown.authorize.get("state"):
        problems.append("the state is not the state the authorize request sent")
    return problems


def _event_examples(page: str) -> dict[str, dict[str, Any]]:
    """The example event of each type on the backend's webhook page."""
    found: dict[str, dict[str, Any]] = {}
    for text in JSON_FENCE.findall(page):
        try:
            event = json.loads(text)
        except ValueError:
            continue
        if isinstance(event, dict) and isinstance(event.get("data"), dict):
            found[str(event.get("type"))] = event
    return found


def _json_type(value: object) -> str:
    match value:
        case bool():
            return "boolean"
        case int() | float():
            return "number"
        case str() | None:
            # The one null in an example is `match`, which holds an OPEN Code.
            return "string"
        case list():
            return "array"
        case _:
            return "object"


def _check_types(values: dict[str, Any], example: dict[str, Any], nullable: set[str]) -> list[str]:
    problems = []
    for name in example.keys() & values.keys():
        want = _json_type(example[name])
        value = values[name]
        fits = name in nullable if value is None else _json_type(value) == want
        if not fits:
            problems.append(f"{name} is a {want}")
    return sorted(problems)


def _once(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """A JSON object, refused when a key repeats."""
    names = [name for name, _ in pairs]
    for name in names:
        if names.count(name) > 1:
            raise ValueError(f"{name} is there twice")
    return dict(pairs)


def _check_event(event: dict[str, Any], page: str) -> list[str]:
    kind = event.get("type")
    example = _event_examples(page).get(str(kind))
    if example is None:
        return [f"the backend's webhook documentation has no example of {kind}"]
    problems = []
    if set(event) != set(example):
        problems.append(f"an event has exactly {', '.join(example)}")
    if event.get("version") != example["version"]:
        problems.append(f"the event's version is {example['version']}")
    problems += _check_types(event, example, set())
    data = event.get("data")
    if not isinstance(data, dict) or set(data) != set(example["data"]):
        problems.append(f"the event's data has exactly {', '.join(example['data'])}")
    if isinstance(data, dict):
        problems += _check_types(data, example["data"], NULLABLE.get(str(kind), set()))
    return problems


def check_delivery(item: Message, host: str, page: str | None) -> list[str]:
    """A signed event OPEN sends to the partner's server."""
    if page is None:
        return ["a webhook delivery needs the backend's webhook documentation to check it"]
    problems = []
    if SIGNED_FORM not in page:
        problems.append(f"the webhook documentation no longer states the signed text {SIGNED_FORM}")
    if item.headers.get("host") != host:
        problems.append(f"the delivery goes to your server, Host: {host}")
    if item.headers.get("content-type") != JSON_TYPE:
        problems.append(f"the delivery has Content-Type: {JSON_TYPE}")
    missing = [name for name in DELIVERY_HEADERS if name not in item.headers]
    if missing:
        return [*problems, f"the delivery needs the headers {', '.join(missing)}"]
    event_id, timestamp, signature = (item.headers[name] for name in DELIVERY_HEADERS)
    if re.fullmatch(r"[0-9]+", timestamp) is None:
        problems.append("webhook-timestamp is in whole seconds")
    body = item.body or ""
    if "\n" in body or not item.block.text.endswith(f"\n{body}"):
        problems.append("show the signed body on one line, with no space around it")
    signed = f"{event_id}.{timestamp}.{body}".encode()
    digest = hmac.new(EXAMPLE_KEY, signed, hashlib.sha256).digest()
    if signature != "v1," + base64.b64encode(digest).decode():
        problems.append("the signature is not the one the example's key makes")
    try:
        event = json.loads(body, object_pairs_hook=_once)
    except ValueError as error:
        return [*problems, f"the body is not JSON the check takes: {error}"]
    if not isinstance(event, dict):
        return [*problems, "an event is a JSON object"]
    if event.get("id") != event_id:
        problems.append("webhook-id is the body's id")
    return problems + _check_event(event, page)


def check_example_key(text: str) -> list[str]:
    """The text a reader needs to make the example's signature again."""
    key = f"`{EXAMPLE_KEY.decode()}`"
    if key in text and "`whsec_`" in text and "base64" in text:
        return []
    return [f"say that the example's key is the text {key}, and its secret `whsec_` and its base64"]


def check_delivery_answer(item: Message, status: str) -> list[str]:
    if not status.startswith("2") or item.body is not None:
        return ["your server answers a delivery with a 2xx with no body"]
    return []


def check_no_answer(item: Message, status: str) -> list[str]:
    return [f"show no answer to a browser's request (got {status})"]


def check_card(block: Block) -> list[str]:
    """An html block: the card script once, then one tag for each player."""
    script, *tags = block.text.split("\n")
    if script == CARD_SCRIPT and tags and all(CARD_TAG.fullmatch(tag) for tag in tags):
        return []
    return [
        f"an html block shows only {CARD_SCRIPT} and then"
        ' <open-rating-card card="<card value>"></open-rating-card> lines,'
        " with an optional theme and size"
    ]

# SPDX-License-Identifier: Apache-2.0
"""Check every request in the collection against an OpenAPI document.

Each request must name an operation the document has (path and method),
send only the query parameters it declares, send a JSON body its request
schema accepts, use the partner bearer token where it asks for one, and
assert a status code it lists. The two OAuth endpoints are not in the
document (they come from the OAuth server, not the API), so they are
checked against a fixed shape instead.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl

from jsonschema import Draft202012Validator

from collection_check.bru import VARIABLE, Request

BASE = "{{base_url}}"
TOKEN_PATH = "/oauth/token/"
REVOKE_PATH = "/oauth/revoke_token/"
OAUTH_PATHS = (TOKEN_PATH, REVOKE_PATH)
# What the OAuth endpoints answer (RFC 6749 section 5, RFC 7009 section 2.2).
OAUTH_STATUSES = {"200", "400", "401", "429"}
CLIENT_AUTH = {"username": "{{client_id}}", "password": "{{client_secret}}"}
BEARER = "{{access_token}}"
PROTECTED = {"access_token"}
DOT_SEGMENT = re.compile(r"(^|/)(\.|%2e){1,2}(/|$)", re.IGNORECASE)
FILENAME = re.compile(r"(\d{2})-[a-z0-9-]+\.bru")
STATUS = re.compile(r"eq (\d{3})")

# Values that stand in for the collection's variables when a JSON body is
# checked against its schema. They are made up, in the form the sandbox
# prints them.
SAMPLES = {
    "event": "E-7K3M-QX9H",
    "organizer": "G-7K3M-QX9H",
    "player": "P-7K3M-QX9H",
    "played_on": "2026-01-01",
    "run_id": "mxe1cck1",
}


def environment_names(path: Path) -> set[str]:
    """The variable names an environment .bru file defines."""
    names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("  ") and ": " in line:
            names.add(line.strip().split(": ", 1)[0])
    return names


def _segments_match(template: str, actual: str) -> bool:
    if not actual.startswith("/"):
        return False
    if DOT_SEGMENT.search(actual):
        return False
    want = template.split("/")
    got = actual.split("/")
    if len(want) != len(got):
        return False
    for w, g in zip(want, got, strict=True):
        if w.startswith("{") and w.endswith("}"):
            if not g:
                return False
        elif w != g:
            return False
    return True


def operation(document: dict[str, Any], method: str, path: str) -> dict[str, Any] | None:
    """The document's operation for this method and concrete path, if any."""
    found = [t for t in document.get("paths", {}) if _segments_match(t, path)]
    literal = [t for t in found if t == path]
    templates = literal or found
    if len(templates) != 1:
        return None
    return document["paths"][templates[0]].get(method.lower())


def _split(url: str) -> tuple[str, list[tuple[str, str]]]:
    path, _, query = url.removeprefix(BASE).partition("?")
    return path, parse_qsl(query, keep_blank_values=True)


def _statuses(request: Request) -> list[str]:
    return [
        match.group(1)
        for key, value in request.asserts
        if key == "res.status" and (match := STATUS.fullmatch(value))
    ]


def _token_scopes(requests: Iterable[Request]) -> set[str]:
    for request in requests:
        if _split(request.url)[0] == TOKEN_PATH:
            return set(dict(request.form).get("scope", "").split())
    return set()


def _check_oauth(request: Request, path: str) -> list[str]:
    problems = []
    if request.method != "POST" or request.body_kind != "formUrlEncoded":
        problems.append(f"{path} takes a POST with a form body")
    if request.query:
        problems.append(f"{path} takes no query string")
    if request.auth != "basic" or dict(request.auth_values) != CLIENT_AUTH:
        problems.append(
            f"{path} authenticates with HTTP Basic, {{{{client_id}}}}:{{{{client_secret}}}}"
        )
    form = dict(request.form)
    if len(form) != len(request.form):
        problems.append(f"{path} sends each form field once")
    if path == TOKEN_PATH:
        if set(form) != {"grant_type", "scope"}:
            problems.append("the token request sends only grant_type and scope")
        if form.get("grant_type") != "client_credentials":
            problems.append("the token request must use grant_type client_credentials")
        if not form.get("scope"):
            problems.append("the token request must name its scopes")
    elif form != {"token": BEARER}:
        problems.append(f"the revoke request sends only token: {BEARER}")
    for status in _statuses(request):
        if status not in OAUTH_STATUSES:
            problems.append(f"asserts status {status}, which {path} does not answer")
    return problems


def _substitute(text: str) -> str:
    def sample(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in SAMPLES:
            raise KeyError(name)
        return SAMPLES[name]

    return VARIABLE.sub(sample, text)


def _validator(schema: dict[str, Any], document: dict[str, Any]) -> Draft202012Validator:
    root = {**schema, "components": document.get("components", {})}
    return Draft202012Validator(root, format_checker=Draft202012Validator.FORMAT_CHECKER)


def _resolve(schema: dict[str, Any], document: dict[str, Any]) -> dict[str, Any]:
    ref = schema.get("$ref", "")
    if ref.startswith("#/components/schemas/"):
        return document["components"]["schemas"][ref.rsplit("/", 1)[1]]
    return schema


def _types(schema: dict[str, Any], document: dict[str, Any]) -> set[str]:
    """Every JSON type a schema allows, through $ref and anyOf or oneOf."""
    schema = _resolve(schema, document)
    found = {schema["type"]} if isinstance(schema.get("type"), str) else set()
    for option in schema.get("anyOf", []) + schema.get("oneOf", []):
        found |= _types(option, document)
    return found


def _item_schema(schema: dict[str, Any], document: dict[str, Any]) -> dict[str, Any]:
    schema = _resolve(schema, document)
    if schema.get("type") == "array":
        return schema.get("items", {})
    for option in schema.get("anyOf", []) + schema.get("oneOf", []):
        if "array" in _types(option, document):
            return _item_schema(option, document)
    return {}


def _coerce(value: str, schema: dict[str, Any], document: dict[str, Any]) -> object:
    """A query string value as the JSON value the parameter's schema reads."""
    types = _types(schema, document)
    if "integer" in types and re.fullmatch(r"-?\d+", value):
        return int(value)
    if "number" in types and re.fullmatch(r"-?\d+(\.\d+)?", value):
        return float(value)
    if "boolean" in types and value in ("true", "false"):
        return value == "true"
    return value


def _check_query(request: Request, op: dict[str, Any], document: dict[str, Any]) -> list[str]:
    problems = []
    declared = {p["name"]: p for p in op.get("parameters", []) if p.get("in") == "query"}
    sent: dict[str, list[str]] = {}
    for key, value in request.query:
        sent.setdefault(key, []).append(value)
    for key in sorted(set(sent) - set(declared)):
        problems.append(f"query parameter {key!r} is not in the operation")
    for name, parameter in declared.items():
        if name not in sent:
            if parameter.get("required"):
                problems.append(f"query parameter {name!r} is required")
            continue
        schema = parameter.get("schema", {})
        try:
            values = [_substitute(v) for v in sent[name]]
        except KeyError as error:
            problems.append(
                f"query parameter {name!r} uses {{{{{error.args[0]}}}}},"
                " which has no sample value in the check"
            )
            continue
        if "array" in _types(schema, document):
            item = _item_schema(schema, document)
            instance: object = [_coerce(v, item, document) for v in values]
        elif len(values) > 1:
            problems.append(f"query parameter {name!r} is sent more than once")
            continue
        else:
            instance = _coerce(values[0], schema, document)
        for error in _validator(schema, document).iter_errors(instance):
            problems.append(f"query parameter {name!r} does not match its schema: {error.message}")
    return problems


def _check_body(request: Request, op: dict[str, Any], document: dict[str, Any]) -> list[str]:
    body = op.get("requestBody")
    if request.json_body is None:
        if body is not None and body.get("required"):
            return ["the operation needs a request body"]
        return []
    schema = (body or {}).get("content", {}).get("application/json", {}).get("schema")
    if schema is None:
        return ["the operation takes no JSON body"]
    try:
        value = json.loads(_substitute(request.json_body))
    except KeyError as error:
        return [f"the body uses {{{{{error.args[0]}}}}}, which has no sample value in the check"]
    except ValueError as error:
        return [f"the body is not JSON: {error}"]
    validator = _validator(schema, document)
    return [
        f"the body does not match the schema at {'/'.join(map(str, e.absolute_path)) or '(root)'}:"
        f" {e.message}"
        for e in sorted(validator.iter_errors(value), key=lambda e: list(e.absolute_path))
    ]


def _check_api(
    request: Request, path: str, op: dict[str, Any], document: dict[str, Any], scopes: set[str]
) -> list[str]:
    problems = _check_query(request, op, document)
    # Each entry of security is one way to authorize; any one is enough.
    options = [set(r["PartnerAuth"]) for r in op.get("security", []) if "PartnerAuth" in r]
    if options:
        if request.auth != "bearer" or dict(request.auth_values) != {"token": BEARER}:
            problems.append(f"the operation needs the partner token, auth: bearer {BEARER}")
        if not any(option <= scopes for option in options):
            missing = min((option - scopes for option in options), key=len)
            problems.append(f"the token request does not ask for {', '.join(sorted(missing))}")
    else:
        problems.append("the operation is not a partner operation (no PartnerAuth)")
    problems += _check_body(request, op, document)
    responses = set(op.get("responses", {}))
    for status in _statuses(request):
        if status not in responses:
            problems.append(f"asserts status {status}, which the operation does not list")
    return problems


def check(requests: list[Request], document: dict[str, Any], environment: set[str]) -> list[str]:
    """Every problem found, one line each, naming the file. Empty when all match."""
    problems: list[str] = []
    seqs = [r.seq for r in requests]
    if seqs != list(range(1, len(requests) + 1)):
        problems.append(f"the seq values must run 1 to {len(requests)} with no gap: {seqs}")
    scopes = _token_scopes(requests)
    tokens = [r for r in requests if _split(r.url)[0] == TOKEN_PATH]
    if not requests or tokens[:1] != requests[:1] or len(tokens) != 1:
        problems.append("the first request, and only it, must get the access token")
    known = set(environment)
    for request in requests:
        name = request.path.name
        own: list[str] = []
        match = FILENAME.fullmatch(name)
        if match is None or int(match.group(1)) != request.seq:
            own.append("the file name must start with its two-digit seq and use kebab case")
        if not request.url.startswith(BASE + "/"):
            own.append(f"the URL must start with {BASE}/")
        path, url_query = _split(request.url)
        if url_query != list(request.query):
            own.append("the URL's query string and the params:query block disagree")
        if not _statuses(request):
            own.append("assert res.status")
        for variable in sorted((request.sets_before | request.sets) & PROTECTED):
            if not (variable == "access_token" and path == TOKEN_PATH):
                own.append(f"a script must not set {{{{{variable}}}}}")
        for variable in sorted((request.sets_before | request.sets) & environment):
            own.append(f"a script must not set the environment value {{{{{variable}}}}}")
        known |= request.sets_before
        for variable in sorted(request.uses - known):
            own.append(f"uses {{{{{variable}}}}} before any environment or request sets it")
        if path in OAUTH_PATHS:
            own += _check_oauth(request, path)
        else:
            op = operation(document, request.method, path)
            if op is None:
                own.append(f"no operation {request.method} {path} in the OpenAPI document")
            else:
                own += _check_api(request, path, op, document, scopes)
        known |= request.sets
        problems += [f"{name}: {problem}" for problem in own]
    return problems

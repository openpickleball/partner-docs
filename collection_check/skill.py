# SPDX-License-Identifier: Apache-2.0
"""Check the agent skill in skills/ against the API it teaches.

The skill is a folder in the Agent Skills format: SKILL.md, with YAML
front matter, and reference files it links. Every code block in it is an
`http` block: a request (`POST /path HTTP/1.1`, headers, a blank line, and
a body) or the answer to the request before it (`HTTP/1.1 200 OK`, headers,
a blank line, and a body). The check reads each one, so every request and
payload in the skill is checked.

`structure` and `error_codes` need no network. `requests` and
`field_mapping` check against a release's verified OpenAPI document:

- Each request names a partner operation the document has, sends only the
  query parameters it declares and a JSON body its schema accepts, uses
  the partner bearer token, and needs only scopes the token request asks
  for. The token request has the fixed shape of /oauth/token/, which is
  not in the document.
- Each answer has a status the operation lists, and a JSON body that its
  response schema accepts.
- Every `METHOD /api/v1/...` the skill names in its text is an operation
  in the document.
- The field mapping table names only fields of the match schema, says
  which are required as the schema does, and leaves none out.
- The error code table names only codes the error codes page lists in the
  same place, with the same answer to "Retry?".
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlsplit

import yaml
from jsonschema import Draft202012Validator

from collection_check import openapi
from collection_check.bru import Request

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"\d+\.\d+\.\d+")
FENCE = re.compile(r"^([ \t>]*)(`{3,}|~{3,})(.*)$")
MENTION = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE) `?(/api/v1/[A-Za-z0-9_{}/.-]*[A-Za-z0-9_}/])")
API_PATH = re.compile(r"/api/v1/[A-Za-z0-9_{}/.-]*[A-Za-z0-9_}]")
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?", re.MULTILINE)
AUTOLINK = re.compile(r"<([A-Za-z][A-Za-z0-9+.-]*:[^>\s]+)>")
PLAIN_HTTP = re.compile(r"http://(?!localhost[:/])")
# Lines outside an http block that would show a request, an answer, or a
# payload the check cannot read.
UNCHECKED = re.compile(
    r"^[ \t>]*(?:(?:GET|POST|PUT|PATCH|DELETE) /\S* HTTP/|HTTP/\d|\{\"|\[\{)|<pre|<code",
    re.IGNORECASE,
)
STATUS_CODE = re.compile(r"\b([45]\d\d) `([a-z_]+)`")
# Other ways the text names an error code, checked against every place.
ANY_CODE = re.compile(r"\b(?:(?:with|as) code|fails (?:as|with)) `([a-z_]+)`")
METHOD = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE)\b")
INLINE_CODE = re.compile(r"`[^`]*`")
HTML = re.compile(r"<(?![A-Za-z][A-Za-z0-9+.-]*:)[A-Za-z/!]")
# A request outside an http block: a command line, or a full API URL.
COMMAND = re.compile(r"\bcurl\b|://\S*/api/v1/|\{\"")
FIELD_CODE = re.compile(r"\bfield code `([a-z_]+)`")
REQUEST_LINE = re.compile(r"(GET|POST|PUT|PATCH|DELETE) (\S+) HTTP/1\.1")
STATUS_LINE = re.compile(r"HTTP/1\.1 (\d{3})(?: ([A-Za-z -]+))?")
HEADER = re.compile(r"([A-Za-z][A-Za-z-]*): (.+)")
BACKTICKED = re.compile(r"`([^`]+)`")
SEGMENT = re.compile(r"([a-z_]+)(\[\])?")

BEARER = "Bearer <access token>"
BASIC = "Basic <base64 of client_id:client_secret>"
TOKEN_ANSWER = "<access token>"
FORM = "application/x-www-form-urlencoded"
JSON_TYPE = "application/json"
MAX_LINES = 500
MATCH_OPERATION = ("POST", "/api/v1/partner/matches")


class SkillError(Exception):
    """A skill file the check cannot read."""


@dataclass(frozen=True)
class Block:
    file: str
    line: int
    info: str
    text: str
    prefix: str = ""


@dataclass(frozen=True)
class Message:
    block: Block
    start: str
    headers: dict[str, str]
    body: str | None

    @property
    def where(self) -> str:
        return f"{self.block.file}:{self.block.line}"


def _split(text: str, name: str) -> tuple[list[Block], list[tuple[int, str]]]:
    """A Markdown file's fenced code blocks, and its other lines with their numbers.

    A fence may be indented or inside a quote, so the check sees it and
    refuses it. Like CommonMark, a block ends at a line of only its fence
    character, at least as many as it opened with.
    """
    found: list[Block] = []
    prose: list[tuple[int, str]] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        match = FENCE.match(lines[index])
        index += 1
        if match is None:
            prose.append((index, lines[index - 1]))
            continue
        prefix, fence, info = match.group(1), match.group(2), match.group(3).strip()
        closing = re.compile(rf"^[ \t>]*{re.escape(fence[0])}{{{len(fence)},}}\s*$")
        start = index
        body: list[str] = []
        while index < len(lines) and closing.match(lines[index]) is None:
            body.append(lines[index])
            index += 1
        if index == len(lines):
            raise SkillError(f"{name}:{start}: a code block is not closed")
        index += 1
        found.append(Block(name, start, info, "\n".join(body), prefix))
    return found, prose


def blocks(text: str, name: str) -> list[Block]:
    """Every fenced code block in a Markdown file, with the line it starts on."""
    return _split(text, name)[0]


def prose(text: str, name: str) -> list[tuple[int, str]]:
    """Every line of a Markdown file outside its code blocks, with its number."""
    return _split(text, name)[1]


def message(block: Block) -> Message:
    """Read an http block: a start line, headers, a blank line, and a body."""
    lines = block.text.strip("\n").splitlines()
    if not lines:
        raise SkillError(f"{block.file}:{block.line}: an empty http block")
    headers: dict[str, str] = {}
    index = 1
    while index < len(lines) and lines[index].strip():
        match = HEADER.fullmatch(lines[index])
        if match is None:
            raise SkillError(f"{block.file}:{block.line}: not a header: {lines[index]!r}")
        key = match.group(1).lower()
        if key in headers:
            raise SkillError(f"{block.file}:{block.line}: the header {match.group(1)} repeats")
        headers[key] = match.group(2).strip()
        index += 1
    body = "\n".join(lines[index + 1 :]).strip() or None
    return Message(block, lines[0].strip(), headers, body)


def markdown_files(folder: Path) -> list[Path]:
    return sorted(folder.rglob("*.md"))


def front_matter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n") or "\n---\n" not in text[3:]:
        raise SkillError("SKILL.md must start with YAML front matter between --- lines")
    end = text.index("\n---\n", 3)
    data = yaml.safe_load(text[4:end])
    if not isinstance(data, dict):
        raise SkillError("SKILL.md's front matter must be a mapping")
    return data, text[end + 5 :]


def check_structure(folder: Path, release: str) -> list[str]:
    """The Agent Skills format, the version line, the links, and the code blocks."""
    problems: list[str] = []
    skill = folder / "SKILL.md"
    if not skill.is_file():
        return [f"{folder.name}: SKILL.md is missing"]
    text = skill.read_text(encoding="utf-8")
    meta, body = front_matter(text)
    name = meta.get("name")
    if not isinstance(name, str) or len(name) > 64 or NAME.fullmatch(name) is None:
        problems.append("SKILL.md: name must be 1 to 64 lowercase letters, digits, and hyphens")
    elif name != folder.name:
        problems.append(f"SKILL.md: name must match its folder, {folder.name}")
    description = meta.get("description")
    if not isinstance(description, str) or not 1 <= len(description) <= 1024:
        problems.append("SKILL.md: description must be 1 to 1024 characters")
    if meta.get("license") != "Apache-2.0":
        problems.append("SKILL.md: license must be Apache-2.0")
    metadata = meta.get("metadata")
    if not isinstance(metadata, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in metadata.items()
    ):
        problems.append("SKILL.md: metadata must map strings to strings")
        metadata = {}
    version = metadata.get("version", "")
    if VERSION.fullmatch(version) is None:
        problems.append("SKILL.md: metadata.version must be a version such as 1.2.3")
    if metadata.get("api-release") != release:
        problems.append(
            f"SKILL.md: metadata.api-release must be {release}, the release in collection.toml"
        )
    line = f"Version {version}, checked against OPEN API release {release}."
    if line not in body:
        problems.append(f"SKILL.md: the text must say {line!r}")
    if len(text.splitlines()) > MAX_LINES:
        problems.append(f"SKILL.md: keep it under {MAX_LINES} lines")
    linked: set[Path] = set()
    for path in markdown_files(folder):
        relative = path.relative_to(folder).as_posix()
        content = path.read_text(encoding="utf-8")
        targets = LINK.findall(content) + REFERENCE.findall(content) + AUTOLINK.findall(content)
        for number, line in prose(content, relative):
            if PLAIN_HTTP.search(line):
                problems.append(f"{relative}:{number}: link with https, not http")
            if METHOD.search(MENTION.sub("", line)) or COMMAND.search(line):
                problems.append(
                    f"{relative}:{number}: name an operation only as `METHOD /api/v1/...`,"
                    " and show a request or payload only in an http block"
                )
            if HTML.search(INLINE_CODE.sub("", line)):
                problems.append(f"{relative}:{number}: no HTML: the check reads Markdown only")
            if UNCHECKED.search(line):
                problems.append(
                    f"{relative}:{number}: a request, answer, or payload outside an http block"
                    " is not checked: put it in an http code block"
                )
        for target in targets:
            parts = urlsplit(target)
            if parts.scheme or target.startswith("#"):
                if parts.scheme not in ("", "https"):
                    problems.append(f"{relative}: link {target} must be https")
                continue
            resolved = (path.parent / parts.path).resolve()
            if not resolved.is_relative_to(folder.resolve()) or not resolved.is_file():
                problems.append(
                    f"{relative}: link {target} must name a file in the skill;"
                    " link anything else by its https URL"
                )
            elif path == skill:
                linked.add(resolved)
        for block in blocks(content, relative):
            if block.prefix:
                problems.append(
                    f"{relative}:{block.line}: keep code blocks at the top level,"
                    " not indented or quoted"
                )
            if block.info != "http":
                problems.append(
                    f"{relative}:{block.line}: every code block is an http block,"
                    f" so the check reads it (got {block.info or 'none'!r})"
                )
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(folder).as_posix()
        if path.suffix != ".md":
            problems.append(
                f"{relative}: the skill holds Markdown files only, which the check reads"
            )
        elif path != skill and path.resolve() not in linked:
            problems.append(f"{relative}: SKILL.md must link it")
    return problems


def messages(folder: Path) -> list[Message]:
    """Every http block of the skill, SKILL.md first, in order."""
    found: list[Message] = []
    files = sorted(markdown_files(folder), key=lambda p: (p.name != "SKILL.md", p))
    for path in files:
        relative = path.relative_to(folder).as_posix()
        for block in blocks(path.read_text(encoding="utf-8"), relative):
            if block.info == "http":
                found.append(message(block))
    return found


def _token_scopes(found: list[Message]) -> set[str]:
    for item in found:
        match = REQUEST_LINE.fullmatch(item.start)
        if match and urlsplit(match.group(2)).path == openapi.TOKEN_PATH and item.body:
            return set(dict(parse_qsl(item.body)).get("scope", "").split())
    return set()


def _known_scopes(document: dict[str, Any]) -> set[str]:
    return {
        scope
        for operations in document.get("paths", {}).values()
        for op in operations.values()
        if isinstance(op, dict)
        for requirement in op.get("security", [])
        for scope in requirement.get("PartnerAuth", [])
    }


def _check_token_request(item: Message, query: str, document: dict[str, Any]) -> list[str]:
    problems = []
    if not item.start.startswith("POST "):
        problems.append("the token request is a POST")
    if query:
        problems.append("the token request takes no query string")
    if item.headers.get("authorization") != BASIC:
        problems.append(f"the token request authenticates with Authorization: {BASIC}")
    if item.headers.get("content-type") != FORM:
        problems.append(f"the token request sends Content-Type: {FORM}")
    try:
        form = parse_qsl(item.body or "", strict_parsing=True)
    except ValueError:
        return [*problems, "the token request's body is not a form"]
    fields = dict(form)
    if len(fields) != len(form) or set(fields) != {"grant_type", "scope"}:
        problems.append("the token request sends grant_type and scope, each once")
    if fields.get("grant_type") != "client_credentials":
        problems.append("the token request uses grant_type client_credentials")
    scopes = fields.get("scope", "").split()
    if not scopes or len(set(scopes)) != len(scopes):
        problems.append("the token request names each scope it needs, once")
    for scope in sorted(set(scopes) - _known_scopes(document)):
        problems.append(f"the token request asks for {scope}, which no partner operation uses")
    return problems


def _check_token_answer(item: Message, request: Message) -> list[str]:
    match = STATUS_LINE.fullmatch(item.start)
    status = match.group(1) if match else ""
    if status not in openapi.OAUTH_STATUSES:
        return [f"/oauth/token/ does not answer {status}"]
    if item.body is None:
        return []
    try:
        body = json.loads(item.body)
    except ValueError as error:
        return [f"the body is not JSON: {error}"]
    if status != "200":
        return [] if isinstance(body, dict) else ["an error answer is a JSON object"]
    scope = dict(parse_qsl(request.body or "")).get("scope", "")
    want = {"access_token", "expires_in", "token_type", "scope"}
    if not isinstance(body, dict) or set(body) != want:
        return [f"a token answer has exactly {', '.join(sorted(want))}"]
    problems = []
    if body["access_token"] != TOKEN_ANSWER:
        problems.append(f"the access token must be the placeholder {TOKEN_ANSWER}")
    if body["token_type"] != "Bearer":
        problems.append("token_type is Bearer")
    if not isinstance(body["expires_in"], int) or body["expires_in"] <= 0:
        problems.append("expires_in is a positive number of seconds")
    if body["scope"] != scope:
        problems.append("the answer's scope must be the scopes the request named")
    return problems


def _check_api_request(
    item: Message,
    method: str,
    path: str,
    query: str,
    op: dict[str, Any],
    document: dict[str, Any],
    scopes: set[str],
) -> list[str]:
    request = Request(
        path=Path(item.block.file),
        name=item.where,
        seq=0,
        method=method,
        url=path,
        auth="bearer",
        query=tuple(parse_qsl(query, keep_blank_values=True)),
        body_kind="json" if item.body is not None else "none",
        json_body=item.body,
    )
    problems = openapi._check_query(request, op, document)
    options = [set(r["PartnerAuth"]) for r in op.get("security", []) if "PartnerAuth" in r]
    if not options:
        problems.append("the operation is not a partner operation (no PartnerAuth)")
    elif not any(option <= scopes for option in options):
        missing = min((option - scopes for option in options), key=len)
        problems.append(f"the token request does not ask for {', '.join(sorted(missing))}")
    if item.headers.get("authorization") != BEARER:
        problems.append(f"the operation needs the partner token, Authorization: {BEARER}")
    if item.body is not None and item.headers.get("content-type") != JSON_TYPE:
        problems.append(f"a JSON body needs Content-Type: {JSON_TYPE}")
    if item.body is None and "content-type" in item.headers:
        problems.append("a request without a body sends no Content-Type")
    problems += openapi._check_body(request, op, document)
    return problems


def _check_api_answer(item: Message, op: dict[str, Any], document: dict[str, Any]) -> list[str]:
    match = STATUS_LINE.fullmatch(item.start)
    status = match.group(1) if match else ""
    response = op.get("responses", {}).get(status)
    if response is None:
        return [f"answers {status}, which the operation does not list"]
    if item.body is None:
        return []
    if item.headers.get("content-type") != JSON_TYPE:
        return [f"a JSON body needs Content-Type: {JSON_TYPE}"]
    schema = response.get("content", {}).get(JSON_TYPE, {}).get("schema")
    if schema is None:
        return [f"the operation's {status} answer has no JSON body"]
    try:
        body = json.loads(item.body)
    except ValueError as error:
        return [f"the body is not JSON: {error}"]
    validator: Draft202012Validator = openapi._validator(schema, document)
    return [
        f"the body does not match the schema at {'/'.join(map(str, e.absolute_path)) or '(root)'}:"
        f" {e.message}"
        for e in sorted(validator.iter_errors(body), key=lambda e: list(e.absolute_path))
    ]


def check_requests(folder: Path, document: dict[str, Any]) -> list[str]:
    """Every request and answer in the skill, and every operation its text names."""
    problems: list[str] = []
    found = messages(folder)
    scopes = _token_scopes(found)
    tokens = 0
    last: tuple[Message, dict[str, Any] | None] | None = None
    for item in found:
        own: list[str] = []
        request_line = REQUEST_LINE.fullmatch(item.start)
        status_line = STATUS_LINE.fullmatch(item.start)
        allowed = (
            {"authorization", "content-type"} if request_line else {"content-type", "retry-after"}
        )
        for key in sorted(set(item.headers) - allowed):
            own.append(f"show only the {' and '.join(sorted(allowed))} headers, not {key}")
        if request_line is not None:
            method = request_line.group(1)
            target = urlsplit(request_line.group(2))
            if target.scheme or target.netloc or target.fragment:
                own.append("the target is a path relative to the base URL")
            if target.path == openapi.TOKEN_PATH:
                tokens += 1
                own += _check_token_request(item, target.query, document)
                last = (item, None)
            else:
                op = openapi.operation(document, method, target.path)
                if op is None:
                    own.append(f"no operation {method} {target.path} in the OpenAPI document")
                    last = None
                else:
                    own += _check_api_request(
                        item, method, target.path, target.query, op, document, scopes
                    )
                    last = (item, op)
        elif status_line is not None:
            reason = status_line.group(2)
            try:
                phrase = HTTPStatus(int(status_line.group(1))).phrase
            except ValueError:
                phrase = None
            if reason is not None and reason != phrase:
                own.append(f"the reason for {status_line.group(1)} is {phrase!r}, not {reason!r}")
            if last is None:
                own.append("an answer must follow the request it answers")
            elif last[1] is None:
                own += _check_token_answer(item, last[0])
            else:
                own += _check_api_answer(item, last[1], document)
            last = None
        else:
            own.append(f"an http block starts with a request or a status line: {item.start!r}")
            last = None
        problems += [f"{item.where}: {problem}" for problem in own]
    if tokens != 1:
        problems.append(f"the skill must show the token request once, not {tokens} times")
    templates = list(document.get("paths", {}))
    for path in markdown_files(folder):
        relative = path.relative_to(folder).as_posix()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for method, mentioned in MENTION.findall(line):
                if openapi.operation(document, method, mentioned) is None:
                    problems.append(
                        f"{relative}:{number}: names {method} {mentioned},"
                        " which is not in the OpenAPI document"
                    )
            for mentioned in API_PATH.findall(line):
                if not any(openapi._segments_match(t, mentioned) for t in templates):
                    problems.append(
                        f"{relative}:{number}: names the path {mentioned},"
                        " which is not in the OpenAPI document"
                    )
    return problems


def table(text: str, first: str) -> list[dict[str, str]]:
    """The rows of the first Markdown table whose first header cell is `first`."""
    lines = text.splitlines()
    starts = [
        index
        for index, line in enumerate(lines)
        if line.startswith("|") and line.strip().strip("|").split("|")[0].strip() == first
    ]
    if len(starts) > 1:
        raise SkillError(f"keep one table with a {first!r} column, not {len(starts)}")
    for index, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] == first:
            header = cells
            rows = []
            for row in lines[index + 2 :]:
                if not row.startswith("|"):
                    break
                values = [c.strip() for c in row.strip().strip("|").split("|")]
                if len(values) != len(header):
                    raise SkillError(f"a row of the {first!r} table has the wrong number of cells")
                rows.append(dict(zip(header, values, strict=True)))
            return rows
    raise SkillError(f"no table with a {first!r} column")


def _resolve(schema: dict[str, Any], document: dict[str, Any]) -> dict[str, Any]:
    schema = openapi._resolve(schema, document)
    for option in schema.get("anyOf", []) + schema.get("oneOf", []):
        resolved = openapi._resolve(option, document)
        if resolved.get("type") != "null":
            return resolved
    return schema


def _match_schema(document: dict[str, Any]) -> dict[str, Any]:
    op = openapi.operation(document, *MATCH_OPERATION) or {}
    schema = op.get("requestBody", {}).get("content", {}).get(JSON_TYPE, {}).get("schema")
    if schema is None:
        raise SkillError(f"{' '.join(MATCH_OPERATION)} has no JSON body in the document")
    return _resolve(schema, document)


def check_field_mapping(path: Path, document: dict[str, Any]) -> list[str]:
    """The field mapping table against the match schema."""
    name = f"{path.parent.name}/{path.name}"
    root = _match_schema(document)
    problems: list[str] = []
    listed: set[str] = set()
    for row in table(path.read_text(encoding="utf-8"), "Your platform's data"):
        cell, required = row.get("OPEN field", ""), row.get("Required", "")
        if required not in ("yes", "no"):
            problems.append(f"{name}: {cell}: Required is yes or no")
        if cell == "None":
            if required != "no":
                problems.append(f"{name}: a row that sends nothing is not required")
            continue
        match = BACKTICKED.fullmatch(cell)
        if match is None:
            problems.append(f"{name}: {cell!r}: name one field in backticks, or None")
            continue
        field = match.group(1)
        schema, needed = root, False
        for segment in field.split("."):
            part = SEGMENT.fullmatch(segment)
            properties = schema.get("properties", {})
            if part is None or part.group(1) not in properties:
                schema = {}
                break
            needed = part.group(1) in schema.get("required", [])
            schema = _resolve(properties[part.group(1)], document)
            if part.group(2):
                if schema.get("type") != "array":
                    schema = {}
                    break
                schema = _resolve(schema.get("items", {}), document)
        if not schema:
            problems.append(f"{name}: {field} is not a field of the match schema")
            continue
        if field in listed:
            problems.append(f"{name}: {field} is listed twice")
        listed.add(field)
        if (required == "yes") != needed:
            want = "yes" if needed else "no"
            problems.append(f"{name}: {field}: Required must be {want}, as in the schema")
    covered: set[str] = set()
    for prop, value in root.get("properties", {}).items():
        if prop not in listed:
            problems.append(f"{name}: the match field {prop} is missing")
        container = _resolve(value, document)
        items = container.get("items", {}) if container.get("type") == "array" else {}
        ref = items.get("$ref")
        inner = _resolve(items, document).get("properties", {}) if items else {}
        if ref and inner and all(f"{prop}[].{sub}" in listed for sub in inner):
            covered.add(ref)
    for prop, value in root.get("properties", {}).items():
        container = _resolve(value, document)
        items = container.get("items", {}) if container.get("type") == "array" else {}
        ref = items.get("$ref")
        inner = _resolve(items, document).get("properties", {}) if items else {}
        if ref and inner and ref not in covered:
            for sub in inner:
                if f"{prop}[].{sub}" not in listed:
                    problems.append(f"{name}: the match field {prop}[].{sub} is missing")
    return problems


def error_code_places(page: str) -> dict[tuple[str, str], str]:
    """(place, code) to the "Retry?" answer, from the error codes page.

    The place is the status of a section under API errors, `field` for a
    field code, or `token` for a token endpoint error.
    """
    places: dict[tuple[str, str], str] = {}
    place: str | None = None
    header: list[str] = []
    for line in page.splitlines():
        if line.startswith("### "):
            status = line[4:].split(" ", 1)[0]
            place = status if status.isdigit() else None
        elif line.startswith("## "):
            title = line[3:].strip()
            place = {"Field codes": "field", "Token endpoint errors": "token"}.get(title)
        elif line.startswith("|") and place is not None:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[0] == "Code":
                header = cells
            elif header and len(cells) == len(header) and not set(cells[0]) <= {"-", " "}:
                row = dict(zip(header, cells, strict=True))
                code = BACKTICKED.fullmatch(row["Code"])
                if code is not None:
                    places[(place, code.group(1))] = row.get("Retry?", "")
                    # A token endpoint error also has its status.
                    if place == "token" and row.get("Status", "").isdigit():
                        places[(row["Status"], code.group(1))] = row.get("Retry?", "")
    return places


def check_error_codes(path: Path, page: Path) -> list[str]:
    """The error code table against the error codes page."""
    name = f"{path.parent.name}/{path.name}"
    places = error_code_places(page.read_text(encoding="utf-8"))
    problems: list[str] = []
    seen: set[tuple[str, str]] = set()
    for row in table(path.read_text(encoding="utf-8"), "Where"):
        match = BACKTICKED.fullmatch(row.get("Code", ""))
        if match is None:
            problems.append(f"{name}: {row.get('Code')!r}: name one code in backticks")
            continue
        key = (row["Where"], match.group(1))
        if key in seen:
            problems.append(f"{name}: {key[1]} under {key[0]} is listed twice")
        seen.add(key)
        if key not in places:
            problems.append(f"{name}: {key[1]} is not on the error codes page under {key[0]}")
        elif row.get("Retry?") != places[key]:
            problems.append(
                f"{name}: {key[1]} under {key[0]}: Retry? must be {places[key]!r},"
                " as on the error codes page"
            )
    return problems


def check_error_mentions(folder: Path, page: Path) -> list[str]:
    """Every error code the skill's text names with its status, or as a field code."""
    places = error_code_places(page.read_text(encoding="utf-8"))
    problems: list[str] = []
    for path in markdown_files(folder):
        relative = path.relative_to(folder).as_posix()
        for number, line in prose(path.read_text(encoding="utf-8"), relative):
            named = STATUS_CODE.findall(line) + [("field", c) for c in FIELD_CODE.findall(line)]
            named += [("", c) for c in ANY_CODE.findall(line)]
            codes = {code for _, code in places}
            for place, code in named:
                if place == "" and code not in codes:
                    problems.append(
                        f"{relative}:{number}: names the code {code},"
                        " which is not on the error codes page"
                    )
                elif place and (place, code) not in places:
                    problems.append(
                        f"{relative}:{number}: names {place} {code},"
                        " which is not on the error codes page there"
                    )
    return problems

# SPDX-License-Identifier: Apache-2.0
"""Render an OpenAPI 3 document as one Markdown page.

The page is plain Markdown, so the site and /llms-full.txt read the same
text, and the reference needs no script from another host. Text from the
document is escaped so it cannot add raw HTML to the page.
"""

from __future__ import annotations

import json
import re
from typing import Any

METHODS = ("get", "post", "put", "patch", "delete")
CODE_SPAN = re.compile(r"(`+)(.+?)\1", re.DOTALL)
SAFE_NAME = re.compile(r"[A-Za-z0-9_.-]+")
HTML = str.maketrans({"<": "&lt;", ">": "&gt;", "&": "&amp;"})

Schema = dict[str, Any]


def escape(text: str) -> str:
    """Escape HTML in text, but leave code spans as written.

    Markdown already escapes a code span's content, so `Bearer <token>`
    in backticks shows as written.
    """
    parts: list[str] = []
    last = 0
    for match in CODE_SPAN.finditer(text):
        parts.append(text[last : match.start()].translate(HTML))
        parts.append(match.group(0))
        last = match.end()
    parts.append(text[last:].translate(HTML))
    return "".join(parts)


def cell(text: str) -> str:
    """Escape text for one table cell: one line, with pipes escaped."""
    flat = " ".join(escape(text).split())
    return flat.replace("|", "\\|")


def code(value: object) -> str:
    """A value as a code span, such as `"pending"` or `11`."""
    text = value if isinstance(value, str) else json.dumps(value)
    fence = "``" if "`" in text else "`"
    pad = " " if fence == "``" else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def schema_anchor(name: str) -> str:
    return f"schema-{name}"


def ref_name(ref: str) -> str:
    name = ref.rsplit("/", 1)[-1]
    if SAFE_NAME.fullmatch(name) is None:
        raise ValueError(f"Unexpected schema name in $ref: {ref!r}")
    return name


def type_of(schema: Schema) -> str:
    """A short, linked description of a schema's type."""
    if not isinstance(schema, dict) or not schema:
        return "any"
    if "$ref" in schema:
        name = ref_name(schema["$ref"])
        return f"[{name}](#{schema_anchor(name)})"
    for key in ("anyOf", "oneOf"):
        if key in schema:
            return " or ".join(dict.fromkeys(type_of(s) for s in schema[key]))
    if "allOf" in schema:
        return " and ".join(type_of(s) for s in schema["allOf"])
    if "const" in schema:
        return code(schema["const"])
    if "enum" in schema:
        return "one of " + ", ".join(code(v) for v in schema["enum"])
    kind = schema.get("type")
    if isinstance(kind, list):
        return " or ".join(type_of({**schema, "type": k}) for k in kind)
    if kind == "array":
        return f"list of {type_of(schema.get('items', {}))}"
    if kind == "object" and isinstance(schema.get("additionalProperties"), dict):
        return f"object of {type_of(schema['additionalProperties'])}"
    if kind is None:
        return "any"
    if "format" in schema:
        return f"{kind} ({schema['format']})"
    return str(kind)


def rules_of(schema: Schema) -> str:
    """The limits and default a schema sets, as one sentence."""
    rules: list[str] = []
    bounds = (
        ("minLength", "maxLength", "characters"),
        ("minItems", "maxItems", "items"),
        ("minimum", "maximum", None),
    )
    for low_key, high_key, unit in bounds:
        low, high = schema.get(low_key), schema.get(high_key)
        suffix = f" {unit}" if unit else ""
        if low is not None and high is not None:
            rules.append(f"{low} to {high}{suffix}")
        elif low is not None:
            rules.append(f"at least {low}{suffix}")
        elif high is not None:
            rules.append(f"at most {high}{suffix}")
    if "pattern" in schema:
        rules.append(f"matches {code(schema['pattern'])}")
    if "default" in schema:
        rules.append(f"default {code(json.dumps(schema['default']))}")
    return ". ".join(rule[0].upper() + rule[1:] for rule in rules) + ("." if rules else "")


def describe(schema: Schema, fallback: str = "") -> str:
    text = schema.get("description", fallback) if isinstance(schema, dict) else fallback
    rules = rules_of(schema) if isinstance(schema, dict) else ""
    return " ".join(part for part in (cell(text), cell(rules)) if part)


def body_type(content: dict[str, Any]) -> str:
    """The media types and schema of a request or response body."""
    if not content:
        return "none"
    items = []
    for media_type, media in content.items():
        items.append(f"{code(media_type)}: {type_of(media.get('schema', {}))}")
    return "; ".join(items)


def auth_of(operation: dict[str, Any], document: dict[str, Any]) -> str:
    security = operation.get("security", document.get("security"))
    if not security:
        return "None"
    options = []
    for requirement in security:
        if not requirement:
            options.append("none")
            continue
        names = []
        for name, scopes in requirement.items():
            if SAFE_NAME.fullmatch(name) is None:
                raise ValueError(f"Unexpected security scheme name: {name!r}")
            text = f"[{name}](#auth-{name})"
            if scopes:
                text += " with scope " + ", ".join(code(s) for s in scopes)
            names.append(text)
        options.append(" and ".join(names))
    return " or ".join(options)


def render_operation(
    path: str, method: str, operation: dict[str, Any], document: dict[str, Any]
) -> list[str]:
    operation_id = operation.get("operationId", f"{method}-{path}")
    anchor = "op-" + re.sub(r"[^A-Za-z0-9_-]", "-", operation_id)
    lines = [f"### {method.upper()} `{path}` {{#{anchor}}}", ""]
    if operation.get("summary"):
        lines += [f"**{escape(operation['summary'])}**", ""]
    if operation.get("description"):
        lines += [escape(operation["description"]), ""]
    lines += [
        f"- Operation ID: {code(operation_id)}",
        f"- Authentication: {auth_of(operation, document)}",
    ]
    body = operation.get("requestBody")
    if body:
        required = "required" if body.get("required") else "optional"
        lines.append(f"- Request body ({required}): {body_type(body.get('content', {}))}")
    lines.append("")
    parameters = operation.get("parameters", [])
    if parameters:
        lines += [
            "| Parameter | In | Type | Required | Description |",
            "| --- | --- | --- | --- | --- |",
        ]
        for parameter in parameters:
            schema = parameter.get("schema", {})
            lines.append(
                f"| {code(parameter.get('name', ''))} | {cell(parameter.get('in', ''))} "
                f"| {type_of(schema)} | {'Yes' if parameter.get('required') else 'No'} "
                f"| {describe({**schema, 'description': parameter.get('description', '')})} |"
            )
        lines.append("")
    responses = operation.get("responses", {})
    if responses:
        lines += ["| Status | Description | Body |", "| --- | --- | --- |"]
        for status, response in sorted(responses.items()):
            lines.append(
                f"| {code(status)} | {cell(response.get('description', ''))} "
                f"| {body_type(response.get('content', {}))} |"
            )
        lines.append("")
    return lines


def render_schema(name: str, schema: Schema) -> list[str]:
    lines = [f"### {name} {{#{schema_anchor(name)}}}", ""]
    if schema.get("description"):
        lines += [escape(schema["description"]), ""]
    properties = schema.get("properties")
    if isinstance(properties, dict) and properties:
        required = set(schema.get("required", []))
        lines += [
            "| Field | Type | Required | Description |",
            "| --- | --- | --- | --- |",
        ]
        for field, field_schema in properties.items():
            lines.append(
                f"| {code(field)} | {type_of(field_schema)} "
                f"| {'Yes' if field in required else 'No'} | {describe(field_schema)} |"
            )
        lines.append("")
    else:
        lines += [f"Type: {type_of({k: v for k, v in schema.items() if k != 'title'})}", ""]
        rules = rules_of(schema)
        if rules:
            lines += [cell(rules), ""]
    return lines


def render_auth(document: dict[str, Any]) -> list[str]:
    schemes = document.get("components", {}).get("securitySchemes", {})
    if not schemes:
        return []
    lines = ["## Authentication", ""]
    for name, scheme in sorted(schemes.items()):
        if SAFE_NAME.fullmatch(name) is None:
            raise ValueError(f"Unexpected security scheme name: {name!r}")
        lines += [f"### {name} {{#auth-{name}}}", ""]
        kind = scheme.get("type", "")
        if kind == "http":
            lines.append(f"HTTP {cell(scheme.get('scheme', ''))} authentication.")
        elif kind == "apiKey":
            lines.append(
                f"A key in the {cell(scheme.get('in', ''))} {code(scheme.get('name', ''))}."
            )
        else:
            lines.append(f"Type {code(kind)}.")
        lines.append("")
        if scheme.get("description"):
            lines += [escape(scheme["description"]), ""]
    return lines


def render(document: dict[str, Any], tag: str) -> str:
    """The reference page for one release, as Markdown."""
    info = document.get("info", {})
    title = info.get("title", "API")
    lines = [
        "---",
        f"description: The reference for the OPEN API in backend release {tag}, "
        "rendered from its verified OpenAPI document.",
        "---",
        "",
        f"# API reference {tag}",
        "",
        f"{escape(title)}, version {code(info.get('version', ''))}, from backend "
        f"release [{tag}](https://github.com/openpickleball/backend/releases/tag/{tag}). "
        f"OpenAPI {code(document.get('openapi', ''))}.",
        "",
        "Download the document, [openapi.json](openapi.json), and its attestation bundle, "
        "[openapi.sigstore.json](openapi.sigstore.json). The site's build checked the "
        "attestation before publishing this page. To check it yourself, see the "
        "[API reference overview](../index.md#check-a-document).",
        "",
        "This reference is part of the OPEN API specification and is licensed under "
        "[Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE).",
        "",
    ]
    if info.get("description"):
        lines += [escape(info["description"]), ""]
    lines += render_auth(document)

    by_tag: dict[str, list[tuple[str, str, dict[str, Any]]]] = {}
    for path, item in document.get("paths", {}).items():
        for method in METHODS:
            if method in item:
                operation = item[method]
                group = (operation.get("tags") or ["other"])[0]
                by_tag.setdefault(group, []).append((path, method, operation))
    for group in sorted(by_tag, key=str.lower):
        lines += [f"## Operations: {escape(group)}", ""]
        for path, method, operation in by_tag[group]:
            lines += render_operation(path, method, operation, document)

    schemas = document.get("components", {}).get("schemas", {})
    if schemas:
        lines += ["## Schemas", ""]
        for name in sorted(schemas, key=str.lower):
            if SAFE_NAME.fullmatch(name) is None:
                raise ValueError(f"Unexpected schema name: {name!r}")
            lines += render_schema(name, schemas[name])
    return "\n".join(lines).rstrip() + "\n"

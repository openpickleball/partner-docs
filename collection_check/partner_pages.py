# SPDX-License-Identifier: Apache-2.0
"""Check the facts on the "Working with OPEN" pages against the backend.

`check_scopes` compares the scopes page with a release's verified OpenAPI
document: every operation that accepts a partner token, the scopes it
needs, the object it returns, and every field of every object a partner
can get.

`check_limits` compares the limits page with the same document (the bulk
size, the rating lookup size, and the page sizes) and with the backend's
config/settings.py at that release's commit (the other defaults, and the
two numbers in the page's intro). It reads the settings file as text and
never imports or runs it.

`check_links` finds a link to a backend file, a link text that names a
release, or a release tag in a command, at any tag but the pinned one.

The pages' other prose is not checked. Each function returns its problems, one
plain line each. A missing table, an empty table, or a row it cannot read
is a problem, never a pass.
"""

from __future__ import annotations

import ast
import re
from collections.abc import Iterator
from typing import Any

from collection_check import skill

JSON_TYPE = "application/json"
PARTNER_AUTH = "PartnerAuth"
# A scope an application can hold that no operation uses yet.
UNUSED_SCOPES = frozenset({"webhooks:manage"})
NOTHING = "Nothing"
SETTINGS_FILE = "config/settings.py"
# The settings the limits page must show.
SETTINGS = (
    "API_PARTNER_THROTTLE_PER_MINUTE",
    "API_PARTNER_THROTTLE_PER_DAY",
    "OAUTH_TOKEN_THROTTLE_PER_MINUTE",
    "OAUTH_TOKEN_THROTTLE_PER_DAY",
    "OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS",
    "OAUTH_REFRESH_TOKEN_EXPIRE_DAYS",
    "PARTNER_CLIENT_SECRET_OVERLAP_HOURS",
    "PARTNER_APPLICATIONS_PER_ACCOUNT",
)
OPERATION = re.compile(r"`((?:GET|POST|PUT|PATCH|DELETE) /[^`\s]*)`")
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
INTRO = re.compile(r"(\d[\d,]*) API requests a minute and (\d[\d,]*) a day")
INTRO_SETTINGS = ("API_PARTNER_THROTTLE_PER_MINUTE", "API_PARTNER_THROTTLE_PER_DAY")
# The body fields that hold a request's list of matches or players.
LISTS = ("matches", "player", "platform_player_id")
RELEASE_NAME = re.compile(r"\[(v\d[^\]]*)\]\(api/index\.md|refs/tags/(v\d[^\s)]*)")
BACKEND_LINK = re.compile(r"github\.com/openpickleball/backend/blob/([^/\s)]+)")

# The ways to authorize an operation. Each is the scopes it needs together.
Choices = frozenset[frozenset[str]]


def _rows(page: str, first: str, *columns: str) -> tuple[list[dict[str, str]], list[str]]:
    """The rows of a table with these columns, and why it cannot be read."""
    try:
        rows = skill.table(page, first)
    except skill.SkillError as error:
        return [], [str(error)]
    if not rows:
        return [], [f"the {first!r} table has no rows"]
    missing = [column for column in columns if column not in rows[0]]
    if missing:
        return [], [f"the {first!r} table has no {column!r} column" for column in missing]
    return rows, []


def _keyed(
    rows: list[dict[str, str]], first: str, pattern: re.Pattern[str], what: str
) -> tuple[dict[str, tuple[int, dict[str, str]]], list[str]]:
    """Each row with its number, by the one name in its first cell, and the problems."""
    found: dict[str, tuple[int, dict[str, str]]] = {}
    problems: list[str] = []
    for number, row in enumerate(rows, start=1):
        match = pattern.fullmatch(row[first])
        if match is None:
            problems.append(f"row {number} of the {first!r} table does not name one {what}")
        elif match.group(1) in found:
            problems.append(f"the {first!r} table lists `{match.group(1)}` twice")
        else:
            found[match.group(1)] = (number, row)
    return found, problems


def _partner_operations(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The operations that accept a partner token, as `METHOD /path`."""
    return {
        f"{method.upper()} {path}": operation
        for path, item in document.get("paths", {}).items()
        for method, operation in item.items()
        if isinstance(operation, dict)
        and any(PARTNER_AUTH in option for option in operation.get("security", []))
    }


def _json_schema(content: dict[str, Any]) -> dict[str, Any]:
    return content.get("content", {}).get(JSON_TYPE, {}).get("schema") or {}


def _refs(schema: object) -> Iterator[str]:
    """The name of every component schema this one refers to itself."""
    if isinstance(schema, dict):
        for key, value in schema.items():
            if key == "$ref" and isinstance(value, str):
                yield value.rsplit("/", 1)[1]
            else:
                yield from _refs(value)
    elif isinstance(schema, list):
        for value in schema:
            yield from _refs(value)


def _answers(operation: dict[str, Any]) -> set[str]:
    """The schema names an operation's successful answers use."""
    return {
        name
        for status, response in operation.get("responses", {}).items()
        if status.startswith("2")
        for name in _refs(_json_schema(response))
    }


def _returned_objects(document: dict[str, Any], names: set[str]) -> dict[str, set[str]]:
    """The fields of every object reachable from these schemas, by object."""
    schemas = document.get("components", {}).get("schemas", {})
    seen: set[str] = set()
    waiting = list(names)
    while waiting:
        name = waiting.pop()
        if name not in seen:
            seen.add(name)
            waiting += _refs(schemas.get(name, {}))
    return {
        name: set(schemas[name]["properties"])
        for name in seen
        if "properties" in schemas.get(name, {})
    }


def _scope_text(choices: Choices) -> str:
    options = (" and ".join(f"`{s}`" for s in sorted(option)) for option in choices)
    return " or ".join(sorted(options))


def _check_operations(page: str, operations: dict[str, dict[str, Any]]) -> list[str]:
    rows, problems = _rows(page, "Operation", "Scope", "What it does", "Returns")
    if problems:
        return problems
    found, problems = _keyed(rows, "Operation", OPERATION, "`METHOD /path`")
    problems += [
        f"the scopes page lacks the operation `{name}`" for name in operations if name not in found
    ]
    for name, (number, row) in found.items():
        operation = operations.get(name)
        if operation is None:
            problems.append(f"`{name}` is not a partner operation in the OpenAPI document")
            continue
        needed: Choices = frozenset(
            frozenset(option[PARTNER_AUTH])
            for option in operation["security"]
            if PARTNER_AUTH in option
        )
        shown: Choices = frozenset(
            frozenset(skill.BACKTICKED.findall(part)) for part in row["Scope"].split(" or ")
        )
        if shown != needed:
            problems.append(
                f"`{name}` needs the scope {_scope_text(needed)},"
                f" but the page says {_scope_text(shown) or 'none'}"
            )
        answers = _answers(operation)
        returns = set(skill.BACKTICKED.findall(row["Returns"]))
        if not returns and row["Returns"] != NOTHING:
            problems.append(
                f"row {number} of the 'Operation' table names no object it returns:"
                f" write `Name` or {NOTHING}"
            )
        elif returns != answers:
            problems.append(
                f"`{name}` returns {_names(answers)}, but the page says {_names(returns)}"
            )
    return problems


def _names(names: set[str]) -> str:
    return ", ".join(f"`{name}`" for name in sorted(names)) or NOTHING.lower()


def _check_objects(page: str, objects: dict[str, set[str]]) -> list[str]:
    rows, problems = _rows(page, "Object", "Fields")
    if problems:
        return problems
    found, problems = _keyed(rows, "Object", skill.BACKTICKED, "`Object`")
    problems += [
        f"the scopes page lacks the object `{name}`"
        for name in sorted(objects)
        if name not in found
    ]
    for name, (_, row) in found.items():
        if name not in objects:
            problems.append(f"no partner operation returns the object `{name}`")
            continue
        fields = set(skill.BACKTICKED.findall(row["Fields"]))
        problems += [
            f"`{name}` lacks the field `{field}` on the scopes page"
            for field in sorted(objects[name] - fields)
        ]
        problems += [
            f"`{name}` has no field `{field}` in the OpenAPI document"
            for field in sorted(fields - objects[name])
        ]
    return problems


def _check_scope_names(page: str, operations: dict[str, dict[str, Any]]) -> list[str]:
    rows, problems = _rows(page, "Scope")
    if problems:
        return problems
    found, problems = _keyed(rows, "Scope", skill.BACKTICKED, "`scope`")
    used = {
        scope
        for operation in operations.values()
        for option in operation["security"]
        for scope in option.get(PARTNER_AUTH, [])
    }
    expected = used | UNUSED_SCOPES
    problems += [
        f"the scopes page lacks the scope `{scope}`" for scope in sorted(expected - set(found))
    ]
    problems += [
        f"no partner operation uses the scope `{scope}`" for scope in sorted(set(found) - expected)
    ]
    return problems


def check_scopes(page: str, document: dict[str, Any]) -> list[str]:
    """Every way the scopes page differs from the OpenAPI document."""
    operations = _partner_operations(document)
    if not operations:
        return ["the OpenAPI document has no partner operation"]
    answers = {name for operation in operations.values() for name in _answers(operation)}
    return (
        _check_operations(page, operations)
        + _check_objects(page, _returned_objects(document, answers))
        + _check_scope_names(page, operations)
    )


def _default(tree: ast.Module, name: str) -> int | None:
    """The default in `NAME = helper("NAME", number, ...)`, the only assignment to NAME."""
    values = [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)
    ]
    match values:
        case [ast.Call(args=[ast.Constant(value=str(read)), ast.Constant(value=int(default))])]:
            return default if read == name else None
    return None


def _check_settings(page: str, settings: str) -> list[str]:
    rows, problems = _rows(page, "Limit", "Default", "Backend setting")
    if problems:
        return problems
    try:
        tree = ast.parse(settings)
    except SyntaxError:
        return [f"{SETTINGS_FILE} is not Python the check can read"]
    named: set[str] = set()
    for number, row in enumerate(rows, start=1):
        setting = skill.BACKTICKED.fullmatch(row["Backend setting"])
        if setting is None:
            problems.append(f"row {number} of the 'Limit' table does not name one backend setting")
            continue
        name = setting.group(1)
        named.add(name)
        shown = NUMBER.findall(row["Default"])
        default = _default(tree, name)
        if default is None:
            problems.append(f"{SETTINGS_FILE} gives `{name}` no default the check can read")
        elif len(shown) != 1:
            problems.append(f"row {number} of the 'Limit' table does not show one number")
        elif shown[0].replace(",", "") != str(default):
            problems.append(
                f"`{name}` is {default} in the backend,"
                f" but the limits page says {shown[0].replace(',', '')}"
            )
    problems += [
        f"the limits page lacks the setting `{name}`" for name in SETTINGS if name not in named
    ]
    return problems + _check_intro(page, tree)


def _check_intro(page: str, tree: ast.Module) -> list[str]:
    """Compare the two numbers the page opens with to their settings."""
    found = INTRO.findall(page)
    if len(found) != 1:
        return ["the limits page does not say 'N API requests a minute and N a day' once"]
    problems: list[str] = []
    for name, number in zip(INTRO_SETTINGS, found[0], strict=True):
        default, shown = _default(tree, name), number.replace(",", "")
        if shown != str(default):
            problems.append(f"`{name}` is {default} in the backend, but the intro says {shown}")
    return problems


def _sizes(operation: dict[str, Any], document: dict[str, Any]) -> tuple[str, str] | None:
    """The default and the most of an operation that takes a page size or a list."""
    for parameter in operation.get("parameters", []):
        if parameter.get("in") == "query" and parameter.get("name") == "limit":
            schema = parameter.get("schema", {})
            return str(schema.get("default")), str(schema.get("maximum"))
    schemas = document["components"]["schemas"]
    fields = {
        name: field
        for body in _refs(_json_schema(operation.get("requestBody", {})))
        for name, field in schemas[body].get("properties", {}).items()
    }
    lists = [fields[name] for name in LISTS if fields.get(name, {}).get("type") == "array"]
    most = dict.fromkeys(str(field.get("maxItems")) for field in lists)
    return ("None", " or ".join(most)) if most else None


def _check_requests(page: str, document: dict[str, Any]) -> list[str]:
    rows, problems = _rows(page, "Request", "Default", "Most")
    if problems:
        return problems
    found, problems = _keyed(rows, "Request", OPERATION, "`METHOD /path`")
    expected = {
        name: sizes
        for name, operation in _partner_operations(document).items()
        if (sizes := _sizes(operation, document)) is not None
    }
    problems += [
        f"the limits page lacks the request `{name}`" for name in expected if name not in found
    ]
    for name, (_, row) in found.items():
        if name not in expected:
            problems.append(f"`{name}` has no size limit in the OpenAPI document")
            continue
        default, most = expected[name]
        if row["Default"] != default:
            problems.append(
                f"`{name}` has a default of {default}, but the limits page says {row['Default']}"
            )
        if row["Most"] != most:
            problems.append(
                f"`{name}` takes at most {most}, but the limits page says {row['Most']}"
            )
    return problems


def check_limits(page: str, document: dict[str, Any], settings: str) -> list[str]:
    """Every way the limits page differs from the document and the settings."""
    return _check_settings(page, settings) + _check_requests(page, document)


def check_links(page: str, tag: str) -> list[str]:
    """Every backend link and every named release at another tag."""
    problems: list[str] = []
    for number, line in enumerate(page.splitlines(), start=1):
        problems += [
            f"line {number} links a backend file at {ref}, not {tag}"
            for ref in BACKEND_LINK.findall(line)
            if ref != tag
        ]
        problems += [
            f"line {number} names the release {name}, not {tag}"
            for match in RELEASE_NAME.finditer(line)
            if (name := match[1] or match[2]) != tag
        ]
    return problems

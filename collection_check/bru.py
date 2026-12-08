# SPDX-License-Identifier: Apache-2.0
"""Read the request collection's .bru files.

This reads only the part of the Bru language the collection uses: the
`meta`, method, `params:query`, `auth:*`, `body:json`, `body:form-urlencoded`,
`script:*`, `assert`, and `docs` blocks. A block it does not know fails the
check, so a new kind of block gets a reader before it is used.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

METHODS = ("get", "post", "put", "patch", "delete")
KNOWN = {
    "meta",
    *METHODS,
    "params:query",
    "auth:basic",
    "auth:bearer",
    "body:json",
    "body:form-urlencoded",
    "script:pre-request",
    "script:post-response",
    "assert",
    "docs",
}
# Blocks whose lines are raw text, not `key: value` pairs.
RAW = {"body:json", "script:pre-request", "script:post-response", "docs"}
BLOCK_START = re.compile(r"^([a-z][a-z:-]*) \{$")
KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_.\[\]-]*")
ANY_VARIABLE = re.compile(r"\{\{([^}]+)\}\}")
VARIABLE = re.compile(r"\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}")
# A script may only keep values for later requests. Each line is blank, a
# comment, or one bru.setVar of a response field or of the run's date or
# suffix, so a script can never change the request the check has read.
SET_VAR = re.compile(
    r"""bru\.setVar\("([A-Za-z_][A-Za-z0-9_]*)", """
    r"""(?:res\.body(?:\.[a-z_]+|\[\d+\])+"""
    r"""|new Date\(\)\.toISOString\(\)\.slice\(0, 10\)"""
    r"""|Date\.now\(\)\.toString\(36\))\);"""
)


class BruError(Exception):
    """A .bru file the check cannot read."""


@dataclass(frozen=True)
class Request:
    path: Path
    name: str
    seq: int
    method: str
    url: str
    auth: str
    query: tuple[tuple[str, str], ...] = ()
    body_kind: str = "none"
    json_body: str | None = None
    form: tuple[tuple[str, str], ...] = ()
    asserts: tuple[tuple[str, str], ...] = ()
    auth_values: tuple[tuple[str, str], ...] = ()
    uses: frozenset[str] = frozenset()
    sets_before: frozenset[str] = frozenset()
    sets: frozenset[str] = frozenset()


def _pairs(
    lines: list[str], path: Path, block: str, keys: set[str] | None = None
) -> list[tuple[str, str]]:
    """The `key: value` lines of a block.

    Bruno splits a line at its first colon and also reads quoted keys, so a
    key with a colon, a space, or a quote is refused. With keys, a block may
    hold only those keys, each once, since Bruno keeps the last of a repeat.
    """
    pairs = []
    for line in lines:
        if not line.strip():
            continue
        key, sep, value = line.strip().partition(": ")
        if not sep or KEY.fullmatch(key) is None:
            raise BruError(f"{path.name}: {block} has a line that is not `key: value`: {line!r}")
        pairs.append((key, value.strip()))
    if keys is not None:
        names = [key for key, _ in pairs]
        if len(set(names)) != len(names) or not set(names) <= keys:
            raise BruError(f"{path.name}: {block} may hold only {sorted(keys)}, each once")
    return pairs


def _script(lines: list[str], path: Path) -> frozenset[str]:
    """The variables a script block sets. Refuse any other statement."""
    names = set()
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        match = SET_VAR.fullmatch(stripped)
        if match is None:
            raise BruError(f"{path.name}: the check does not allow this script line: {stripped!r}")
        names.add(match.group(1))
    return frozenset(names)


def blocks(text: str, path: Path) -> dict[str, list[str]]:
    """Split a .bru file into its top-level blocks, each a list of body lines."""
    found: dict[str, list[str]] = {}
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip():
            continue
        match = BLOCK_START.match(line)
        if match is None:
            raise BruError(f"{path.name}: expected a block, got {line!r}")
        name = match.group(1)
        if name not in KNOWN:
            raise BruError(f"{path.name}: the check does not read a {name!r} block")
        if name in found:
            raise BruError(f"{path.name}: {name} appears twice")
        body: list[str] = []
        while index < len(lines) and lines[index] != "}":
            raw = lines[index]
            if raw and not raw.startswith("  "):
                raise BruError(f"{path.name}: {name} has a line not indented by two spaces")
            body.append(raw[2:])
            index += 1
        if index == len(lines):
            raise BruError(f"{path.name}: {name} is not closed")
        index += 1
        found[name] = body
    return found


def read(path: Path) -> Request:
    found = blocks(path.read_text(encoding="utf-8"), path)
    meta = dict(_pairs(found.get("meta", []), path, "meta", {"name", "type", "seq"}))
    methods = [m for m in METHODS if m in found]
    if len(methods) != 1:
        raise BruError(f"{path.name}: needs exactly one method block")
    method = methods[0]
    request = dict(_pairs(found[method], path, method, {"url", "body", "auth"}))
    try:
        seq = int(meta["seq"])
        name = meta["name"]
        url = request["url"]
    except (KeyError, ValueError) as error:
        raise BruError(f"{path.name}: meta needs name and seq, the method needs url") from error
    if meta.get("type") != "http":
        raise BruError(f"{path.name}: meta type must be http")
    body_kind = request.get("body", "none")
    json_body = "\n".join(found["body:json"]) if "body:json" in found else None
    if (body_kind == "json") != (json_body is not None):
        raise BruError(f"{path.name}: body: json and a body:json block go together")
    form = tuple(_pairs(found.get("body:form-urlencoded", []), path, "body:form-urlencoded"))
    if (body_kind == "formUrlEncoded") != bool(form):
        raise BruError(f"{path.name}: body: formUrlEncoded and its block go together")
    if body_kind not in ("none", "json", "formUrlEncoded"):
        raise BruError(f"{path.name}: the check does not read body: {body_kind}")
    auth = request.get("auth", "none")
    if auth != "none" and f"auth:{auth}" not in found:
        raise BruError(f"{path.name}: auth: {auth} needs an auth:{auth} block")
    query = tuple(_pairs(found.get("params:query", []), path, "params:query"))
    asserts = tuple(_pairs(found.get("assert", []), path, "assert"))
    auth_keys = {"basic": {"username", "password"}, "bearer": {"token"}}.get(auth, set())
    auth_values = tuple(_pairs(found.get(f"auth:{auth}", []), path, f"auth:{auth}", auth_keys))
    before = _script(found.get("script:pre-request", []), path)
    after = _script(found.get("script:post-response", []), path)
    sent = [line for name, body in found.items() if name not in RAW for line in body]
    sent += found.get("body:json", [])
    for variable in ANY_VARIABLE.findall("\n".join(sent)):
        if VARIABLE.fullmatch("{{" + variable + "}}") is None:
            raise BruError(
                f"{path.name}: the check reads only named variables, not {{{{{variable}}}}}"
            )
    return Request(
        path=path,
        name=name,
        seq=seq,
        method=method.upper(),
        url=url,
        auth=auth,
        query=query,
        body_kind=body_kind,
        json_body=json_body,
        form=form,
        asserts=asserts,
        auth_values=auth_values,
        uses=frozenset(VARIABLE.findall("\n".join(sent))),
        sets_before=before,
        sets=after,
    )


def collection(folder: Path) -> list[Request]:
    """Every request in the collection folder, in run order.

    Bruno runs a subfolder's requests too, so any .bru file outside the
    top level, other than an environment, is refused.
    """
    for path in sorted(folder.rglob("*.bru")):
        relative = path.relative_to(folder)
        if len(relative.parts) > 1 and relative.parent != Path("environments"):
            raise BruError(f"{relative}: only the top level holds requests")
    requests = [read(path) for path in sorted(folder.glob("*.bru"))]
    return sorted(requests, key=lambda r: r.seq)

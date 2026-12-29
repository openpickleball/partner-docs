# SPDX-License-Identifier: Apache-2.0
"""Check the match results CSV page and template against the backend's files.

`check_page` needs no network. The page's column table names the template's
header cells, in order, and the page's `csv` example is the template's header
and some of its rows.

`check_backend` compares both with the backend's files at the commit in
collection.toml: the template's bytes, the codes in the page's row error
table against the backend's "Common errors" table (and the few codes that
table omits, CODES_BACKEND_TABLE_OMITS), and the sha256 of the
backend's format document against the version the page was last reviewed
against. The page's prose is not checked: the sha256 makes a person read it
again when the document changes.

Each function returns its problems, one plain line each. A missing table or
section is a problem, never a pass.
"""

from __future__ import annotations

import csv
import hashlib
import re
from itertools import zip_longest

from collection_check import skill

COLUMN_TABLE = "Column"
ERROR_TABLE = "What went wrong"
BACKEND_SECTION = "Common errors"
BACKEND_TABLE = "Problem"
# Codes the backend returns for a row but its "Common errors" table omits.
# The page must explain them too. All come from _game_issue in
# apps/matches/services.py. not_won_by_two: a game such as 11-10 with a
# target of 11. The other two only for a file uploaded with a score cap:
# with a cap of 15, above_score_cap for 16-14 and capped_score_unreachable
# for 15-12.
CODES_BACKEND_TABLE_OMITS = frozenset(
    {"not_won_by_two", "above_score_cap", "capped_score_unreachable"}
)
# One code, and a note in parentheses or none: `match_number_used` (the row
# is a `duplicate`).
CODE_CELL = re.compile(rf"{skill.BACKTICKED.pattern}(?: \([^()]*\))?")


def _quoted(name: str | None) -> str:
    return "missing" if name is None else f"`{name}`"


def _check_columns(page: str, header: list[str]) -> list[str]:
    problems: list[str] = []
    names: list[str] = []
    for number, row in enumerate(skill.table(page, COLUMN_TABLE), start=1):
        found = skill.BACKTICKED.findall(row[COLUMN_TABLE])
        if not found:
            problems.append(f"row {number} of the page's column table names no column")
        names += found
    for number, (name, expected) in enumerate(zip_longest(names, header), start=1):
        if name != expected:
            problems.append(
                f"the page's column {number} is {_quoted(name)},"
                f" but the template's is {_quoted(expected)}"
            )
            break
    return problems


def _check_example(page: str, lines: list[str]) -> list[str]:
    examples = [block for block in skill.blocks(page, "the page") if block.info == "csv"]
    if not examples:
        return ["the page has no csv example"]
    problems: list[str] = []
    for example in examples:
        shown = example.text.splitlines()
        if shown[:1] != lines[:1]:
            problems.append("the page's csv example does not start with the template's header")
        if len(shown) < 2:
            problems.append("the page's csv example has no match row")
        problems += [
            f"line {number} of the page's csv example is not a line of the template"
            for number, line in enumerate(shown, start=1)
            if line not in lines
        ]
    return problems


def check_page(page: str, template: bytes) -> list[str]:
    """Every way the page's columns and example differ from the template."""
    try:
        lines = template.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        return ["the template is not UTF-8"]
    header = next(csv.reader(lines), None)
    if not header:
        return ["the template has no header"]
    problems: list[str] = []
    try:
        problems += _check_columns(page, header)
    except skill.SkillError as error:
        problems.append(f"the page: {error}")
    try:
        problems += _check_example(page, lines)
    except skill.SkillError as error:
        problems.append(str(error))
    return problems


def _codes(rows: list[dict[str, str]], name: str) -> tuple[set[str], list[str]]:
    """The codes in a table's Code column, and its problems."""
    if not rows:
        return set(), [f"{name} has no rows"]
    if "Code" not in rows[0]:
        return set(), [f"{name} has no 'Code' column"]
    codes: set[str] = set()
    problems: list[str] = []
    for number, row in enumerate(rows, start=1):
        code = CODE_CELL.fullmatch(row["Code"])
        if code is None:
            problems.append(f"row {number} of {name} does not hold one code")
        else:
            codes.add(code.group(1))
    return codes, problems


def _section(text: str, title: str) -> str:
    """The text under a `## ` heading, up to the next one."""
    lines = text.splitlines()
    if f"## {title}" not in lines:
        raise skill.SkillError(f"no section {title!r}")
    start = lines.index(f"## {title}") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "\n".join(lines[start:end])


def _check_codes(page: str, backend_format: str) -> list[str]:
    try:
        rows = skill.table(page, ERROR_TABLE)
    except skill.SkillError as error:
        return [f"the page: {error}"]
    try:
        backend_rows = skill.table(_section(backend_format, BACKEND_SECTION), BACKEND_TABLE)
    except skill.SkillError as error:
        return [f"the backend's format document: {error}"]
    codes, problems = _codes(rows, "the page's row error table")
    backend_name = f"the backend's {BACKEND_SECTION} table"
    backend_codes, backend_problems = _codes(backend_rows, backend_name)
    problems += backend_problems
    expected = backend_codes | CODES_BACKEND_TABLE_OMITS
    problems += [
        f"the page's row error table lacks the code `{code}`" for code in sorted(expected - codes)
    ]
    problems += [f"{backend_name} has no code `{code}`" for code in sorted(codes - expected)]
    return problems


def check_backend(
    page: str,
    template: bytes,
    backend_template: bytes,
    backend_format: bytes,
    format_sha256: str,
) -> list[str]:
    """Every way the page and the template differ from the backend's files."""
    problems: list[str] = []
    if template != backend_template:
        problems.append("the template is not the backend's, byte for byte")
    actual = hashlib.sha256(backend_format).hexdigest()
    if actual != format_sha256:
        problems.append(
            "the backend's docs/csv-format.md is not the version this page was last"
            " reviewed against: read its changes, update the page, then set"
            f" csv_format_sha256 in collection.toml to {actual}"
        )
    return problems + _check_codes(page, backend_format.decode("utf-8", errors="replace"))

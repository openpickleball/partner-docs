# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from typing import Any

import markdown
import pytest

from builder import openapi_markdown as om


def test_escape_keeps_code_spans_and_escapes_html() -> None:
    text = "Use `Bearer <token>`, never <b>bold</b> & co."
    assert om.escape(text) == "Use `Bearer <token>`, never &lt;b&gt;bold&lt;/b&gt; &amp; co."


def test_cell_is_one_line_with_pipes_escaped() -> None:
    assert om.cell("a |\nb") == "a \\| b"


@pytest.mark.parametrize(
    ("schema", "expected"),
    [
        ({"$ref": "#/components/schemas/MatchOut"}, "[MatchOut](#schema-MatchOut)"),
        ({"anyOf": [{"type": "string"}, {"type": "null"}]}, "string or null"),
        ({"type": "array", "items": {"type": "integer"}}, "list of integer"),
        ({"enum": ["a", "b"]}, "one of `a`, `b`"),
        ({"const": "x"}, "`x`"),
        ({"type": "string", "format": "date"}, "string (date)"),
        ({"type": "object", "additionalProperties": {"type": "string"}}, "object of string"),
        ({}, "any"),
    ],
)
def test_type_of(schema: dict[str, Any], expected: str) -> None:
    assert om.type_of(schema) == expected


def test_type_of_refuses_an_odd_schema_name() -> None:
    with pytest.raises(ValueError):
        om.type_of({"$ref": "#/components/schemas/a)(b"})


def test_rules_of() -> None:
    schema = {"minLength": 1, "maxLength": 128, "default": ""}
    assert om.rules_of(schema) == '1 to 128 characters. Default `""`.'


def test_render_page(document: dict[str, Any]) -> None:
    page = om.render(document, "v9.9.9")
    assert page.startswith("---\ndescription: ")
    assert "# API reference v9.9.9" in page
    assert "### GET `/api/v1/partner/matches/{code}` {#op-get_partner_match}" in page
    assert "[PartnerAuth](#auth-PartnerAuth) with scope `matches:read`" in page
    assert "### MatchOut {#schema-MatchOut}" in page
    assert "| `best_of` | [BestOf](#schema-BestOf) or null | No |  |" in page
    assert "| `games` | list of integer | No | At most 5 items. Default `[]`. |" in page
    assert "Type: one of `1`, `3`, `5`" in page
    assert "<script>" not in page
    assert "\\| or not." in page


def test_rendered_html_has_no_injected_tags(document: dict[str, Any]) -> None:
    html = markdown.markdown(
        om.render(document, "v9.9.9").split("---\n", 2)[2],
        extensions=["tables", "attr_list"],
    )
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "<code>Authorization: Bearer &lt;token&gt;</code>" in html
    assert 'id="schema-MatchOut"' in html

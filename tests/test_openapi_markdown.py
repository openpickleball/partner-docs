# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import copy
import re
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


def ref(name: str) -> dict[str, Any]:
    return {"$ref": f"#/components/schemas/{name}"}


def operation(operation_id: str, tag: str, scheme: str, body: str) -> dict[str, Any]:
    return {
        "operationId": operation_id,
        "tags": [tag],
        "security": [{scheme: []}],
        "requestBody": {"content": {"application/json": {"schema": ref(body)}}},
        "responses": {"204": {"description": "Done."}},
    }


@pytest.fixture
def full_document(document: dict[str, Any]) -> dict[str, Any]:
    """The small document, with the setup operations and one that partners do not use."""
    paths, components = document["paths"], document["components"]
    paths["/api/v1/apps"] = {
        "get": operation("list_rankings", "rankings", "KeyAuth", "Unreached"),
        "post": operation("register_app", "partner applications", "SessionAuth", "AppIn"),
    }
    paths["/api/v1/links"] = {
        "post": operation("create_link", "platform player links", "SessionAuth", "Tree"),
    }
    components["schemas"] |= {
        "AppIn": {"type": "object", "properties": {"site": {"anyOf": [ref("Site")]}}},
        "Site": {"type": "string"},
        "Tree": {
            "type": "object",
            "properties": {"children": {"type": "array", "items": ref("Tree")}},
        },
        "Unreached": {"type": "object", "properties": {"site": ref("OnlyUnreached")}},
        "OnlyUnreached": {"type": "string"},
    }
    for name in ("SessionAuth", "KeyAuth"):
        components["securitySchemes"][name] = {"type": "apiKey", "in": "header", "name": name}
    return document


def operation_ids(document: dict[str, Any]) -> set[str]:
    return {o["operationId"] for item in document["paths"].values() for o in item.values()}


def test_partner_document_keeps_the_partner_operations(full_document: dict[str, Any]) -> None:
    kept = om.partner_document(full_document)
    assert operation_ids(kept) == {"get_partner_match", "register_app", "create_link"}


def test_partner_document_keeps_only_what_the_operations_reach(
    full_document: dict[str, Any],
) -> None:
    components = om.partner_document(full_document)["components"]
    assert set(components["schemas"]) == {"MatchOut", "BestOf", "AppIn", "Site", "Tree"}
    assert set(components["securitySchemes"]) == {"PartnerAuth", "SessionAuth"}


def test_partner_document_does_not_change_its_input(full_document: dict[str, Any]) -> None:
    before = copy.deepcopy(full_document)
    om.partner_document(full_document)
    assert full_document == before


def test_partner_document_reads_the_security_of_the_document(
    full_document: dict[str, Any],
) -> None:
    """An operation with no security of its own takes the document's."""
    full_document["security"] = [{"PartnerAuth": []}]
    assert "health" in operation_ids(om.partner_document(full_document))


@pytest.mark.parametrize(
    ("path", "method", "missing"),
    [
        ("/api/v1/partner/matches/{code}", "get", "PartnerAuth"),
        ("/api/v1/apps", "post", "partner applications"),
        ("/api/v1/links", "post", "platform player links"),
    ],
)
def test_partner_document_fails_when_a_rule_selects_nothing(
    full_document: dict[str, Any], path: str, method: str, missing: str
) -> None:
    full_document["paths"][path][method] |= {"tags": ["renamed"], "security": [{"KeyAuth": []}]}
    with pytest.raises(ValueError, match=missing):
        om.partner_document(full_document)


def test_render_partner(full_document: dict[str, Any]) -> None:
    section = om.render_partner(full_document, ("v9.9.9", "v9.9.8"), "https://x.test/api/")
    assert section.startswith("# API reference v9.9.9: partner operations\n")
    assert "https://github.com/openpickleball/backend/releases/tag/v9.9.9" in section
    assert "LICENSE-APACHE" in section
    assert "Made up for tests. &lt;script&gt;" in section
    for tag in ("v9.9.9", "v9.9.8"):
        assert f"(https://x.test/api/{tag}/)" in section
        assert f"(https://x.test/api/{tag}/openapi.json)" in section
    intro = section[: section.index("Made up for tests.")]
    assert "`SessionTokenAuth` or `SessionAuth`" in intro
    assert "signed in to an OPEN account, not a partner token" in intro
    assert "(https://api.openpb.org/_allauth/openapi.html)" in intro
    assert "guides/" not in intro
    assert "{#op-register_app}" in section
    assert "list_rankings" not in section
    links = set(re.findall(r"\]\(#([^)]+)\)", section))
    headings = set(re.findall(r"\{#([^}]+)\}", section))
    assert {"schema-Tree", "auth-SessionAuth"} <= links <= headings

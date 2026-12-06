# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from typing import Any

import pytest


@pytest.fixture
def document() -> dict[str, Any]:
    """A small made-up OpenAPI document, with placeholder values only."""
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "OPEN API",
            "version": "9.9.9",
            "description": "Made up for tests. <script>alert(1)</script>",
        },
        "paths": {
            "/api/v1/partner/matches/{code}": {
                "get": {
                    "operationId": "get_partner_match",
                    "summary": "Get Partner Match",
                    "description": "Send `Authorization: Bearer <token>`.",
                    "tags": ["partner"],
                    "security": [{"PartnerAuth": ["matches:read"]}],
                    "parameters": [
                        {
                            "name": "code",
                            "in": "path",
                            "required": True,
                            "description": "An OPEN Code, such as M-7K3M-QX9H | or not.",
                            "schema": {"type": "string", "maxLength": 20},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "OK",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/MatchOut"}
                                }
                            },
                        },
                        "404": {"description": "Not found."},
                    },
                }
            },
            "/api/v1/health": {
                "get": {
                    "operationId": "health",
                    "tags": ["health"],
                    "responses": {"200": {"description": "OK"}},
                }
            },
        },
        "components": {
            "schemas": {
                "MatchOut": {
                    "type": "object",
                    "description": "A made-up match.",
                    "required": ["code"],
                    "properties": {
                        "code": {"type": "string", "description": "Its OPEN Code."},
                        "best_of": {
                            "anyOf": [{"$ref": "#/components/schemas/BestOf"}, {"type": "null"}]
                        },
                        "games": {
                            "type": "array",
                            "items": {"type": "integer"},
                            "maxItems": 5,
                            "default": [],
                        },
                    },
                },
                "BestOf": {"enum": [1, 3, 5], "type": "integer", "title": "BestOf"},
            },
            "securitySchemes": {
                "PartnerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "description": "An access token, `Bearer <token>`.",
                }
            },
        },
    }

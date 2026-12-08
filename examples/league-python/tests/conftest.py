# SPDX-License-Identifier: Apache-2.0
"""A fake OPEN partner API on httpx.MockTransport, and a fake clock.

The fake answers only what the example calls, in the shapes the backend's
OpenAPI document gives. Every value is made up.
"""

from __future__ import annotations

import base64
import json
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from typing import Any

import httpx
import pytest

from league_example.client import OpenClient
from league_example.config import Config

BASE_URL = "http://open.test"
CLIENT_ID = "made-up-client"
CLIENT_SECRET = "made-up-secret-value"
ORGANIZER = "G-7K3M-QX9H"
EVENT = "E-3W1Y-K8BB"
LINKED = {f"sandbox-player-{n}" for n in range(1, 9)}


@dataclass
class FakeClock:
    now: float = 1000.0
    slept: list[float] = field(default_factory=list)

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.now += seconds


def rating(**changes: Any) -> dict[str, Any]:
    value: dict[str, Any] = {
        "rating": 3.569,
        "reliability": 13.8,
        "reliability_level": "new",
        "imported_reliability": None,
        "provisional": False,
        "established": False,
        "demonstration": True,
        "official": True,
        "spec_version": "1.0.0rc1",
        "updated_at": "2026-12-08T01:18:33.965Z",
        "matches_played": 2,
        "last_played": "2026-11-14",
        "percentile": None,
    }
    value.update(changes)
    return value


@dataclass
class FakeOpen:
    """The partner API, as far as the example uses it."""

    clock: FakeClock
    organizers: list[dict[str, Any]] = field(
        default_factory=lambda: [
            {
                "organizer": ORGANIZER,
                "relation": "grant",
                "verified": True,
                "granted_at": "2026-11-01T00:00:00Z",
            }
        ]
    )
    linked: set[str] = field(default_factory=lambda: set(LINKED))
    expires_in: int = 3600
    # Answers given before any handling, one per request: a Retry-After
    # value (None for no header) gives a 429.
    throttle: list[str | None] = field(default_factory=list)
    # The same, for the requests to one path only.
    throttle_on: dict[str, list[str | None]] = field(default_factory=dict)
    # How many API requests answer 401 whatever the token.
    unauthorized: int = 0
    # The largest page the list operation answers, to test paging.
    page_size: int = 100
    # external_ids the bulk submit refuses as already recorded although
    # the check passed them (a match recorded between the two).
    raced: set[str] = field(default_factory=set)
    # Called when the fake answers 401, to change what comes next.
    on_unauthorized: Callable[[], None] | None = None
    # 200 answers of the wrong shape, by path.
    shapes: dict[str, Any] = field(default_factory=dict)
    # A 200 API answer whose body is not JSON.
    not_json: bool = False
    # A token answer without expires_in.
    token_without_expiry: bool = False
    requests: list[httpx.Request] = field(default_factory=list)
    tokens: dict[str, float] = field(default_factory=dict)
    token_requests: int = 0
    # Every stored match row, in the order recorded.
    rows: list[dict[str, Any]] = field(default_factory=list)

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        queue = self.throttle_on.get(request.url.path) or self.throttle
        if queue:
            retry_after = queue.pop(0)
            # Latin-1 bytes, as on the wire, so a test can send any header value.
            headers: dict[bytes, bytes] = {}
            if retry_after is not None:
                headers[b"Retry-After"] = retry_after.encode("latin-1")
            return httpx.Response(
                429,
                headers=headers,
                json={"code": "throttled", "message": "Too many requests.", "errors": []},
            )
        if request.url.path == "/oauth/token/":
            return self.token(request)
        authorization = request.headers.get("Authorization", "")
        token = authorization.removeprefix("Bearer ")
        if self.unauthorized > 0 or self.tokens.get(token, 0.0) <= self.clock.now:
            self.unauthorized = max(self.unauthorized - 1, 0)
            if self.on_unauthorized is not None:
                self.on_unauthorized()
            return httpx.Response(
                401, json={"code": "unauthorized", "message": "Not signed in.", "errors": []}
            )
        if self.not_json:
            return httpx.Response(200, text="<html>maintenance</html>")
        if request.url.path in self.shapes:
            return httpx.Response(200, json=self.shapes[request.url.path])
        route = (request.method, request.url.path)
        if route == ("GET", "/api/v1/partner/organizers"):
            return httpx.Response(200, json=self.organizers)
        if route == ("POST", "/api/v1/partner/ratings/lookup"):
            return self.lookup(json.loads(request.content))
        if route == ("POST", "/api/v1/partner/matches/bulk/check"):
            return self.bulk(json.loads(request.content), record=False)
        if route == ("POST", "/api/v1/partner/matches/bulk"):
            return self.bulk(json.loads(request.content), record=True)
        if route == ("GET", "/api/v1/partner/matches"):
            return self.list_matches(request)
        return httpx.Response(404, json={"code": "not_found", "message": "No.", "errors": []})

    def token(self, request: httpx.Request) -> httpx.Response:
        self.token_requests += 1
        expected = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
        form = dict(httpx.QueryParams(request.content.decode()))
        if request.headers.get("Authorization") != f"Basic {expected}":
            return httpx.Response(401, json={"error": "invalid_client"})
        if form.get("grant_type") != "client_credentials":
            return httpx.Response(400, json={"error": "unsupported_grant_type"})
        token = f"token-{self.token_requests}"
        self.tokens[token] = self.clock.now + self.expires_in
        if self.token_without_expiry:
            return httpx.Response(200, json={"access_token": token, "token_type": "Bearer"})
        return httpx.Response(
            200,
            json={
                "access_token": token,
                "expires_in": self.expires_in,
                "token_type": "Bearer",
                "scope": form.get("scope", ""),
            },
        )

    def revoke_tokens(self) -> None:
        self.tokens.clear()

    def lookup(self, body: dict[str, Any]) -> httpx.Response:
        assert body["organizer"] == ORGANIZER
        assert len(body["platform_player_id"]) <= 100
        results = []
        for number, platform_id in enumerate(body["platform_player_id"], start=1):
            found = platform_id in self.linked
            results.append(
                {
                    "player": None,
                    "platform_player_id": platform_id,
                    "found": found,
                    "code": f"P-TEST-{number:04d}" if found else None,
                    "profile_url": None,
                    "ratings": {"doubles": rating()} if found else {},
                }
            )
        return httpx.Response(200, json={"demonstration": True, "results": results})

    def stored(self, external_id: str) -> dict[str, Any] | None:
        for row in self.rows:
            if row["external_id"] == external_id and row["correction"] is None:
                return row
        return None

    def bulk(self, body: dict[str, Any], *, record: bool) -> httpx.Response:
        assert 1 <= len(body["matches"]) <= 100
        passed: list[dict[str, Any]] = []
        failed: list[dict[str, Any]] = []
        for index, match in enumerate(body["matches"]):
            external_id = match["external_id"]
            existing = self.stored(external_id)
            if existing is None and record and external_id in self.raced:
                existing = self.record(match)
            if existing is not None:
                failed.append(
                    {
                        "external_id": external_id,
                        "code": "duplicate_match",
                        "message": "This match is already recorded.",
                        "errors": [
                            {
                                "field": f"body.matches.{index}.external_id",
                                "code": "duplicate_external_id",
                                "message": "This external ID is already recorded.",
                                "existing_code": existing["code"],
                            }
                        ],
                    }
                )
                continue
            unmapped = [
                (team, slot)
                for team in ("team_a", "team_b")
                for slot, player in enumerate(match[team])
                if player["platform_player_id"] not in self.linked
            ]
            if unmapped:
                team, slot = unmapped[0]
                failed.append(
                    {
                        "external_id": external_id,
                        "code": "validation_error",
                        "message": "The request is not valid.",
                        "errors": [
                            {
                                "field": f"body.matches.{index}.{team}.{slot}",
                                "code": "unmapped_player",
                                "message": "No confirmed mapping links this platform "
                                "player ID to an OPEN player.",
                            }
                        ],
                    }
                )
                continue
            if record:
                passed.append({"external_id": external_id, "code": self.record(match)["code"]})
            else:
                passed.append({"external_id": external_id})
        if record:
            return httpx.Response(200, json={"succeeded": passed, "failed": failed})
        return httpx.Response(200, json={"passed": passed, "failed": failed})

    def record(self, match: dict[str, Any]) -> dict[str, Any]:
        row = {
            "code": f"M-TEST-{len(self.rows) + 1:04d}",
            "external_id": match["external_id"],
            "status": "confirmed",
            "held": False,
            "correction": None,
            "event": match.get("event"),
        }
        self.rows.append(row)
        return row

    def correct(self, external_id: str) -> str:
        """Void the stored match and record a correction, as a PATCH would."""
        old = self.stored(external_id)
        assert old is not None
        new = self.record({"external_id": external_id, "event": old["event"]})
        old["status"] = "voided"
        old["correction"] = new["code"]
        return str(new["code"])

    def list_matches(self, request: httpx.Request) -> httpx.Response:
        params = request.url.params
        wanted = params.get_list("external_id")
        assert 1 <= len(wanted) <= 100
        limit = int(params.get("limit", "50"))
        assert limit <= 100
        offset = int(params.get("offset", "0"))
        rows = [row for row in reversed(self.rows) if row["external_id"] in wanted]
        page = rows[offset : offset + min(limit, self.page_size)]
        return httpx.Response(200, json={"count": len(rows), "items": page})

    def sent(self, method: str, path: str) -> list[httpx.Request]:
        return [r for r in self.requests if r.method == method and r.url.path == path]


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def fake(clock: FakeClock) -> FakeOpen:
    return FakeOpen(clock=clock)


@pytest.fixture
def config() -> Config:
    return Config(
        base_url=BASE_URL,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        organizer=ORGANIZER,
        event=EVENT,
    )


@pytest.fixture
def client(fake: FakeOpen, clock: FakeClock, config: Config) -> Iterator[OpenClient]:
    with httpx.Client(base_url=BASE_URL, transport=httpx.MockTransport(fake.handler)) as http:
        yield OpenClient(config, http, clock=clock, sleep=clock.sleep)

# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import logging

import httpx
import pytest

from league_example.client import ApiError, OpenClient, Throttled
from league_example.config import Config
from tests.conftest import BASE_URL, CLIENT_SECRET, FakeClock, FakeOpen

ORGANIZERS = "/api/v1/partner/organizers"


def test_one_token_serves_many_requests(client: OpenClient, fake: FakeOpen) -> None:
    for _ in range(3):
        client.get(ORGANIZERS)
    assert fake.token_requests == 1


def test_the_token_request_names_the_scopes(client: OpenClient, fake: FakeOpen) -> None:
    client.get(ORGANIZERS)
    form = dict(httpx.QueryParams(fake.sent("POST", "/oauth/token/")[0].content.decode()))
    assert form == {
        "grant_type": "client_credentials",
        "scope": "matches:read matches:write ratings:read",
    }


def test_a_short_token_is_renewed_a_quarter_before_it_expires(
    client: OpenClient, fake: FakeOpen, clock: FakeClock
) -> None:
    fake.expires_in = 60
    client.get(ORGANIZERS)
    clock.now += 44
    client.get(ORGANIZERS)
    assert fake.token_requests == 1
    clock.now += 2
    client.get(ORGANIZERS)
    assert fake.token_requests == 2
    # The renewed token was asked for before the first one expired.
    assert fake.sent("GET", ORGANIZERS)[-1].headers["Authorization"] == "Bearer token-2"


def test_an_hour_token_is_renewed_a_minute_before_it_expires(
    client: OpenClient, fake: FakeOpen, clock: FakeClock
) -> None:
    client.get(ORGANIZERS)
    clock.now += 3539
    client.get(ORGANIZERS)
    assert fake.token_requests == 1
    clock.now += 2
    client.get(ORGANIZERS)
    assert fake.token_requests == 2


def test_a_401_gets_one_new_token_and_one_resend(client: OpenClient, fake: FakeOpen) -> None:
    client.get(ORGANIZERS)
    fake.revoke_tokens()
    assert client.get(ORGANIZERS)[0]["verified"] is True
    assert fake.token_requests == 2
    assert len(fake.sent("GET", ORGANIZERS)) == 3


def test_a_second_401_stops(client: OpenClient, fake: FakeOpen) -> None:
    fake.unauthorized = 2
    with pytest.raises(ApiError) as raised:
        client.get(ORGANIZERS)
    assert raised.value.status == 401
    assert raised.value.code == "unauthorized"
    assert len(fake.sent("GET", ORGANIZERS)) == 2


def test_a_429_waits_retry_after_then_sends_once_more(
    client: OpenClient, fake: FakeOpen, clock: FakeClock
) -> None:
    client.get(ORGANIZERS)
    fake.throttle = ["7"]
    assert client.get(ORGANIZERS)[0]["verified"] is True
    assert clock.slept == [7]
    assert len(fake.sent("GET", ORGANIZERS)) == 3


def test_a_second_429_stops_without_a_second_wait(
    client: OpenClient, fake: FakeOpen, clock: FakeClock
) -> None:
    client.get(ORGANIZERS)
    fake.throttle = ["7", "7"]
    with pytest.raises(Throttled):
        client.get(ORGANIZERS)
    assert clock.slept == [7]


@pytest.mark.parametrize("retry_after", [None, "soon", "-3", "2.5"])
def test_a_missing_or_unreadable_retry_after_stops_without_waiting(
    client: OpenClient, fake: FakeOpen, clock: FakeClock, retry_after: str | None
) -> None:
    client.get(ORGANIZERS)
    fake.throttle = [retry_after]
    with pytest.raises(Throttled):
        client.get(ORGANIZERS)
    assert clock.slept == []


def test_a_retry_after_over_the_cap_stops_without_waiting(
    fake: FakeOpen, clock: FakeClock, config: Config
) -> None:
    transport = httpx.MockTransport(fake.handler)
    with httpx.Client(base_url=BASE_URL, transport=transport) as http:
        client = OpenClient(config, http, max_wait=30, clock=clock, sleep=clock.sleep)
        fake.throttle = ["31"]
        with pytest.raises(Throttled, match="31"):
            client.get(ORGANIZERS)
    assert clock.slept == []


def test_the_token_endpoint_429_is_waited_for_too(
    client: OpenClient, fake: FakeOpen, clock: FakeClock
) -> None:
    fake.throttle = ["4"]
    client.get(ORGANIZERS)
    assert clock.slept == [4]
    assert fake.token_requests == 1


def test_a_refused_token_request_stops(fake: FakeOpen, clock: FakeClock, config: Config) -> None:
    transport = httpx.MockTransport(fake.handler)
    wrong = Config(**{**config.__dict__, "client_secret": "wrong"})
    with httpx.Client(base_url=BASE_URL, transport=transport) as http:
        client = OpenClient(wrong, http, clock=clock, sleep=clock.sleep)
        with pytest.raises(ApiError) as raised:
            client.get(ORGANIZERS)
    assert raised.value.code == "invalid_client"


def test_an_error_answer_keeps_its_code_and_message(client: OpenClient) -> None:
    with pytest.raises(ApiError) as raised:
        client.get("/api/v1/partner/nothing")
    assert (raised.value.status, raised.value.code) == (404, "not_found")


def test_no_secret_or_token_is_logged(
    client: OpenClient, fake: FakeOpen, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    fake.throttle = ["1"]
    client.get(ORGANIZERS)
    fake.revoke_tokens()
    client.get(ORGANIZERS)
    assert CLIENT_SECRET not in caplog.text
    assert "token-1" not in caplog.text
    assert "token-2" not in caplog.text


def test_one_429_wait_per_call_across_the_401_resend(
    client: OpenClient, fake: FakeOpen, clock: FakeClock
) -> None:
    client.get(ORGANIZERS)
    fake.throttle_on = {ORGANIZERS: ["3"]}
    fake.unauthorized = 1

    def throttle_again() -> None:
        fake.throttle_on = {ORGANIZERS: ["3"]}

    # 429, then 401 on the resend, then 429 again after the new token.
    fake.on_unauthorized = throttle_again
    sends = len(fake.sent("GET", ORGANIZERS))
    with pytest.raises(Throttled):
        client.get(ORGANIZERS)
    assert clock.slept == [3]
    assert len(fake.sent("GET", ORGANIZERS)) - sends == 3


def test_a_retry_after_of_non_ascii_digits_stops_without_waiting(
    client: OpenClient, fake: FakeOpen, clock: FakeClock
) -> None:
    client.get(ORGANIZERS)
    fake.throttle = ["²"]
    with pytest.raises(Throttled):
        client.get(ORGANIZERS)
    assert clock.slept == []


def test_an_answer_that_is_not_json_stops(client: OpenClient, fake: FakeOpen) -> None:
    client.get(ORGANIZERS)
    fake.not_json = True
    with pytest.raises(ApiError, match="not JSON"):
        client.get(ORGANIZERS)


def test_a_token_answer_without_expires_in_stops(client: OpenClient, fake: FakeOpen) -> None:
    fake.token_without_expiry = True
    with pytest.raises(ApiError, match="token"):
        client.get(ORGANIZERS)


@pytest.mark.parametrize("retry_after", ["1234567890", "9" * 5000])
def test_a_retry_after_of_too_many_digits_stops_without_waiting(
    client: OpenClient, fake: FakeOpen, clock: FakeClock, retry_after: str
) -> None:
    client.get(ORGANIZERS)
    fake.throttle = [retry_after]
    with pytest.raises(Throttled):
        client.get(ORGANIZERS)
    assert clock.slept == []

# SPDX-License-Identifier: Apache-2.0
"""A small client for the OPEN partner API.

It follows the integration guide's rules:

- One token, reused until it is close to expiry, then a new one is asked
  for before the old one expires. The client credentials grant gives no
  refresh token, so a new token is asked for the same way.
- After a 401 from the API, one new token and one resend. A second 401
  stops.
- After a 429, wait the Retry-After seconds, then send the same request
  once more. One wait per call in total, across the resend after a 401:
  a second 429 stops. No loop.

Neither the client secret nor a token is ever logged.
"""

from __future__ import annotations

import logging
import math
import time
from collections.abc import Callable
from typing import Any

import httpx

from league_example.config import Config

logger = logging.getLogger(__name__)

TOKEN_PATH = "/oauth/token/"
SCOPE = "matches:read matches:write ratings:read"
DEFAULT_MAX_WAIT = 300.0

# Query parameters as pairs, so a name such as external_id can repeat.
Params = list[tuple[str, str | int | float | bool | None]]


class ApiError(Exception):
    """OPEN refused a request. `code` is the stable error code to branch on."""

    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(f"{status} {code}: {message}")
        self.status = status
        self.code = code
        self.message = message


class Throttled(ApiError):
    """A 429 the client will not wait for, or a second 429 after a wait."""


def _json(response: httpx.Response) -> Any:
    """A success answer's JSON body. A body that is not JSON stops the run."""
    try:
        return response.json()
    except ValueError as error:
        raise ApiError(
            response.status_code, "invalid_response", "OPEN's answer is not JSON."
        ) from error


def _error(response: httpx.Response) -> ApiError:
    """Read an error answer: the API's ErrorResponse or OAuth's error format."""
    try:
        body = response.json()
    except ValueError:
        body = None
    code, message = "unknown", response.reason_phrase
    if isinstance(body, dict):
        if isinstance(body.get("code"), str):
            code = body["code"]
            message = str(body.get("message", message))
        elif isinstance(body.get("error"), str):
            code = body["error"]
            message = str(body.get("error_description", message))
    return ApiError(response.status_code, code, message)


class OpenClient:
    """Sends partner API requests with a cached token."""

    def __init__(
        self,
        config: Config,
        http: httpx.Client,
        *,
        max_wait: float = DEFAULT_MAX_WAIT,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._config = config
        self._http = http
        self._max_wait = max_wait
        self._clock = clock
        self._sleep = sleep
        self._token: str | None = None
        self._renew_at = 0.0

    def get(self, path: str, params: Params | None = None) -> Any:
        return self._call("GET", path, params=params)

    def post(self, path: str, body: dict[str, Any]) -> Any:
        return self._call("POST", path, body=body)

    def _call(
        self,
        method: str,
        path: str,
        *,
        params: Params | None = None,
        body: dict[str, Any] | None = None,
    ) -> Any:
        def attempt() -> httpx.Response:
            # The token is read at each attempt, so a resend after a long
            # wait gets a new token when the old one is close to expiry.
            headers = {"Authorization": f"Bearer {self._access_token()}"}
            return self._http.request(method, path, params=params, json=body, headers=headers)

        # One 429 wait and one new token after a 401, in total for the call.
        waited = renewed = False
        while True:
            response = attempt()
            if response.status_code == 429:
                if waited:
                    raise Throttled(
                        429, "throttled", "A second 429 after the wait, so the run stops."
                    )
                self._wait(response)
                waited = True
            elif response.status_code == 401 and not renewed:
                logger.info("OPEN answered 401: getting a new token and sending once more.")
                self._token = None
                renewed = True
            else:
                break
        if response.is_error:
            raise _error(response)
        return _json(response)

    def _access_token(self) -> str:
        if self._token is not None and self._clock() < self._renew_at:
            return self._token

        def attempt() -> httpx.Response:
            return self._http.post(
                TOKEN_PATH,
                data={"grant_type": "client_credentials", "scope": SCOPE},
                auth=(self._config.client_id, self._config.client_secret),
            )

        response = attempt()
        if response.status_code == 429:
            self._wait(response)
            response = attempt()
            if response.status_code == 429:
                raise Throttled(429, "throttled", "A second 429 after the wait, so the run stops.")
        if response.is_error:
            raise _error(response)
        answer = _json(response)
        try:
            expires_in = float(answer["expires_in"])
            token = answer["access_token"]
        except (KeyError, TypeError, ValueError) as error:
            raise ApiError(
                response.status_code, "invalid_response", "The token answer is incomplete."
            ) from error
        if not isinstance(token, str) or not math.isfinite(expires_in) or expires_in <= 0:
            raise ApiError(
                response.status_code, "invalid_response", "The token answer is not valid."
            )
        # Renew before expiry: a minute early, or a quarter of the lifetime
        # for a short token, so a request never carries an expired token.
        self._renew_at = self._clock() + expires_in - min(60.0, expires_in / 4)
        self._token = token
        logger.info("Got a new access token, valid for %d seconds.", expires_in)
        return self._token

    def _wait(self, response: httpx.Response) -> None:
        """Wait the Retry-After seconds of a 429, or stop when it cannot be waited for."""
        retry_after = response.headers.get("Retry-After", "")
        # 1 to 9 ASCII digits: a longer value is over any cap, and int() refuses
        # a very long one.
        if not (retry_after.isascii() and retry_after.isdigit() and len(retry_after) <= 9):
            raise Throttled(429, "throttled", "OPEN sent no usable Retry-After, so the run stops.")
        wait = int(retry_after)
        if wait > self._max_wait:
            raise Throttled(
                429,
                "throttled",
                f"Retry-After is {wait} seconds, over the {self._max_wait:g} second cap.",
            )
        logger.info("OPEN answered 429: waiting %d seconds as Retry-After asks.", wait)
        self._sleep(wait)

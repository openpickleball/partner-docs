---
description: Install OPEN's Python or TypeScript client, read a rating in the sandbox, and handle errors by code. The clients take care of access tokens and of waiting after a 429.
---

# Client libraries

OPEN publishes a client for Python and one for TypeScript. Each gives your platform typed calls for every partner operation of the [API release it was built from](#versions), and does three things you would otherwise write yourself:

- It gets an access token, uses it until shortly before it expires, and gets a new one once after a 401.
- It waits `Retry-After` once after a 429.
- It raises one error type, with OPEN's stable `code`, when OPEN refuses a request.

You do not need a client to use OPEN. Every step of the [integration guide](integration.md) works with any HTTP library.

!!! warning "Pilot ratings only"

    No OPEN rating is live. Every rating the API serves is a pilot rating (`demonstration: true`): it is for testing and can change. Do not show it to players as an OPEN rating.

!!! warning "The clients are behind the current release"

    Neither client, at version 0.2.0, has `POST /api/v1/rating-cards` or the `include_peaks` option of release v0.3.0. Call those with any HTTP library.

    Version 0.2.0 of the Python client also cannot read a rating from that release, in the sandbox or in production. The answer no longer has a field that this version expects, so each call that reads ratings or a rating history raises `OpenError` with the message "OPEN answered 200 with a body this client cannot read." Until version 0.3.0 of the client is out, read ratings with any HTTP library, as in the [quick start](quick-start.md#step-1-read-a-rating). The TypeScript client can read them.

## Before you start

- Any app that shows an OPEN rating must show its reliability next to it, and label a rating that is not `established` as provisional. See [Showing OPEN ratings](integration.md#showing-open-ratings).
- The clients send your client secret, so use them on your server only. Never put the secret in a browser or a mobile app.
- Start the [partner sandbox](sandbox.md) and keep the values it prints in your shell, as the [quick start](quick-start.md#before-step-1-start-the-sandbox-and-get-a-token) shows: `OPEN_BASE_URL`, `CLIENT_ID`, `CLIENT_SECRET`, and `PLAYER`.

## Python

You need Python 3.11 or newer. Install [openpickleball-client](https://pypi.org/project/openpickleball-client/):

```bash
pip install openpickleball-client
```

Read a rating:

```python
import os
from openpickleball_client import OpenClient
from openpickleball_client.api.partner import get_partner_player_ratings

url = os.environ["OPEN_BASE_URL"]
key, secret = os.environ["CLIENT_ID"], os.environ["CLIENT_SECRET"]
client = OpenClient(client_id=key, client_secret=secret, scopes=["ratings:read"], base_url=url)
player = get_partner_player_ratings.sync(os.environ["PLAYER"], client=client)
for name, rating in player.ratings.additional_properties.items():
    print(name, rating.rating, "reliability", rating.reliability, "(pilot rating)")
```

Each operation is a module with its operation ID as its name. The modules are in `openpickleball_client.api.partner`, and the three for a player's token (such as `get_linked_player`) are in `openpickleball_client.api.log_in_with_open`. `sync` returns the answer, and `asyncio` does the same for `await`.

Handle an error by its `code`:

```python
from openpickleball_client import OpenError, OpenRateLimitError

try:
    player = get_partner_player_ratings.sync("P-7K3M-QX9H", client=client)
except OpenRateLimitError as error:
    print("Try again in", error.retry_after, "seconds")
except OpenError as error:
    print(error.status, error.code, error.message)
```

## TypeScript

You need Node 22.18 or newer, and a project that uses ES modules. To compile the example, the project also needs `@types/node`. Install [@openpickleball/client](https://www.npmjs.com/package/@openpickleball/client):

```bash
npm install @openpickleball/client
```

Read a rating:

```ts
import { createOpenClient } from "@openpickleball/client";

const { CLIENT_ID = "", CLIENT_SECRET = "", OPEN_BASE_URL = "", PLAYER = "" } = process.env;
const credentials = { clientId: CLIENT_ID, clientSecret: CLIENT_SECRET, scopes: ["ratings:read"] };
const open = createOpenClient({ ...credentials, baseUrl: OPEN_BASE_URL });
const params = { path: { code: PLAYER } };
const { data } = await open.GET("/api/v1/partner/players/{code}/ratings", { params });
for (const [format, rating] of Object.entries(data.ratings)) {
  console.log(format, rating.rating, "reliability", rating.reliability, "(pilot rating)");
}
```

Call an operation by its method and path, as the [API reference](../api/index.md) writes them.

Handle an error by its `code`:

```ts
import { OpenError, OpenRateLimitError } from "@openpickleball/client";

try {
  await open.GET("/api/v1/partner/players/{code}/ratings", { params });
} catch (error) {
  if (error instanceof OpenRateLimitError) {
    console.log("Try again in", error.retryAfter, "seconds");
  } else if (error instanceof OpenError) {
    console.log(error.status, error.code, error.message);
  } else {
    throw error;
  }
}
```

## What both clients do

- **Errors.** Compare `code`, never `message`. The [error codes](../error-codes.md) page says what each one means. The token endpoint's errors use the same type. `code` is empty (`None` or `undefined`) when the answer was not in OPEN's error format, such as a proxy's error page.
- **Network failures.** A timeout or a failed connection is not an `OpenError`. Python raises an `httpx2.TransportError`. TypeScript throws a `TypeError`, or a `DOMException` named `TimeoutError`.
- **Waiting.** A call waits once at most, for up to 60 seconds. You can change that limit with `max_wait_seconds` in Python or `maxWaitSeconds` in TypeScript. A longer wait, or a second 429, is an error.
- **Nothing else is sent again.** After a timeout or a server error, OPEN may or may not have handled the request. Within 30 days of the date played, submit the match again with the same `external_id`: OPEN never records one twice. A `duplicate_match` error whose `errors` hold `duplicate_external_id` then means the first request was recorded. Before you repeat a correction or a void, read the match first. [Idempotency](integration.md#idempotency) has the full rules.
- **One client for your whole app.** Make it once and keep it, so it uses its token again.
- **Log in with OPEN.** For a request that needs a player's token, make a client with that token in place of your credentials: `access_token` in Python, `accessToken` in TypeScript. The client never refreshes a player's token. Your platform does that, where it stores the token.
- **New values.** OPEN may add a value to an answer's enum at any time. The clients pass it on as it is, so handle values you do not know.

In production, leave out the base URL: the clients use `https://api.openpb.org`.

## Versions

A client has the version of the OPEN API release it was built from: version 0.2.0 matches [release v0.2.0](https://github.com/openpickleball/backend/releases/tag/v0.2.0). A new client follows each API release, usually within a day or two, though a release can be skipped. The [versioning policy](../versioning.md) says what can change and how much notice you get.

Both packages are published with signed provenance, which names the workflow and the commit they were built from. The code is in the [clients repository](https://github.com/openpickleball/clients), under Apache-2.0. The Python package also holds code from its generator's templates, under the MIT License. Report a problem in that repository. Never put a real secret or real player data in an issue.

---
description: The request limits, page sizes, body size, and token lifetimes of the OPEN partner API, and what your code should do when it reaches one.
---

# Limits

Each application can send 120 API requests a minute and 10,000 a day by default. Past a limit, OPEN answers 429 with a `Retry-After` header: wait that many seconds, then send the request again.

The numbers on this page are the defaults of the backend release [v0.3.0](api/index.md). OPEN can change them without a new release, so build on `Retry-After` and the `expires_in` of each token, not on the numbers.

## Defaults

| Limit | Default | Backend setting |
| --- | --- | --- |
| API requests a minute, for each application | 120 requests | `API_PARTNER_THROTTLE_PER_MINUTE` |
| API requests a day, for each application | 10,000 requests | `API_PARTNER_THROTTLE_PER_DAY` |
| Requests a minute to the `/oauth/` endpoints, for each client IP address | 30 requests | `OAUTH_TOKEN_THROTTLE_PER_MINUTE` |
| Requests a day to the `/oauth/` endpoints, for each client IP address | 1,000 requests | `OAUTH_TOKEN_THROTTLE_PER_DAY` |
| How long an access token lasts | 3,600 seconds (one hour) | `OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS` |
| How long a refresh token lasts after its access token expires | 30 days | `OAUTH_REFRESH_TOKEN_EXPIRE_DAYS` |
| How long your old client secret still works after you rotate it | 24 hours | `PARTNER_CLIENT_SECRET_OVERLAP_HOURS` |
| Applications one account may own, revoked ones not counted | 5 applications | `PARTNER_APPLICATIONS_PER_ACCOUNT` |
| Webhook endpoints one application may keep, turned off ones counted | 5 endpoints | `WEBHOOK_ENDPOINTS_PER_APPLICATION` |
| Webhook URL checks a minute, for each application | 5 checks | `API_WEBHOOK_URL_CHECK_THROTTLE_PER_MINUTE` |
| Webhook URL checks a day, for each application | 50 checks | `API_WEBHOOK_URL_CHECK_THROTTLE_PER_DAY` |
| How long your old webhook signing secret stays valid after you rotate it | 24 hours | `WEBHOOK_SECRET_OVERLAP_HOURS` |
| Rating cards a minute, for each visitor's IP address | 300 cards | `EMBED_CARD_THROTTLE_PER_MINUTE` |
| Rating cards a day, for each visitor's IP address | 20,000 cards | `EMBED_CARD_THROTTLE_PER_DAY` |

Each refresh gives a new refresh token with a new 30 days. There is no limit on the total, so a player stays linked for as long as your application keeps refreshing.

## How requests are counted

There are two separate budgets for your requests.

- **The API.** Every token of your application spends the same budget, players' tokens from Log in with OPEN included. More tokens do not give you more requests.
- **The `/oauth/` endpoints.** `/oauth/token/`, `/oauth/revoke_token/`, and `/oauth/authorize/` share one budget for each client IP address. Keep an access token until it expires instead of asking for one per request.

A bulk request or a bulk check counts as one request, however many matches it holds. So does a rating lookup, however many players it names. Use them when you have many matches or players.

Registering a webhook endpoint, or changing its URL, makes OPEN check the URL. These checks have the lower limit in the table, beside the API budget.

Asking for rating cards with `POST /api/v1/rating-cards` counts as one request to the API, however many players it names. Loading a card spends none of your budget: each visitor's browser loads it, and the two limits in the table count for that visitor's IP address. Past them, the card says "Rating not available".

The windows are fixed: each minute, and each day from midnight UTC. A budget comes back in full when the next window starts.

## Matches, players, and pages

| Request | What is limited | Default | Most |
| --- | --- | --- | --- |
| `POST /api/v1/partner/matches/bulk` | Matches in one request | None | 100 |
| `POST /api/v1/partner/matches/bulk/check` | Matches in one request | None | 100 |
| `POST /api/v1/partner/ratings/lookup` | OPEN Codes and platform player IDs in total, repeats counted | None | 100 |
| `GET /api/v1/partner/matches` | Matches on one page (`limit`) | 20 | 100 |
| `GET /api/v1/partner/clubs` | Clubs on one page (`limit`) | 20 | 100 |
| `GET /api/v1/partner/players/{code}/rating-history` | Changes on one page (`limit`) | 20 | 100 |

`POST /api/v1/rating-cards` takes 1 to 100 OPEN Codes, repeats counted. Each `card` value it answers works for one hour.

`GET /api/v1/partner/ratings` takes as many players as the `POST` lookup. The `external_id` filter of the match list takes up to 100 IDs.

A list over its limit gets 422 [`validation_error`](error-codes.md#422-unprocessable-content).

A match can be sent for 30 days after it was played, counted in UTC days. After that it gets 422 [`too_old`](error-codes.md#field-codes).

## Request size

- **The body** is at most 2.5 MiB. A bulk request of 100 matches fits. A larger body gets a 413.
- **The request line** (method, path, query, and version) must fit in 8190 bytes. A longer one gets a 414 before OPEN reads it, with no JSON body. For a long rating lookup, send the values to `POST /api/v1/partner/ratings/lookup`. For a long `external_id` filter, split it over several requests.

The organizers' CSV upload has its own limits: see [Match results CSV](match-results-csv.md#the-file).

## When you reach a limit

Too many requests:

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 23
Content-Type: application/json

{"code": "throttled", "message": "Too many requests.", "errors": []}
```

`Retry-After` is in seconds. If your budget for the day is used up, it can be many hours. The `/oauth/` endpoints send the same body, not an OAuth error.

A body that is too large:

```http
HTTP/1.1 413 Content Too Large
Content-Type: application/json

{"code": "too_large", "message": "The request body is too large.", "errors": []}
```

A 413 will fail again until you send less. Branch on `code`, never on `message`. The [error codes](error-codes.md) page covers both codes and every other error.

## Timeouts

OPEN does not publish a time limit for an answer. Set a timeout in your own HTTP client.

After a timeout or a server error, you cannot tell whether OPEN did what you asked.

- **A submission.** Send the same request again with the same `external_id`. OPEN never records the match twice. Do this within 30 days of the date played: after that, the answer is [`too_old`](error-codes.md#field-codes), recorded or not, and your match list shows whether OPEN has it. A single submission of a match it already has gets 409 [`duplicate_match`](error-codes.md#409-conflict). A [bulk request](submission-format.md#bulk-requests) still answers 200, and lists that match in `failed` with the code `duplicate_match`. If your first single submission confirmed a match the players reported themselves, you get [that match](submission-format.md#responses) back instead.
- **A correction or a void.** Read the match before you send it again. If your correction went through, the old match's `correction` names the new match. Once a match is voided, a second request gets 409 [`conflict`](error-codes.md#409-conflict).

<!-- guides:start -->
The [integration guide](guides/integration.md#errors-throttling-and-idempotency) shows how to handle retries, and the [sandbox](guides/sandbox.md#lower-the-limits) lets you lower these limits to test your code.
<!-- guides:end -->

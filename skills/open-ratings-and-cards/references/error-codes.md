# Error codes for ratings and rating cards

The error codes you meet most when you read ratings or ask for rating cards, and what to do. The full list is the partner docs' [error codes](https://partner.openpb.org/error-codes/) page. A check in the partner-docs repository fails when a code below is not on that page under the same place.

Every API error has one body, an `ErrorResponse`: `code`, `message`, and `errors`, a list of `{field, code, message}` items. Branch on `code`, never on `message`.

`Where` is the HTTP status of an API error, or `token` for an error from `/oauth/token/`. The token endpoint answers in OAuth's format, with the code in `error`, except its 429, which is an `ErrorResponse` with the code in `code`.

| Where | Code | Retry? | What to do |
| --- | --- | --- | --- |
| 401 | `unauthorized` | Yes, with a new access token. | Get one new token and send the request once more. If that also gets 401, stop: check that the application is still approved. |
| 403 | `insufficient_scope` | Yes, with a new access token. | Ask for a token with `ratings:read`. A `results_only` application cannot get it. |
| 403 | `forbidden` | Only after something changes in OPEN. | You asked for rating cards with a player's token. Use the client credentials token. |
| 404 | `not_found` | No. | The OPEN Code is wrong, or OPEN does not share this player. It never says which. |
| 422 | `validation_error` | Only after you fix the request. | Fix each item in `errors`. A lookup refuses no values, more than 100, your own player IDs without `organizer`, and an Organizer that does not own or grant your application. Rating cards refuse a malformed OPEN Code. |
| 429 | `throttled` | Yes, after the `Retry-After` wait. | Wait `Retry-After` seconds, then send the request once more. Ask for many players in one request. |
| token | `invalid_client` | Only after you fix the request. | Check the `client_id` and client secret. |
| token | `invalid_scope` | Only after you fix the request. | Name each scope once, from your application's Scope Set. |
| token | `unauthorized_client` | Only after something changes in OPEN. | The application is not approved, or is suspended or revoked. Do not retry in a loop. |
| token | `throttled` | Yes, after the `Retry-After` wait. | Reuse a token until it expires instead of asking for one per request. |

Setting `card_origins` is an account operation, with two codes of its own that are not on the partner page: 403 `mfa_required` and 403 `agreements_required`. The skill's section 6 says what to do.

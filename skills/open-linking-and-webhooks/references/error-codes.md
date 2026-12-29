# Error codes for account linking and webhooks

The error codes you meet most when you link players or manage webhook endpoints, and what to do. The full list is the partner docs' [error codes](https://partner.openpb.org/error-codes/) page. A check in the partner-docs repository fails when a code below is not on that page under the same place.

Every API error has one body, an `ErrorResponse`: `code`, `message`, and `errors`, a list of `{field, code, message}` items. Branch on `code`, never on `message`.

`Where` is the HTTP status of an API error, `field` for the `code` of an item in `errors`, or `token` for an error from `/oauth/token/`. The token endpoint answers in OAuth's format, with the code in `error`, except its 429, which is an `ErrorResponse` with the code in `code`.

| Where | Code | Retry? | What to do |
| --- | --- | --- | --- |
| 401 | `unauthorized` | Yes, with a new access token. | During a new sign-in, end the sign-in (section 2 of the skill). For a linked player's token, refresh it once and send the request once more. If the refresh gets `invalid_grant`, treat the player as unlinked, as section 3 of the skill says. For the client's token, get one new token. |
| 403 | `insufficient_scope` | Yes, with a new access token. | The token lacks the scope. A refresh never adds one: send the player through Log in with OPEN again, or ask for a client token with the scope the operation needs. |
| 403 | `player_token_required` | No. | You used the client's token where a player's token is needed, or OPEN no longer shares this player. It never says which. |
| 404 | `not_found` | No. | No endpoint of yours has this code. A test event gets it for every code outside the sandbox. |
| 409 | `platform_link_taken` | No. | This player already has another ID with you, or this ID belongs to another player. Nothing changed. End this sign-in and leave the player's record as it was (section 2 of the skill). Check which player the ID belongs to on your platform. |
| 409 | `webhook_endpoint_limit` | Only after something changes in OPEN. | You have as many endpoints as you may keep, 5 by default. Change one, or delete one you no longer use. |
| 409 | `webhook_endpoint_off` | Only after something changes in OPEN. | Turn the endpoint on, then ask for the test event again. |
| 409 | `webhook_event_not_chosen` | Only after something changes in OPEN. | Add the event to the endpoint's `events`. |
| 422 | `validation_error` | Only after you fix the request. | Fix each item in `errors`, by its `field` and `code`. |
| 429 | `throttled` | Yes, after the `Retry-After` wait. | Wait `Retry-After` seconds, then send the request once more. Registering a URL has a lower limit of its own. |
| field | `webhook_url` | Only after you fix the request. | Use https on port 443, with a public host name (recommended) or public IP address, and no user name, password, or `#fragment`. The answer never says which rule refused it. |
| token | `invalid_grant` | No. | The code or refresh token is used, expired, or revoked, or the player removed your app. Section 3 of the skill says what to do. |
| token | `invalid_request` | Only after you fix the request. | A field is missing or changed, such as `code_verifier` or `redirect_uri`. |
| token | `invalid_client` | Only after you fix the request. | Check the `client_id` and client secret. |
| token | `invalid_scope` | Only after you fix the request. | Name each scope once, from your application's Scope Set. |
| token | `unauthorized_client` | Only after something changes in OPEN. | The application is not approved, is suspended or revoked, or lacks the Log in with OPEN approval. Do not mark players as unlinked. |
| token | `throttled` | Yes, after the `Retry-After` wait. | Wait, then send the request once more. All `/oauth/` requests from one IP address share a limit. |

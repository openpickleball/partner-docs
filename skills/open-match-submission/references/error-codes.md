# Error codes for match submission

The error codes a match submission integration meets most, and what to do. The full list, with every code's meaning, is the partner docs' [error codes](https://partner.openpb.org/error-codes/) page. A check in the partner-docs repository fails when a code below is not on that page under the same place.

Every API error has one body, an `ErrorResponse`: `code`, `message`, and `errors`, a list of `{field, code, message}` items. A duplicate's item can also carry `existing_code`. Branch on `code`, never on `message`. A bulk request or check answers 200 and reports each refused match in `failed` with the same `code`, `message`, and `errors`.

`Where` is the HTTP status of an API error, `field` for the `code` of an item in `errors`, or `token` for an error from `/oauth/token/`. The token endpoint answers in OAuth's format, with the code in `error`, except its 413 and 429, which are an `ErrorResponse` with the code in `code`.

| Where | Code | Retry? | What to do |
| --- | --- | --- | --- |
| 401 | `unauthorized` | Yes, with a new access token. | Get one new token and send the request once more. If that also gets 401, stop: check that the application is still approved. |
| 403 | `forbidden` | Only after something changes in OPEN. | Your application may not do this, such as submit for this Event. `errors` is empty and never says which rule refused it. Check that the Event's Organizer owns or granted your application and is verified, and that the match's Club allows that Organizer. Do not resend the match until that changes. |
| 403 | `insufficient_scope` | Yes, with a new access token. | Ask for a token that names the scope. |
| 404 | `not_found` | No. | The match code is unknown, or not a match your application may see or change. |
| 409 | `duplicate_match` | No. | OPEN already has a match with this `external_id`, or this result. Look at the field code: the `duplicate_external_id` row below says to act on the earlier match's `status`, and the `duplicate_match` row says when to send a match once more. Use `existing_code` when the item has it: OPEN names the earlier match only when your application may know it. Do not send the match again as it is, and never under a new `external_id`, except as sections 5 and 7 of the skill allow for a voided match. |
| 409 | `conflict` | No. | The match does not allow this change now, such as a voided match. Read the match first. |
| 413 | `too_large` | Only after you fix the request. | Send fewer matches per request. |
| 422 | `validation_error` | Only after you fix the request. | Fix each item in `errors`, by its `field` and `code`. |
| 429 | `throttled` | Yes, after the `Retry-After` wait. | Wait `Retry-After` seconds, then send the request once more. Never loop. |
| field | `duplicate_external_id` | No. | Your application already used this `external_id`, for example in a request whose answer you lost. The earlier match can have any status, voided included. Read it with `existing_code`, and act on its `status`, as section 5 of the skill says. With no `existing_code`, your own check request holds the ID twice. |
| field | `duplicate_match` | No. | OPEN already has the match, for example from another sender ([full rules](https://partner.openpb.org/submission-format/#two-matches-on-one-day)). Keep it as failed. When the players confirmed their own report of it first, and your other match of that day is held, send this one once more with its own `external_id`, after that other match is recorded. It is refused again, and that ends the hold. |
| field | `unmapped_player` | Only after something changes in OPEN. | No confirmed link maps this platform player ID. Ask the Organizer to link and confirm the player, then send the match again. |
| field | `unknown_player` | Only after you fix the request. | No player has this OPEN Code. Check it. |
| field | `unknown_event` | Only after you fix the request. | No Event has this OPEN Code. Check it with the Organizer. |
| field | `player_reference` | Only after you fix the request. | Send exactly one of `code` and `platform_player_id` per player. |
| field | `team_size` | Only after you fix the request. | One player per team for singles, two for doubles. |
| field | `future_date` | Only after you fix the request. | Send the date the match was played. |
| field | `too_old` | Only after you fix the request. | The match was played more than 30 days ago, in UTC days. Check the date. List your matches by `external_id`: an earlier request may have recorded it, so read its `status`. If not, and the date is right, OPEN cannot take it. |
| field | `outside_event_dates` | Only after you fix the request. | The date is outside the Event's dates. Check the date or the Event. |
| field | `target_not_reached` | Only after you fix the request. | Fix the score or the `game_target`. |
| field | `cannot_infer` | Only after you fix the request. | Send `best_of`. |
| field | `match_count` | Only after you fix the request. | Send 1 to 100 matches per bulk request or check. |
| field | `reason_required` | Only after you fix the request. | A disputed match needs a `reason`. Never name a player in it. |
| field | `reason_refused` | Only after you fix the request. | Leave `reason` out: the match is not disputed. |
| token | `invalid_client` | Only after you fix the request. | Check the `client_id` and client secret. |
| token | `invalid_scope` | Only after you fix the request. | Name each scope once, from your application's Scope Set. |
| token | `unauthorized_client` | Only after something changes in OPEN. | The application is not approved, or is suspended or revoked. Do not retry in a loop. |
| token | `throttled` | Yes, after the `Retry-After` wait. | Reuse a token until it expires instead of asking for one per request. |

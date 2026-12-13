---
description: The open submission format, version 1, the one match payload every partner path uses, with its fields, rules, errors, endpoints, and CSV columns.
---

# Submission format

!!! note "License and source"

    This page is part of the OPEN API specification and is licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE), not the CC BY 4.0 of the site's other text. It is adapted from the backend's [match payload page](https://github.com/openpickleball/backend/blob/main/docs/partners/match-payload.md) and [CSV results format](https://github.com/openpickleball/backend/blob/main/docs/csv-format.md).

This page describes the one schema a partner uses to send OPEN a match. A platform, a club system, or a tournament tool sends this payload. The schema is `MatchSubmissionIn` in the [API reference](api/index.md). The successful response is `SubmittedMatchOut`, and a bulk request's failed item is `SubmissionFailureOut`.

The single endpoint is `POST /api/v1/partner/matches`, with reads, corrections, and voids of your own matches (see "Endpoints" below). The bulk endpoint is `POST /api/v1/partner/matches/bulk` (see "Bulk requests" below), with a check of a bulk request that records nothing at `POST /api/v1/partner/matches/bulk/check` (see "Checking a bulk request" below).

## Version

This is version 1 of the format. The API path version, `/api/v1/`, carries it. A breaking change gets a new version. OPEN never changes what an existing field means. A new optional field is not a breaking change.

## One schema, three paths

Every way a partner sends a match uses the same fields and the same rules, and the bulk check applies them without recording anything:

- The single submission endpoint takes one `MatchSubmissionIn`.
- The bulk endpoint takes a list of them and reports each one that fails as a `SubmissionFailureOut`. Its check takes the same list and reports the same failures without recording anything.
- The CSV upload is a column layout for the same fields. See "CSV columns" below.

All three record each match through the same service, so the same score checks apply everywhere. The bulk check runs that service's checks without recording. There is no second set of rules for any path.

## Fields

| Field | Type | Required | Default | Rules |
| --- | --- | --- | --- | --- |
| `external_id` | string | Yes | none | Your own ID for the match. 1 to 128 characters, with no control character and no space at either end. Unique per partner application. |
| `event` | string or null | Yes, unless approved to submit directly | null | The Event's OPEN Code, such as `E-3W1Y-K8BB`. The Event must belong to the verified Organizer you submit for. Leave it out, or send null, only for a match with no Event (see "Matches with no Event"). |
| `club` | string or null | No | null | A Club's OPEN Code. The Club must have granted the Event's Organizer the right to name it. An empty string is an unknown Club: leave `club` out or send null for none. A match with no Event may not name a Club for now. |
| `played_on` | string | Yes | none | The date played, as `YYYY-MM-DD`. Not in the future, and within the Event's dates when there is an Event. |
| `location` | string | No | `""` | A place's name, such as a court or park. At most 200 characters. Never a street address. |
| `format` | string | Yes | none | `singles` or `doubles`. |
| `scoring_type` | string or null | No | `side_out` | `side_out` or `rally`. |
| `best_of` | integer or null | No | inferred | 1, 3, or 5. Left out, OPEN works it out from the games. |
| `game_target` | integer or null | No | 11 | 11, 15, or 21. One target for the whole match. |
| `win_by` | integer or null | No | 2 | 1 or 2. The margin a game is won by, for the whole match. |
| `score_cap` | integer or null | No | null | A score above `game_target` where a game ends whatever the margin, such as 15 for games to 11. Null for no cap. |
| `team_a` | list of player references | Yes | none | One player for singles, two for doubles. More than 10 entries are refused. |
| `team_b` | list of player references | Yes | none | The same as `team_a`. |
| `games` | list of game scores | Yes | none | Each item is `{"team_a": <points>, "team_b": <points>}`, in order of play. 1 to 5 games. More than 20 entries are refused. |
| `event_label` | string | No | `""` | A short label, such as a round. At most 200 characters. |
| `bracket_label` | string | No | `""` | A bracket or division name. At most 200 characters. |
| `match_type` | string or null | Only with no Event | null | `tournament`, `league`, or `rec_verified`. Required for a match with no Event. Refused with an `event`: the Event's kind sets the type. |

OPEN ignores any other key. You can send your existing payload's extra keys, and OPEN reads none of them.

## Player references

Each entry in `team_a` and `team_b` names one player with exactly one of these keys:

- `code`: the player's OPEN Code, such as `P-Z06Z-RMX0`. Case, spaces, and hyphens do not matter, and the `P-` prefix may be left out.
- `platform_player_id`: your own ID for the player, 1 to 128 characters, with no control character and no space at either end. It finds a player through one of two kinds of link. A player who linked their own account through Log in with OPEN is found for every Event your application may submit for; your application records that link with `PUT /api/v1/me/platform-link` and the player's token. Otherwise a member of the verified Organizer that runs the Event makes and confirms a link, for an application that Organizer owns or granted, and a link made by another Organizer does not count for this Event. When a player's own link and an Organizer's link give your ID to different players, the player's own link wins and the Organizer's link no longer counts. An ID with no such confirmed link fails with `unmapped_player`, and the error names the reference by its place, such as `body.team_b.0`, never by your ID.

An entry with both keys, or neither, is refused.

On a match with no Event, a `platform_player_id` finds only a player who linked their own account to your application through Log in with OPEN. An Organizer's link never counts there, even a confirmed one: the ID fails with `unmapped_player`. You can always name a player by OPEN Code.

A name never finds or creates a player. OPEN does not accept player names in this format.

## Matches with no Event

An application that OPEN's moderators approved to submit matches directly may send a match with no Event. Two moderators approve that, apart from your application's own approval. Leave out `event` (or send null) and send `match_type`, one of `tournament`, `league`, or `rec_verified`, to say what kind of play it was. OPEN stores that label, and the rating engine weighs the match by it.

- **Pending.** Every match with no Event is recorded `pending`. It counts toward ratings once at least one player on each team confirms it in OPEN. Your application cannot confirm it. A pending match that no one confirms can expire and be voided, like any pending match. OPEN does not yet send the players a confirmation request for it.
- **No Club.** A match with no Event may not name a Club for now. A `club` gets 403 `forbidden`.
- **Players.** Name each player by OPEN Code, or by your `platform_player_id` for a player who linked through Log in with OPEN (see "Player references").
- **Duplicates.** An exact duplicate of a stored match is a 409, as for any match. A match with no Event never confirms a pending match the players reported themselves: it is refused as a duplicate match. A near duplicate is recorded and held for review, as for any match.
- **Disputes.** A player may dispute it. Only the players settle a dispute on it: they withdraw it, or it expires. While it is disputed, your correction or void gets 409 `conflict`.
- **Reads.** The reads show it with `event` null. You can still read it after your approval to submit directly ends.
- **Changes.** You can correct or void it only while your application is still approved to submit directly. A correction keeps its `match_type` and is `pending` again.
- **When approval ends.** If your application is suspended or revoked, or its approval to submit directly is withdrawn, new matches with no Event get 403, and corrections and voids of them get 404. Matches already recorded stay.

## Teams and games

- Singles has one player per team. Doubles has two.
- No player may appear twice in a match.
- Each game's winner reaches the game target and wins by the `win_by` margin or more, or, past the target, wins by exactly the margin. For example, with a target of 11 and win by 2: 11-9, 11-4, and 13-11 are valid; 11-10 and 15-10 are not.
- With a `score_cap`, a game that reaches the cap ends there, won by 1 up to the margin. For example, with a target of 11, win by 2, and a cap of 15: 15-14 and 15-13 are valid; 16-14 fails with `above_score_cap`, and 15-12 with `capped_score_unreachable`. A `score_cap` that is not above `game_target` fails with `invalid`.
- With a `win_by` of 1, a game past the target ends when one team leads by 1: with a target of 11, 11-10 and 12-11 are valid, and 13-11 fails with `played_past_target`.
- The games must decide the match, and no game may come after it is decided.

## Defaults and inference

- No `scoring_type` means side-out.
- No `game_target` means 11.
- No `win_by` means 2.
- No `score_cap` means no cap.
- No `best_of` means OPEN infers it: the smallest of 1, 3, or 5 whose winning number of games the last game reaches. For example 11-5 is best of 1, and 11-5, 9-11, 11-6 is best of 3.

The response shows the values OPEN stored, with these applied.

## Responses

A recorded match returns `SubmittedMatchOut`:

- `code`: the match's OPEN Code.
- `external_id`: your ID, as OPEN stored it.
- `status`: `confirmed` for a match from a verified Organizer, or `pending` while that Organizer is in its trial period. A match with no Event is always `pending` when recorded.
- `held`: true while a possible duplicate holds the match from counting. A voided match is never held.
- `event`, `club`, `played_on`, `location`, `format`, `scoring_type`, `best_of`, `game_target`, `win_by`, `score_cap`, `event_label`, `bracket_label`: the stored values. `score_cap` is null for no cap.
- `team_a`, `team_b`: each player as `code` and `platform_player_id`. `code` is null for a player OPEN does not show to partners. `platform_player_id` is your ID for that player when the player linked it through Log in with OPEN or the Event's Organizer has a confirmed link for it, else null. On a match with no Event, only the player's own link counts. It is always null for a player whose birth year and month were removed and a player who deleted their OPEN account. A player aged 13 to 17 is shown like an adult.
- `games`: each game's `number`, `team_a`, and `team_b`.
- `created_at`: when OPEN recorded the match.
- `correction`: the OPEN Code of the match that corrected this one, when your application submitted that correction too, else null. It is always null in the submission response.

Sometimes your match is already in OPEN as a pending match the players reported themselves, with the same players, date, and scores. Then a single submission confirms that match instead of adding a new one. A player's own report is the only pending match a partner submission can confirm: a match pending in an Organizer's trial period is refused as a duplicate instead. So in this case the response shows the players' match as OPEN stored it: `external_id` is empty, `event` and `club` are null, and the teams are in the players' order. Nothing else from your submission is stored. The single endpoint answers 200 instead of 201 when this happens. That match is not your application's submission, so the reads do not show it. A submission in a bulk request never confirms a match this way: it is refused as a duplicate match. Neither does a submission while your Organizer is in its trial period: it is refused as a duplicate match with no `existing_code`.

## Errors

Every error body is an `ErrorResponse`: `code`, `message`, and `errors`, a list of `{field, code, message}` items. A message never repeats a value you sent.

- **422, `validation_error`.** One item per problem. `field` is the path in the body, such as `body.games.1` or `body.team_b.0`. Common codes: `unknown_player` (no player has this OPEN Code), `unmapped_player` (no confirmed link for this platform player ID; not checked while the event is unknown), `unknown_event`, `unknown_club`, `player_reference`, `team_size`, `too_many_games`, `no_games`, `cannot_infer`, `target_not_reached`, `future_date`, and `outside_event_dates`. On `body.match_type`: `match_type_required` (a match with no Event and no `match_type`) and `match_type_with_event` (a `match_type` sent with an `event`). A `match_type` that is not one of the three labels, `self_reported` included, fails while the body is read, with code `enum`, the code a bad `format` gets. A refused `external_id` or `platform_player_id` gets `blank`, `whitespace`, `invalid` (a control character), or `too_long`. A refused `location` or label gets `invalid` or `too_long`, and a list over its limit gets `too_long`.
- **409, `duplicate_match`.** One item. Field `match` with code `duplicate_match` when the same teams, date, and scores were already recorded, or field `external_id` with code `duplicate_external_id` when your application already used that `external_id`. The item has `existing_code`, the earlier match's OPEN Code, when you may know it. A repeated `external_id` always names it, except a repeat of an earlier match within one bulk check, which names no code (see "Checking a bulk request").
- **403, `forbidden`.** Your application may not submit this match, for example for this Event, or with no Event without approval to submit directly, or with no Event and a Club. The message never says which rule refused it. An unknown Event, Club, or player code is a 422. See "Order of checks" below.
- **Bulk.** Each match that fails is reported as a `SubmissionFailureOut`: your `external_id` (null when the item had none that passes the `external_id` rules) and the same `code`, `message`, and `errors` the single endpoint would return for that match, with each body field path under the match's place in the request (`body.matches.3.games.1` for the fourth match). A duplicate's item keeps its field, `match` or `external_id`. Each match is recorded on its own, so one failure does not stop the others. See "Bulk requests" below.

## Which Organizers your application acts for

Your application submits matches only for the Events of a verified Organizer that owns it or granted it. An Organizer grants your application from its own side: give its admin your application's `client_id`, and the admin pastes it in. Only an approved application out of the sandbox can be granted. The admin can remove the grant at any time. Your matches already recorded stay, but from then on your application cannot submit, correct, or void matches for that Organizer's Events.

`GET /api/v1/partner/organizers` (scope `matches:write` or `matches:read`, either is enough) lists the Organizers your application acts for: the one that owns it, then each that granted it. Each item has `organizer` (the OPEN Code), `relation` (`owner` or `grant`), `verified` (whether its Events take your submissions now), and `granted_at` (null for `owner`). It never shows an Organizer's name.

## Endpoints

Each endpoint takes an access token from `/oauth/token/` in the `Authorization: Bearer` header. A missing or unusable token gets 401. A token without the scope an endpoint needs gets 403 with code `insufficient_scope`.

- `POST /api/v1/partner/matches` (scope `matches:write`) takes one `MatchSubmissionIn`. A new match answers 201 with `SubmittedMatchOut`. A submission that confirmed a match the players reported themselves answers 200 (see Responses).
- `GET /api/v1/partner/matches/{code}` (scope `matches:read`) answers one match your application submitted, by its OPEN Code. Another application's match, any other match, and an unknown code all get the same 404.
- `GET /api/v1/partner/matches` (scope `matches:read`) lists the matches your application submitted, newest first, voided ones included. It is paged with `limit` (default 20, at most 100) and `offset`, and answers `items` and `count`.
- `PATCH /api/v1/partner/matches/{code}` (scope `matches:write`) corrects a match your application submitted. OPEN never edits a match: the match is voided, and a correction with a new OPEN Code is recorded. The answer is the correction (200, `SubmittedMatchOut`), and a read of the old code names it as `correction`. See "Corrections" below.
- `DELETE /api/v1/partner/matches/{code}` (scope `matches:write`) voids a match your application submitted. It answers 204. The match stays in OPEN as voided and no longer counts. The body is optional (see "Reasons" below).
- `POST /api/v1/partner/matches/bulk` (scope `matches:write`) takes `{"matches": [...]}`, 1 to 100 `MatchSubmissionIn` items, and answers 200 with `succeeded` and `failed` lists. See "Bulk requests" below.
- `POST /api/v1/partner/matches/bulk/check` (scope `matches:write`) takes the same body and answers 200 with `passed` and `failed` lists, recording nothing. See "Checking a bulk request" below.

The list takes these filters. Repeat a filter to list matches with any of its values. Different filters combine: a match must pass each one.

- `external_id`: your external IDs, at most 100 (the bulk limit). More is a 422. A voided match and its correction keep the same `external_id`, so both are listed. The request line (method, path, query, and version) must fit in 8190 bytes, or the server answers 414 before OPEN reads it. That fits 100 external IDs of up to 68 characters that need no percent encoding, such as UUIDs. Longer IDs, or IDs with characters that must be percent encoded, fit fewer per request: split the check into several reads.
- `status`: `pending`, `confirmed`, `disputed`, or `voided`.
- `held`: `true` for matches a possible duplicate holds from counting, `false` for the others.

The reads show a match only while your application still acts for its Event's Organizer: the Organizer owns your application or grants it. After the Organizer removes its grant, its matches answer 404 and leave the list; if it grants your application again, they come back. A match with no Event has no Organizer: the reads always show it.

Each read shows the match as it is now, so a match disputed, held, or voided after you submitted it shows that status. No response names the other match of a possible duplicate, and no response shows a rating.

### Bulk requests

`POST /api/v1/partner/matches/bulk` sends many matches in one request. The body is `{"matches": [...]}`, each item a match in this format.

- **Limit.** 1 to 100 matches. An empty list or more than 100 is a 422 on `body.matches`, and nothing is checked or recorded. The largest valid request of 100 matches fits the 2.5 MiB body limit; a larger body gets a 413.
- **Each match on its own.** Each item is read and checked on its own, in request order, with the single endpoint's checks in the same order (see "Order of checks"), and each is recorded in its own transaction. It is never all or nothing: an item that does not parse, or fails any check, fails only itself, and the others are still recorded.
- **Result.** 200 with `succeeded`, each `{external_id, code}` (your ID and the new match's OPEN Code), and `failed`, each a `SubmissionFailureOut` (see "Errors"). Both lists keep the request order. The result names no player: read a match to see how OPEN shows its players.
- **Idempotency.** A repeated `external_id`, from an earlier request or earlier in the same one, fails as `duplicate_match` with `duplicate_external_id` and names the earlier match. So when a request fails partway (a timeout, a server error), send it again: the matches already recorded come back as duplicates, and the rest are recorded. A request never counts a match twice. When a request fails with a server error, the players in the matches it already recorded are still told about them. A request cut off by the server's timeout can lose those notices: the matches still count, but OPEN does not send their notices later.
- **No confirmations.** A bulk request never confirms a pending match the players reported themselves: that item fails as `duplicate_match`, without `existing_code` unless you may know the match. Send that match on its own to confirm it.
- **One batch.** The matches one request records form one submission batch, so OPEN can review or void them together. Each player gets one notice for the whole batch, not one per match. Items with no Event get no recorded notice, and they do not count until a player on each team confirms them.
- **Rate limit.** A bulk request counts once against your application's rate limit, however many matches it holds.
- **Ratings.** Rating updates run after the request, not in it.
- **Re-checking.** List the request's matches with `GET /api/v1/partner/matches?external_id=...` (up to 100 IDs, within the request line limit above) to see their status later. The list's default page size is 20, so a full re-check of 100 IDs needs `limit=100`. A voided match and its correction share an `external_id`, so 100 IDs can list more than 100 matches: follow the next page until there is none.

### Checking a bulk request

`POST /api/v1/partner/matches/bulk/check` answers what a bulk request with the same body would do now, and records nothing. Use it to show an organizer which matches can be submitted, and why the others cannot, before they press Submit.

- **Same body, same limit.** The body is the bulk request's `{"matches": [...]}`. An empty list or more than 100 is the same 422 on `body.matches`.
- **Same checks, same order.** Each item runs the bulk request's checks in the same order (see "Order of checks"): the Event, your application's authority for it before any player is looked up, the players and Club, the score and match rules, then the duplicates. An application refused for a match gets the same `forbidden` failure, with no other detail.
- **Result.** 200 with `passed`, each `{external_id}`, and `failed`, each a `SubmissionFailureOut` with the error body the bulk request gives that match. Both lists keep the request order.
- **Duplicates.** A match already in OPEN fails as it would in a bulk request, and names the earlier match only when a bulk request would. A near duplicate (same players and date, other scores) passes: a bulk request records it with a flag for review.
- **Repeats within the request.** A match that repeats the `external_id`, or the players, date, and scores, of an earlier match in the same request that passed fails as a bulk request would fail it, but without `existing_code`: that earlier match is not recorded yet, so it has no OPEN Code. For a repeated `external_id`, the failure's `code` is `duplicate_match` and its one error item has field `external_id` and code `duplicate_external_id`. For repeated players, date, and scores, the `code` is `duplicate_match` and the item has field `match` and code `duplicate_match`. A repeat of an earlier match that failed is checked on its own.
- **Records nothing.** A check records no match, batch, flag, or audit event, sends no notice, and queues no rating work.
- **A pass is advisory.** Between the check and the submission, other matches can be recorded (another submission can land first), the Organizer can be unverified or remove its grant, a platform player link can be removed, an Event's dates can change, and a player can delete their Account. The bulk request's own answer is the one that counts.
- **Rate limit.** A check counts once against your application's rate limit, like a bulk request, however many matches it holds.

### Corrections

The body of a correction has the fields of a submission without `external_id`, `event`, `club`, and `match_type`: the correction keeps the match's own. `played_on`, `format`, and `games` are required. A team you leave out, or send as null, keeps the match's players for that team, so you can correct a match with a player OPEN no longer shares with you (shown with a null `code`). A `location`, `scoring_type`, `game_target`, `win_by`, `event_label`, or `bracket_label` you leave out keeps the match's value. A `score_cap` you leave out keeps the match's cap, and a `score_cap` of null removes it. This differs from the other fields, where null also keeps the match's value. A kept cap must still be above the `game_target`: a correction that raises the target to the cap or above must send a new `score_cap` or null. A missing `best_of` is inferred from the games. The match's time of play is kept when `played_on` stays and cleared when it changes. A correction that repeats the match still gets a new OPEN Code. To move a match to another Event, void it and submit a new one with a new `external_id`: a voided match keeps its `external_id`. The correction is checked like a new submission: invalid scores are a 422, and a correction that repeats another match is a 409.

### Reasons

A disputed match is corrected or voided only with a `reason` in the JSON body, such as `{"reason": "Score entered for the wrong court."}`. The reason is kept in the match's audit log, which cannot be erased, so do not name a player in it. It is at most 1000 characters. A disputed match without one gets a 422 with code `reason_required` on `body.reason`. While the Event's Organizer is in its trial period, or for a match recorded during it, a disputed match gets 409 with code `conflict`: its players settle it. Any other match takes no reason: one gets a 422 with code `reason_refused` on `body.reason`. A voided match gets 409 with code `conflict`.

### Who may change a match

Only your application, for a match it submitted, while the Event's Organizer owns or grants your application and is verified. For a match with no Event, only while your application is approved to submit directly, and only for a match with no Club and its own `match_type`. Another application's match, any other match, a match after the Organizer removes its grant or is unverified, and an unknown code all get the same 404, before the body's players are looked up. A correction also needs the consent of each Club the match names to the Event's Organizer; without it the correction gets the same 404, after the players are looked up, though you can still read and void the match.

### Order of checks

A submission is checked in this order, and the first failure answers:

1. The body: a field that does not parse is a 422.
2. The Event: an unknown or malformed Event code is a 422 on `body.event`, and nothing else is checked. With no Event, this step is skipped.
3. Your application's authority for that Event, or, with no Event, its approval to submit directly and no `club`: a 403 `forbidden`, before any player, Club, or platform player ID is looked up.
4. The players and the Club: unknown codes and unmapped platform player IDs are a 422.
5. The match itself: a 403 (such as a Club that did not grant the Organizer), a 422 (such as invalid scores, or a `match_type` issue), or a 409 (a duplicate).

Before step 1, the token is checked: a suspended application's token gets 401, and a token without `matches:write` gets 403 `insufficient_scope`.

A 403 never says which rule refused the match. A 403 at step 3 comes before any player code is looked up, so it never tells you whether one exists.

A correction (`PATCH`) or a void (`DELETE`) is checked in this order:

1. The body: a field that does not parse is a 422. A void's body is optional.
2. The match: a 404 when it is not a match your application may change (see "Who may change a match"), before anything in the body is looked up.
3. A voided match, or a disputed match you cannot settle (see "Reasons"): a 409 with code `conflict`.
4. For a correction, the players: unknown codes and unmapped platform player IDs are a 422.
5. For a correction, the consent of each Club the match names: the same 404 as step 2 when one is missing. A match with no Event names no Club, so this step does not apply.
6. The reason, then the match itself: a 422 on `body.reason`, a 422 (such as invalid scores), or a 409 (a duplicate).

## What OPEN never asks for

The format has no field for payment status, entitlements, memberships, subscriptions, player names, or birthdates. OPEN is free, and whether a player paid for anything has no place in a rating, per OPEN's charter.

## Differences from a typical standard external rating system payload

Partners who already send matches to a standard external rating system will find the same information here. Some of it is shaped differently, on purpose:

- **Games are a list of score pairs.** A typical payload has numbered score fields per team for each game. A list holds any number of games without empty fields, and each game's two scores stay together.
- **Teams are lists.** A typical payload has numbered player slots. A list makes singles and doubles the same shape, with no empty second slot.
- **Each player reference says what kind it is.** A reference is either an OPEN Code or your platform ID, never a bare value OPEN has to guess about. This keeps an OPEN Code from being read as a platform ID, or the reverse.
- **No player names.** Names are not unique and never identify a player in OPEN. A name cannot find or create a player.
- **An Event is required, with one exception.** OPEN trusts a match because a verified Organizer stands behind it, and the Event says which Organizer. A match with a Club and no Event is refused. An application approved to submit directly may send a match with no Event and a `match_type` (see "Matches with no Event").
- **Scoring type and game target are fields with defaults.** They are not implied by the event or a separate setting. The game target is one value for the whole match.
- **Best-of is optional.** OPEN infers it from the games when you leave it out, with one documented rule.
- **Your match ID is unique per application.** Sending the same `external_id` again is a 409 that names the earlier match, not a second copy. This makes a retry safe. One exception: when your submission confirmed a match the players reported themselves (see Responses), that match does not carry your `external_id`. Sending the same match again as a single submission then returns that same match again, as confirmed, with nothing new stored. Sending it again in a bulk request fails that item as a duplicate match (code `duplicate_match`, the 409 body) with no `existing_code`, since your application did not submit that match. Either way it is never counted twice.
- **Dates are ISO 8601.** `played_on` is `YYYY-MM-DD`, with no time or time zone.
- **Unknown keys are ignored.** You can send extra keys without an error.
- **Scoring type goes to the rating engine as is.** OPEN does no rating math of its own: the rating engine reads it.

## CSV columns

An organizer's CSV upload fills the same fields. Each row becomes one match submission and goes through the same checks as an API submission. The CSV is a column layout for this format, not a second format. [Match results CSV](match-results-csv.md) explains the file for organizers, with a template to download.

OPEN reads the 22 column layout that a standard external rating system's export uses. An organizer can upload the same file to both systems with no edits, as long as the player ID columns hold OPEN player IDs.

### The columns

Every file has a header row and then one row per match. The columns come in this order.

| # | Column | Field | Required | What to enter |
| --- | --- | --- | --- | --- |
| 1 | `matchType` | `format` | Yes | `S` for singles or `D` for doubles. |
| 2 | `scoreType` | `scoring_type` | Yes | `SIDEOUT` or `RALLY`. |
| 3 | `event` | `event_label` | No | A short label, such as a round or a bracket name. At most 200 characters. |
| 4 | `date` | `played_on` | Yes | The date played, as `YYYY-MM-DD`. |
| 5 | `playerA1` | none (a name check, see below) | No | Team A's first player's name. |
| 6 | `playerA1Id` | `team_a` | Yes | Team A's first player's OPEN player ID. |
| 7 | `playerA2` | none (a name check) | No | Team A's second player's name. Empty in singles. |
| 8 | `playerA2Id` | `team_a` | Doubles | Team A's second player's OPEN player ID. Empty in singles. |
| 9 | `playerB1` | none (a name check) | No | Team B's first player's name. |
| 10 | `playerB1Id` | `team_b` | Yes | Team B's first player's OPEN player ID. |
| 11 | `playerB2` | none (a name check) | No | Team B's second player's name. Empty in singles. |
| 12 | `playerB2Id` | `team_b` | Doubles | Team B's second player's OPEN player ID. Empty in singles. |
| 13, 14 | `teamAGame1`, `teamBGame1` | `games[0]` | Yes | Game 1's points for Team A and Team B. |
| 15, 16 | `teamAGame2`, `teamBGame2` | `games[1]` | No | Game 2. |
| 17, 18 | `teamAGame3`, `teamBGame3` | `games[2]` | No | Game 3. |
| 19, 20 | `teamAGame4`, `teamBGame4` | `games[3]` | No | Game 4. |
| 21, 22 | `teamAGame5`, `teamBGame5` | `games[4]` | No | Game 5. |

`matchType` and `scoreType` are compared without regard to case or spaces around them, and must use only ASCII characters.

`matchType` is the match's format (singles or doubles). It is not OPEN's Match Type (tournament, league, and so on). The Event chosen at upload sets the Match Type.

A CSV row has no `external_id`, no `club`, and no `bracket_label`.

### The header

- The header must be the first row that is not blank, with the 22 columns in the order above. Blank rows before it are skipped.
- Header names are compared without regard to case or spaces around them. They must use only ASCII characters.
- Each player ID column header may have any letters, digits, or underscores between the slot and `Id`. For example `playerA1Id`, `playerA1ExternalId`, and `playerA1RatingId` are all accepted in column 6. So the header from another system's export works unchanged.
- Empty cells after the last header column are ignored.
- A header that does not match is refused with `bad_header`. The message names the column number and the expected column, never the text in the file.

### Player IDs and names

- Each player ID column holds an OPEN player ID, such as `P-Z06Z-RMX0`. Case, spaces, and hyphens do not matter, and the `P-` prefix may be left out.
- A CSV upload does not map another system's player IDs to OPEN players yet.
- A player ID that is not a valid OPEN player ID fails the row with `unknown_player`. So does a valid ID that belongs to no player, or to a player whose account is closed. The report names the row and the ID column (such as `playerB1Id`), never the ID itself.
- A name with no player ID fails the row with `missing_player_id`.
- Names never find or create a player. They are only a check. When a name does not match the player's display name, the upload's report shows a warning and the row still counts.
- In singles, fill the first player of each team and leave the second empty (both the name and the ID). A team whose only player is in the second slot is also accepted.

### Dates

- Enter the date played as `YYYY-MM-DD`, such as `2026-04-11`. Other forms, such as `04/11/2026` or `20260411`, fail with `invalid_date`.
- A date in the future fails with `future_date`.
- A row dated before its Event's start date or after its end date fails with `outside_event_dates`.

### Scores

- Each score is a whole number made of the digits 0 to 9, such as `11` or `9`, with at most 9 digits. A longer one fails with `invalid_score`. No plus signs, decimals, spaces inside, or other characters: these fail with `invalid_score`, as does `-0`. A minus sign before another number is read, and the row then fails with `negative_score`.
- Enter games in order from game 1. Leave the cells of games not played empty. Empty cells at the end of a row may also be left out entirely.
- Both teams' cells of a played game must be filled.
- A game is won at the game target by the win-by margin or more, or past the target by exactly the margin (for example 11-9, 11-4, or 13-11 with a target of 11 and win by 2). With a score cap, a game that reaches the cap ends there, won by 1 up to the margin (for example 15-14 or 15-13 with a target of 11 and a cap of 15). A score above the cap fails with `above_score_cap`, and a capped game the loser could not have reached (such as 15-12) fails with `capped_score_unreachable`.
- With win by 1, a game past the target ends when one team leads by 1 (for example 11-10 or 12-11 with a target of 11). 13-11 fails with `played_past_target`.

### Values set once per upload

The file does not carry these. The upload sets them for the whole file.

- **Event.** The organizer picks the Event for the upload. The Event sets the Match Type. The `event` column is stored only as the event label.
- **Location.** Optional, a place's name such as a court or park.
- **Game target.** 11, 15, or 21 points. The default is 11.
- **Win by.** 1 or 2 points. The default is 2. OPEN's upload form does not offer this choice yet, so a file uploaded there is checked as win by 2.
- **Score cap.** Optional, a score above the game target where a game ends whatever the margin, such as 15 for games to 11. The default is no cap. OPEN's upload form does not offer this choice yet.

The upload is refused with 409 `change_window_closed`, and nothing is stored, when the Event ended more than 30 days ago, by the UTC date.

### Values OPEN works out

- **Best of.** OPEN infers best of 1, 3, or 5 from the games, with the same rule as an API submission: the smallest best of whose winning number of games the last game reaches, with no game after it. For example 11-5 is best of 1, 11-5, 9-11, 11-6 is best of 3, and 11-5, 11-5, 11-5 is best of 5. A row whose games decide no best of 1, 3, or 5 fails with `cannot_infer`.
- **Order of play.** Row order is the order of play, so matches on the same day replay in that order. Blank rows are skipped and take no place in the order. A row that fails still takes its place, so the order does not depend on which rows pass.

### File rules

- Save the file as UTF-8, with or without a byte order mark. Other encodings are refused with `not_utf8`.
- Use standard CSV quoting. A name with a comma or a quote goes in double quotes, such as `"O'Nealy, Morgan"`. Apostrophes need no quoting.
- Line endings may be CRLF (Windows) or LF. A trailing newline is optional.
- Blank rows are skipped.
- A file that is not valid CSV is refused with `malformed`: a quote that is never closed, a character right after a closing quote (such as `"Morgan"x`), or a NUL byte. A quote inside a cell that does not start with a quote (such as `Mo"rgan`) is read as part of the cell.
- A file with a header and no match rows is refused with `no_rows`.
- A file is at most 1 MiB (1,048,576 bytes) and at most 1000 match rows. A larger file is refused when it is sent. A file with more rows fails as a whole with `too_many_rows`, and no row is recorded.

### Common errors

Each example starts from a valid doubles row and changes one thing.

| Problem | Example | Code | Columns |
| --- | --- | --- | --- |
| Unknown `scoreType` | `scoreType` is `TIMED` | `invalid_choice` | `scoreType` |
| Unknown `matchType` | `matchType` is `X` | `invalid_choice` | `matchType` |
| Match not decided | Games 11-5 and 9-11 only | `cannot_infer` | the game columns |
| Game after the match was decided | Games 11-5, 11-5, then 5-11 | `cannot_infer` | the game columns |
| Unknown player ID | `playerB1Id` holds an ID that is not an OPEN player ID | `unknown_player` | `playerB1Id` |
| Name without an ID | `playerA2` has a name, `playerA2Id` is empty | `missing_player_id` | `playerA2Id` |
| Same player twice on a team | `playerA1Id` and `playerA2Id` hold the same ID | `duplicate_player` | `playerA1Id`, `playerA2Id` |
| Same player on both teams | `playerA1Id` and `playerB1Id` hold the same ID | `player_on_both_teams` | `playerB1Id`, `playerB2Id` |
| Invalid score | A score of `abc`, `+9`, or `9.5` | `invalid_score` | that game's two columns |
| Negative score | A score of `-3` | `negative_score` | that game's two columns |
| Tied game | 11-11 | `tie` | that game's two columns |
| Winner short of the target | 9-7 with a target of 11 | `target_not_reached` | that game's two columns |
| Game played past the target by more than 2 | 15-10 with a target of 11 | `played_past_target` | that game's two columns |
| Only one score in a game | `teamAGame3` filled, `teamBGame3` empty | `incomplete_game` | that game's two columns |
| A game skipped | Game 2 empty, game 3 filled | `missing_game` | game 2's columns |
| No games | Every score cell empty | `no_games` | the game columns |
| Future date | A date after today | `future_date` | `date` |
| Date outside the Event | A date after the Event's last day | `outside_event_dates` | `date` |
| Wrong date form | `2026/04/11` or `2026-02-30` | `invalid_date` | `date` |
| Wrong team size for `matchType` | `D` with one player a side, or `S` with two | `team_size` | the ID columns of that team that hold a player (both of the team's ID columns when it has none) |
| Event label too long | More than 200 characters | `too_long` | `event` |
| Cells past the last column | A note in column 23 | `extra_columns` | none (the whole row) |

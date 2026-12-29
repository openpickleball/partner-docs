---
name: open-match-submission
description: Build an integration that submits pickleball match results to OPEN, the Open Pickleball Evaluation Network, through its partner API. Covers registration and approval, the OAuth2 client credentials token and scopes, mapping platform player IDs, the bulk check, single and bulk submission, reading match statuses again, corrections and voids, and the local partner sandbox. Use when writing or reviewing code that sends matches to OPEN, reads OPEN ratings, or handles OPEN API errors.
license: Apache-2.0
metadata:
  version: "0.6.0"
  api-release: "v0.3.0"
---

# Integrate OPEN match submission

This skill helps you build a platform's match submission to OPEN, the Open Pickleball Evaluation Network. It follows the partner integration guide's path. Version 0.6.0, checked against OPEN API release v0.3.0.

No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating (`demonstration: true`). Never present one to players as an official OPEN rating. [The pilot](https://partner.openpb.org/#the-pilot) says more.

Build and test against the local sandbox first (section 8). It needs no approval and no account.

## Rules you must never break

1. **Show reliability next to every rating.** Wherever the platform shows an OPEN rating, show its `reliability` (or `reliability_level`) next to it. Section 3 lists what each rating field means.
2. **Give each match one `external_id`, and never resend a failed one unchanged.** Store the ID before you send, and use it for every retry. Two IDs are two matches, and both normally count, even with the same teams, date, and scores, so a retry with a new ID counts the match twice. The full rules are in [Two matches on one day](https://partner.openpb.org/submission-format/#two-matches-on-one-day). A match in the `failed` list of a check or a bulk request failed for a reason that a resend of the same payload will not fix. Send it again, with the same `external_id`, only when one of these holds:
    - Its payload changed, such as a fixed score.
    - It failed only with the field code `unmapped_player`, and the missing links are now confirmed: a ratings lookup finds each platform player ID that failed, or the Organizer tells you it confirmed them. A lookup answers `found: false` for a linked player OPEN does not share with partners, such as a player whose account is not active. Players aged 13 to 17 are shared like adults.
    - It failed with code `forbidden`, and its cause is fixed: the Event's Organizer now owns or granted your application and is verified (`GET /api/v1/partner/organizers` lists it with `verified: true`), and the match's Club, if it names one, allows that Organizer. Ask the Organizer when you cannot tell.
    - The players had confirmed their own report of it before you sent it, and another match of yours, with the same teams on the same day, is held. Once that other match is recorded, send the refused one once more. OPEN refuses it again, and that ends the hold.
3. **A check result is advisory.** `POST /api/v1/partner/matches/bulk/check` records nothing. Only the bulk request's own answer says what OPEN recorded.
4. **OPEN does not store a failed match.** Keep each failed match on the platform side with its `code`, `message`, and every item in `errors`, so an organizer can see why and fix it.
5. **Honor `Retry-After` and never retry in a loop.** On a 429, wait the number of seconds in the `Retry-After` header, then send the same request once more. One wait per request in total, also across a resend after a 401: a second 429 stops the work and reports it. A missing or unreadable `Retry-After` stops without waiting. This holds for the token endpoint too.
6. **Never send names.** Name each player by an OPEN Code, in `code`, or by your mapped platform player ID, in `platform_player_id`. OPEN never finds or creates a player by name or email.

Also:

- Send each match within 30 days of the day it was played, counted in UTC days. An older one fails with the field code `too_old`, with or without an Event, and also when OPEN already recorded it. So send a long Event's matches as they are played. The dates in this skill's examples are examples.
- Branch on an error's `code`, never on its `message`. [Error codes](references/error-codes.md) lists the codes an integration meets, with whether a retry can succeed.
- Keep the client secret on the server, read it from the environment or a secret store, and never log it or a token.
- Use only made-up player data in tests and examples.

## Reference implementation

The [example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python) is a small Python program that follows the rules above against the sandbox: the bulk check before submitting, failed matches kept with their reasons and never resent unchanged (except a failure with field code `unmapped_player` once every player in the match resolves, a stricter form of rule 2), one wait on `Retry-After` with no retry loop, statuses read again by `external_id`, and reliability printed next to every rating. Read it before you write your own.

## 1. Register and get approved

Production needs an approved Partner Application: an OAuth2 confidential client with a `client_id` and a client secret.

- An OPEN account with a verified login address registers the application with `POST /api/v1/me/partner-applications`. The answer shows the client secret once. Store it in a secret store.
- Ask for the `results_only` Scope Set to submit matches and read them back, with `matches:write` and `matches:read`. Ask for `submitter` if the platform also reads ratings, looks up which IDs resolve (section 3), or uses webhooks. `read_only` cannot submit. An application cannot move between `read_only` and `results_only` directly: ask for `submitter`.
- Ask for production access with `POST /api/v1/me/partner-applications/{client_id}/production-request`. OPEN moderators approve each application by hand. Until then, the application gets no token.
- Do not send match results to production until [the pilot](https://partner.openpb.org/#the-pilot) opens. Build and test in the sandbox until then.
- The application submits only for the Events of a verified Organizer that owns it or granted it access. `GET /api/v1/partner/organizers` lists them, with `relation` and `verified`.

These account steps are for a person, not for your platform's code. The sandbox's application is already approved with every scope.

## 2. Get an access token

Use the client credentials grant at `/oauth/token/`, authenticated with HTTP Basic (`client_id:client_secret`). Name every scope you need. There is no default scope. A `results_only` application leaves out `ratings:read`: asking for it fails with `invalid_scope`.

```http
POST /oauth/token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=matches:read+matches:write+ratings:read
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "matches:read matches:write ratings:read"}
```

| Scope | Allows |
| --- | --- |
| `matches:write` | Submit, check, correct, and void matches. List your Organizers. |
| `matches:read` | Read and list the matches your application submitted (section 6). List your Organizers. |
| `ratings:read` | Read OPEN ratings, and look up which platform player IDs resolve (section 3). |

- Reuse one token for every request until it is close to `expires_in`. Never ask for a token per request: the token endpoint has its own limit.
- There is no refresh token. Ask for a new token the same way.
- After a 401 from the API, get one new token and send the request once more. A second 401 stops the work.
- Send the token as `Authorization: Bearer <access token>`.

## 3. Map your platform player IDs

A player in a match is an object with exactly one of `code`, the player's OPEN Code, and `platform_player_id`, your own ID for the player. A platform player ID counts only through a confirmed link:

- A member of the Event's verified Organizer links your ID to an OPEN player and confirms it. The link counts for that Organizer's Events only.
- Or the player links their own OPEN account to your platform through Log in with OPEN.

An ID with no confirmed link fails with the field code `unmapped_player`. To see which of your IDs resolve now, with a token that holds `ratings:read`, look them up with the Organizer's OPEN Code. It only reads, and takes up to 100 values:

```http
POST /api/v1/partner/ratings/lookup HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"organizer": "G-7K3M-QX9H", "platform_player_id": ["sandbox-player-1", "not-linked-player"]}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"demonstration": true,
 "results": [
  {"player": null, "platform_player_id": "sandbox-player-1", "found": true, "code": "P-7K3M-QX9H",
   "profile_url": "https://app.openpb.org/players/P-7K3M-QX9H",
   "ratings": {"doubles": {"rating": 3.569, "reliability": 13.8, "reliability_level": "new",
                           "reliability_path": {"target": 60.0, "verified_matches_needed": 1, "matches_needed_new_contacts": 7,
                                                "matches_needed_same_contacts": 10, "connectivity_capped": false,
                                                "assumed_match": {"match_type": "league", "best_of": 3, "games_played": 3, "game_target": 11,
                                                                  "effective_weight": 1.116, "played_on": "2026-01-15"},
                                                "engine_version": "1.1.0"},
                           "provisional": false, "established": false, "spec_version": "1.0.0rc1", "demonstration": true,
                           "official": true, "updated_at": "2026-01-15T18:00:00Z", "matches_played": 2, "last_played": "2026-01-15"}},
   "peak_ratings": null},
  {"player": null, "platform_player_id": "not-linked-player", "found": false, "code": null, "profile_url": null, "ratings": {}, "peak_ratings": null}]}
```

The results keep the request order. An ID that resolves comes back `found: true` with its OPEN Code and its ratings, `singles` and `doubles` only. `found: false` means no confirmed link, or a player OPEN does not share with partners. It never says which. [Field mapping](references/field-mapping.md) maps a typical platform's match data to the payload.

The same lookup gives each player's ratings, and their peak ratings when the body sets `include_peaks` to true (else `peak_ratings` is null). Show each one with its reliability (rule 1):

- `reliability`: the OPEN-earned reliability, 0 to 100. `reliability_level` is a label for it: `new`, `building`, or `reliable`.
- `established`: false means OPEN cannot call the rating reliable yet, so its `reliability_level` is `new` or `building`. The reliability you show already says this, so add no other label.
- `provisional`: true means the rating holds updates a full replay has not confirmed yet, and can change. This is a field for your code. Do not show players the word "provisional": the label "Pilot rating" already says that the rating can change.
- `reliability_path`: an estimate of what would raise the reliability to the level of an established rating. Null for a rating stored before OPEN kept it. It is never a promise: say what `assumed_match` it assumes, or leave it out.
- `official`: true for `singles` and `doubles`, the two formats that OPEN's official ratings will use. It does not make a rating live.
- `demonstration`: true for a pilot rating, which is unofficial and can change. Every rating is one today. Show the label "Pilot rating" next to it, and never present it as an official OPEN rating. OPEN recommends its own rating card, on a player's profile, once the player has connected their account: see [What you may show players](https://partner.openpb.org/#what-you-may-show-players).
- `peak_ratings`: the player's highest singles and doubles ratings, each with its own `reliability`, which you show next to it too. `peaks` holds only matches that left the player with `minimum_reliability` or more: show that number from the answer. A missing format means not enough reliable matches yet, never a low rating. `window_peak` is for checking divisions, together with the current rating. `lifetime_high` is not.

Ratings update after a submission, not in it, so a lookup right after a submission can show the ratings from before it.

## 4. Check the batch

Before a bulk submission, check it. The body is the bulk body: 1 to 100 matches in the submission format, version 1. The check records nothing.

```http
POST /api/v1/partner/matches/bulk/check HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"matches": [
  {"external_id": "league-2026-week1-1", "event": "E-7K3M-QX9H", "played_on": "2026-01-15", "format": "singles",
   "team_a": [{"platform_player_id": "sandbox-player-5"}], "team_b": [{"platform_player_id": "sandbox-player-6"}],
   "games": [{"team_a": 11, "team_b": 8}]},
  {"external_id": "league-2026-week1-2", "event": "E-7K3M-QX9H", "played_on": "2026-01-15", "format": "doubles",
   "team_a": [{"platform_player_id": "sandbox-player-1"}, {"platform_player_id": "sandbox-player-2"}],
   "team_b": [{"platform_player_id": "sandbox-player-3"}, {"platform_player_id": "not-linked-player"}],
   "games": [{"team_a": 11, "team_b": 7}, {"team_a": 9, "team_b": 11}, {"team_a": 11, "team_b": 5}]}
]}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"passed": [{"external_id": "league-2026-week1-1"}],
 "failed": [{"external_id": "league-2026-week1-2", "code": "validation_error", "message": "The request is not valid.",
             "errors": [{"field": "body.matches.1.team_b.1", "code": "unmapped_player", "message": "No confirmed mapping links this platform player ID to an OPEN player."}]}]}
```

Show the organizer the failed matches and their reasons. Submit only the ones that passed. A pass is advisory (rule 3).

## 5. Submit matches

### One match

`POST /api/v1/partner/matches` takes one match. A new match answers 201 with the stored match, `SubmittedMatchOut`, and its OPEN Code in `code`.

```http
POST /api/v1/partner/matches HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"external_id": "league-2026-week1-3", "event": "E-7K3M-QX9H", "played_on": "2026-01-15", "format": "doubles",
 "team_a": [{"platform_player_id": "sandbox-player-1"}, {"platform_player_id": "sandbox-player-2"}],
 "team_b": [{"platform_player_id": "sandbox-player-3"}, {"platform_player_id": "sandbox-player-4"}],
 "games": [{"team_a": 11, "team_b": 7}, {"team_a": 9, "team_b": 11}, {"team_a": 11, "team_b": 5}]}
```

```http
HTTP/1.1 201 Created
```

- 200 instead of 201 is only for a repeat of an old submission, from a release before v0.3.0, that confirmed a match the players reported themselves. The answer is the players' match, with an empty `external_id`. Store its `code`: the reads by `external_id` never list it.
- Read `status` and `held` in the answer to see whether the match counts now. After the trial period, a player's report that the other team has not confirmed normally does not stop your match: it is recorded beside the report and counts. The full rules are in [Two matches on one day](https://partner.openpb.org/submission-format/#two-matches-on-one-day) and [After the trial period](https://partner.openpb.org/submission-format/#after-the-trial-period).
- A refused match answers 422 `validation_error`, with one item per problem in `errors`, or 409 `duplicate_match`, with one item. A 403 `forbidden` has an empty `errors` and never says which rule refused the match: check that the Event's Organizer owns or granted your application and is verified, and that the match's Club allows that Organizer.

### Many matches

`POST /api/v1/partner/matches/bulk` takes the same body as the check, up to 100 matches.

```http
POST /api/v1/partner/matches/bulk HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"matches": [
  {"external_id": "league-2026-week1-1", "event": "E-7K3M-QX9H", "played_on": "2026-01-15", "format": "singles",
   "team_a": [{"platform_player_id": "sandbox-player-5"}], "team_b": [{"platform_player_id": "sandbox-player-6"}],
   "games": [{"team_a": 11, "team_b": 8}]}
]}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"succeeded": [{"external_id": "league-2026-week1-1", "code": "M-4F7K-9QX2-HB3D"}], "failed": []}
```

- Each match is checked and recorded on its own. One failure never stops the others.
- Store each `code` from `succeeded` with your match.
- Keep each item in `failed` with its reasons (rule 4), and do not send it again unchanged (rule 2).
- An item that fails with code `duplicate_match` and the field code `duplicate_match` repeats a match OPEN already has, such as one another sender sent ([full rules](https://partner.openpb.org/submission-format/#two-matches-on-one-day)). Keep it as failed, unless rule 2 says to send it once more.
- `external_id` is your own ID for the match, unique per application. If the answer is lost (a timeout or a server error), send the same batch again, within 30 days of the dates played. Later than that, a recorded match fails as `too_old` too: list it by `external_id` (section 6) to see whether OPEN has it. Each match already recorded comes back in `failed` with code `duplicate_match` and the field code `duplicate_external_id` and the earlier match's OPEN Code in `existing_code`. Mark it recorded. With the same IDs, no match is recorded twice.
- The answer has no `status` and no `held`. List the matches afterwards (section 6) to see whether each one counts.
- A bulk request counts once against the rate limit, however many matches it holds.

## 6. Read the statuses again

A match can be disputed, held, or voided after you submitted it. List your matches by `external_id`, up to 100 IDs per request, with `limit=100`. The request line must fit in 8190 bytes, or the server answers 414: that fits 100 IDs of up to 68 characters that need no percent encoding. Send fewer IDs per request when yours are longer.

```http
GET /api/v1/partner/matches?external_id=league-2026-week1-1&external_id=league-2026-week1-3&limit=100 HTTP/1.1
Authorization: Bearer <access token>
```

```http
HTTP/1.1 200 OK
```

The answer has `items`, a page of `SubmittedMatchOut`, newest first, and `count`, the number of matches that pass the filters. Each item has:

- `code` and `external_id`.
- `status`: `confirmed` for a match from a verified Organizer, `pending` while that Organizer is in its trial period (a match with no Event can be `pending` too), then `disputed` or `voided` when that happens. OPEN voids a match that stays `pending` for 30 days.
- `held`: true while a possible duplicate holds the match from counting. Show it as not counting yet. Do not resend it.
- `correction`: the OPEN Code of the match that corrected it, else null.

A voided match and its correction share an `external_id`, so 100 IDs can list more than 100 matches: raise `offset` by the page's length and read again until you have read `count` items or a page is empty. A failed match is never listed: OPEN did not store it. Read one match with `GET /api/v1/partner/matches/{code}`.

## 7. Correct or void a match

OPEN never edits a match. Fix a wrong score with a correction, never with a new match: both could count. A correction voids the match and records a new match with a new OPEN Code. The body is the match without `external_id`, `event`, and `club`. `played_on`, `format`, and `games` are required, and a team left out keeps its players. A correction may always keep the match's date, however old.

```http
PATCH /api/v1/partner/matches/M-4F7K-9QX2-HB3D HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"played_on": "2026-01-15", "format": "singles", "games": [{"team_a": 11, "team_b": 6}]}
```

```http
HTTP/1.1 200 OK
```

To void a match without a correction:

```http
DELETE /api/v1/partner/matches/M-4F7K-9QX2-HB3D HTTP/1.1
Authorization: Bearer <access token>
```

```http
HTTP/1.1 204 No Content
```

- A disputed match needs a `reason` in the body to be corrected or voided. Never name a player in it: it is kept in an audit log that cannot be erased. While the Event's Organizer is in its trial period, or for a match recorded during it, a disputed match gets 409 `conflict` instead: its players settle it.
- A correction or a void is not repeatable. A retry gets 409 `conflict`: read the match to see its `status` and `correction`.
- To move a match to another Event, void it and submit a new match with a new `external_id`. The new one is refused when the match was played more than 30 days ago.

## 8. Build against the sandbox

The sandbox is the OPEN backend on your own machine, with made-up data and an application already approved with every scope. Start it as the [sandbox guide](https://github.com/openpickleball/partner-docs/blob/main/pages/guides/sandbox.md) says: Docker Compose, the backend's `sandbox/compose.yaml`, and `OPEN_SANDBOX_IMAGE` set to a published backend image. Keep `OPEN_SANDBOX_IMAGE` set for every `docker compose` command, then print the sandbox's values with `docker compose logs setup`.

- The base URL is `http://localhost:8000`. Every path in this skill is relative to it.
- The `client_id` is `open-sandbox-client`. Setup prints its client secret, a published sandbox value. Read both from the environment, never from code.
- Setup prints the Organizer's and the Event's OPEN Codes. They change after each reset: never hard-code them. The codes in this skill's examples are made up.
- `sandbox-player-1` to `sandbox-player-10` are platform player IDs with confirmed links. `not-linked-player` has none, so a match that names it fails with the field code `unmapped_player`. A ratings lookup answers `found: false` for it. `sandbox-player-9` is 15, and is shared like an adult.
- `played_on` must not be in the future, must fall within the Event's dates, and must be at most 30 days ago. In the sandbox, use today's date.
- To see a 429 or an expired token sooner, start the sandbox with `API_PARTNER_THROTTLE_PER_MINUTE=4` or `OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS=60`.
- The seed's own matches have external IDs that start with `sandbox-seed-`. Never give your matches that prefix.
- `docker compose exec web python manage.py sandbox_check --client-id open-sandbox-client` reports whether your integration submitted its own matches, got a 409 `duplicate_match`, handled a 429, and renewed an expired token. Only a 409 from `POST /api/v1/partner/matches` or a correction counts, not a duplicate inside a bulk answer: submit one match twice to see it. The report is advisory.

A working sandbox run does, in order: get one token, look up which IDs resolve, check the batch, submit what passed, keep what failed with its reasons, read the statuses again by `external_id`, and print each rating with its reliability.

## Where to read more

- [Error codes](references/error-codes.md) and [field mapping](references/field-mapping.md), in this skill.
- The partner docs, at [partner.openpb.org](https://partner.openpb.org): the submission format, every error code, and the API reference of each release. [/llms.txt](https://partner.openpb.org/llms.txt) indexes them for tools.

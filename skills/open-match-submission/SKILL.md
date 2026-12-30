---
name: open-match-submission
description: Build an integration that submits pickleball match results to OPEN, the Open Pickleball Evaluation Network, through its partner API. Covers registration and approval, the OAuth2 client credentials token and scopes, mapping platform player IDs, the bulk check, single and bulk submission, reading match statuses again, corrections and voids, and the local partner sandbox. Use when writing or reviewing code that sends matches to OPEN, reads OPEN ratings, or handles OPEN API errors.
license: Apache-2.0
metadata:
  version: "0.8.0"
  api-release: "v0.3.0"
---

# Integrate OPEN match submission

This skill helps you build a platform's match submission to OPEN, the Open Pickleball Evaluation Network. It follows the partner integration guide's path. Version 0.8.0, checked against OPEN API release v0.3.0.

No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating (`demonstration: true`). Never present one to players as an official OPEN rating. [The pilot](https://partner.openpb.org/#the-pilot) says more.

Build and test against the local sandbox first (section 8). It needs no approval and no account.

## Rules you must never break

1. **Show the label "Pilot rating" and the reliability next to every rating.** Wherever the platform shows an OPEN rating, a peak rating included, show the label and its `reliability` next to it. For a current rating, `reliability_level` can stand in for the number. Section 3 lists what each rating field means.
2. **Give each match one `external_id`, and never resend a failed one unchanged.** Store the ID before you send, and use it for every retry. Two IDs are two matches, and both normally count, even with the same teams, date, and scores, so a retry with a new ID counts the match twice. OPEN refuses an ID your application already used, even when the earlier match is voided: section 5 says what to do then. The full rules are in [Two matches on one day](https://partner.openpb.org/submission-format/#two-matches-on-one-day). A match in the `failed` list of a check or a bulk request failed for a reason that a resend of the same payload will not fix. Send it again, with the same `external_id`, only when one of these holds:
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

The [example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python) is a small Python program that follows the rules above against the sandbox: the bulk check before submitting, failed matches kept with their reasons and never resent unchanged (except a failure with field code `unmapped_player` once every player in the match resolves, a stricter form of rule 2), one wait on `Retry-After` with no retry loop, statuses read again by `external_id`, and the reliability and the label "Pilot rating" printed next to every rating. Read it before you write your own.

## Client libraries

OPEN publishes a client for Python, `openpickleball-client`, and one for TypeScript, `@openpickleball/client`. Version 0.3.0 of each is built from API release v0.3.0. Each gets and renews the token, waits `Retry-After` once after a 429 when it is at most 60 seconds, the default limit, and raises one error type with OPEN's `code`. Your code still keeps the other rules above. [Client libraries](https://partner.openpb.org/guides/client-libraries/) says how to install and use them. You do not need one: every request in this skill works with any HTTP library.

## 1. Register and get approved

Production needs an approved Partner Application: an OAuth2 confidential client with a `client_id` and a client secret.

- An OPEN account with a verified login address registers the application with `POST /api/v1/me/partner-applications`. The answer shows the client secret once. Store it in a secret store.
- Ask for the `results_only` Scope Set to submit matches and read them back, with `matches:write` and `matches:read`. Ask for `submitter` if the platform also reads ratings, looks up which IDs resolve (section 3), or uses webhooks. `read_only` cannot submit. An application cannot move between `read_only` and `results_only` directly: ask for `submitter`.
- Ask for production access with `POST /api/v1/me/partner-applications/{client_id}/production-request`. OPEN moderators approve each application by hand. Until then, the application gets no token.
- Do not send match results to production until [the pilot](https://partner.openpb.org/#the-pilot) opens. Build and test in the sandbox until then.
- **Matches for an Event.** The application submits only for the Events of a verified Organizer that owns it or granted it access. To ask for a grant, give the Organizer's admin your `client_id`: the admin adds it in the OPEN app. `GET /api/v1/partner/organizers` lists these Organizers, with `relation` and `verified`.
- **Matches with no Event.** The application may send these only after a second approval, which comes after the production approval. To ask for it, open an issue in the [partner docs repository](https://github.com/openpickleball/partner-docs/issues), or email `info@openpb.org` if you have no GitHub account. Give the `client_id`, what the application does, and which kinds of matches it would send. Never put a client secret or a player's data in either. Without this approval, a match with no Event gets 403 `forbidden`. [Matches with no Event](https://partner.openpb.org/submission-format/#matches-with-no-event) has the rules.

**The trial period.** Every newly verified Organizer starts in a trial period. So does every application newly approved to send matches with no Event, for those matches only. A match recorded during it has the status `pending`, and does not count until a player on each team confirms it in OPEN or an OPEN moderator releases it. The end of the trial period does not confirm it, and OPEN voids a match that stays `pending` for 30 days. So tell the organizer that the players must confirm or, for a match with no Event, tell the players in your own app. The trial period ends without a request from you, but only once enough of its matches are confirmed and enough days have passed. No partner API read shows it. The `status` of a new match does: `pending` during it, and normally `confirmed` after it. [The trial period](https://partner.openpb.org/submission-format/#the-trial-period) has the rules for an application, and [Who confirms a match](https://partner.openpb.org/submitted-matches/#who-confirms-a-match) covers an Organizer.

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

- Reuse one token for every request, and get a new one shortly before `expires_in` runs out: 60 seconds early, or a tenth of `expires_in` early when that is shorter. Never ask for a token per request: the token endpoint has its own limit. [Limits](https://partner.openpb.org/limits/) lists every rate limit.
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

The same lookup gives each player's ratings, and their peak ratings when the body sets `include_peaks` to true (else `peak_ratings` is null). Show each one with the label "Pilot rating" and its reliability (rule 1). Each rating in `ratings` has:

- `reliability`: the OPEN-earned reliability, 0 to 100. `reliability_level` is a label for it: `new`, `building`, or `reliable`.
- `established`: false means OPEN cannot call the rating reliable yet, so its `reliability_level` is `new` or `building`. The level already says this, so add no other label.
- `provisional`: true means the rating holds updates a full replay has not confirmed yet, and can change. This is a field for your code. Do not show players the word "provisional": the label "Pilot rating" already says that the rating can change.
- `reliability_path`: an estimate of what would raise the reliability to the level of an established rating. Null for a rating stored before OPEN kept it. It is never a promise: say what `assumed_match` it assumes, or leave it out.
- `official`: true for `singles` and `doubles`, the two formats that OPEN's official ratings will use. It does not make a rating live.
- `demonstration`: true for a pilot rating, which is unofficial and can change. Every rating is one today. Show the label "Pilot rating" next to it, and never present it as an official OPEN rating. OPEN recommends its own rating card, on a player's profile, once the player has connected their account: see [What you may show players](https://partner.openpb.org/#what-you-may-show-players).

`peak_ratings` holds the player's highest singles and doubles ratings. A peak rating has only `rating`, `reliability`, `spec_version`, `official`, and `demonstration`. It has no `reliability_level`, `established`, `provisional`, or `reliability_path`, so show the number in `reliability` next to it, with the label "Pilot rating". `peaks` holds only matches that left the player with `minimum_reliability` or more: show that number from the answer. A missing format means not enough reliable matches yet, never a low rating. `window_peak` is for checking divisions, together with the current rating, but not yet: no official OPEN rating is live. `lifetime_high` is never for divisions.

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
Content-Type: application/json

{"code": "M-8T5C-3WZ6-NK1R", "external_id": "league-2026-week1-3", "status": "confirmed", "held": false,
 "event": "E-7K3M-QX9H", "club": null, "played_on": "2026-01-15", "location": "", "format": "doubles",
 "scoring_type": "side_out", "best_of": 3, "game_target": 11, "win_by": 2, "score_cap": null,
 "team_a": [{"code": "P-7K3M-QX9H", "platform_player_id": "sandbox-player-1"}, {"code": "P-3D8N-WT5V", "platform_player_id": "sandbox-player-2"}],
 "team_b": [{"code": "P-9R2F-CJ6B", "platform_player_id": "sandbox-player-3"}, {"code": "P-5H4X-ZE8M", "platform_player_id": "sandbox-player-4"}],
 "games": [{"number": 1, "team_a": 11, "team_b": 7}, {"number": 2, "team_a": 9, "team_b": 11}, {"number": 3, "team_a": 11, "team_b": 5}],
 "event_label": "", "bracket_label": "", "match_type": "league", "created_at": "2026-01-15T18:30:00Z", "correction": null}
```

- 200 instead of 201 is only for a repeat of an old submission, from a release before v0.3.0, that confirmed a match the players reported themselves. The answer is the players' match, with an empty `external_id`. Store its `code`: the reads by `external_id` never list it.
- Read `status` and `held` in the answer to see whether the match counts now. After the trial period (section 1), a player's report that the other team has not confirmed normally does not stop your match: it is recorded beside the report and counts. The full rules are in [Two matches on one day](https://partner.openpb.org/submission-format/#two-matches-on-one-day) and [After the trial period](https://partner.openpb.org/submission-format/#after-the-trial-period).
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
- `external_id` is your own ID for the match, unique per application. If the answer is lost (a timeout or a server error), send the same batch again, within 30 days of the dates played. Later than that, a recorded match fails as `too_old` too: list it by `external_id` (section 6) to see whether OPEN has it, and its `status`. Each match already recorded comes back in `failed` with code `duplicate_match` and the field code `duplicate_external_id` and the earlier match's OPEN Code in `existing_code`. Read that match's `status` before you mark yours, as the next part says. With the same IDs, no match is recorded twice.
- The answer has no `status` and no `held`. List the matches afterwards (section 6) to see whether each one counts.
- A bulk request counts once against the rate limit, however many matches it holds.

### An `external_id` OPEN already has

OPEN refuses an `external_id` your application already used, whatever the earlier match's status, voided included. One match answers 409 `duplicate_match`. A bulk request or a check lists it in `failed` with code `duplicate_match`. The item in `errors` has the field code `duplicate_external_id`, and the earlier match's OPEN Code in `existing_code`. A check leaves `existing_code` out when the ID repeats inside the same request: then your own batch holds the ID twice, so fix the batch.

This says that OPEN has a match with this ID. It does not say that the match counts. List the refused matches by `external_id`, up to 100 in one request (section 6). For each one, take the row whose `code` is the `existing_code`, store that code, and look at its `status`. If no row has it, keep the match as failed and show it to the organizer.

- `confirmed`: recorded. It counts, unless `held` is true.
- `pending`: recorded, but it does not count until a player on each team confirms it. An OPEN moderator can release only a match recorded during a trial period.
- `disputed`: recorded, but it does not count now. Show it to the organizer, and do not send it again. Your code must never settle a dispute on its own: a person decides, and writes the `reason`, unless the trial period leaves it to the players (section 7).
- `voided`: it does not count, and no match with this ID does. When there is a correction that is not voided, `existing_code` names the correction instead. Show the organizer that the match is voided, and never send it again automatically.

A person can decide to send the result of a voided match as a new match, with a new `external_id`, in two cases only: your own application voided the match by mistake, or it voided the match to move it to another Event. In both cases, no player had disputed the match, and it was played at most 30 days ago. Do this once: before you send it, make the new ID the match's current ID in your records, keep the old one beside it, and use the new one for every retry and read. Read `status` and `held` in the answer: a new match with no Event can be `pending` when it repeats an earlier one, also a voided one.

When anybody else voided the match, or a player had disputed it, do not send it again, even though OPEN may accept it. The API does not say who voided a match, or why, so your own record of the void decides.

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
Content-Type: application/json

{"code": "M-6J9P-2RV4-XE7G", "external_id": "league-2026-week1-1", "status": "confirmed", "held": false,
 "event": "E-7K3M-QX9H", "club": null, "played_on": "2026-01-15", "location": "", "format": "singles",
 "scoring_type": "side_out", "best_of": 1, "game_target": 11, "win_by": 2, "score_cap": null,
 "team_a": [{"code": "P-2V7K-MG4T", "platform_player_id": "sandbox-player-5"}],
 "team_b": [{"code": "P-8Q6W-RN3C", "platform_player_id": "sandbox-player-6"}],
 "games": [{"number": 1, "team_a": 11, "team_b": 6}],
 "event_label": "", "bracket_label": "", "match_type": "league", "created_at": "2026-01-15T19:05:00Z", "correction": null}
```

The answer is the new match, not the old one. It has a new `code` and keeps the `external_id`. Store the new code. A read of the old code now shows the `status` `voided`, and the new code in `correction`.

To void a match without a correction:

```http
DELETE /api/v1/partner/matches/M-6J9P-2RV4-XE7G HTTP/1.1
Authorization: Bearer <access token>
```

```http
HTTP/1.1 204 No Content
```

A disputed match needs a `reason` in the body, to be voided as here or to be corrected:

```http
DELETE /api/v1/partner/matches/M-3N7D-QG5X-8VJ2 HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"reason": "Score entered for the wrong court."}
```

```http
HTTP/1.1 204 No Content
```

- Send a `reason` only for a disputed match. Without one, a disputed match fails with the field code `reason_required`. With one, a `pending` or `confirmed` match fails with the field code `reason_refused`. A voided match gets 409 `conflict` either way. Never name a player in it: it is kept in an audit log that cannot be erased.
- The trial period (section 1) limits changes. While the Event's Organizer is in it, or for a match recorded during it, a disputed match gets 409 `conflict`: its players settle it. While your application is in its own, every correction or void of a match with no Event gets 409 `conflict`.
- A correction or a void is not repeatable. A retry gets 409 `conflict`: read the match to see its `status` and `correction`.
- To move a match to another Event, void it and send it as a new match, under the conditions at the end of section 5: a person decides, no player had disputed it, and it was played at most 30 days ago. Check them before you void it.

## Give organizers a screen to manage their matches

Recommend this screen to the platform's developer, and build it when they agree. OPEN strongly recommends it, and it is not a condition of production approval. The design is the platform's. Without it, an organizer may not learn that a match failed, is disputed, or does not count, and cannot fix it in the app they used.

On it, let the person who submitted the matches:

| Action | How |
| --- | --- |
| See which matches can be sent, and why the others cannot | `POST /api/v1/partner/matches/bulk/check` (section 4) |
| Submit | `POST /api/v1/partner/matches` or `POST /api/v1/partner/matches/bulk` (section 5) |
| See submitted matches, and whether each one counts now | `GET /api/v1/partner/matches`, with the `status` and `held` filters (section 6) |
| See failed matches and their reasons, fix them, and send them again | Kept by the platform (rule 4). Send a fixed match again with the same `external_id` (rule 2), within 30 days of the date played. When a submission fails with the field code `duplicate_external_id`, OPEN already has a match with that ID: read it, and show it with its `status` beside the platform's own (section 5). If the players, date, or score differ, a person decides what to do: the same match may need a correction (section 7), and a different match needs its own new `external_id`. |
| Correct a match | `PATCH /api/v1/partner/matches/{code}` (section 7) |
| Void a match | `DELETE /api/v1/partner/matches/{code}` (section 7) |
| Leave a match out | In the platform only: do not send it |

- Never show only "Success". Show whether each match is `pending`, `confirmed`, `disputed`, or `voided`, and whether it is `held`. It counts now only when it is `confirmed` and not `held`. Read the matches again after submitting, because this can change.
- Say what each button does. A correction voids the old match and records a new one with a new OPEN Code. A void keeps the match on record. Neither edits or deletes it.
- For a wrong score, offer a correction, not "void and send again". OPEN takes a new match only within 30 days of the date played, but a correction may keep the match's own date, however old. A voided match also keeps its `external_id`, so OPEN refuses a new match with that ID.
- Ask for a `reason` when the match is disputed, and only then. A person writes it, never your code, and it must not name a player (sections 5 and 7).
- On a 409 `conflict`, read the match again first: a match that is already voided gets it too. Otherwise a trial period does not allow the change, and it is up to the players (section 7). Tell the organizer that the players settle a dispute, and that a player can dispute a wrong match.
- On a 404 to a correction or a void, tell the organizer that the application may no longer change the match, such as after its Organizer removed the grant or lost its verification. Do not retry until the cause is fixed. [Who may change a match](https://partner.openpb.org/submission-format/#who-may-change-a-match) has the rules.
- Decide who may do this. OPEN authorizes the application, not the person using it, and the list mixes the matches of every Organizer the application acts for. So the platform must decide who may see, submit, correct, and void each match, such as the person who submitted it and the event's organizers.

The integration guide has [the same advice](https://partner.openpb.org/guides/integration/#give-organizers-a-screen-to-manage-their-matches).

## 8. Build against the sandbox

The sandbox is the OPEN backend on your own machine, with made-up data and an application already approved with every scope. Follow three sections of the sandbox guide, in order: [What you need](https://partner.openpb.org/guides/sandbox/#what-you-need), for Docker, `compose.yaml`, and the image to name in `OPEN_SANDBOX_IMAGE`; [Start the sandbox](https://partner.openpb.org/guides/sandbox/#start-the-sandbox); and [Get the credentials](https://partner.openpb.org/guides/sandbox/#get-the-credentials), for the values setup prints. Keep `OPEN_SANDBOX_IMAGE` set for every `docker compose` command.

- The base URL is `http://localhost:8000`. Every path in this skill is relative to it.
- The `client_id` is `open-sandbox-client`. Setup prints its client secret, a published sandbox value. Read both from the environment, never from code.
- Setup prints the Organizer's and the Event's OPEN Codes. They change after each reset: never hard-code them. The codes in this skill's examples are made up.
- `sandbox-player-1` to `sandbox-player-10` are platform player IDs with confirmed links. `not-linked-player` has none, so a match that names it fails with the field code `unmapped_player`. A ratings lookup answers `found: false` for it. `sandbox-player-9` is 15, and is shared like an adult.
- The application may also [send a match with no Event](https://partner.openpb.org/guides/sandbox/#send-a-match-with-no-event). It stays in its trial period, so these matches are `pending`. Name their players by OPEN Code: the seeded platform player IDs count only for the Event.
- `played_on` must not be in the future, must fall within the Event's dates, and must be at most 30 days ago. In the sandbox, use today's date.
- To see a 429 or an expired token sooner, start the sandbox with `API_PARTNER_THROTTLE_PER_MINUTE=4` or `OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS=60`.
- The seed's own matches have external IDs that start with `sandbox-seed-`. Never give your matches that prefix.
- `docker compose exec web python manage.py sandbox_check --client-id open-sandbox-client` reports whether your integration submitted its own matches, got a 409 `duplicate_match`, handled a 429, and renewed an expired token. Only a 409 from `POST /api/v1/partner/matches` or a correction counts, not a duplicate inside a bulk answer: submit one match twice to see it. The report is advisory.

A working sandbox run does, in order: get one token, look up which IDs resolve, check the batch, submit what passed, keep what failed with its reasons, read the statuses again by `external_id`, and print each rating with its reliability and the label "Pilot rating".

## Where to read more

- [Error codes](references/error-codes.md) and [field mapping](references/field-mapping.md), in this skill.
- The partner docs, at [partner.openpb.org](https://partner.openpb.org): the submission format, every error code, and the API reference of each release. [/llms.txt](https://partner.openpb.org/llms.txt) indexes them for tools.

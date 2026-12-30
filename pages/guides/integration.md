---
description: Take a platform, club system, or tournament tool from the sandbox to production with OAuth2 client credentials, ratings reads, single and bulk match submission, and the display rules.
---

# Integration guide

This guide takes your platform from its first token to production. Follow the steps in order. Steps 1 to 8 run against the [partner sandbox](sandbox.md) on your own machine, so you can try every request before you ask OPEN for anything. To see a rating, the rating card, account linking, and a webhook work first, follow the [quick start](quick-start.md), which takes about 15 minutes.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating (`demonstration: true`). Read [what you may show players](../index.md#what-you-may-show-players).

## How an integration works

- **One application, one secret.** Your platform is a Partner Application: an OAuth2 confidential client with a `client_id` and a client secret. It gets access tokens with the client credentials grant and sends them as `Authorization: Bearer <access token>`.
- **One submission format.** Every way a partner sends a match, the single endpoint, the bulk endpoint, and the CSV upload, uses the same payload with the same rules: the [submission format](../submission-format.md), version 1. There is no second format.
- **Matches need an Organizer.** A match belongs to an Event, and the Event to a verified Organizer. Your application submits only for Organizers that own it or granted it access.
- **Free.** Reading ratings and sending matches cost nothing, for every partner.

The [API reference](../api/index.md) lists every operation and schema. The [error codes](../error-codes.md) page lists every error a partner can get.

## The steps

1. [Start the sandbox](#1-start-the-sandbox)
2. [Get an access token](#2-get-an-access-token)
3. [Read one player's ratings](#3-read-one-players-ratings)
4. [Look up ratings for many players](#4-look-up-ratings-for-many-players)
5. [Submit one match](#5-submit-one-match)
6. [Read, correct, and void your matches](#6-read-correct-and-void-your-matches)
7. [Submit league results in bulk](#7-submit-league-results-in-bulk)
8. [Revoke a token](#8-revoke-a-token)
9. [Register your application](#9-register-your-application)
10. [Ask for production access](#10-ask-for-production-access)
11. [Get access to Organizers and their players](#11-get-access-to-organizers-and-their-players)
12. [Rotate your client secret](#12-rotate-your-client-secret)

Between steps 7 and 8, the guide recommends [a screen where organizers manage their matches](#give-organizers-a-screen-to-manage-their-matches). After the steps, the guide covers [errors, throttling, and idempotency](#errors-throttling-and-idempotency), [showing OPEN ratings](#showing-open-ratings), the [read-only integration](#read-only-integration), [adding OPEN to an existing integration](#adding-open-to-an-existing-integration), [sending each match to both systems](#sending-each-match-to-both-systems), and [webhooks](#webhooks).

## 1. Start the sandbox

The sandbox is the OPEN backend on your machine, with made-up data and an application that is already approved with every scope. Start it as the [sandbox guide](sandbox.md#start-the-sandbox) says, then print its credentials and OPEN Codes:

```bash
docker compose logs setup
```

Keep these values in your shell for the commands below. Use the values setup printed, not the placeholders:

```bash
export OPEN_BASE_URL=http://localhost:8000
export CLIENT_ID='<client_id from setup>'
export CLIENT_SECRET='<client secret from setup>'
export ORGANIZER='<Organizer code from setup>'
export EVENT='<Event code from setup>'
export PLAYER='<OPEN Code of sandbox-player-1 from setup>'
```

The platform player IDs `sandbox-player-1` to `sandbox-player-10` are fixed. The OPEN Codes change after each reset.

!!! tip "Try it in your request tool"

    The [request collection](https://github.com/openpickleball/partner-docs/tree/main/collection) runs steps 2 to 8 in order against the sandbox, with the token request already wired up. It is a Bruno collection of plain files. Put the values above in its `sandbox` environment and run it.

!!! tip "See a whole integration run"

    The [example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python) is a small Python program for a made-up league. It reads the same values under its own names: export `OPEN_BASE_URL`, `OPEN_CLIENT_ID`, `OPEN_CLIENT_SECRET`, `OPEN_ORGANIZER`, and `OPEN_EVENT`, as its README shows. Then one command checks and submits a season's matches, keeps the one that fails, waits after a 429, reads the statuses again, and prints each rating with its reliability.

## 2. Get an access token

Ask the token endpoint for a token with the client credentials grant. Authenticate with your `client_id` and client secret (HTTP Basic, as below, or `client_id` and `client_secret` in the form body), and name every scope you need:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=client_credentials \
  -d "scope=matches:read matches:write ratings:read" \
  "$OPEN_BASE_URL/oauth/token/"
```

```json
{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "matches:read matches:write ratings:read"}
```

Keep the token for the next steps:

```bash
export TOKEN='<access token>'
```

### Scopes

| Scope | What it allows | Operations |
| --- | --- | --- |
| `ratings:read` | Read OPEN ratings. | `GET /api/v1/partner/players/{code}/ratings`, `GET /api/v1/partner/players/{code}/rating-history`, `GET /api/v1/partner/ratings`, `POST /api/v1/partner/ratings/lookup`, `POST /api/v1/rating-cards` (not with a player's token) |
| `matches:write` | Submit and change matches. | `POST /api/v1/partner/matches`, `PATCH` and `DELETE /api/v1/partner/matches/{code}`, `POST /api/v1/partner/matches/bulk`, `POST /api/v1/partner/matches/bulk/check`, `POST /api/v1/partner/matches/{code}/vouch`, `GET /api/v1/partner/organizers`, `GET /api/v1/partner/clubs` |
| `matches:read` | Read the matches your application submitted. | `GET /api/v1/partner/matches`, `GET /api/v1/partner/matches/{code}`, `GET /api/v1/partner/organizers`, `GET /api/v1/partner/clubs` |
| `profile:read` | Read the OPEN Code and profile link of a player who linked their account. Useful only in a player's token from Log in with OPEN: a client credentials token can hold it, but these operations answer it with 403 [`player_token_required`](../error-codes.md#403-forbidden). | `GET /api/v1/me`, `PUT /api/v1/me/platform-link` |
| `eligibility:read` | Read the age and gender division of a player who linked their account and allowed it. Useful only in a player's token, like `profile:read`. | `GET /api/v1/me/eligibility` |
| `webhooks:manage` | Set up and change webhooks (see [Webhooks](#webhooks)). | `GET` and `POST /api/v1/partner/webhooks`, `GET`, `PATCH`, and `DELETE /api/v1/partner/webhooks/{code}`, `POST /api/v1/partner/webhooks/{code}/rotate-secret`, `POST /api/v1/partner/webhooks/{code}/test` |

An approved application holds one Scope Set:

- `read_only`: `ratings:read` and `webhooks:manage`.
- `results_only`: `matches:write` and `matches:read`, to send results and nothing more. It gets no webhook events.
- `submitter`: all six scopes above.

There are no default scopes. A token request must name at least one scope, each once, and each in your application's Scope Set, or it gets [`invalid_scope`](../error-codes.md#token-endpoint-errors). A token never holds a scope your application has lost: if a moderator narrows the Scope Set, a request that needs the lost scope gets 403 [`insufficient_scope`](../error-codes.md#403-forbidden) at once, even with a token issued before.

### Token lifetime

- An access token lasts one hour (`expires_in`, in seconds). The sandbox lets you set a shorter lifetime to test expiry (see [Lower the limits](sandbox.md#lower-the-limits)).
- The client credentials grant gives no refresh token. When a token expires, ask for a new one the same way.
- Reuse one token for every request until it expires. Do not ask for a token per request: the token endpoint has its own limit (see [Throttling](#throttling)).
- Every token of your application ends at once when OPEN suspends or revokes the application, or when you end its previous client secret (step 12). After any 401 from the API, get a new token and send the request again once.
- Call the token endpoint from your server only. Never put the client secret in a browser or a mobile app. The `/oauth/` endpoints do not allow cross-origin browser requests.

## 3. Read one player's ratings

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "$OPEN_BASE_URL/api/v1/partner/players/$PLAYER/ratings"
```

The answer has the player's OPEN Code, a `profile_url`, and one rating per format the player has, `singles` and `doubles` only. Each rating comes with its reliability. Read [Showing OPEN ratings](#showing-open-ratings) before you show one.

```json
{
  "code": "P-7K3M-QX9H",
  "profile_url": "https://app.openpb.org/players/P-7K3M-QX9H",
  "demonstration": true,
  "ratings": {
    "doubles": {
      "rating": 3.569,
      "reliability": 13.8,
      "reliability_level": "new",
      "reliability_path": {
        "target": 60.0,
        "verified_matches_needed": 1,
        "matches_needed_new_contacts": 7,
        "matches_needed_same_contacts": 10,
        "connectivity_capped": false,
        "assumed_match": {
          "match_type": "league",
          "best_of": 3,
          "games_played": 3,
          "game_target": 11,
          "effective_weight": 1.116,
          "played_on": "2026-12-08"
        },
        "engine_version": "1.1.0"
      },
      "provisional": false,
      "established": false,
      "spec_version": "1.0.0rc1",
      "demonstration": true,
      "official": true,
      "updated_at": "2026-12-08T01:18:33.965Z",
      "matches_played": 2,
      "last_played": "2026-11-14"
    }
  }
}
```

`GET /api/v1/partner/players/{code}/rating-history` lists every change to the same ratings, newest first, paged with `limit` and `offset`. Its items have no `reliability_path`.

A player OPEN does not share with partners gets the same 404 [`not_found`](../error-codes.md#404-not-found) as an unknown code. OPEN does not share a player whose account is not active or whose birth year and month were removed. Players aged 13 to 17 are shared like adults: in the sandbox, `sandbox-player-9` is 15. The rating history follows the same sharing rule.

## 4. Look up ratings for many players

One request looks up to 100 players, by OPEN Code (`player`), by your own platform player ID (`platform_player_id`), or both. Platform player IDs need `organizer`: the OPEN Code of the Organizer whose confirmed links they use, which must own or have granted your application.

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "$OPEN_BASE_URL/api/v1/partner/ratings?player=$PLAYER&organizer=$ORGANIZER&platform_player_id=sandbox-player-2&platform_player_id=sandbox-player-unlinked"
```

The answer has one result per value, in the order sent: every `player` first, then every `platform_player_id`. An ID no player is linked to, such as `sandbox-player-unlinked`, is `found: false`. So is a player OPEN does not share, without saying why.

```json
{
  "demonstration": true,
  "results": [
    {"player": "P-7K3M-QX9H", "platform_player_id": null, "found": true, "code": "P-7K3M-QX9H", "profile_url": "https://app.openpb.org/players/P-7K3M-QX9H", "ratings": {"doubles": {"rating": 3.569, "reliability": 13.8, "...": "..."}}, "peak_ratings": null},
    {"player": null, "platform_player_id": "sandbox-player-2", "found": true, "code": "P-4N8D-2VQB", "profile_url": "https://app.openpb.org/players/P-4N8D-2VQB", "ratings": {"...": "..."}, "peak_ratings": null},
    {"player": null, "platform_player_id": "sandbox-player-unlinked", "found": false, "code": null, "profile_url": null, "ratings": {}, "peak_ratings": null}
  ]
}
```

A GET request line must fit in 8190 bytes. For long platform player IDs, send the same values as a JSON body to `POST /api/v1/partner/ratings/lookup`, which only reads.

### Peak ratings

Add `include_peaks=true` to the `GET`, or `"include_peaks": true` to the body of the `POST`, to get each player's peak ratings too:

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "$OPEN_BASE_URL/api/v1/partner/ratings?player=$PLAYER&include_peaks=true"
```

Each player found then has `peak_ratings`. Without `include_peaks`, and for a player not found, it is null. This one is made up, for a player with enough matches:

```json
{
  "demonstration": true,
  "window_days": 365,
  "window_start": "2025-12-08",
  "minimum_reliability": 60.0,
  "replay": {
    "as_of": "2026-12-08",
    "engine_version": "1.1.0",
    "spec_version": "1.0.0rc1",
    "config_version": "1.1.0",
    "config_fingerprint": "0123456789abcdef",
    "params_version": "v1"
  },
  "peaks": {
    "doubles": {
      "window_peak": {"rating": 4.012, "reliability": 71.5, "spec_version": "1.0.0rc1", "official": true, "demonstration": true},
      "lifetime_high": {"rating": 4.105, "reliability": 66.2, "spec_version": "1.0.0rc1", "official": true, "demonstration": true}
    }
  }
}
```

- `window_peak`: the player's highest rating from a match played in the last `window_days` days. Use it to check which division a player may enter, together with the current rating: take the higher one. It stays up when the current rating drops. This is a recommendation, and your division rules are yours.
- `lifetime_high`: the highest rating from any match, however long ago. It is for a profile, not for divisions.
- Only a match that left the player with a reliability of `minimum_reliability` or more counts for a peak. Show that number from the answer, and never keep your own copy: it can change.
- When `singles` or `doubles` is missing from `peaks`, say "not enough reliable matches yet". When only `window_peak` is null, say the same about the last `window_days` days. Never show either as zero or as a low rating.
- Show each peak with its own `reliability` next to it.
- Peaks come from OPEN's full recalculation of every match (`replay`). A new match can take up to about a week to show in them.

When a player has no peak in singles or doubles, `replay` is null and `peaks` is empty. Every seeded player in the sandbox gets this answer, because they have too few matches:

```json
{
  "demonstration": true,
  "window_days": 365,
  "window_start": "2025-12-08",
  "minimum_reliability": 60.0,
  "replay": null,
  "peaks": {}
}
```

No official OPEN rating is live, so do not decide who may enter an event with a peak yet. The backend's [guidance on peak ratings](https://github.com/openpickleball/backend/blob/v0.3.0/docs/peak-ratings.md) says more.

## 5. Submit one match

Write the match in the [submission format](../submission-format.md). This doubles match names its players by platform player ID, through the sandbox Organizer's confirmed links. `played_on` must not be in the future, must fall within the Event's dates, and must be at most 30 days ago, counted in UTC days. So send matches as they are played, not when a long Event ends.

```bash
cat > match.json <<EOF
{
  "external_id": "guide-match-1",
  "event": "$EVENT",
  "played_on": "$(date +%F)",
  "format": "doubles",
  "team_a": [{"platform_player_id": "sandbox-player-1"}, {"platform_player_id": "sandbox-player-2"}],
  "team_b": [{"platform_player_id": "sandbox-player-3"}, {"platform_player_id": "sandbox-player-4"}],
  "games": [{"team_a": 11, "team_b": 7}, {"team_a": 9, "team_b": 11}, {"team_a": 11, "team_b": 5}]
}
EOF
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d @match.json "$OPEN_BASE_URL/api/v1/partner/matches"
```

A new match answers 201 with the stored match and its OPEN Code:

```json
{
  "code": "M-4F7K-9QX2-HB3D",
  "external_id": "guide-match-1",
  "status": "confirmed",
  "held": false,
  "event": "E-3W1Y-K8BB",
  "format": "doubles",
  "scoring_type": "side_out",
  "best_of": 3,
  "game_target": 11,
  "match_type": "league",
  "team_a": [{"code": "P-7K3M-QX9H", "platform_player_id": "sandbox-player-1"}, {"code": "P-4N8D-2VQB", "platform_player_id": "sandbox-player-2"}],
  "...": "..."
}
```

`external_id` is your own ID for the match, unique per application. Send the same request again and it answers 409 [`duplicate_match`](../error-codes.md#409-conflict), with the earlier match's OPEN Code in `existing_code`. That is what makes a retry safe (see [Idempotency](#idempotency)).

Give each match one `external_id`, store it before you send, and use it for every retry. Two IDs are two matches, and both normally count, even with the same teams, date, and scores. So a retry with a new ID counts the match twice. Read `status` and `held` in the answer to see whether a match counts now. [Two matches on one day](../submission-format.md#two-matches-on-one-day) has the full rules.

## 6. Read, correct, and void your matches

Set `MATCH` to the `code` from step 5.

- Read one match: `GET /api/v1/partner/matches/{code}` (`matches:read`).
- List your matches: `GET /api/v1/partner/matches`, newest first, paged with `limit` (at most 100) and `offset`, and filtered by `external_id`, `status`, and `held`.

```bash
export MATCH='<match code from step 5>'
curl -s -H "Authorization: Bearer $TOKEN" "$OPEN_BASE_URL/api/v1/partner/matches/$MATCH"
curl -s -H "Authorization: Bearer $TOKEN" "$OPEN_BASE_URL/api/v1/partner/matches?external_id=guide-match-1&limit=100"
```

Each read shows the match as it is now: `status` (`pending`, `confirmed`, `disputed`, or `voided`) and `held` (true while a possible duplicate holds it from counting).

OPEN never edits a match. A correction voids it and records a new match with a new OPEN Code:

```bash
curl -s -X PATCH -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{\"played_on\": \"$(date +%F)\", \"format\": \"doubles\", \"games\": [{\"team_a\": 11, \"team_b\": 7}, {\"team_a\": 9, \"team_b\": 11}, {\"team_a\": 11, \"team_b\": 6}]}" \
  "$OPEN_BASE_URL/api/v1/partner/matches/$MATCH"
```

The answer is the correction, with its own `code`. A read of the old code now shows `status: voided` and the correction's code in `correction`. To void a match without a correction, send `DELETE /api/v1/partner/matches/{code}`, which answers 204. A disputed match needs a `reason` in the body for both. While the Event's Organizer is in its trial period, or for a match recorded during it, a disputed match gets 409 [`conflict`](../error-codes.md#409-conflict) instead: its players settle it (see [Reasons](../submission-format.md#reasons)). The [submission format](../submission-format.md#corrections) has the rules.

## 7. Submit league results in bulk

A platform that sends a league's results sends them in this order.

### Map your player IDs

Each player in a match is an OPEN Code or your own platform player ID. A platform player ID counts only through a confirmed link:

- A member of the Event's verified Organizer links your ID to an OPEN player and confirms it (see [step 11](#11-get-access-to-organizers-and-their-players)). The link counts only for that Organizer's Events.
- Or the player links their own OPEN account to your platform through Log in with OPEN, which counts for every Organizer your application acts for. The [account linking guide](account-linking.md) shows how.

An ID with no confirmed link fails with [`unmapped_player`](../error-codes.md#field-codes). In the sandbox, `sandbox-player-1` to `sandbox-player-10` are already linked and confirmed.

### Check the batch

`POST /api/v1/partner/matches/bulk/check` takes the bulk body, 1 to 100 matches, and answers which would be recorded now and why the others would not. It records nothing. Use it to show an organizer which matches can be submitted before they press Submit.

```bash
cat > batch.json <<EOF
{"matches": [
  {"external_id": "guide-bulk-1", "event": "$EVENT", "played_on": "$(date +%F)", "format": "singles",
   "team_a": [{"platform_player_id": "sandbox-player-5"}], "team_b": [{"platform_player_id": "sandbox-player-6"}],
   "games": [{"team_a": 11, "team_b": 8}]},
  {"external_id": "guide-bulk-2", "event": "$EVENT", "played_on": "$(date +%F)", "format": "singles",
   "team_a": [{"platform_player_id": "sandbox-player-7"}], "team_b": [{"platform_player_id": "not-linked-player"}],
   "games": [{"team_a": 11, "team_b": 8}]}
]}
EOF
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d @batch.json "$OPEN_BASE_URL/api/v1/partner/matches/bulk/check"
```

```json
{
  "passed": [{"external_id": "guide-bulk-1"}],
  "failed": [
    {"external_id": "guide-bulk-2", "code": "validation_error", "message": "The request is not valid.",
     "errors": [{"field": "body.matches.1.team_b.0", "code": "unmapped_player", "message": "No confirmed mapping links this platform player ID to an OPEN player."}]}
  ]
}
```

A check result is advisory. Between the check and the submission, another match can be recorded, the Organizer can be unverified or remove its grant, a link can be removed, a match can become too old, or a player can delete their account. The bulk request's own answer is the one that counts.

### Submit the batch

`POST /api/v1/partner/matches/bulk` takes the same body:

```bash
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d @batch.json "$OPEN_BASE_URL/api/v1/partner/matches/bulk"
```

```json
{
  "succeeded": [{"external_id": "guide-bulk-1", "code": "M-8RJ2-TW5N-6KCE"}],
  "failed": [{"external_id": "guide-bulk-2", "code": "validation_error", "...": "..."}]
}
```

- Each match is checked and recorded on its own. One failure never stops the others.
- A match in `failed` is not stored by OPEN. Fix it and send it again.
- If the answer is lost (a timeout or a server error), send the same batch again, within 30 days of the dates played. Every match already saved comes back in `failed` as [`duplicate_match`](../error-codes.md#409-conflict), with its OPEN Code in `existing_code`, and the rest are recorded. Read their `status` too, as below: one may have been voided since. Keep each match's `external_id` as it was, so that no match is recorded twice.
- A player's report of the same match that the other team has not confirmed normally does not stop yours: it is recorded beside the report and counts. The answer to a bulk request has no `status` or `held`, so list the matches afterwards, as below. [Two matches on one day](../submission-format.md#two-matches-on-one-day) has the full rules.

### Read the statuses again

A match can be disputed, held, or voided after the bulk answer. List the batch's matches by your external IDs to see their status now:

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "$OPEN_BASE_URL/api/v1/partner/matches?external_id=guide-bulk-1&external_id=guide-bulk-2&limit=100"
```

Only `guide-bulk-1` is listed: the failed match was never stored. The filter takes up to 100 IDs. A voided match and its correction share an `external_id`, so follow the next page until there is none.

## Give organizers a screen to manage their matches

We strongly recommend a screen in your app where the person who submitted the matches can manage them. Without one, an organizer may not learn that a match failed, is disputed, or does not count, and cannot fix it in the app they used. The design is yours. The screen is not a condition of production approval.

On it, let them:

| Action | How |
| --- | --- |
| See which matches can be sent, and why the others cannot | `POST /api/v1/partner/matches/bulk/check` ([Check the batch](#check-the-batch)) |
| Submit | `POST /api/v1/partner/matches` or `POST /api/v1/partner/matches/bulk` |
| See submitted matches, and whether each one counts now | `GET /api/v1/partner/matches`, with the `status` and `held` filters |
| See failed matches and their reasons, fix them, and send them again | Kept by your app, because OPEN does not store a failed match. Send a fixed match again with the same `external_id`, within 30 days of the date played. When a submission fails with `duplicate_external_id`, OPEN already has a match with that ID: read it, and show it with its `status` beside yours. If the players, date, or score differ, a person decides what to do. [Idempotency](#idempotency) has the rules. |
| Correct a match | `PATCH /api/v1/partner/matches/{code}` |
| Void a match | `DELETE /api/v1/partner/matches/{code}` |
| Leave a match out | In your app only: do not send it |

- **Do not show only "Success".** Show whether each match is `pending`, `confirmed`, `disputed`, or `voided`, and whether it is `held`. It counts now only when it is `confirmed` and not `held`. Read the matches again after submitting, because this can change.
- **Say what each button does.** A correction voids the old match and records a new one with a new OPEN Code. A void keeps the match on record. Neither edits or deletes it.
- **Offer a correction for a wrong score, not "void and send again".** OPEN takes a new match only within 30 days of the date played, but a correction may keep the match's own date, however old. A voided match also keeps its `external_id`, so OPEN refuses a new match with that ID.
- **Ask for a `reason` when the match is disputed,** and only then. A person writes it, and it must not name a player: OPEN keeps it in a log that cannot be erased.
- **Explain a 409 [`conflict`](../error-codes.md#409-conflict).** Read the match again first, because a match that is already voided gets it too. Otherwise a trial period does not allow the change, and it is up to the players. Tell the organizer that the players settle a dispute, and that a player can dispute a wrong match. [Reasons](../submission-format.md#reasons) has the rules.
- **Explain a 404 too.** Your application may no longer change the match, such as after its Organizer removed the grant or lost its verification. [Who may change a match](../submission-format.md#who-may-change-a-match) has the rules.
- **Decide who may do this.** OPEN authorizes your application, not the person using it. The list mixes the matches of every Organizer your application acts for. So your app must decide who may see, submit, correct, and void each match, such as the person who submitted it and the event's organizers.

## 8. Revoke a token

To end an access token before it expires, send it to the revoke endpoint, authenticated like a token request:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" -d "token=$TOKEN" "$OPEN_BASE_URL/oauth/revoke_token/"
```

It answers 200. The token then gets 401 [`unauthorized`](../error-codes.md#401-unauthorized) on every request.

## 9. Register your application

Steps 9 to 12 are for production. They need an OPEN account, and an OPEN moderator approves each application by hand.

The OPEN app has no screen for registration. You register through the API while signed in to your OPEN account: sign in through OPEN's account endpoints ([documented as JSON](https://api.openpb.org/_allauth/openapi.json)) and send the session token they return in the `X-Session-Token` header. If a request gets 403 `agreements_required`, read `GET /api/v1/accounts/me/agreements` and the documents it lists as `pending`: the [Terms of Service](https://openpb.org/terms/) and the [Privacy Policy](https://openpb.org/privacy/). If you accept them, send `{"accepted_terms": true, "accepted_privacy": true}` to `POST /api/v1/accounts/me/agreements`, then send the first request again.

`POST /api/v1/me/partner-applications`, from an account whose login address is verified:

```json
{
  "name": "Example League Platform",
  "purpose": "Send league results from our platform and show players their OPEN ratings.",
  "requested_scope_set": "submitter",
  "security_contact_email": "security@example.com",
  "redirect_uris": [],
  "card_origins": [],
  "sharing_rules_accepted": true
}
```

- `requested_scope_set`: `read_only`, `results_only`, or `submitter` (see [Scopes](#scopes)).
- `security_contact_email`: where OPEN writes about a security problem with your application.
- `redirect_uris`: optional. Client credentials need none. Log in with OPEN needs at least one, all https (see the [account linking guide](account-linking.md#before-you-start)).
- `card_origins`: optional, the websites that may show your [rating cards](quick-start.md#step-2-show-the-rating-card). At most 10 exact https origins, such as `https://www.example.org`: no path, no trailing slash, and no wildcard. `https://example.org` and `https://www.example.org` are two origins. With an empty list, no website can show your cards. To replace the whole list later, send `{"card_origins": ["https://www.example.org"]}` to `PUT /api/v1/me/partner-applications/{client_id}/card-origins`. That needs two-factor authentication and no review.
- `organizer`: optional, the OPEN Code of a verified Organizer you are an admin of, which then owns the application. This needs two-factor authentication and a recent two-factor step. Without it, your application is a platform, which acts only for Organizers that grant it.
- `sharing_rules_accepted`: must be `true`. You accept OPEN's partner sharing rules: OPEN never shares a player's birth year and month, city or region, or picture, and never shares a player whose data was removed or whose account is inactive. It shares a player's age and gender division only when that player allowed it through Log in with OPEN.

The 201 answer holds your `client_id` and your client secret. It is shown once: OPEN keeps only its hash. Store it now. An account may own 5 applications that are not revoked, by default.

A new application is unapproved (its `is_sandbox` is true): it gets no token anywhere, the local sandbox included, until it is approved. Steps 1 to 8 use the sandbox's own pre-approved application instead.

## 10. Ask for production access

`POST /api/v1/me/partner-applications/{client_id}/production-request` opens a request that OPEN moderators review. It needs two-factor authentication on your account. The body is optional: send `{"requested_scope_set": "submitter"}` to raise a `read_only` or `results_only` request. You cannot move between those two directly: ask for `submitter`, and moderators can narrow it after they approve it.

Moderators approve the requested Scope Set or a narrower one, and OPEN emails you when the application is approved. For approval, the application needs a purpose, a security contact, the sharing rules accepted, https redirect URIs only, an owner account that is active with two-factor authentication, and, if an Organizer owns it, an Organizer that is verified and that you still administer. A platform, owned by no Organizer, needs two different moderators to approve it.

Read the state of your applications with `GET /api/v1/me/partner-applications` and `GET /api/v1/me/partner-applications/{client_id}`: `approved`, `scope_set`, `production_requested_at`, `suspended_at`, and `revoked_at`.

The [sandbox check](sandbox.md#check-your-integration) report is advisory. You may attach it to your request, and moderators read it as a help, not as a condition.

## 11. Get access to Organizers and their players

Wait for [the pilot](../index.md#the-pilot) to open before you send match results to production.

Your application submits matches only for the Events of a verified Organizer that owns it or granted it access. To get a grant, give the Organizer's admin your `client_id`. The admin enters it in the OPEN app, on the Organizer's platforms page, and can remove the grant at any time. Only an approved production application can be granted.

`GET /api/v1/partner/organizers` lists the Organizers your application acts for, by OPEN Code, with `relation` (`owner` or `grant`) and `verified`.

For each player your platform names by platform player ID, a member of the Organizer links your ID to the player's OPEN Code (`POST /api/v1/organizer/organizers/{code}/platform-player-links`) and then confirms it (`POST .../platform-player-links/{player}/confirm`). Only confirmed links count. OPEN never matches players by name or email. The OPEN app has no screen for links yet (openpickleball/frontend#426).

## 12. Rotate your client secret

Rotate the secret when it may have leaked, or on your own schedule. Both calls need two-factor authentication and a recent two-factor step.

1. `POST /api/v1/me/partner-applications/{client_id}/client-secret` answers the new secret, once, and `previous_secret_expires_at`. The old secret still gets tokens until then (24 hours by default), and tokens already issued keep working, so you can switch without downtime.
2. Deploy the new secret everywhere your application runs.
3. `DELETE /api/v1/me/partner-applications/{client_id}/previous-client-secret` ends the old secret at once. It also ends every token of the application: get a new one with the new secret.

Every rotation call rotates again, and only one previous secret is kept. If you retry a rotation whose answer you lost, the secret you still hold stops at once: switch to the secret in the retry's answer right away. If a secret leaked, end the old one at once with step 3.

## Errors, throttling, and idempotency

### Errors

Every API error has one body, `ErrorResponse`, with `code`, `message`, and `errors`. Branch on `code`, never on `message`: a code is stable within `/api/v1/`, and a message is for people and can change. The [error codes](../error-codes.md) page lists every code, whether a retry can succeed, and what to do. The ones an integration meets most:

| You get | It means | See |
| --- | --- | --- |
| 401 `unauthorized` | The token is missing, expired, or revoked, or the application is not approved now. | [401 Unauthorized](../error-codes.md#401-unauthorized) |
| 403 `insufficient_scope` | The token lacks a scope this operation needs. | [403 Forbidden](../error-codes.md#403-forbidden) |
| 403 `forbidden` | Your application may not submit for this Event. | [403 Forbidden](../error-codes.md#403-forbidden) |
| 409 `duplicate_match` | The `external_id` is already recorded, or another sender already sent the match. | [409 Conflict](../error-codes.md#409-conflict) |
| 409 `conflict` | The match does not allow this change now, such as a voided match, or a match with no Event during your application's trial period. | [409 Conflict](../error-codes.md#409-conflict) |
| 422 `validation_error` | The input is not valid. Each item in `errors` has a field code. | [Field codes](../error-codes.md#field-codes) |
| 429 `throttled` | Too many requests. | [429 Too Many Requests](../error-codes.md#429-too-many-requests) |
| `invalid_client`, `invalid_scope`, `unauthorized_client` | The token endpoint refused the request, in OAuth's error format. | [Token endpoint errors](../error-codes.md#token-endpoint-errors) |

A bulk request or check answers 200 and reports each refused match in `failed`, with the same body the single endpoint would send.

### Throttling

- **The API.** Each application has one budget, shared by all its tokens: by default 120 requests a minute and 10,000 a day. A bulk request or a bulk check counts once, however many matches it holds.
- **The token endpoint.** The `/oauth/` endpoints (`/oauth/token/`, `/oauth/revoke_token/`, and `/oauth/authorize/`) share one budget per client IP address: by default 30 requests a minute and 1,000 a day.
- **Past a limit**, the answer is 429 [`throttled`](../error-codes.md#429-too-many-requests) with a `Retry-After` header in seconds. Wait that long, then send the request again.
- **Body size.** A request body is at most 2.5 MiB, or it gets 413 [`too_large`](../error-codes.md#413-content-too-large). A bulk request of 100 matches fits.

### Idempotency

OPEN has no idempotency header. Your `external_id` does the job:

- It is unique per application. A match sent again with the same `external_id`, alone or in a bulk request, is never recorded twice: it gets [`duplicate_match`](../error-codes.md#409-conflict) with the earlier match's OPEN Code in `existing_code`.
- So after a timeout or a server error, send the same request again, within 30 days of the date played. An `errors` item with the field code [`duplicate_external_id`](../error-codes.md#field-codes) then means OPEN already has a match with that ID, normally from your first request. It can be voided, so read its `status` before you count on it. After the 30 days, the answer is [`too_old`](../error-codes.md#field-codes), recorded or not: list your matches by `external_id` to see whether OPEN has it.
- **A retry must use the same `external_id`.** OPEN reads a new one as another match, and normally counts both, even with the same teams, date, and scores (see [Two matches on one day](../submission-format.md#two-matches-on-one-day)). To fix a score, send a correction, never a new match.
- Never reuse an `external_id` for a different match. A voided match keeps its `external_id`, and so does its correction. A voided match does not count. If your own application voided it by mistake, or to move it to another Event, and no player had disputed it, the organizer can decide to have the result sent as a new match with a new `external_id`, once, within the same 30 days. From then on, use the new ID for that match. Your code must never do this on its own. When anybody else voided the match, do not send it again.
- A correction or a void is not repeatable: the match is voided by the first one, so a retry gets 409 [`conflict`](../error-codes.md#409-conflict). Read the match to see its status, and its `correction`.

## Showing OPEN ratings

The OPEN standard requires any app that shows an OPEN rating to show its reliability next to it. Every rating the API returns carries what you need:

- `reliability`: the OPEN-earned reliability, 0 to 100. Show it next to the rating, every time you show the rating.
- `reliability_level`: a plain label for it, `new`, `building`, or `reliable`, if you want words instead of a number.
- `established`: false means OPEN cannot call the rating reliable yet, so its `reliability_level` is `new` or `building`. The level already says this, so add no other label.
- `provisional`: true means the rating holds updates a full replay has not confirmed yet, and can change. This is a field for your code. Do not show players the word "provisional": the label "Pilot rating" already says that the rating can change.
- `reliability_path`: an estimate of what would raise the reliability to `target`, the level of an established rating. It is null for a rating stored before OPEN kept it. See [Showing the reliability path](#showing-the-reliability-path).
- `official`: true for `singles` and `doubles`, the two formats that OPEN's official ratings will use. It does not make a rating live. Partner reads return only these two.
- `demonstration`: true for a pilot rating, which is unofficial and can change. Every rating is one today. Show the label "Pilot rating" next to it, and never present it as an official OPEN rating.

We recommend OPEN's own [rating card](quick-start.md#step-2-show-the-rating-card) on a player's profile, once the player has connected their account. The card shows the reliability and the label "Pilot rating" for you. It shows a rating only for players who linked your application, and it is off in production until OPEN turns it on. [What you may show players](../index.md#what-you-may-show-players) says more.

A [peak rating](#peak-ratings) follows the same rule: show its own reliability next to it.

### Showing the reliability path

`reliability_path` can help a player see how to make a rating more reliable. It is optional to show. The counts are estimates, never promises: real matches can weigh more or less than the one the engine assumes.

- `matches_needed_new_contacts`: how many more matches would reach `target` if every other player in each match is someone new.
- `matches_needed_same_contacts`: the same, if the player keeps playing with and against the same people.
- `verified_matches_needed`: how many more matches from a tournament, a league, or verified rec play the player needs in this format before the rating can be established.
- `assumed_match`: the match the first two counts assume. Say what it is wherever you show a count, such as "best of 3 league matches to 11".
- `connectivity_capped`: true means that more matches alone do not reach the target, because the people this player plays are not connected to the main network of players.

A null count means more than 1,000 such matches, or that the target cannot be reached that way. Never show it as zero.

## Read-only integration

A platform that only shows ratings asks for the `read_only` Scope Set: `ratings:read` and `webhooks:manage`. It uses steps 2, 3, and 4, and the production steps 9 to 12.

- It can read any player OPEN shares with partners by OPEN Code.
- To look players up by platform player ID, it always names an Organizer that owns or granted it (`organizer`). That Organizer's confirmed links apply (step 11), and a player's own link from Log in with OPEN wins when there is one.
- It cannot list its Organizers: `GET /api/v1/partner/organizers` needs `matches:read` or `matches:write`. Get each Organizer's OPEN Code from the Organizer.
- It cannot get `matches:write`: a token request for it gets [`invalid_scope`](../error-codes.md#token-endpoint-errors). To submit matches later, ask for production access again with `submitter`, which goes back to review.

## Adding OPEN to an existing integration

If your platform already sends matches to a standard external rating system, you have most of what OPEN needs. Map each field of your existing payload to the [submission format](../submission-format.md):

| In a typical existing payload | In OPEN's format | Notes |
| --- | --- | --- |
| Your match ID | `external_id` | Unique per application. It makes retries safe. |
| Event or league ID | `event` | The OPEN Code of an Event of a verified Organizer that owns or granted your application. Required, unless OPEN approved your application to [submit matches directly](../submission-format.md#matches-with-no-event). |
| Club or venue ID | `club` | Optional. A Club's OPEN Code, and the Club must have granted the Event's Organizer. On a match with no Event, the Club must have granted your application. |
| Venue or court name | `location` | Optional. A place's name, never a street address. |
| Match date | `played_on` | `YYYY-MM-DD`, with no time. At most 30 days ago, so you cannot send older results. |
| Singles or doubles | `format` | `singles` or `doubles`. |
| Numbered player slots per team | `team_a`, `team_b` | A list per team: one player for singles, two for doubles. |
| A player's ID on your platform | `{"platform_player_id": "..."}` | Counts only through a confirmed link (step 11). |
| A player's ID in OPEN | `{"code": "P-..."}` | The player's OPEN Code. |
| Player names | None | OPEN never finds or creates a player by name. |
| Numbered score fields per game | `games` | A list of `{"team_a": <points>, "team_b": <points>}`, in order of play. |
| Scoring type | `scoring_type` | `side_out` (the default) or `rally`. |
| Points to win a game | `game_target` | 11 (the default), 15, or 21, one for the whole match. |
| Margin to win a game | `win_by` | 2 (the default) or 1, one for the whole match. |
| Score a game stops at | `score_cap` | Optional. A score above `game_target`, such as 15 for games to 11. |
| Best-of | `best_of` | Optional. OPEN works it out from the games. |
| Round or division names | `event_label`, `bracket_label` | Optional, free text. |
| Anything else | Leave it in | OPEN ignores keys it does not know. |

The [submission format](../submission-format.md#differences-from-a-typical-standard-external-rating-system-payload) explains each difference and why.

Before your first production match:

1. Register, and get production access (steps 9 and 10).
2. Get a grant from each Organizer you submit for, and its Events' OPEN Codes (step 11).
3. Have each Organizer link and confirm your player IDs (step 11). Until a player is linked, matches naming them fail with [`unmapped_player`](../error-codes.md#field-codes).
4. Check that [the pilot](../index.md#the-pilot) has opened.

The submission format has no rating field: OPEN rates players from their matches.

## Sending each match to both systems

You can keep sending matches to your current system and send each one to OPEN as well. Build OPEN's payload from the same match, with the map above.

- Use the same match ID as your `external_id`, and never make a new one for a retry. Then a retry to OPEN is safe whatever happened on the other side.
- Treat each system's answer on its own. A match OPEN refuses does not change what the other system did, and the reverse.
- A match in OPEN's `failed` list is not stored. Keep it, fix the cause (often an unlinked player), and send it again with the same `external_id`. Then a resend never makes a copy of a match already saved.
- To send many matches at once, use the bulk check and the bulk request (step 7), up to 100 matches each.

## Webhooks

OPEN can tell your server about a change, so you do not have to keep asking. It sends a signed `POST` to a URL you register, and tries again for about a day if your server does not answer. You need a token with the `webhooks:manage` scope, which `read_only` and `submitter` hold.

| Event | What it tells you | What else you need |
| --- | --- | --- |
| `rating.updated` | A linked player's singles or doubles rating changed. | `ratings:read`, and a confirmed link to the player: their own through Log in with OPEN, or one from an Organizer that owns or granted your application. |
| `match.confirmed` | A match you submitted is confirmed. | `matches:read` |
| `match.updated` | A match you submitted was corrected. | `matches:read` |
| `match.deleted` | A match you submitted was voided. | `matches:read` |

The [quick start](quick-start.md#step-4-receive-a-webhook) registers a URL, checks a signature, and gets a test event from the sandbox, with a receiver you can copy. The [webhook documentation](https://github.com/openpickleball/backend/blob/v0.3.0/docs/partners/webhooks.md) has the rules for the URL, every field of each event, the retries, and how to change the secret.

Treat an event as a hint, not as your only source. Events can be lost if your server is down for long, and OPEN does not tell you when a match is disputed or held. So still read your matches' status again with `GET /api/v1/partner/matches` (see [Read the statuses again](#read-the-statuses-again)).

## Where to go next

- [Submission format](../submission-format.md): every field and rule of the match payload, and the CSV columns.
- [Error codes](../error-codes.md): every error, with whether to retry.
- [API reference](../api/index.md): every operation and schema, one page per release. The sandbox also serves interactive docs at `http://localhost:8000/api/v1/docs`.
- [Account linking](account-linking.md): Log in with OPEN, so players link their OPEN account to your platform.
- [Partner sandbox](sandbox.md): limits you can lower, the advisory check, and reset.
- [Request collection](https://github.com/openpickleball/partner-docs/tree/main/collection): steps 2 to 8 as ready-made requests.
- [Example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python): a Python program that submits a league's matches to the sandbox and reads ratings, following the rules of this guide.
- [Client libraries](client-libraries.md): a Python and a TypeScript client that handle tokens, waiting, and errors for you.
- [Agent skills](agent-skill.md): this guide's path and rules as skills for an AI coding assistant, one for each job.

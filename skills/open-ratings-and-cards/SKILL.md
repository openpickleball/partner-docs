---
name: open-ratings-and-cards
description: Show pickleball ratings from OPEN, the Open Pickleball Evaluation Network, on a website or in an app. Covers the client credentials token, reading one player's ratings, looking up many players by OPEN Code or your own player ID, peak ratings, the label and reliability that must stand next to every rating, OPEN's rating card on a web page, registering the website with card_origins, and the local partner sandbox. Use when writing or reviewing code that reads or shows OPEN ratings, adds the open-rating-card element, or handles an OPEN card that says "Rating not available".
license: Apache-2.0
metadata:
  version: "0.1.0"
  api-release: "v0.3.0"
---

# Show OPEN ratings and rating cards

This skill helps you read players' ratings from OPEN, the Open Pickleball Evaluation Network, and show them. Build and test against the local sandbox first (section 7): it needs no approval and no account. Version 0.1.0, checked against OPEN API release v0.3.0.

No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating (`demonstration: true`). [The pilot](https://partner.openpb.org/#the-pilot) says more.

## Rules you must never break

1. **Show the label "Pilot rating" and the reliability next to every rating.** This holds on every page, and also in lists, emails, exports, and notifications, for a peak rating, and for a rating a webhook gave you. For a current rating, `reliability_level` can stand in for the number.
2. **Never present a rating as an official OPEN rating,** and never show players the word "provisional".
3. **Show no card before a player connects** their OPEN account to your platform with Log in with OPEN. Offer them a way to connect.
4. **Keep the client secret and every token on your server.** Read the secret from the environment or a secret store, and never log it or a token. Never put either in a page or an app. Only the `card` value is made to be seen in a page.
5. **Never retry in a loop.** On a 429, wait the seconds in `Retry-After`, then send the request once more. When a visitor is waiting for the page, show "ratings not available", and send nothing until the wait is over. After a 401 to an API request, get one new token and send the request once more. If that fails too, or the token request itself is refused, stop and report it.

Branch on an error's `code`, never on its `message`. [Error codes](references/error-codes.md) lists the ones you meet. Use only made-up players in tests and examples.

## 1. Choose the card or the numbers

- **A website:** OPEN's rating card is the recommended way, on a player's profile, once the player has connected (sections 5 and 6). It shows the label and the reliability for you. In production, every card says "Rating not available" until OPEN turns rating cards on, so show connected players the numbers there until then.
- **Lists and your own design:** read the ratings and show them yourself (sections 3 and 4). You can do this for a player who has not connected, with the label and the reliability.
- **A phone app:** your server reads the ratings, and your app shows them. There is no card for native apps.

What production needs, by [account steps](https://partner.openpb.org/getting-approved/) that a person does, not your platform's code (the sandbox needs none of them):

- **To read ratings:** an application with production access, and the `read_only` or `submitter` Scope Set. `results_only` cannot read ratings.
- **To show a card:** the same, plus the separate Log in with OPEN approval, your website in `card_origins`, and a player who connected and allowed `ratings:read`.

## 2. Get an access token

Your server asks `/oauth/token/` at `https://api.openpb.org`, the base URL of every request here, with HTTP Basic (`client_id:client_secret`):

```http
POST /oauth/token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=ratings:read
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "ratings:read"}
```

Reuse the token until shortly before `expires_in` runs out, then ask for a new one the same way. Never ask for a token per request: the token endpoint has its own [limit](https://partner.openpb.org/limits/). There is no refresh token.

## 3. Read the ratings

### One player

```http
GET /api/v1/partner/players/P-7K3M-QX9H/ratings HTTP/1.1
Authorization: Bearer <access token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"code": "P-7K3M-QX9H", "profile_url": "https://app.openpb.org/players/P-7K3M-QX9H", "demonstration": true,
 "ratings": {"doubles": {"rating": 3.569, "reliability": 13.8, "reliability_level": "new",
   "reliability_path": {"target": 60.0, "verified_matches_needed": 1, "matches_needed_new_contacts": 7, "matches_needed_same_contacts": 10,
     "connectivity_capped": false, "assumed_match": {"match_type": "league", "best_of": 3, "games_played": 3, "game_target": 11, "effective_weight": 1.116, "played_on": "2026-01-15"}, "engine_version": "1.1.0"},
   "provisional": false, "established": false, "spec_version": "1.0.0rc1", "demonstration": true, "official": true, "updated_at": "2026-01-15T18:00:00Z", "matches_played": 2, "last_played": "2026-01-15"}}}
```

- `ratings` holds `singles` and `doubles` only. A missing one means that the player has no rating in it yet. Say so, and never show it as zero. An unrated player has an empty `ratings`.
- Show `rating` with `reliability`, 0 to 100, or with `reliability_level`: `new`, `building`, or `reliable`.
- `provisional`, `established`, and `official` are for your code. Do not turn them into labels: the level and "Pilot rating" already say it. `official` is true for both formats, and does not make a rating live.
- `reliability_path` is an estimate, never a promise, and can be null. Leave it out unless you also say which match it assumes.
- A 404 `not_found` means that the code is wrong, or that OPEN does not share this player. It never says which. Do not retry.

### Up to 100 players

Name each player by OPEN Code in `player`, by your own player ID in `platform_player_id`, or use both lists, 100 values in total. Your own IDs need `organizer`, the OPEN Code of an Organizer that owns or granted your application, and count only through a confirmed link. OPEN never finds a player by name or email.

```http
POST /api/v1/partner/ratings/lookup HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"player": ["P-3D8N-WT5V"], "organizer": "G-7K3M-QX9H", "platform_player_id": ["league-player-7"], "include_peaks": true}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"demonstration": true, "results": [
  {"player": "P-3D8N-WT5V", "platform_player_id": null, "found": true, "code": "P-3D8N-WT5V", "profile_url": "https://app.openpb.org/players/P-3D8N-WT5V",
   "ratings": {"doubles": {"rating": 3.912, "reliability": 68.4, "reliability_level": "reliable", "reliability_path": null,
     "provisional": false, "established": true, "spec_version": "1.0.0rc1", "demonstration": true, "official": true, "updated_at": "2026-01-15T18:00:00Z", "matches_played": 31, "last_played": "2026-01-15"}},
   "peak_ratings": {"demonstration": true, "window_days": 365, "window_start": "2025-01-15", "minimum_reliability": 60.0,
     "replay": {"as_of": "2026-01-15", "engine_version": "1.1.0", "spec_version": "1.0.0rc1", "config_version": "1.1.0", "config_fingerprint": "0123456789abcdef", "params_version": "v1"},
     "peaks": {"doubles": {"window_peak": {"rating": 3.984, "reliability": 67.1, "spec_version": "1.0.0rc1", "official": true, "demonstration": true},
                           "lifetime_high": {"rating": 4.105, "reliability": 66.2, "spec_version": "1.0.0rc1", "official": true, "demonstration": true}}}}},
  {"player": null, "platform_player_id": "league-player-7", "found": false, "code": null, "profile_url": null, "ratings": {}, "peak_ratings": null}]}
```

- One result per value, in the order sent: every `player`, then every `platform_player_id`. A repeated value counts again.
- `found: false` means an unknown code, no confirmed link, or a player OPEN does not share. It never says which. Show "no rating to show", not a reason.
- A `read_only` application cannot list its Organizers. Get the Organizer's OPEN Code from the Organizer.

### Peak ratings

`include_peaks` adds `peak_ratings`, else it is null. `peaks` holds `singles` and `doubles`, each with two values:

- `window_peak`: the highest rating from a match played in the last `window_days` days. It can be null. Once official ratings are live, it is for checking divisions, together with the current rating: take the higher one.
- `lifetime_high`: the highest rating from any match. It is for a profile, not for checking divisions.

A peak has `reliability` and no `reliability_level`, so show the number. Only matches that left the player with `minimum_reliability` or more count: show that number from the answer, never your own copy. When a format is missing, or `window_peak` is null, say "not enough reliable matches yet". It never means a low rating. A new match can take about a week to count. Do not decide who may enter an event with a peak yet: no official OPEN rating is live.

## 4. Show the numbers yourself

Put the label, the rating, and its reliability together, wherever a rating appears. For the answers in section 3:

- The first answer: "Pilot rating: doubles 3.57, reliability 14 of 100 (new)", and "No singles rating yet".
- The peaks in the second: "Pilot rating: highest doubles in the last 365 days 3.98, reliability 67 of 100", and "Pilot rating: highest doubles ever 4.11, reliability 66 of 100". Take the days from `window_days`, and add "Counts matches with a reliability of 60 or more" from `minimum_reliability`.

You can round for display. If there is no room for the reliability, show no rating there. Ratings change when a player has not played, so read them again from time to time instead of keeping a copy for good.

## 5. Put a rating card on a web page

OPEN hosts the card. Each time your server builds the page, it asks for the cards of 1 to 100 connected players, by OPEN Code, with the token from section 2. With none, send no request. A player's own token is refused with 403 `forbidden`.

```http
POST /api/v1/rating-cards HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"players": ["P-7K3M-QX9H"]}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"expires_at": "2026-01-15T19:00:00Z",
 "cards": [{"player": "P-7K3M-QX9H", "card": "<card value>", "url": "https://api.openpb.org/embed/v2/cards/<card value>"}]}
```

Put the script on the page once, and one tag for each player:

```html
<script src="https://api.openpb.org/embed/v2/card.js" async></script>
<open-rating-card card="<card value>" theme="auto" size="compact"></open-rating-card>
```

- **Write the closing tag.** Without it, the rest of the page ends up inside the card and does not show.
- `theme` is `auto` (the default), `light`, or `dark`. `size` is `compact` (the default) or `full`. Both are optional.
- **A `card` value works for one hour.** Ask for a new one each time you build the page, and never cache the page, in a CDN too, for longer than that.
- **Ask only for players who connected.** The answer looks the same for a player who never did, so it cannot tell you. Your own record of who connected decides whether to show a card or a way to connect.
- Load the script from OPEN with a plain script tag, never from a copy. `type="module"`, `crossorigin`, and `integrity` do not work. With a Content Security Policy, add `https://api.openpb.org` to `script-src` and `frame-src`.
- Give the card at least 240 pixels of width. It sets its own height. Never copy the numbers out of the card. To use them, read the ratings (section 3).
- Anyone who can open the page sees the card, and the card of a player aged 13 to 17 shows like an adult's. Say so in your own terms and privacy policy.

When a card does not work:

- **"Rating not available":** the player did not connect, did not allow `ratings:read`, or removed your app. The `card` value is over an hour old. The OPEN Code is wrong. Your application lost an approval. In production, see section 1 too. The card never says which.
- **The browser's own error, or an empty frame:** the page's address is not in `card_origins` exactly, or the `card` value is missing or changed.

Letting players connect is a job of its own: the [linking skill](https://github.com/openpickleball/partner-docs/tree/main/skills/open-linking-and-webhooks) or the [account linking guide](https://partner.openpb.org/guides/account-linking/) covers it. When a player disconnects on your platform, stop asking for their card and take it off your pages: ending their tokens does not stop it.

## 6. Register the website

Browsers show your cards only on the websites in the application's `card_origins`. The owner sets them when [registering the application](https://partner.openpb.org/guides/integration/#9-register-your-application), or later with `PUT /api/v1/me/partner-applications/{client_id}/card-origins`. No moderator reviews a change. Register the redirect URIs of Log in with OPEN at the same time, since a card needs it and no API operation changes them later.

- The body has one field, `card_origins`, a list of up to 10 origins. It replaces the whole list, so send every website each time.
- Each is an exact https origin, such as `https://www.example.org`: no path, no slash at the end, no wildcard. `https://example.org` and `https://www.example.org` are two.

This needs the owner's signed-in session, not an access token. The [JSON sign-in document](https://api.openpb.org/_allauth/openapi.json) describes how to sign in and how to set up two-factor authentication. Send the session token that sign-in returns in the `X-Session-Token` header.

Two refusals have a way out. One account can get both, one after the other:

- **403 `mfa_required`:** the account has no two-factor authentication, or this sign-in did not use it. The owner sets it up, which can first ask for the password again (a 401 with a `reauthenticate` flow), or signs in again with it.
- **403 `agreements_required`:** OPEN's Terms of Service or Privacy Policy changed since the owner accepted them. Read `GET /api/v1/accounts/me/agreements`, and show the owner each agreement whose `pending` is true: the answer has no text, so link the [Terms of Service](https://openpb.org/terms/) and the [Privacy Policy](https://openpb.org/privacy/). The owner decides: your code must never accept for them. After the owner accepts, send `POST /api/v1/accounts/me/agreements` with `accepted_terms` and `accepted_privacy`, each the JSON value true, for the pending ones. Then send the first request again.

## 7. Build against the sandbox

The sandbox is the OPEN backend on your own machine, with made-up players and an application that has every approval. Follow three sections of the sandbox guide, in order: [What you need](https://partner.openpb.org/guides/sandbox/#what-you-need), [Start the sandbox](https://partner.openpb.org/guides/sandbox/#start-the-sandbox), and [Get the credentials](https://partner.openpb.org/guides/sandbox/#get-the-credentials).

- The base URL is `http://localhost:8000`. Load the card's script from `http://localhost:8000/embed/v2/card.js` there. Make both a setting.
- Setup prints the `client_id`, the client secret, and each OPEN Code. The codes change after a reset, so read them from the environment.
- `sandbox-player-1` to `sandbox-player-10` are platform player IDs with a confirmed link, for the Organizer that setup prints. Any other ID gives `found: false`.
- Cards are on. `sandbox-player-1` starts connected. Any other player's card says "Rating not available".
- The one registered website is `http://localhost:8081`. On any other address, 127.0.0.1 in place of `localhost` included, the browser refuses the card.
- No seeded player has enough matches for a peak, so `peaks` is empty.

## Where to read more

- [Error codes](references/error-codes.md), in this skill.
- [What you may show players](https://partner.openpb.org/#what-you-may-show-players), the [quick start](https://partner.openpb.org/guides/quick-start/), and the [API reference](https://partner.openpb.org/api/). [/llms.txt](https://partner.openpb.org/llms.txt) indexes the site for tools.
- The backend's [rating card page](https://github.com/openpickleball/backend/blob/v0.3.0/docs/partners/rating-card.md): sizes, and an iframe in place of the script.

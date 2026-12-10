---
description: Get a token from the local sandbox, read a player's OPEN rating with its reliability, and see how players link their OPEN accounts, in about 15 minutes.
---

# Connect your app in 15 minutes

This quick start gets your app from nothing to its first OPEN rating read. It runs against the [partner sandbox](sandbox.md) on your own machine, so you need nothing from OPEN to start. The [integration guide](integration.md) has every step and rule in full.

!!! warning "Demonstration ratings only"

    No OPEN rating is live. Every rating the API serves is a demonstration rating (`demonstration: true`). Do not show it to players as an OPEN rating.

## Show reliability next to every rating

Read this before you write any code. Any app that shows an OPEN rating anywhere, in OPEN's card or in its own screens, must show the rating's reliability next to it. This is part of the OPEN standard, not a style choice.

Every rating the API returns carries what you need:

- `reliability`: the OPEN-earned reliability, 0 to 100. Show it next to the rating, every time.
- `reliability_level`: the same in words, `new`, `building`, or `reliable`, if you want words instead of a number.
- `established`: false means show the rating labeled as provisional, next to its reliability.
- `provisional`: true means the rating holds updates a full replay has not confirmed yet, and can change.
- `imported_reliability`: reliability carried from an external rating, when there is one. Show it apart from the OPEN-earned reliability.

[Showing OPEN ratings](integration.md#showing-open-ratings) in the integration guide lists every field.

## The steps

1. [Before step 1: get a token](#before-step-1-get-a-token)
2. [Step 1: read a rating](#step-1-read-a-rating)
3. [Step 2: show the rating card](#step-2-show-the-rating-card)
4. [Step 3: link accounts](#step-3-link-accounts)
5. [Step 4: stay current](#step-4-stay-current)

## Before step 1: get a token

Start the sandbox as the [sandbox guide](sandbox.md#start-the-sandbox) says, then print its credentials and OPEN Codes:

```bash
docker compose logs setup
```

Keep these values in your shell. Use the values setup printed, not the placeholders:

```bash
export OPEN_BASE_URL=http://localhost:8000
export CLIENT_ID='<client_id from setup>'
export CLIENT_SECRET='<client secret from setup>'
export PLAYER='<OPEN Code of sandbox-player-1 from setup>'
```

Ask the token endpoint for a token with the client credentials grant. Reading ratings needs only `ratings:read`:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=client_credentials \
  -d "scope=ratings:read" \
  "$OPEN_BASE_URL/oauth/token/"
```

```json
{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "ratings:read"}
```

Keep the token for the next steps:

```bash
export TOKEN='<access token>'
```

- Reuse the token for every request until it expires, after one hour (`expires_in`, in seconds).
- There is no refresh token. When the token expires, get a new one the same way.
- Call the token endpoint from your server only. Never put the client secret in a browser or a mobile app.

The sandbox's application is already approved. A newly registered application gets no token anywhere, the sandbox included, until an OPEN moderator approves it: its token requests get 400 [`unauthorized_client`](../error-codes.md#token-endpoint-errors). That is why this quick start uses the sandbox's own application. For production, see [Register your application](integration.md#9-register-your-application).

!!! tip "Try it in your request tool"

    The [request collection](https://github.com/openpickleball/partner-docs/tree/main/collection) has these requests ready, with the token request already wired up. It is a Bruno collection of plain files. Put the values above in its `sandbox` environment and run it.

## Step 1: read a rating

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "$OPEN_BASE_URL/api/v1/partner/players/$PLAYER/ratings"
```

The answer has the player's OPEN Code, a `profile_url`, and one rating per format the player has. Only `singles` and `doubles` are returned.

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
      "imported_reliability": null,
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

Show `rating` with `reliability` (or `reliability_level`) next to it. This player is not `established`, so label the rating as provisional.

### Throttling

Your application has one budget, shared by all its tokens: by default 120 requests a minute and 10,000 a day. Past it, the answer is 429 [`throttled`](../error-codes.md#429-too-many-requests) with a `Retry-After` header in seconds. Wait that long, then send the request again.

### Errors

Every API error has a `code`. Branch on `code`, never on `message`: a message is for people and can change.

| You get | It means | What to do |
| --- | --- | --- |
| 404 [`not_found`](../error-codes.md#404-not-found) | The code is unknown or malformed, or OPEN does not share this player with partners. The answer is the same in each case and never says why. | Check the code. Do not retry. |
| 401 [`unauthorized`](../error-codes.md#401-unauthorized) | The token is missing, expired, or revoked, or the application is not approved now. | Get a new token and send the request again once. |
| 403 [`insufficient_scope`](../error-codes.md#403-forbidden) | The token does not hold `ratings:read`. | Ask for a token with `ratings:read`. |
| 429 [`throttled`](../error-codes.md#429-too-many-requests) | Too many requests. | Wait for `Retry-After`, then retry. |

The [error codes](../error-codes.md) page lists every code.

`GET /api/v1/players/{code}/ratings`, without `partner` in the path, is for players signed in to their own OPEN account. Partners never use it.

### Next: many players at once

`GET /api/v1/partner/ratings` looks up to 100 players in one request, by OPEN Code (`player`) or by your own platform player ID (`platform_player_id`, with `organizer`). See [Look up ratings for many players](integration.md#4-look-up-ratings-for-many-players).

## Step 2: show the rating card

An embeddable OPEN rating card is coming (openpickleball/backend#96). Until it ships, show the rating in your own screens, with its reliability next to it, as [Show reliability next to every rating](#show-reliability-next-to-every-rating) says.

## Step 3: link accounts

A player links their OPEN account to your app through Log in with OPEN. Your app then knows which OPEN player it is talking to, without matching anyone by name or email.

!!! note "You cannot run this step yet"

    The sandbox cannot run Log in with OPEN: its application has no linking approval and no redirect URI, and its made-up players cannot sign in. The OPEN app's consent page, where a player agrees, is not live yet either (openpickleball/frontend#520). The [account linking guide](account-linking.md#status) has the details. The requests below show the flow as the API runs it today, so you can build against it now.

Log in with OPEN is the OAuth2 authorization code grant with PKCE:

- PKCE is required, with the `S256` method only.
- The scopes are `profile:read`, `ratings:read`, or both. No other scope is allowed.
- Your application is a confidential client: your server keeps the client secret.
- Every redirect URI is https and registered exactly. OPEN compares them character for character.
- Log in with OPEN needs its own approval from OPEN, separate from production approval.

Send the player's browser to the authorize endpoint on the OPEN app's host:

```text
https://app.openpb.org/oauth/authorize/?response_type=code&client_id=<client_id>&redirect_uri=https%3A%2F%2Fleague.example%2Fopen%2Fcallback&scope=profile%3Aread%20ratings%3Aread&state=<state>&code_challenge=<code challenge>&code_challenge_method=S256
```

When the player allows, the browser comes back to your redirect URI with a `code`. From your server, within 60 seconds, exchange it for tokens with the code verifier:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=authorization_code \
  -d "code=<code>" \
  -d "redirect_uri=https://league.example/open/callback" \
  -d "code_verifier=<code verifier>" \
  "$OPEN_BASE_URL/oauth/token/"
```

```json
{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "profile:read ratings:read", "refresh_token": "<refresh token>"}
```

Then read who linked, with the player's access token:

```bash
curl -s -H "Authorization: Bearer <player access token>" "$OPEN_BASE_URL/api/v1/me"
```

```json
{"player": "P-7K3M-QX9H", "profile_url": "https://app.openpb.org/players/P-7K3M-QX9H"}
```

Keep the OPEN Code with the player's record on your platform. The [account linking guide](account-linking.md) covers the rest:

- [making the PKCE pair and the state](account-linking.md#1-make-a-pkce-pair-and-a-state);
- [checking `state` and `iss` on the redirect back](account-linking.md#3-handle-the-redirect-back), and its errors;
- [recording your own player ID](account-linking.md#6-record-your-own-player-id) with `PUT /api/v1/me/platform-link`;
- [refreshing the access token](account-linking.md#7-refresh-the-access-token);
- [revoking the tokens](account-linking.md#8-revoke-the-tokens).

## Step 4: stay current

Webhooks are coming. They are tracked in openpickleball/backend#84 (registration), #85 (events), #86 (signed delivery), and #88 (a test event in the sandbox). Until then, read ratings again on your own schedule, within your [throttle](#throttling). See [Webhooks](integration.md#webhooks).

## Where to go next

- [Integration guide](integration.md): every step, from the sandbox to production, and the rules.
- [Account linking](account-linking.md): Log in with OPEN in full.
- [Error codes](../error-codes.md): every error, with whether to retry.
- [API reference](../api/index.md): every operation and schema, one page per release.
- [Partner sandbox](sandbox.md): limits you can lower, the advisory check, and reset.
- [Request collection](https://github.com/openpickleball/partner-docs/tree/main/collection): the partner requests, ready to run against the sandbox.
- [Example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python): a Python program that submits a league's matches to the sandbox and reads ratings.

---
description: Link a player's OPEN account to your platform with Log in with OPEN, using the authorization code grant with PKCE, then confirm their OPEN Code and record your own player ID.
---

# Account linking

Log in with OPEN lets a player link their OPEN account to your platform. The player signs in to OPEN and agrees, and your platform learns which OPEN player it is talking to. You never match players by name or email.

This guide covers the authorization request, PKCE, consent, the token exchange, confirming the player's OPEN Code, recording your own player ID, refresh, and revocation. Read the [integration guide](integration.md) first: it covers the client credentials grant, scopes, and errors, which this guide builds on.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating (`demonstration: true`). Read [what you may show players](../index.md#what-you-may-show-players).

## What linking gives you

- **The player's OPEN Code**, from `GET /api/v1/me`, and the link to their public profile.
- **Their age and gender division, if you ask for them.** `GET /api/v1/me/eligibility` gives both to a platform that checks who may enter an event. The player must allow the `eligibility:read` scope.
- **Your own player ID, linked by the player.** You record it once with `PUT /api/v1/me/platform-link`. Then matches and rating lookups that name the player by your `platform_player_id` find them for every Organizer your application acts for. The player's own link wins over an Organizer's link for the same ID.
- **Their rating card on your website.** A player who allows `ratings:read` also lets the websites you registered as `card_origins` show OPEN's card with their rating. The [quick start](quick-start.md#step-2-show-the-rating-card) shows how to add it. In production, every card says "Rating not available" until OPEN turns rating cards on.
- **A token for that player.** It holds only the scopes the player allowed: `profile:read`, `ratings:read`, and `eligibility:read`. It can never submit matches.

## Try it first

You can run the whole flow on your own machine, with a made-up player. The [quick start](quick-start.md#step-3-link-a-players-account) has every command, and the [sandbox guide](sandbox.md#log-in-with-open) has the details.

## Before you start

Your application needs all of these:

1. **Production approval** ([integration guide, step 10](integration.md#10-ask-for-production-access)). Any Scope Set works. A `read_only` or `results_only` platform can link players too.
2. **A confidential client.** Every application you register is one. Your server keeps the client secret, and every token request authenticates with it.
3. **Exact https redirect URIs.** Register them in `redirect_uris` when you [register your application](integration.md#9-register-your-application). OPEN compares the `redirect_uri` you send with each registered one character for character. No pattern, no wildcard, no extra path or query. There is no API operation to change them later, so register every one you need.
4. **The Log in with OPEN approval.** It is separate from production approval. OPEN moderators review it with the same bar: two different moderators for a platform, one for an application an Organizer owns. The owner account must be active with two-factor authentication, and an owning Organizer must be verified, with the owner still one of its admins. There is no API operation to ask for it yet. Until there is, [ask as Getting approved says](../getting-approved.md#approvals-you-ask-for-separately).

If a moderator later withdraws the approval, or suspends or revokes your application, every player token of your application ends at once. Your client credentials tokens follow the usual rules.

## The flow

1. [Make a PKCE pair and a state](#1-make-a-pkce-pair-and-a-state)
2. [Send the player to OPEN](#2-send-the-player-to-open)
3. [Handle the redirect back](#3-handle-the-redirect-back)
4. [Exchange the code for tokens](#4-exchange-the-code-for-tokens)
5. [Confirm the player's OPEN Code](#5-confirm-the-players-open-code)
6. [Record your own player ID](#6-record-your-own-player-id)
7. [Refresh the access token](#7-refresh-the-access-token)
8. [Revoke the tokens](#8-revoke-the-tokens)

In steps 2 and 3, the player's browser goes to OPEN and comes back to your server with a code. From step 4 on, your server talks to OPEN directly, and no token passes through the browser.

![The Log in with OPEN flow between your server, the player's browser, and OPEN. The browser carries the player to OPEN and back with a code. Then your server exchanges the code for tokens and makes every later request itself.](images/log-in-with-open.svg){ width="440" height="1084" }

The examples use placeholder values: the client `<client_id>`, the redirect URI `https://league.example/open/callback`, and the made-up OPEN Code `P-7K3M-QX9H`. `OPEN_BASE_URL` is the API host, as in the integration guide.

## 1. Make a PKCE pair and a state

PKCE is required, with the `S256` method only. A request with no challenge, or with the `plain` method, is refused.

For each sign-in, on your server:

- **The code verifier.** A new random string of 43 to 128 characters from `A-Z`, `a-z`, `0-9`, `-`, `.`, `_`, and `~`. Keep it secret, with the player's session on your platform.
- **The code challenge.** The SHA-256 of the verifier, encoded as base64url with no `=` padding. It is always 43 characters.
- **The state.** A new random value that ties the answer to this player's session on your platform. At most 500 characters, with no control character.

With a shell:

```bash
CODE_VERIFIER=$(openssl rand -base64 48 | tr '+/' '-_' | tr -d '=\n')
CODE_CHALLENGE=$(printf '%s' "$CODE_VERIFIER" | openssl dgst -sha256 -binary | openssl base64 -A | tr '+/' '-_' | tr -d '=')
STATE=$(openssl rand -hex 16)
```

## 2. Send the player to OPEN

Send the player's browser to the authorize endpoint on the OPEN app's host, `https://app.openpb.org/oauth/authorize/`. It must be that host: OPEN reads the player's signed-in session there.

```text
https://app.openpb.org/oauth/authorize/?response_type=code&client_id=<client_id>&redirect_uri=https%3A%2F%2Fleague.example%2Fopen%2Fcallback&scope=profile%3Aread%20ratings%3Aread&state=<state>&code_challenge=<code challenge>&code_challenge_method=S256
```

| Parameter | Value |
| --- | --- |
| `response_type` | `code`. The only response type. |
| `client_id` | Your application's `client_id`. |
| `redirect_uri` | One of your registered redirect URIs, exactly as registered. Send it once. |
| `scope` | One or more of `profile:read`, `ratings:read`, and `eligibility:read`, separated by a space, each once. Ask for `profile:read` to read the OPEN Code and to record your player ID (steps 5 and 6). Ask for `ratings:read` to show the player's rating card: the consent page then tells the player that your registered websites can show it. Ask for `eligibility:read` only if you check who may enter an event. No other scope is allowed. |
| `state` | The state from step 1. |
| `code_challenge` | The code challenge from step 1. |
| `code_challenge_method` | `S256`. |

Use a GET in the browser, never a request from your server. Do not send `grant_type`: it belongs to the token endpoint, and the request is refused with it. OPEN does not support `prompt=consent`: it cannot force the consent page.

What the player sees:

1. **Sign in.** A player who is not signed in to OPEN signs in first, then comes back to this request. A player with two-factor authentication passes it as usual.
2. **Consent.** The OPEN app shows your application's name, who owns it, and each scope you asked for in plain language. The player allows or denies.
3. **Back to you.** OPEN sends the browser to your redirect URI.

The player has ten minutes to answer.

### Remembered consent

OPEN remembers what a player allowed, per application. When you send the player again and ask only for scopes they already allowed, OPEN skips the consent page and sends the browser straight back with a code. You cannot tell a remembered approval from a clicked one. A request with a scope the player has not allowed yet shows the consent page again.

OPEN forgets every player's consent for your application when a moderator suspends or revokes it, or withdraws or grants its Log in with OPEN approval again. It also forgets one player's consent when that player removes your application from their linked apps (see [When a player removes your application](#when-a-player-removes-your-application)). Those players see the consent page next time.

### Who can link

Any player with an active OPEN account can link. Players aged 13 to 17 link like adults. An OPEN account with no player profile cannot link, and neither can a player whose birth year and month were removed. OPEN tells the player on its own page, and never tells your platform why. The browser comes back only if the player then denies, with `access_denied`.

## 3. Handle the redirect back

When the player allows, the browser comes back to your redirect URI with three parameters:

```text
https://league.example/open/callback?code=<code>&state=<state>&iss=https%3A%2F%2Fapp.openpb.org
```

- `code`: the authorization code. It lasts 60 seconds and works once.
- `state`: the state you sent. Check that it equals the state you stored for this player's session. If it does not, stop: do not exchange the code.
- `iss`: the issuer, `https://app.openpb.org` (RFC 9207). Check it too.

Any query your registered redirect URI already has is kept as it is, before these parameters.

### When it fails

Some errors come back to your redirect URI with `error`, the `state` when you sent one, and `iss`. Some may also carry an `error_description`, for people: branch on `error` only.

| `error` | It means |
| --- | --- |
| `access_denied` | The player denied. OPEN never says more, and sends no description. |
| `invalid_request` | A parameter is missing, repeated, or not valid: no PKCE challenge, a method other than `S256`, a challenge of the wrong shape, a state too long or with a control character, or a `grant_type` parameter. |
| `invalid_scope` | No scope, a scope sent twice, or a scope other than `profile:read`, `ratings:read`, and `eligibility:read`. |
| `unsupported_response_type` or `unauthorized_client` | A `response_type` other than `code`. |

Other errors never reach your redirect URI. OPEN shows the player a page that says the link request is not valid, with status 400. This happens when:

- the `client_id` is missing or unknown;
- the `redirect_uri` is missing, sent twice, or not registered exactly as sent;
- your application does not hold the Log in with OPEN approval now: not approved, suspended, revoked, or the approval withdrawn.

OPEN redirects only to URIs a moderator reviewed, so it never sends a player to an address it has not checked.

## 4. Exchange the code for tokens

From your server, within 60 seconds, send the code to the token endpoint. Authenticate with your `client_id` and client secret, as for client credentials (HTTP Basic, as below, or `client_id` and `client_secret` in the form body). Send the same `redirect_uri` and the code verifier:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=authorization_code \
  -d "code=<code>" \
  -d "redirect_uri=https://league.example/open/callback" \
  -d "code_verifier=$CODE_VERIFIER" \
  "$OPEN_BASE_URL/oauth/token/"
```

```json
{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "profile:read ratings:read", "refresh_token": "<refresh token>"}
```

Keep both tokens on your server. They are the player's credentials for your application: never send them to a browser or an app. A new sign-in is separate until step 6 succeeds: until then, change nothing in the player's record.

The [token endpoint errors](../error-codes.md#token-endpoint-errors) you can get here:

- `invalid_grant`: the code is expired, already used (a second exchange gets this even when the first one worked), issued to another application, or the verifier does not match, or the player's account is no longer active. Send the player through step 2 again.
- `invalid_request`: a parameter is missing or not valid, such as no `code_verifier` or a different `redirect_uri`.
- `invalid_client`: the client authentication failed.
- `unauthorized_client`: your application may not get this token now, such as after the Log in with OPEN approval was withdrawn.
- 401 `invalid_client` can also mean the approval was withdrawn, or the application suspended or revoked, while your request ran. No token was stored.

## 5. Confirm the player's OPEN Code

Read who linked, with the player's access token:

```bash
curl -s -H "Authorization: Bearer <player access token>" "$OPEN_BASE_URL/api/v1/me"
```

```json
{"player": "P-7K3M-QX9H", "profile_url": "https://app.openpb.org/players/P-7K3M-QX9H"}
```

It needs `profile:read`. `player` is the OPEN Code of who signed in.

- 403 [`insufficient_scope`](../error-codes.md#403-forbidden): the token does not hold `profile:read`, or your application no longer holds it, such as a player token from a sign-in that asked only for `ratings:read`, or a client credentials token of a `read_only` application.
- 403 [`player_token_required`](../error-codes.md#403-forbidden): the token has no player (a client credentials token that holds `profile:read`), or OPEN no longer shares this player with partners. It never says which.

With `ratings:read`, the player's token also reads ratings through the partner rating operations, as in [steps 3 and 4](integration.md#3-read-one-players-ratings) of the integration guide. With `eligibility:read`, `GET /api/v1/me/eligibility` answers the player's OPEN Code, their `age` in whole years, and their `gender_division` (`mens`, `womens`, or null when it is not known). The player's consent decides this, not their privacy settings in OPEN, and it covers players aged 13 to 17. A refresh never adds the scope: a player who linked before you asked for it must go through step 2 again. [Scopes and data shared](../scopes.md#age-and-gender-division) has the rules.

Requests with player tokens count against your application's one API budget, like every other token of your application.

## 6. Record your own player ID

Tell OPEN your own ID for this player, from your server, with the player's token. It needs `profile:read`, like step 5:

```bash
curl -s -X PUT -H "Authorization: Bearer <player access token>" \
  -H "Content-Type: application/json" \
  -d '{"platform_player_id": "league-player-1042"}' \
  "$OPEN_BASE_URL/api/v1/me/platform-link"
```

```json
{"player": "P-7K3M-QX9H", "platform_player_id": "league-player-1042"}
```

- 201 when the link is made, 200 when this player already has this ID. Now put the sign-in's tokens and OPEN Code in the player's record, under the same lock as a refresh (step 7). If the record held an earlier refresh token, [revoke](#8-revoke-the-tokens) that one: the new tokens keep working.
- After any refusal, here or in step 5, revoke the new refresh token, delete the sign-in's tokens and OPEN Code, and leave the record as it was. A 401 is a refusal too: do not refresh. Only a 429 gets one more try first, after its `Retry-After` wait.
- After no answer or a server error, send the same request once more. If that fails too, end the sign-in as after a refusal, but the link may exist at OPEN. Tell the player only that you could not confirm it, and ask them to sign in again later.
- `platform_player_id` follows the [submission format's](../submission-format.md) rules: 1 to 128 characters, with no control character and no space at either end.
- A player has one ID per application, and an ID names one player. Another ID for this player, or an ID another player already linked, is 409 [`platform_link_taken`](../error-codes.md#409-conflict), and nothing changes. Do not retry: check which player the ID belongs to on your platform. To change to another OPEN account, the player first [removes your application](#when-a-player-removes-your-application) from the account that is linked now, then signs in with the other one.
- 403 [`player_token_required`](../error-codes.md#403-forbidden): the token has no player, OPEN does not share this player with partners, or the player removed your application while the request ran. Nothing was written.

Never put your player ID in the authorize request. It travels through the player's browser there, and could link someone else's account.

Once linked, your matches and rating lookups can name the player by `platform_player_id`, for every Organizer your application acts for (see [Map your player IDs](integration.md#map-your-player-ids)). If an Organizer linked the same ID to a different player, the player's own link wins, and the Organizer's link stops counting for good. It does not come back, even if the player later removes your application.

## 7. Refresh the access token

The access token lasts one hour by default (`expires_in` says how long). For a linked player, before it ends or after a 401, get a new one with the refresh token:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=refresh_token \
  -d "refresh_token=<refresh token>" \
  "$OPEN_BASE_URL/oauth/token/"
```

The answer has the same shape as in step 4, with a new access token and a new refresh token.

- **Refresh tokens rotate.** Each refresh ends the old refresh token. Store the new one before you use the new access token.
- **Never reuse a refresh token.** If an old refresh token comes back, OPEN treats it as stolen: it ends every token from that sign-in, and the refresh gets `invalid_grant`. The player must link again. There is no grace period.
- **Refresh one player from one place at a time.** Use a lock, or one worker for each player. Do not send a refresh again blindly after a network error: check the token you stored first.
- **When two refreshes overlap.** If two of your requests send the same refresh token at the same moment, one gets new tokens and the other gets `invalid_grant`. Before you treat the player as unlinked, check whether another worker stored a newer refresh token, and use that one. If that one is refused too, your second request came after the first had finished. That counts as reuse and ended the sign-in, so send the player through step 2 again.
- **Lifetime.** By default, a refresh token lasts 30 days after its access token expires. Each refresh gives a new token with a new 30 days, and there is no limit on the total. A player you have not refreshed for that long is signed out: send the player through step 2 again.
- **Scopes.** A refresh keeps the scopes of the original sign-in, never more.
- **Errors.** [`invalid_grant`](../error-codes.md#token-endpoint-errors) means the refresh token is expired, used, or revoked, used by another request at the same moment, issued to another application, or the player's account is no longer active. `unauthorized_client` means your application lost the Log in with OPEN approval, or is suspended or revoked. `invalid_scope` means the refresh named a scope twice, or your application no longer holds any of the original scopes. Unless another worker stored a newer token, stop using this player's tokens.

## 8. Revoke the tokens

When a player unlinks on your platform, end their tokens. Do it under the same lock as a refresh, with the newest refresh token, and delete the stored tokens before you let go: revoking an older one also answers 200, but ends nothing. Send the refresh token to the revoke endpoint, authenticated like a token request:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d "token=<refresh token>" -d token_type_hint=refresh_token \
  "$OPEN_BASE_URL/oauth/revoke_token/"
```

It answers 200. Revoking the refresh token also ends its access token. To end only an access token, send it with `token_type_hint=access_token`, as in [the integration guide's step 8](integration.md#8-revoke-a-token).

Revoking ends the tokens only. The player's link to your player ID and their remembered consent stay, and so does their [rating card](quick-start.md#step-2-show-the-rating-card), which needs the consent and no token. So when a player unlinks on your platform, also:

- stop asking for that player's card, and take it off your pages. A `card` value you already have works for up to an hour;
- tell the player that removing your application in the OPEN app ends the consent, the link, and the card.

### When a player removes your application

A player can see and remove linked apps in the OPEN app, under Connected apps in their settings. Then, at once:

- every access token of that player for your application gets 401 [`unauthorized`](../error-codes.md#401-unauthorized);
- every refresh token of that player gets `invalid_grant`, and so does a code not yet exchanged;
- the player's own link to your player ID is removed, so matches and rating lookups that name that ID no longer find the player through it. An Organizer's link that the player's link replaced stays replaced, so the ID then finds no player at all, and matches naming it fail with [`unmapped_player`](../error-codes.md#field-codes);
- the player's rating card on your website stops showing a rating. A browser can keep a card it loaded before for up to five minutes, and a card already on the screen stays until the page is loaded again;
- OPEN forgets the player's consent, so the consent page shows again next time.

Treat a player as unlinked only when the refresh gets `invalid_grant` and no other worker stored a newer refresh token. Then offer Log in with OPEN again. An `unauthorized_client` is about your application, not the player.

## Security checklist

- Keep the client secret, the code verifier, and every token on your server only.
- Make a new verifier and state for every sign-in, and check the state and `iss` on every redirect back.
- Exchange the code at once: it lasts 60 seconds and works once.
- Store each new refresh token before you use it, and never send an old one again.
- Record your player ID from your server after the exchange, never through the browser.

## Where to go next

- [Integration guide](integration.md): client credentials, matches, rating reads, and production access.
- [Error codes](../error-codes.md): every error, with whether to retry.
- [Agent skills](agent-skill.md): this guide as a skill for an AI coding assistant.
- [API reference](../api/index.md): `GET /api/v1/me`, `GET /api/v1/me/eligibility`, and `PUT /api/v1/me/platform-link`, under "log in with open".
- [Example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python): a league program that names its players by platform player ID. It uses the client credentials grant only, but each ID it sends resolves through a player's own link from this guide just as through an Organizer's.

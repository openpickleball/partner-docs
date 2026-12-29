---
name: open-linking-and-webhooks
description: Link players' accounts to a platform with Log in with OPEN, and receive OPEN's webhooks. Covers the OAuth2 authorization code grant with PKCE, state and issuer checks, the token exchange, recording your own player ID, refresh token rotation and reuse, unlinking and revoking, registering a webhook endpoint, checking its signature, duplicate and late events, rotating the signing secret, and the local partner sandbox. Use when writing or reviewing code that connects a player's OPEN account, stores or refreshes OPEN tokens, or handles events such as rating.updated from OPEN, the Open Pickleball Evaluation Network.
license: Apache-2.0
metadata:
  version: "0.1.1"
  api-release: "v0.3.0"
---

# Link OPEN accounts and receive webhooks

This skill helps you connect players' accounts on OPEN, the Open Pickleball Evaluation Network, to a platform, and receive OPEN's events. Version 0.1.1, checked against OPEN API release v0.3.0.

No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating (`demonstration: true`). [The pilot](https://partner.openpb.org/#the-pilot) says more.

Linking (sections 2 to 4) and webhooks (section 5) are two jobs. Do the ones you need. Build and test both against the local sandbox first (section 6).

## Rules you must never break

1. **Keep secrets on your server.** The client secret, the code verifier, every token, and each webhook signing secret never go to a browser, an app, a repository, or a log.
2. **Make a new code verifier and a new `state` for each sign-in,** and keep both with that player's session on your platform. When the player comes back, check `state` and `iss` before you do anything else. If either is wrong, stop: do not exchange the code.
3. **Never match players by name or email.** `GET /api/v1/me` says who linked. Record your own player ID from your server after the exchange, for the player whose session it is. Never put it in the authorize request.
4. **After a refresh, store the new refresh token before you use the new access token, and never send an old one.** OPEN reads an old one as stolen, and ends every token of that sign-in. Refresh one player from one place at a time.
5. **Check a webhook's signature over the raw bytes, before you read the event.** Then check the timestamp and the event's ID.
6. **Show the label "Pilot rating" and the reliability next to every rating,** also one a webhook gave you, the old one included. Never present it as an official OPEN rating, and never show players the word "provisional".
7. **Never retry in a loop.** On a 429, wait the seconds in `Retry-After`, then send the request once more.

Branch on an error's `code` (`error` at the token endpoint), never on its message. [Error codes](references/error-codes.md) lists the ones you meet. Use only made-up players in tests.

## 1. What it takes

- **An application with production access.** Any Scope Set can link players. Webhooks need `webhooks:manage`, which `read_only` and `submitter` hold and `results_only` does not.
- **For linking, exact https redirect URIs.** OPEN compares them character for character. Register every one you need with the application: no API operation changes them later.
- **For linking, the Log in with OPEN approval,** which is separate from production access.

A person does these account steps, not your platform's code: [register](https://partner.openpb.org/guides/integration/#9-register-your-application), then [get approved](https://partner.openpb.org/getting-approved/). The sandbox needs none of them.

## 2. Link a player

### Send the player to OPEN

On your server, make two values with a cryptographic random generator:

- **The code verifier:** 43 to 128 characters from letters, digits, and `-`, `.`, `_`, `~`. The code challenge is its SHA-256, as base64url with no `=` at the end.
- **The `state`:** at most 500 characters.

Then redirect the player's browser to the OPEN app, `https://app.openpb.org`. This is never a request from your server. Percent-encode each value:

```http
GET /oauth/authorize/?response_type=code&client_id=<client_id>&redirect_uri=https%3A%2F%2Fleague.example%2Fopen%2Fcallback&scope=profile%3Aread%20ratings%3Aread&state=<state>&code_challenge=E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM&code_challenge_method=S256 HTTP/1.1
Host: app.openpb.org
```

The challenge here and the verifier below are the test pair of RFC 7636: never use them for a real sign-in. Ask only for the scopes you need: `profile:read` to learn who linked and to record your player ID, `ratings:read` for the player's rating card, and `eligibility:read` for age and gender division, only to check who may enter an event. No other scope is allowed.

OPEN remembers what a player allowed, so the next request for the same scopes comes straight back with no question.

### Handle the way back

The browser comes back to your redirect URI:

```http
GET /open/callback?code=<code>&state=<state>&iss=https%3A%2F%2Fapp.openpb.org HTTP/1.1
Host: league.example
```

1. Check that `state` equals the one in this browser's session, and that `iss` is exactly `https://app.openpb.org`.
2. If there is an `error` in place of `code`, nothing is linked. `access_denied` means that the player said no. `invalid_request` and `invalid_scope` mean that your authorize request is wrong.
3. Else exchange the code at once: it works once, for 60 seconds.
4. Nothing comes back when the `client_id` or the redirect URI is wrong, or the approval is missing: OPEN shows the player its own error page.

### Exchange the code

**A new sign-in is separate until the link request below succeeds.** Until then, keep its tokens and OPEN Code apart, and change nothing in the player's record. Every request from here on goes from your server to `https://api.openpb.org`. Send the same redirect URI and the verifier:

```http
POST /oauth/token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code&code=<code>&redirect_uri=https%3A%2F%2Fleague.example%2Fopen%2Fcallback&code_verifier=dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"access_token": "<player access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "profile:read ratings:read", "refresh_token": "<refresh token>"}
```

A 400 `invalid_grant` means that the code is used, too old, or does not fit the verifier: start again.

### Confirm the player and record your ID

```http
GET /api/v1/me HTTP/1.1
Authorization: Bearer <player access token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"player": "P-7K3M-QX9H", "profile_url": "https://app.openpb.org/players/P-7K3M-QX9H"}
```

`player` is the OPEN Code of who signed in. Tell OPEN your own ID for this player, 1 to 128 characters:

```http
PUT /api/v1/me/platform-link HTTP/1.1
Authorization: Bearer <player access token>
Content-Type: application/json

{"platform_player_id": "league-player-1042"}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"player": "P-7K3M-QX9H", "platform_player_id": "league-player-1042"}
```

- **201, or 200 when this player already has this ID:** linked. Take the player's lock (section 3). Inside it, read the record's refresh token, if any, put this sign-in's tokens and OPEN Code in the record, and revoke the one you read (section 4). The new tokens keep working.
- **A refusal, also of `GET /api/v1/me`:** revoke this sign-in's refresh token, delete its tokens and OPEN Code, and leave the record as it was. Do not retry, and do not refresh after a 401. Only a 429 gets one more try first, after its wait (rule 7). A 409 `platform_link_taken` means that this player has another ID with you, or that another player has this ID. To change to another OPEN account, the player first removes your app from the linked one (section 4), then signs in with the other.
- **No answer or a 5xx:** send the same request once more. If that fails too, end the sign-in as after a refusal. The link may exist at OPEN, so tell the player only that you could not confirm it, and to sign in again later. That gets 200 if it was made.

Once linked, `rating.updated` events come for this player, and matches and rating lookups can name them by `platform_player_id`. A lookup by it also needs `organizer`, an Organizer that owns or granted your application. With none, use the OPEN Code.

## 3. Keep the tokens

For a linked player, before the access token ends or after a 401, use the refresh token:

```http
POST /oauth/token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

grant_type=refresh_token&refresh_token=<refresh token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"access_token": "<player access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "profile:read ratings:read", "refresh_token": "<refresh token>"}
```

- **Both tokens are new,** and both old ones have ended, the old access token included. There is no grace period.
- **Use a lock for each player.** Inside it, read the stored tokens again. If there are none, the player unlinked: stop. If another worker has replaced them, use the new ones. If not, refresh, and store the answer before you let go of the lock.
- **After 400 `invalid_grant`,** look at the stored token first. If another worker stored a newer one, use that. If not, or if that one is refused too, the sign-in has ended: treat the player as unlinked, and offer Log in with OPEN again.
- **After a network error or a 5xx,** also look at the stored token first. If it is still the one you sent, you cannot know whether OPEN took it. Send it once more, the one exception to rule 4: if OPEN had taken it, you get `invalid_grant`, and the player signs in again. If the second try gets no answer or a 5xx too, keep the stored token, stop, and report it. Never mark the player as unlinked for that.
- **After 400 `unauthorized_client` or 401 `invalid_client`,** the problem is your application, not the player: its approval or its secret. Do not mark players as unlinked. Stop and report it. When OPEN withdraws the Log in with OPEN approval, or suspends or revokes the application, every player's tokens and consent end. Once it is approved again, each player must sign in again.
- A refresh token lasts 30 days after its access token ends, by default, and each refresh starts a new 30 days.
- A refresh never adds a scope. To ask for one more, send the player through section 2 again.

## 4. Unlink

**When a player unlinks on your platform,** take that player's lock from section 3. Read the newest stored refresh token, revoke it, and delete the stored tokens before you let go of the lock. That ends the access token too. Revoking an older refresh token also answers 200, but ends nothing. If a revoke gets no 200, here or in section 2, keep that refresh token apart from the record, and send the revoke again later.

```http
POST /oauth/revoke_token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

token=<refresh token>&token_type_hint=refresh_token
```

```http
HTTP/1.1 200 OK
```

**Revoking ends the tokens only.** The link to your player ID, the player's consent, and their rating card all stay. So also:

- stop asking for the player's rating card, and take it off your pages;
- ignore `rating.updated` events about the player, which still come;
- tell the player that removing your app in the OPEN app, under Connected apps in their settings, ends the consent, the link, and the card.

**When a player removes your app in OPEN,** no event tells you. So check each linked player from time to time, well inside the 30 days, with the refresh in section 3. Spread the checks out: all `/oauth/` requests from one IP address share a [limit](https://partner.openpb.org/limits/). Every token of that player ends at once, so a request gets 401 `unauthorized` and the refresh gets `invalid_grant`. The player ID you recorded in section 2 no longer finds the player through their own link (an Organizer's link to the same player can remain, and then `rating.updated` events still come: ignore them), their rating card shows no rating, and OPEN forgets the consent. Treat the player as unlinked only when the refresh gets `invalid_grant` and section 3's check finds no newer token.

## 5. Receive webhooks

OPEN sends a signed request with a JSON body to an https URL on your server when a linked player's rating changes, or when a match you submitted is confirmed, corrected, or voided. [Webhooks](references/webhooks.md) has the steps: register the URL, check the signature, handle the event, and rotate the secret. Read all of it before you write a receiver.

## 6. Build against the sandbox

The sandbox is the OPEN backend on your own machine, with made-up players and an application that has every approval. Follow the sandbox guide, in order: [What you need](https://partner.openpb.org/guides/sandbox/#what-you-need), [Start the sandbox](https://partner.openpb.org/guides/sandbox/#start-the-sandbox), [Get the credentials](https://partner.openpb.org/guides/sandbox/#get-the-credentials), then [Log in with OPEN](https://partner.openpb.org/guides/sandbox/#log-in-with-open) and [Receive webhooks](https://partner.openpb.org/guides/sandbox/#receive-webhooks). Make these values settings, since production's differ:

- The API is `http://localhost:8000`. Setup prints the `client_id`, the client secret, the player password, and each player's email, such as `sandbox-player-1@sandbox.invalid`.
- The player's browser goes to the OPEN app, which you run too, at `http://localhost:5173`. There, `iss` is `http://localhost:5173`.
- The one registered redirect URI is `https://localhost:8443/callback`. If nothing listens there, copy `code` and `state` from the browser's address bar.
- Register `http://host.docker.internal:<port>/<path>` as the webhook URL. With Docker Desktop, listen on `127.0.0.1`. With Docker Engine on Linux, listen on the address the guide says how to find, usually `172.17.0.1`.
- `POST /api/v1/partner/webhooks/{code}/test` sends a made-up event of the `type` you name, such as `rating.updated`. It exists in the sandbox only. The event also has `test`, always true, and its OPEN Codes belong to no player.

## Where to read more

- [Webhooks](references/webhooks.md) and [error codes](references/error-codes.md), in this skill.
- The [account linking guide](https://partner.openpb.org/guides/account-linking/), the [quick start](https://partner.openpb.org/guides/quick-start/), which has a receiver to copy, and the [API reference](https://partner.openpb.org/api/). [/llms.txt](https://partner.openpb.org/llms.txt) indexes the site for tools.
- The backend's [webhook page](https://github.com/openpickleball/backend/blob/v0.3.0/docs/partners/webhooks.md): the match events' fields, the URL's rules, and the retries.
- To show ratings and rating cards: the [ratings skill](https://github.com/openpickleball/partner-docs/tree/main/skills/open-ratings-and-cards).

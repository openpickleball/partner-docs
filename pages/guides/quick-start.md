---
description: Connect your app to OPEN in about 15 minutes, on your own machine. Read a rating, show the rating card, link a player's account, and receive a signed webhook.
---

# Connect your app in 15 minutes

This quick start takes your app through its first four steps with OPEN. It runs against the [partner sandbox](sandbox.md), the OPEN backend on your own machine with made-up players, so you need nothing from OPEN to start. Every command you need is on this page. The links are for more detail only.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating (`demonstration: true`). Read [what you may show players](../index.md#what-you-may-show-players).

## Show reliability next to every rating

Read this before you write any code. Any app that shows an OPEN rating anywhere, in OPEN's card or in its own screens, must show the rating's reliability next to it. This is part of the OPEN standard, not a style choice.

OPEN's card does this for you. In your own screens, use what comes with every rating:

- `reliability`: the OPEN-earned reliability, 0 to 100. Show it next to the rating, every time.
- `reliability_level`: the same in words, `new`, `building`, or `reliable`, if you want words instead of a number.
- `established`: false means OPEN cannot call the rating reliable yet, so its `reliability_level` is `new` or `building`. The level already says this, so add no other label.
- `provisional`: true means the rating holds updates a full replay has not confirmed yet, and can change. This is a field for your code. Do not show players the word "provisional": the label "Pilot rating" already says that the rating can change.
- `reliability_path`: an estimate of what would raise the reliability to the level of an established rating. It is optional to show. If you show it, say that it is an estimate, never a promise.

## The steps

1. [Before step 1: start the sandbox and get a token](#before-step-1-start-the-sandbox-and-get-a-token)
2. [Step 1: read a rating](#step-1-read-a-rating)
3. [Step 2: show the rating card](#step-2-show-the-rating-card)
4. [Step 3: link a player's account](#step-3-link-a-players-account)
5. [Step 4: receive a webhook](#step-4-receive-a-webhook)

Steps 2, 3, and 4 do not depend on each other. Do the ones your app needs.

## What you need

- Docker with Docker Compose v2, running.
- A Bash or Zsh shell with `curl`, `openssl`, and Python 3.9 or newer (`python3`). On Windows, use WSL.
- For step 3 only: `git`, Node 26 (the OPEN app refuses any other version), and [pnpm](https://pnpm.io/installation).
- These ports free on your machine: 8000 for the sandbox, 8081 for step 2, 5173 for step 3, and 9000 for step 4.

## Before step 1: start the sandbox and get a token

Make a folder, and download the sandbox's one file into it:

```bash
mkdir -p ~/open-quick-start && cd ~/open-quick-start
export OPEN_COMMIT=7e9f316fa469da9cfcbeab3807623c8663e985e9
curl -fsS -o compose.yaml "https://raw.githubusercontent.com/openpickleball/backend/$OPEN_COMMIT/sandbox/compose.yaml"
```

Start the sandbox. The first start downloads the images, so it can take a few minutes:

```bash
export OPEN_SANDBOX_IMAGE="ghcr.io/openpickleball/backend:$OPEN_COMMIT"
docker compose up -d --wait
```

Print its credentials and its players' OPEN Codes. They are in the last lines:

```bash
docker compose logs setup
```

Keep these values in your shell. Use the values setup printed, not the placeholders:

```bash
export OPEN_BASE_URL=http://localhost:8000
export CLIENT_ID='<client_id>'
export CLIENT_SECRET='<client_secret>'
export PLAYER='<OPEN Code of sandbox-player-1>'
```

Keep this terminal open. The steps call it your first terminal, and it needs these values to the end.

Ask for an access token. Reading ratings needs only the `ratings:read` scope:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=client_credentials \
  -d "scope=ratings:read" \
  "$OPEN_BASE_URL/oauth/token/"
```

```json
{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "ratings:read"}
```

Keep the token:

```bash
export TOKEN='<access token>'
```

- Reuse the token until it expires, after one hour. Then get a new one the same way. There is no refresh token.
- Call the token endpoint from your server only. Never put the client secret in a browser or a mobile app.

!!! tip "Try it in your request tool"

    The [request collection](https://github.com/openpickleball/partner-docs/tree/main/collection) has the token, rating, and match requests ready for the sandbox, as a Bruno collection. Its README says which values to fill in.

## Step 1: read a rating

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "$OPEN_BASE_URL/api/v1/partner/players/$PLAYER/ratings"
```

The answer has the player's OPEN Code, a link to their OPEN profile, and one rating for each format the player has, `singles` or `doubles`. Here is the doubles part:

```json
{
  "code": "P-7K3M-QX9H",
  "profile_url": "http://localhost:5173/players/P-7K3M-QX9H",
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

Show `rating` with the label "Pilot rating" and its `reliability` (or `reliability_level`) next to it. This player is not `established`. The level `new` already says so, so add no other label.

When a request fails, branch on the error's `code`, never on its `message`:

| You get | It means | What to do |
| --- | --- | --- |
| 401 [`unauthorized`](../error-codes.md#401-unauthorized) | The token is missing, expired, or revoked, or the application is not approved now. | Get a new token and send the request again once. |
| 403 [`insufficient_scope`](../error-codes.md#403-forbidden) | The token does not hold `ratings:read`. | Ask for a token with `ratings:read`. |
| 404 [`not_found`](../error-codes.md#404-not-found) | The code is wrong, or OPEN does not share this player with partners. The answer never says which. | Check the code. Do not retry. |
| 429 [`throttled`](../error-codes.md#429-too-many-requests) | Too many requests. By default your application may send 120 a minute and 10,000 a day. | Wait the number of seconds in `Retry-After`, then retry. |

To read up to 100 players in one request, see [Look up ratings for many players](integration.md#4-look-up-ratings-for-many-players).

## Step 2: show the rating card

OPEN hosts a card with a player's current rating and its reliability. Your server asks OPEN for the card, and your page shows it with one script and one tag. The card shows the player's OPEN Code and never a name.

A card shows a rating only for a player who linked your app with OPEN and allowed `ratings:read`, and only on the websites your app registered. In the sandbox, `sandbox-player-1` starts linked to your app, and the one registered website is `http://localhost:8081`.

!!! note "Cards are off in production for now"

    In production, every card says "Rating not available" until OPEN turns rating cards on. You can build and test yours in the sandbox now.

**Ask for the card.** Your token from before step 1 holds the scope it needs, `ratings:read`. In your first terminal:

```bash
curl -s -X POST -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"players\": [\"$PLAYER\"]}" \
  "$OPEN_BASE_URL/api/v1/rating-cards"
```

```json
{
  "expires_at": "2026-12-13T10:00:00Z",
  "cards": [
    {
      "player": "P-7K3M-QX9H",
      "card": "<card value>",
      "url": "http://localhost:8000/embed/v2/cards/<card value>"
    }
  ]
}
```

**Make a page** with the `card` value:

```bash
CARD='<card value>'
mkdir -p card
cat > card/index.html <<EOF
<!doctype html>
<script src="http://localhost:8000/embed/v2/card.js" async></script>
<open-rating-card card="$CARD"></open-rating-card>
EOF
```

**Serve it** in a second terminal:

```bash
cd ~/open-quick-start/card && python3 -m http.server 8081 --bind 127.0.0.1
```

Open `http://localhost:8081` in a browser. Use exactly that address: on any other, `http://127.0.0.1:8081` included, the browser refuses to show the card. You see the card:

![The rating card of a made-up player: their OPEN Code, a Doubles and a Singles rating, the reliability of each, and the label Pilot rating.](images/rating-card.png){ width="500" }

The card always has a place for Doubles, rated or not. Singles shows only when the player has a Singles rating. The card's profile link opens the OPEN app, so in the sandbox it works only while that app runs (step 3).

To see "Rating not available", ask for the card of `sandbox-player-2`, who has not linked your app, and put that `card` value in `card/index.html`. OPEN's answer looks the same for every OPEN Code, so it never tells you who linked your app. Then stop the server with Ctrl+C.

On your real website:

- **Put the card on a player's profile** once they have connected their account. Before that, show no card and offer them a way to connect. [What you may show players](../index.md#what-you-may-show-players) says more.
- **Ask for new cards each time you build the page.** A `card` value works for one hour. After that, the card says "Rating not available". One request takes up to 100 OPEN Codes.
- **Ask from your server.** Never put your access token or client secret in a page. The `card` value is made to be seen there.
- **Register your websites** as your application's `card_origins`, [when you register it or later](integration.md#9-register-your-application). Each must match the website's address exactly: `https://example.org` and `https://www.example.org` are two.
- **You decide who can open the pages with a card.** A visitor needs no OPEN account to see it, and the card of a player aged 13 to 17 shows like an adult's. Tell players about the card in your own terms and privacy policy.
- **Load the script from OPEN,** at `https://api.openpb.org/embed/v2/card.js`.

The tag takes two more attributes:

| Attribute | Values | Default |
| --- | --- | --- |
| `theme` | `auto` (the visitor's light or dark setting), `light`, or `dark` | `auto` |
| `size` | `compact`, or `full`, which dates each rating and adds two lines of explanation | `compact` |

The backend's [rating card page](https://github.com/openpickleball/backend/blob/v0.3.0/docs/partners/rating-card.md) covers the card's size, a page with a Content Security Policy, an iframe in place of the script, and what to check when a card does not show.

## Step 3: link a player's account

With Log in with OPEN, a player signs in to OPEN and allows your app. Your app then knows which OPEN player it is talking to, and never has to match anyone by name or email. It is the OAuth2 authorization code grant with PKCE.

**Run the OPEN app.** The pages where the player signs in and allows your app are the OPEN app's. In a second terminal:

```bash
cd ~/open-quick-start
git clone https://github.com/openpickleball/frontend
cd frontend/app
pnpm install && pnpm dev
```

Leave it running. It serves the app at `http://localhost:5173`.

**Make the address to open.** Each sign-in needs a new code verifier, its challenge, and a state. In your first terminal:

```bash
CODE_VERIFIER=$(openssl rand -base64 48 | tr '+/' '-_' | tr -d '=\n')
CODE_CHALLENGE=$(printf '%s' "$CODE_VERIFIER" | openssl dgst -sha256 -binary | openssl base64 -A | tr '+/' '-_' | tr -d '=')
STATE=$(openssl rand -hex 16)
echo "http://localhost:5173/oauth/authorize/?response_type=code&client_id=$CLIENT_ID&redirect_uri=https%3A%2F%2Flocalhost%3A8443%2Fcallback&scope=profile%3Aread%20ratings%3Aread&state=$STATE&code_challenge=$CODE_CHALLENGE&code_challenge_method=S256"
```

**Be the player.** Open the address it printed in a browser.

1. Sign in with the email `sandbox-player-1@sandbox.invalid` and the player password that setup printed as `Player pass`.
2. If the app offers to add a passkey, choose "Not now".
3. Choose "Allow".

**Copy the code.** The browser goes to `https://localhost:8443/callback`, where your app would listen. Nothing listens there now, so the browser shows an error page. That is expected. The address bar holds what your app would get:

```text
https://localhost:8443/callback?code=<code>&state=<state>&iss=http%3A%2F%2Flocalhost%3A5173
```

If your browser shows another address there, find this one in its developer tools, in the Network tab.

Your app must check that `state` is the one it sent, and that `iss` is the address it sent the player to. If either is wrong, stop.

**Exchange the code** within 60 seconds, in your first terminal:

```bash
CODE='<code>'
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=authorization_code \
  -d "code=$CODE" \
  -d "redirect_uri=https://localhost:8443/callback" \
  -d "code_verifier=$CODE_VERIFIER" \
  "$OPEN_BASE_URL/oauth/token/"
```

```json
{"access_token": "<player access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "profile:read ratings:read", "refresh_token": "<refresh token>"}
```

If you get [`invalid_grant`](../error-codes.md#token-endpoint-errors), the 60 seconds were over or the code was already used. Open the same address again: OPEN remembers that the player allowed your app, and gives you a new code at once. If you ran the code verifier commands again, open the newly printed address instead.

**Read who linked,** with the player's access token:

```bash
PLAYER_TOKEN='<player access token>'
curl -s -H "Authorization: Bearer $PLAYER_TOKEN" "$OPEN_BASE_URL/api/v1/me"
```

```json
{"player": "P-7K3M-QX9H", "profile_url": "http://localhost:5173/players/P-7K3M-QX9H"}
```

`player` is the OPEN Code that setup printed for `sandbox-player-1`. Your app keeps it with the player's record once [recording your own player ID](account-linking.md#6-record-your-own-player-id) has worked. You can now stop the OPEN app with Ctrl+C.

In production, three things differ:

- The address starts with `https://app.openpb.org/oauth/authorize/`, and `iss` is `https://app.openpb.org`.
- The redirect URI is your own. It must be https, and OPEN compares it with the one you registered character for character.
- Your application needs the Log in with OPEN approval. It is separate from production approval.

The account linking guide has the rest: [errors on the way back](account-linking.md#when-it-fails), [recording your own player ID](account-linking.md#6-record-your-own-player-id), [refreshing the token](account-linking.md#7-refresh-the-access-token), and [revoking it](account-linking.md#8-revoke-the-tokens).

## Step 4: receive a webhook

OPEN can tell your server when a linked player's rating changes, so you do not have to keep asking. It sends a signed `POST` to a URL you register. In the sandbox, you can ask for a test event.

**Register the URL.** This needs a token with the `webhooks:manage` scope. In your first terminal:

```bash
curl -s -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=client_credentials \
  -d "scope=webhooks:manage" \
  "$OPEN_BASE_URL/oauth/token/"
```

```bash
export WEBHOOK_TOKEN='<access token>'
```

The sandbox runs in Docker, and calls your machine `host.docker.internal`:

```bash
curl -s -X POST -H "Authorization: Bearer $WEBHOOK_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"url": "http://host.docker.internal:9000/open", "events": ["rating.updated"]}' \
  "$OPEN_BASE_URL/api/v1/partner/webhooks"
```

```json
{
  "code": "W-7K3M-QX9B",
  "url": "http://host.docker.internal:9000/open",
  "events": ["rating.updated"],
  "active": true,
  "created_at": "2026-12-13T09:00:00.000Z",
  "disabled_at": null,
  "disabled_by_open": false,
  "previous_secret_expires_at": null,
  "secret": "whsec_<signing secret>"
}
```

Keep the `code`, and copy the whole `secret`, with `whsec_`. OPEN shows the secret only this once.

```bash
export WEBHOOK_CODE='<code>'
```

**Write the receiver.** Save this as `receiver.py` in `~/open-quick-start`. It needs only Python:

```python
import base64
import hashlib
import hmac
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = os.environ["WEBHOOK_SECRET"]
ADDRESS = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
TOLERANCE_SECONDS = 5 * 60
seen = set()


def verify(secret, headers, body):
    """Return the event, or raise ValueError if it is not from OPEN."""
    event_id = headers.get("webhook-id", "")
    timestamp = headers.get("webhook-timestamp", "")
    signatures = headers.get("webhook-signature", "")

    key = base64.b64decode(secret.removeprefix("whsec_"))
    signed = f"{event_id}.{timestamp}.".encode() + body
    digest = hmac.new(key, signed, hashlib.sha256).digest()
    expected = "v1," + base64.b64encode(digest).decode()

    # There are two signatures while you change the secret. One match is enough.
    if not any(
        hmac.compare_digest(expected.encode(), given.encode()) for given in signatures.split(" ")
    ):
        raise ValueError("No signature matches.")

    # This refuses an old request that someone recorded and sends again.
    if abs(time.time() - int(timestamp)) > TOLERANCE_SECONDS:
        raise ValueError("The timestamp is too far from now.")
    return json.loads(body)


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["content-length"]))
        try:
            event = verify(SECRET, self.headers, body)
        except ValueError as error:
            print("Refused:", error, flush=True)
            # After a 500, OPEN sends the event again later. After a 401, it
            # would give up, even if only your secret was wrong.
            self.send_response(500)
            self.end_headers()
            return

        if event["id"] in seen:
            print("Skipped, already handled:", event["id"], flush=True)
        else:
            seen.add(event["id"])
            print("Verified:", event["type"], event["id"], flush=True)
            print(json.dumps(event, indent=2), flush=True)
        self.send_response(204)
        self.end_headers()


HTTPServer((ADDRESS, 9000), Receiver).serve_forever()
```

**Start it** in a second terminal. With Docker Desktop, on any system:

```bash
cd ~/open-quick-start
WEBHOOK_SECRET='<secret>' python3 receiver.py
```

With Docker Engine on Linux, the request comes in from Docker's network, so the receiver must listen on another address. Print it in your first terminal. It is the first value, usually `172.17.0.1`:

```bash
docker compose exec worker getent ahostsv4 host.docker.internal
```

Then start the receiver on the address it printed:

```bash
cd ~/open-quick-start
WEBHOOK_SECRET='<secret>' python3 receiver.py '<address>'
```

**Ask for a test event,** in your first terminal:

```bash
curl -s -X POST -H "Authorization: Bearer $WEBHOOK_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"type": "rating.updated"}' \
  "$OPEN_BASE_URL/api/v1/partner/webhooks/$WEBHOOK_CODE/test"
```

```json
{"id": "0b8f1c52-6a53-4c0e-9d0a-3f6f1d1b7a11", "type": "rating.updated", "created_at": "2026-12-13T09:00:00.000Z"}
```

Within a few seconds the receiver prints `Verified: rating.updated` with the same ID, and then the event. The order of the fields can differ:

```json
{
  "id": "0b8f1c52-6a53-4c0e-9d0a-3f6f1d1b7a11",
  "type": "rating.updated",
  "version": 2,
  "created_at": "2026-12-13T09:00:00.000Z",
  "data": {
    "player": "P-TEST-TEST",
    "rating_format": "singles",
    "old_rating": 3.5,
    "old_reliability": 41.0,
    "rating": 3.56,
    "reliability": 43.5,
    "reliability_level": "building",
    "provisional": true,
    "established": false,
    "official": true,
    "demonstration": true,
    "spec_version": "1.0.0rc1",
    "updated_at": "2026-12-13T09:00:00.000Z",
    "match": "M-TEST-TEST-TEST"
  },
  "test": true
}
```

The values are made up, and the OPEN Codes belong to no record. A real event has the same fields without `test`.

If it prints `Refused`, read the reason. "The timestamp is too far from now." means your computer's clock and Docker's differ. Any other reason means the secret is wrong or was not copied whole. Fix it and start the receiver again, and OPEN sends the event again: one to two minutes after the first failed try, and later after each one that follows.

If nothing arrives, `docker compose logs worker` in your first terminal shows each try. On Linux, a `timeout` there often means that a firewall blocks port 9000 from Docker's networks. The sandbox documentation has [more to check](https://github.com/openpickleball/backend/blob/v0.3.0/docs/partners/sandbox.md#receive-webhooks).

After a failed try, OPEN sends nothing to that endpoint for a minute or two, and for longer after each failure in a row, up to 30 minutes. To go on at once, turn the endpoint off and on, then ask for a new test event:

```bash
curl -s -X PATCH -H "Authorization: Bearer $WEBHOOK_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"active": false}' \
  "$OPEN_BASE_URL/api/v1/partner/webhooks/$WEBHOOK_CODE"
curl -s -X PATCH -H "Authorization: Bearer $WEBHOOK_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"active": true}' \
  "$OPEN_BASE_URL/api/v1/partner/webhooks/$WEBHOOK_CODE"
```

In your real receiver:

- **Check every signature,** over the raw bytes you received.
- **Skip an event you already handled.** The same event can arrive twice, with the same `id`. The example keeps the IDs in memory. Your app should store the ID in its database, in one transaction with the change it makes.
- **Answer with a 2xx within 5 seconds,** and do slow work after that.
- **Do not rely on the order.** Events can arrive late or out of order. Compare `updated_at` with what you stored, or read the rating again.
- **Show the new reliability with the new rating.** When `rating` is null, the player no longer has that rating, so stop showing it.

In production, the URL must be https on port 443, and you get `rating.updated` only for players linked to your app. Test events exist only in the sandbox. The [webhook documentation](https://github.com/openpickleball/backend/blob/v0.3.0/docs/partners/webhooks.md) has the match events, the retries, and how to change the secret.

## Go to production

1. [Register your application](integration.md#9-register-your-application). The `read_only` Scope Set is enough for everything on this page.
2. [Ask for production access](integration.md#10-ask-for-production-access). A new application gets no token until OPEN approves it.
3. For steps 2 and 3, also ask for the [Log in with OPEN approval](account-linking.md#before-you-start). A rating card shows only for players who linked your app.
4. For step 2, register your websites as `card_origins`. Cards say "Rating not available" in production until OPEN turns them on, as [step 2](#step-2-show-the-rating-card) says.

## Clean up

Stop the receiver with Ctrl+C. In your first terminal, stop the sandbox and delete its data:

```bash
docker compose down -v
```

Then you can delete the `open-quick-start` folder.

## Where to go next

- [Integration guide](integration.md): every step from the sandbox to production, sending matches included.
- [Account linking](account-linking.md): Log in with OPEN in full.
- [Error codes](../error-codes.md): every error, with whether to retry.
- [API reference](../api/index.md): every operation and schema, one page per release.
- [Partner sandbox](sandbox.md): limits you can lower, a check of your integration, and reset.
- [Request collection](https://github.com/openpickleball/partner-docs/tree/main/collection): the partner requests, ready to run against the sandbox.
- [Example league integration](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python): a Python program that submits a league's matches and reads ratings.
- [Agent skills](agent-skill.md): each step of this page as a skill for an AI coding assistant.

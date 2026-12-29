# Receive OPEN's webhooks

This page is part of the skill, and its rules hold here too. Production's base URL is `https://api.openpb.org`, and the sandbox's values are in the skill's section 6.

| Event | Sent when | You also need |
| --- | --- | --- |
| `rating.updated` | A player's singles or doubles rating changed. | `ratings:read`, and a confirmed link to the player: their own, recorded with `PUT /api/v1/me/platform-link` (the skill's section 2), or an Organizer's |
| `match.confirmed`, `match.updated`, `match.deleted` | A match you submitted was confirmed, corrected, or voided. | `matches:read` |

A rating event comes only when a rating changes. So read the player's current ratings once after they link, with `GET /api/v1/partner/players/{code}/ratings`. That read needs a client token with `ratings:read`. Reading a match needs `matches:read`: ask for it only if you receive match events. A `read_only` application does not hold it, and one scope that you do not hold gets the whole token request a 400 `invalid_scope`.

## Register the URL

This takes a client credentials token. A player's token never works here.

```http
POST /oauth/token/ HTTP/1.1
Authorization: Basic <base64 of client_id:client_secret>
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&scope=webhooks:manage
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"access_token": "<access token>", "expires_in": 3600, "token_type": "Bearer", "scope": "webhooks:manage"}
```

```http
POST /api/v1/partner/webhooks HTTP/1.1
Authorization: Bearer <access token>
Content-Type: application/json

{"url": "https://league.example/open/webhooks", "events": ["rating.updated"]}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{"code": "W-7K3M-QX9B", "url": "https://league.example/open/webhooks", "events": ["rating.updated"], "active": true,
 "created_at": "2026-01-15T17:00:00Z", "disabled_at": null, "disabled_by_open": false, "previous_secret_expires_at": null, "secret": "whsec_<signing secret>"}
```

Store the whole `secret` at once: OPEN shows it only here. If you lose the answer, do not register again. Find the endpoint with `GET /api/v1/partner/webhooks`, which answers a plain list of your endpoints with no secret in it, and get a new secret with `POST /api/v1/partner/webhooks/{code}/rotate-secret`. The URL must use port 443 and a host name that resolves only to public addresses. A public IP address is accepted too, but a host name is recommended.

## Check the signature

```http
POST /open/webhooks HTTP/1.1
Host: league.example
Content-Type: application/json
webhook-id: 0b8f1c52-6a53-4c0e-9d0a-3f6f1d1b7a11
webhook-timestamp: 1768500000
webhook-signature: v1,zLS80xHGcFhh29KBjr7+TZSJPTaqxKznkyVGMD5vUMA=

{"id":"0b8f1c52-6a53-4c0e-9d0a-3f6f1d1b7a11","type":"rating.updated","version":2,"created_at":"2026-01-15T18:00:00Z","data":{"player":"P-7K3M-QX9H","rating_format":"doubles","old_rating":3.569,"old_reliability":13.8,"rating":3.612,"reliability":21.4,"reliability_level":"new","provisional":true,"established":false,"official":true,"demonstration":true,"spec_version":"1.0.0rc1","updated_at":"2026-01-15T18:00:00Z","match":null}}
```

```http
HTTP/1.1 204 No Content
```

1. Take the raw bytes of the body, before anything parses them. Read the three headers without regard to case. Refuse a request that lacks one.
2. Make the key: drop `whsec_` from the secret, and decode the rest from standard base64.
3. Join the `webhook-id`, a dot, the `webhook-timestamp`, a dot, and the raw body.
4. Take the HMAC-SHA256 of that with the key, encode it in standard base64, and put `v1,` in front.
5. Split `webhook-signature` at its spaces. Compare your value with each part, in constant time. One match is enough. With none, refuse the request.
6. Only then read the timestamp, in seconds since 1970. Refuse a time more than five minutes from now, in either direction.
7. Only then parse the body.

Test your code with the request above. Its key is the 32 bytes of the text `made-up-secret-for-this-example!`, so its secret is `whsec_` and the base64 of that text. The signature must match, and step 6 must refuse it, because it is old.

## Handle the event

- **Answer a 2xx within 5 seconds,** once the event is stored. Do slow work after that.
- **Answer a refused request with a 500, not a 401.** After a 500, OPEN sends the event again, when you may have fixed a wrong secret. After most 4xx answers it gives up. It never follows a redirect.
- **Skip an event you already handled.** It can arrive twice. Store its `id` and your change in one database transaction, keep the IDs for at least a week, and answer a repeat with a 2xx.
- **Do not rely on the order.** For `rating.updated`, compare `updated_at` with the one you stored for that player and format, and skip an older one. A match event has no `updated_at`, and a late one can say `confirmed` after a `match.deleted`: read the match again with `GET /api/v1/partner/matches/{code}` before you act on it.
- **When `rating` is null,** the player no longer has that rating. Stop showing it. `old_rating` is null for a first rating.
- **Ignore fields you do not know.** This page describes `version` 2. A field that is removed, renamed, or given a new meaning comes with a new version. Store an event with any other version and answer a 2xx, but do not apply it: report it, and read the rating or match through the API.
- **An event is a hint, not your only source.** OPEN tries again for about a day, then drops it. Read the ratings again from time to time.

To change the secret, call `POST /api/v1/partner/webhooks/{code}/rotate-secret`. Until `previous_secret_expires_at`, 24 hours by default, each request has two signatures, one for each secret, so step 5 keeps working while you switch. If a secret leaked, rotate twice and use the second answer's: the first rotation keeps the leaked one valid.

OPEN turns off an endpoint that takes nothing for days, and emails the application's owner. Then `active` is false and `disabled_by_open` is true. Fix the server, send `active` true with `PATCH /api/v1/partner/webhooks/{code}`, and read what you missed.

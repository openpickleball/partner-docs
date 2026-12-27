---
description: How OPEN protects players' data, what your integration must do to protect it too, how to report a vulnerability, and how OPEN tells partners about an incident.
---

# Security and data handling

Report a vulnerability privately: email `security@openpb.org`. Never post it in a public issue or discussion. If your client secret leaked, [end it now](#if-your-client-secret-leaks).

## What your integration must do

### Credentials

- Keep the client secret on your server only. Never put it in a browser, a mobile app, or a repository.
- Store access tokens and refresh tokens on your server too, and keep them out of your logs.
- Ask for only the [scopes](scopes.md) you need.
- Rotate the client secret on your own schedule. The old one keeps working for a short time, so you can switch without downtime.

### Log in with OPEN

- Use PKCE with `S256` on every sign-in. OPEN refuses a request without it.
- Make a new `state` for every sign-in, and check it when the player comes back.
- Register exact https redirect URIs. OPEN compares them character for character and accepts no pattern.
- Store each new refresh token before you use the access token that came with it. Never send an old refresh token again: OPEN treats that as theft and ends every token from that sign-in.
- When a player unlinks on your platform, revoke their tokens, stop asking for their rating card, and take it off your pages. Revoking tokens does not stop the card. Tell the player that removing your application in the OPEN app ends their consent and the card.
- When OPEN refuses a player's refresh token, treat the player as unlinked and stop using their tokens.

### Webhooks

- Keep each endpoint's signing secret on your server, like the client secret. OPEN shows it only once.
- Check the signature of every event, over the raw bytes you received, and refuse an old timestamp.
- If a signing secret leaks, rotate it twice and use the second one. The first rotation alone keeps the old secret valid for a time.

### People

- Keep your security contact working. It is where OPEN writes when something is wrong.
- Tell OPEN at `security@openpb.org` if you find a problem in your own integration that affects OPEN players.

<!-- guides:start -->
The [account linking guide](guides/account-linking.md#security-checklist) has a checklist for Log in with OPEN, and the [integration guide](guides/integration.md#12-rotate-your-client-secret) shows how to rotate a secret.
<!-- guides:end -->

## If your client secret leaks

Both requests need two-factor authentication and a recent two-factor step.

1. Get a new secret with `POST /api/v1/me/partner-applications/{client_id}/client-secret`.
2. Put the new secret on your servers.
3. End the old one with `DELETE /api/v1/me/partner-applications/{client_id}/previous-client-secret`. This also ends every token of your application, so nobody can keep using one they took.

Do not wait for the old secret to expire. Whoever has it can get tokens until you finish step 3. If you cannot do this quickly, do step 3 before step 2 and accept a short outage.

After step 3, ask for new client credentials tokens with the new secret. Players who linked their account must go through Log in with OPEN again, because their tokens ended too. Do not delay for that: while the old secret works, whoever has it can act as your application.

Then tell OPEN at `security@openpb.org`.

## What OPEN does

- **Encryption in transit.** Production answers over https only, and tells browsers to use nothing else (HSTS).
- **Encryption of personal data.** A player's first and last name, birth year and month, and gender division are encrypted field by field in the database. So are the secrets behind two-factor authentication.
- **Client secrets.** OPEN stores only a hash of your client secret. Nobody at OPEN can read it back to you.
- **Short-lived tokens.** An access token lasts one hour by default. A refresh token works once, and each refresh gives you a new one.
- **An audit log.** Approvals, suspensions, changes to matches and ratings, and each time staff reveal a player's encrypted details are recorded. The database refuses to change or delete an entry.
- **Signed releases.** From v0.1.2 on, each release's OpenAPI document is signed, and you can [check the signature](versioning.md#check-that-the-changelog-is-genuine).
- **Little data shared.** Partners never get a player's name, email, or home city. They get a player's age and gender division only when that player allows it. [Scopes and data shared](scopes.md) lists every field you can get.

## Report a vulnerability

- Email `security@openpb.org`, or use "Report a vulnerability" in the Security tab of the repository on GitHub.
- Say what is affected, how to reproduce it, and what an attacker could do.
- Test only with accounts and data you own. The sandbox is a good place.

The [security policy](https://github.com/openpickleball/.github/blob/main/SECURITY.md) says what is in scope, how fast OPEN aims to answer and fix, and how disclosure works. The API host also serves the contact details at [security.txt](https://api.openpb.org/.well-known/security.txt).

## How OPEN tells you about an incident

If an incident affects your application, its tokens, or players who use it, OPEN aims to tell you within 72 hours of confirming it, even if the investigation is still open. The message says what happened, what was affected, what OPEN did, and what you need to do.

The [incident response plan](https://github.com/openpickleball/.github/blob/main/docs/security/incident-response.md) covers the rest.

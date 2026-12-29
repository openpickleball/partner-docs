# Plan: Add agent skills for ratings and cards, and for account linking (issue #59)

Risk tier: High, docs, skills, tests, and `collection_check/` only. Starts at Low and is raised for each of these: whether an assistant is led right is something a unit test cannot fully show, `collection_check skill` changes behavior that guards the current skill, and more than a few files change. The linking skill also teaches sign-in and signature checks, where a wrong sentence makes partners write unsafe code. No code here runs in production. The cosign check, the CI workflows, credentials, and dependencies do not change.

Approval: approved on 2026-12-29 by the orchestrator, under Brad's delegation for docs, skills, tests, and `collection_check/`, with the conditions under "Conditions of the approval". Anything outside those areas goes back for a decision.

Domain skills: superpowers:test-driven-development: invoke, for the checks. superpowers:writing-skills: not applicable, because this repo sets a skill's rules and format in `CONTRIBUTING.md` "The agent skill", and a fresh assistant test is part of this plan. django-allauth: not applicable, no allauth code changes. Django, API, payments, email, and UI skills: not applicable, no such code changes.

## Acceptance criteria

1. `skills/open-ratings-and-cards/` teaches an assistant to look up ratings, show them with the label "Pilot rating" and the reliability, and put a rating card on a website.
2. `skills/open-linking-and-webhooks/` teaches Log in with OPEN, token refresh, unlinking, and receiving a webhook with its signature checked.
3. Each skill stands alone: a reader needs no other skill to do its tasks. Each is small: `SKILL.md` at most about 200 lines.
4. Both follow the display rules on Home, "What you may show players": the label and the reliability next to every rating, never the word "provisional" for players, never presented as an official OPEN rating, and no card before a player connects.
5. Each place that needs it says once that rating cards are off in production, in the words `until OPEN turns rating cards on`, so one search finds every line for #61.
6. `collection_check skill` checks every request, answer, card tag, webhook delivery, signature, and error code in every skill against the v0.3.0 OpenAPI document, the error codes page, or the backend's webhook documentation at the pinned commit. It is no weaker than before for the match submission skill.
7. The skills are listed on `pages/guides/agent-skill.md`, in `llms.txt` (the build does this from the front matter), and in `CLAUDE.md`.
8. The rating card skill says how to get past 403 `agreements_required` and 403 `mfa_required` when setting `card_origins`, and links the JSON sign-in document.
9. `llms-full.txt` stays under 500,000 bytes, with the limit unchanged. It is 482,775 bytes before this change.
10. A fresh assistant with only `llms.txt` and one skill does that skill's tasks in a real v0.3.0 sandbox. One run per skill, with the honest result in the pull request.

## Conditions of the approval

1. The match submission skill's check gets no looser. Every existing test stays, and new tests add a player-token request, an authorize block, and an `html` block to a copy of `open-match-submission`, and show that the same closed forms check each one: a wrong one fails. The pull request says what the check cannot see.
2. Every security instruction in the linking skill (state, `iss`, PKCE, token storage, refresh rotation and reuse, revocation, signature comparison, timestamps, replays) has a source: a line in the backend at the pinned commit, the verified document, or this site's guides. One finder does only this. An instruction with no source is corrected or removed.
3. The live drive proves that revoking leaves the link and the consent, and shows what the platform sees after the player removes the app.
4. Each fresh assistant starts in an empty directory outside the repository, with copies of only `llms.txt` and its one skill. Its transcript is checked for reads of anything else. The first result is reported as well as the last.

## Files that change

### `collection_check/skill.py`, `config.py`, and `__main__.py`

Measured on `main`: see "Proof". Today the check refuses each thing the new skills must show. Extend it, keeping one principle: a block the check cannot check is an error. Update the module docstring to match.

- **Field mapping.** `references/field-mapping.md` is required only for a skill that shows a request that sends matches (`MATCH_OPERATION`, or its bulk and check paths), and is checked wherever it exists. `references/error-codes.md` stays required for every skill.
- **Token requests.** Choose the fields by `grant_type`:
  - `client_credentials`: as today, exactly once in each skill. It alone sets the client token's scopes.
  - `authorization_code`: exactly `grant_type`, `code` (`<code>`), `redirect_uri`, `code_verifier`. At most once.
  - `refresh_token`: exactly `grant_type`, `refresh_token` (`<refresh token>`). At most once.
  - Any other grant fails. The two player grants answer with today's four keys and `refresh_token`. Their placeholders are `<player access token>` and `<refresh token>`, and `scope` is the authorize request's.
- **Revoke.** `POST /oauth/revoke_token/`: Basic, a form with `token` (`<refresh token>`, `<player access token>`, or `<access token>`) and an optional `token_type_hint` that agrees with it. Its answer is 200 with no body.
- **Authorize.** `GET /oauth/authorize/?...` is the player's browser. It has the header `Host: app.openpb.org` and no other, and exactly these parameters, each once: `response_type=code`, `client_id=<client_id>`, `redirect_uri` (https), `scope`, `state`, `code_challenge`, `code_challenge_method=S256`. Each scope is one of `profile:read`, `ratings:read`, `eligibility:read`. At most once in a skill. Placeholders may need percent encoding in the target: pick one form and check it.
- **PKCE.** The `code_challenge` must be the S256 of the exchange's `code_verifier`, and both must name the same `redirect_uri`. The skill uses RFC 7636 appendix B's pair, so a reader can test their own code with it.
- **Redirect back.** `GET <path of redirect_uri>?code=<code>&state=...&iss=https://app.openpb.org`: a request to the partner. Exactly these three parameters, with the state the authorize request sent, and a `Host` header with the redirect URI's host, so a reader sees that it does not go to OPEN.
- **API requests.** `Authorization` is `Bearer <access token>` (the client's scopes) or `Bearer <player access token>` (the authorize request's scopes). An operation under `/api/v1/me` needs the player's token. `POST /api/v1/rating-cards` refuses it, as the operation's description says. A token's scopes must cover the operation's.
- **Webhook deliveries.** `POST <path of a URL the skill registers>`, a request to the partner, with `Host` (the host of the registered URL), `Content-Type: application/json`, `webhook-id`, `webhook-timestamp`, and `webhook-signature`, and no `Authorization`. The check fails unless:
  - `webhook-id` equals the body's `id`, and the timestamp is whole seconds;
  - the signature is `v1,` and the base64 HMAC-SHA256 of `{id}.{timestamp}.{body}`, with the body's exact text as the block shows it, keyed with `EXAMPLE_KEY`, 32 made-up bytes: `made-up-secret-for-this-example!`. The skill must name that text and say that the secret is `whsec_` and its base64. Do not write the whole `whsec_` value in any file: secret scanners take it for a real one. The structure check refuses one anywhere in a skill;
  - the body has the same keys, `version`, and `data` keys as the example of that `type` in the backend's `docs/partners/webhooks.md` at the pinned commit, and that file still states the signed form. Add `webhooks_url` to `ReleasePin`, and download it as `check_csv` does. This part needs the network, so it runs with the document, not offline.
  - Its answer is a 2xx with no body.
- **Card tag.** An `html` block is allowed only when it holds exactly the script line `<script src="https://api.openpb.org/embed/v2/card.js" async></script>` once and one or more `<open-rating-card card="<card value>"></open-rating-card>`, each with an optional `theme` (`auto`, `light`, `dark`) and `size` (`compact`, `full`). Anything else in it fails, an access token included.
- **Account codes.** 403 `agreements_required` and 403 `mfa_required` are not on the error codes page, because only signed-in account operations answer them (`config/error_codes.py`, `NOT_PARTNER_CODES`). Allow exactly these two as named constants. With the document, also check that a session operation's 403 description still names each one the skill uses.
- **The sandbox's name for your machine.** The text may name `http://host.docker.internal:<port>`, as it already may `http://localhost`. Every other `http` address still fails.
- **Count.** The success line counts requests and answers in every skill. Every block of every skill must be counted or checked.

Keep the functions small. A new module (`collection_check/skill_flows.py`) is fine if `skill.py` grows past what reads well. Prefer it for the authorize, webhook, and card checks.

### `skills/open-ratings-and-cards/`

`SKILL.md` and `references/error-codes.md`. Version 0.1.0, `api-release` v0.3.0. The description names the tasks and when to use it, and has no guide link. Contents, in order:

1. The status notice, word for word, then: every rating the API serves is a pilot rating.
2. Rules: the label and the reliability next to every rating, peaks and webhook values included, also in exports, emails, and lists. Never the word "provisional" to players. Never official. No card before a player connects: offer a way to connect. Secret and tokens stay on the server. One wait of `Retry-After` on a 429, one new token on a 401, then stop. Branch on `code`.
3. What it takes: reading ratings needs production access only, with the `read_only` Scope Set or `submitter` (`results_only` has no `ratings:read`). A card also needs the Log in with OPEN approval, the website in `card_origins`, and a player who connected and allowed `ratings:read`. Account steps are for a person. The sandbox needs none of this.
4. The client credentials token with `ratings:read`.
5. Read one player (`GET /api/v1/partner/players/{code}/ratings`) and up to 100 (`POST /api/v1/partner/ratings/lookup`, by OPEN Code, or by your player ID with `organizer`), with a full answer. What to show and what is for code only. A format that is missing means no rating yet, never zero. `found: false` and 404 never say why. Peaks: `include_peaks`, the shape, `window_peak` can be null, a peak has `reliability` and no level, show `minimum_reliability` from the answer.
6. Show it: one example line in words, such as "Pilot rating: doubles 3.57, reliability 14 of 100 (new)". No other label.
7. The card: `POST /api/v1/rating-cards` from the server on each page build, up to 100 codes, the answer, the `html` block, the closing tag, `theme` and `size`. A value works for one hour, so do not cache the page longer. The answer looks the same for a player who never connected, so the platform's own record of who connected decides whether to show a card. "Rating not available" and its causes. The Content Security Policy hosts. A phone app reads ratings through its server instead. Off in production, once.
8. Register the website: `PUT /api/v1/me/partner-applications/{client_id}/card-origins`, the whole list each time, exact origins, two-factor authentication. Then the two 403s: `mfa_required`, and `agreements_required`, whose way out is `GET /api/v1/accounts/me/agreements`, show each pending one to the person, then `POST /api/v1/accounts/me/agreements` with `accepted_terms` and `accepted_privacy`. The person decides: code never accepts for them. An account can get both, in either order: `config/auth.py` checks a needed second factor before the agreements, and the operation checks for two-factor authentication after them. So the skill gives no order. Sign-in is documented at `https://api.openpb.org/_allauth/openapi.json`, and the session token goes in `X-Session-Token`.
9. Sandbox: the sections of the sandbox guide to follow, base URL, `sandbox-player-1` starts connected, `http://localhost:8081` is the only registered website, the script's sandbox address, a second player shows "Rating not available", and peaks are empty for the seeded players.
10. Where to read more, with the linking skill by its https URL on GitHub.

### `skills/open-linking-and-webhooks/`

`SKILL.md`, `references/webhooks.md` (item 7 below, with the four events), and `references/error-codes.md`. With item 7 inside it, `SKILL.md` was 281 lines, over criterion 3. Same version and form. Contents, in order:

1. The status notice, and the same sentence after it (webhooks carry ratings).
2. Rules: verifier, tokens, and client secret stay on the server. A new verifier and state for each sign-in, tied to the player's session. Check `state` and `iss` before the exchange. Never match players by name or email. Never put your player ID in the authorize request. Store the new refresh token before using the new access token, never send an old one, and refresh one player from one place at a time. Check a webhook's signature over the raw bytes, before reading it. The label and the reliability next to any rating shown, an old one from a webhook included.
3. What it takes: redirect URIs registered exactly, https, with no way to change them later. Production approval, and the separate Log in with OPEN approval. `webhooks:manage` is in `read_only` and `submitter`. Account steps are for a person, with a link to the integration guide's step 9.
4. Link a player: PKCE pair and state, the authorize request (production host, a browser redirect, never a server request), what comes back, the errors (`access_denied`, and the ones OPEN shows on its own page), the exchange within 60 seconds with its answer, `GET /api/v1/me`, `PUT /api/v1/me/platform-link` with 201, 200, and 409 `platform_link_taken`. A new sign-in stays separate from the player's record until the PUT succeeds, so a player who signs in as someone else, or an answer that never comes, changes no record and leaves no live token behind. The account linking guide and the quick start say the same. `eligibility:read` in one line.
5. Keep the tokens: refresh, rotation, reuse ends the sign-in, what to do after `invalid_grant` when another worker may have refreshed, 30 days, scopes never grow. After a network error during a refresh, look at the stored token first.
6. Unlink: on the platform's side, revoke the refresh token, stop asking for the player's cards and take them off the pages, and tell the player that removing the app in OPEN ends the consent, the link, and the card. On OPEN's side, a 401 that a refresh cannot fix means the player removed the app. Say plainly that revoking does not remove the link or the consent.
7. Webhooks: the client token with `webhooks:manage`, register, the answer (the secret is shown once), one `rating.updated` delivery and its answer, how to check the signature in numbered steps (headers, key, signed text, constant-time compare with each signature, then the timestamp within five minutes, then the ID), what to answer (2xx within 5 seconds, 500 and not 401 when the secret may be wrong), duplicates, order, `rating` null, the four events and what each needs, unknown fields ignored, a hint and not the only source, rotation with two signatures, an endpoint OPEN turned off.
8. Sandbox: the OPEN app at `http://localhost:5173` for sign-in, the redirect URI `https://localhost:8443/callback`, `iss` is `http://localhost:5173` there, the player's email and password from setup, `http://host.docker.internal:<port>` for a receiver and where it must listen, and `POST /api/v1/partner/webhooks/{code}/test`, in the sandbox only.
9. Where to read more, with the ratings skill by its https URL on GitHub.

Rating cards are named in this skill only for unlinking and `ratings:read`. Say there once that they are off in production only if a reader needs it. If not, leave it out.

Sources for both: `pages/guides/account-linking.md`, `quick-start.md`, `integration.md`, `sandbox.md`, `pages/error-codes.md`, the verified document, and the backend's `docs/partners/rating-card.md` and `docs/partners/webhooks.md` at 7e9f316fa469da9cfcbeab3807623c8663e985e9. That webhook page says the event version is "now 1", but `apps/webhooks/payloads.py` and its own examples say 2. Use 2, and tell the reader to ignore unknown fields, and to store but not apply an event with another version: `payloads.py` gives a removed, renamed, or redefined field a new version.

### `tests/test_skill.py`, `tests/test_skill_flows.py`, `tests/test_pages.py`

The tests of the new blocks are in their own file, since `tests/test_skill.py` is already long. Every test there stays as it is, apart from the ones that now run over every skill.

- Parametrize over `skills/*`: the offline checks, the release line, every block checked, and the links to real pages and headings. Allow links under `/api/`, which the build writes.
- New tests for each rule above, one good made-up skill for each flow and one broken value for each problem, in the style of `test_a_request_or_answer_that_disagrees_fails`.
- The match submission skill still needs its field mapping.
- `NOTICE_COPIES` gains both `SKILL.md` files.
- A test over every skill: a line that says cards are off, or not on, uses the words `until OPEN turns rating cards on`. Keep it only if it stays simple.

### Pages and repository documents

- `pages/guides/agent-skill.md`: title "Agent skills". A table of the three skills, what each does, and when to choose it. Each skill's rules stay short. The install command copies the folder or folders wanted. The file name and URL stay.
- `mkdocs.yml`: the navigation label, "Agent skills".
- `pages/index.md`, `pages/guides/integration.md`: the lines that say the skill is for match submission. `pages/guides/quick-start.md` and `account-linking.md`: one "Where to go next" line each, if it fits.
- `pages/guides/integration.md`, step 9, folded in: link `https://api.openpb.org/_allauth/openapi.json` instead of the page that is empty without JavaScript, and say in one or two sentences that 403 `agreements_required` ends with the two agreement operations.
- `README.md`: the skills line, and "agent skills" in the license line. `CONTRIBUTING.md`: "The agent skills" with the new block kinds and placeholders, and the license line.
- `CLAUDE.md`: only the `skills/` entry, the command's comment, and "the agent skill (`skills/`)" in the license line. The issue asks for the entry, and Brad approved the issue.
- `skills/open-match-submission/` changes in one clause only, as version 0.7.1: its `window_peak` sentence says not to use a peak for divisions yet, as the integration guide and the ratings skill do. Review found that the two skills disagreed. Its check gets no looser.
- `pages/guides/account-linking.md`, step 8: unlink under the refresh lock, and count a player as unlinked only after `invalid_grant`. Observed in the sandbox: revoking an already rotated refresh token answers 200, and the newest tokens keep working.

## Order of work

1. The checks, test first, with made-up skills.
2. The ratings skill, then the linking skill, each run through `collection_check skill`.
3. The pages and repository documents.
4. The full gate, then the live drive.
5. The coordinator runs the two fresh assistant tests. What they get wrong because of the skill is fixed, and a skill whose instructions changed is tested again.

## Risks

- **A wrong sentence in the linking skill makes unsafe code.** The riskiest part. The check covers the requests, PKCE, and the signature. The prose is checked in review against the sources above, and by the live drive.
- **The check gets looser for the current skill.** Every existing test stays, unedited in what it asserts. Each new block kind has a closed set of forms.
- **A signature example that does not survive copying.** The body is one line in the block, and the check signs what the block shows.
- **Two skills that repeat the match skill.** Each repeats only what it needs to stand alone: the token, the error rules, and the sandbox start.
- **Size.** The pages have about 17 KB left in `llms-full.txt`. The skill files are not in it.

Not here: the match submission skill's text (except one clause, as 0.7.1), a skill for the CSV path, a sample program for each skill (the quick start has a receiver to copy), and rating history.

## Proof

| Criterion | Proof |
| --- | --- |
| 1, 2, 10 | The live drive, and the fresh assistant runs |
| 3 | Line counts, review |
| 4, 5 | The notice, "provisional", and label tests in `tests/test_pages.py`, a search for the card words, review |
| 6 | `tests/test_skill.py`, `collection_check skill` |
| 7, 9 | `tests/test_build.py`, `wc -c site/llms-full.txt` |
| 8 | The account code check, and a sandbox call to both agreement operations |

Live drive, in a fresh v0.3.0 sandbox: send every request both skills show, with real values in place of the made-up ones, and compare each answer's status and keys with the skill's. Open the card in a browser on `http://localhost:8081`, for a connected and an unconnected player. Run Log in with OPEN through the OPEN app, then refresh, reuse an old refresh token, revoke, and remove the app. Receive a test event, check its signature with code written only from the skill's steps, then rotate the secret and check an event with two signatures. Check the skill's PKCE pair and signature example with that same code.

Measured on `main` at 7e061d6 with a made-up second skill (`skill_problems` offline, then `check_requests` with the verified document):

| The skill shows | Result on `main` |
| --- | --- |
| no field mapping | `references/field-mapping.md is missing` |
| a `refresh_token` grant | refused: `uses grant_type client_credentials` |
| `GET /oauth/authorize/` | refused: `no operation GET /oauth/authorize/` |
| `Bearer <player access token>` | refused: `needs the partner token` |
| a webhook delivery | refused: `not webhook-id`, `no operation POST` |
| an `html` block | refused: `every code block is an http block` |
| 403 `agreements_required` | refused: `not on the error codes page there` |

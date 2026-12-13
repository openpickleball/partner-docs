# Plan: Add scopes, limits, versioning, approval, and security pages (issue #13)

Risk tier: Medium. It only adds (seven pages and a check), but it touches more than a few files, and whether a page is true, clear, and safe to publish is not something a unit test can fully show. It handles no credentials and changes no authentication code, so High is not forced.

Domain skills:

- superpowers:test-driven-development, for the check: invoke.
- humanizer, for the pages' text: invoke.
- django, django-ninja-api, django-allauth, python-fastapi, claude-api, React, Expo, Brevo: not applicable because the change is Markdown and a small Python check. The backend is only read.
- frontend-design, impeccable, dataviz: not applicable because no style, layout, or chart changes.

## Acceptance criteria

1. Seven pages exist, are in the navigation, on the home page, and in `/llms.txt`, whatever `guides.publish` says: `/scopes/`, `/limits/`, `/versioning/`, `/getting-approved/`, `/security/`, `/submitted-matches/`, and `/support/`.
2. Facts that live in backend code are checked against it or link to it. CI fails when the scopes page's operations, scopes, or returned fields differ from the verified OpenAPI document of the release in `collection.toml`, when a number in the limits page's tables or intro differs from that document or from `config/settings.py` at that release's commit, or when a page links a backend file, or names a release in a link to the API reference or in a command, at another tag than the pinned release. Three numbers on the limits page are checked by review only, because the document does not hold them as values: the body size, the request line, and the `external_id` filter. Error codes link to the error codes page.
3. No secret, internal host, real player, competing rating system, or defense threshold is on any page. The submitted matches page says each defense exists and what it protects against, and gives no number, weight, signal, or time window for it.
4. Every statement is true of backend release v0.1.3. Nothing describes unreleased `main`.
5. What is not built yet is said plainly: no hosted sandbox, no registration screen, no consent page, no webhooks, no network stats (openpickleball/backend#580).

### Where the issue's text is out of date

The issue says to state that players under 18 are never shared. Release v0.1.3 changed that (backend ADR 0123): players aged 13 to 17 are shared like adults. The scopes page follows the release. Never shared: a player whose birth data was removed, a player whose account is inactive or deleted, and a player whose stored birth data would make them under 13.

Backend `main` already adds an `eligibility:read` scope that shares a linked player's age and gender division (ADR 0132). It is unreleased, so no page mentions it. The check will fail when `collection.toml` moves to the release that has it, which makes a person update the page.

## Files that change

- `pages/scopes.md`, `pages/limits.md`, `pages/versioning.md`, `pages/getting-approved.md`, `pages/security.md`, `pages/submitted-matches.md`, `pages/support.md`: the pages.
- `mkdocs.yml`: a section "Working with OPEN" between "Error codes" and "Guides", with the seven pages in the issue's order.
- `pages/index.md`: a "Working with OPEN" list, and a link to the support page under "Help and security".
- `collection_check/partner_pages.py`: the check. `collection_check/__main__.py`: the `pages` command. `collection_check/config.py`: a `settings_url` property.
- `tests/test_partner_pages.py`, `tests/test_build.py`.
- `.github/workflows/collection.yml`: a `pages` job, like `skill`.
- `CLAUDE.md`, `CONTRIBUTING.md`: the pages, the command, and what to reread when the release moves. `README.md` needs no change: its license list names only the Apache-2.0 pages.

The pages sit outside `pages/guides/` because they are the terms a partner decides on, so they must stay public if the guides are ever held. So each link to a guide is inside a guide block, and each page must read well without it. They explain the API and do not specify it, so they are CC BY 4.0 like the home page.

## Order of work

1. Tests first, red. Then `partner_pages.py`. Each function returns its problems as plain lines. A missing table, an empty table, or a row it cannot read is a problem, never a pass. Reuse `skill.table`, `skill.BACKTICKED`, and `openapi`.
   - `check_scopes(page, document)`:
     - The table whose first column is "Operation" has columns Operation, Scope, What it does, Returns. Its rows equal the document's operations that accept `PartnerAuth`, each with the scopes its `security` lists and the schema name its 200 and 201 answers use (`Nothing` for a 204). `GET /api/v1/partner/organizers` takes either of two scopes.
     - The table whose first column is "Object" has columns Object, Fields. Its rows equal every object schema reachable from those answers, and each Fields cell names exactly that schema's properties, in any order.
     - The table whose first column is "Scope" names every scope the operations use, plus `webhooks:manage`, which no operation uses yet.
   - `check_limits(page, document, settings)`:
     - The table whose first column is "Limit" has columns Limit, Default, Backend setting. Every row names a setting, so no number in the table goes unchecked, and must show the default of that setting in `config/settings.py`, read with `ast` from its literal (`_rate("NAME", 10_000)`, `_seconds("NAME", 3600, ...)`), never by importing or running the file. The settings that must be there: `API_PARTNER_THROTTLE_PER_MINUTE`, `API_PARTNER_THROTTLE_PER_DAY`, `OAUTH_TOKEN_THROTTLE_PER_MINUTE`, `OAUTH_TOKEN_THROTTLE_PER_DAY`, `OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS`, `OAUTH_REFRESH_TOKEN_EXPIRE_DAYS`, `PARTNER_CLIENT_SECRET_OVERLAP_HOURS`, `PARTNER_APPLICATIONS_PER_ACCOUNT`.
     - The intro says the requests a minute and a day, equal to their two settings.
     - The table whose first column is "Request" holds the bulk size, the rating lookup size, and the page sizes. They equal `maxItems` of `PartnerBulkSubmissionIn.matches`, `maxItems` of `player` and `platform_player_id` in `PartnerRatingsLookupIn`, and the `limit` parameter's default and maximum on both paged operations.
   - `check_links(page, tag)`: every link to `github.com/openpickleball/backend/blob/`, every `[vX.Y.Z](api/index.md)` link text, and every `refs/tags/` in a command uses the pinned tag.
2. The pages, in the order below. Plain, short sentences. Lead with what a partner must know. Link the submission format, error codes, and API reference for detail, and do not copy their rules.
3. The navigation, the home page, the CI job, and the docs.

### What each page says

**Scopes and data shared.** The five scopes in plain words. The two Scope Sets (`read_only`: `ratings:read` and `webhooks:manage`; `submitter`: every scope). A player's Log in with OPEN token holds only `profile:read` and `ratings:read`. The operations table and the fields table. Then: what OPEN never shares (birth year and month, city or region, gender division, picture, name, email), who is never shared and why, that players aged 13 to 17 are shared like adults and why (a rating is an assessment of skill, and one standard must work the same for every player; their stricter privacy settings inside OPEN stay), and that "not found" never says why. Only singles and doubles ratings are returned, because a category stat would reveal a player's gender division.

**Limits.** Two budgets: each application's, shared by its tokens, players' tokens included, and the `/oauth/` endpoints' per client IP. A bulk request or check counts once. The windows are fixed: each minute and each day, in UTC. Body size 2.5 MiB (Django's default, which the backend does not change), up to 100 matches in a bulk request, up to 100 values in a rating lookup, 100 external IDs in a filter, a request line of 8190 bytes (414 past it), pages of 20 by default and 100 at most. What a 429 and a 413 look like, as JSON, with `Retry-After` in seconds. Timeouts: OPEN publishes no server time limit, so set your own client timeout and send the same request again with the same `external_id`. The numbers are defaults and OPEN may change them, so read `Retry-After`. Do not publish limits on first-party operations.

**Versioning and changelog.** What the promise covers, when it binds (from the first Partner Application approved for production; before that a breaking change needs only a changelog entry), what is breaking and what is not, what your code must tolerate, six months' notice, twelve months for `/api/v1/` after an `/api/v2/`, the security exception, and how partners hear (the `Deprecation` and `Sunset` headers, `deprecated: true`, the changelog, an email to the owner and the security contact). Say no operation is deprecated today. Each release's `changelog.md`, from v0.1.3 on, is on the backend's releases page, with the command that verifies it. Use the release tag to compare versions, because `info.version` does not move. Link ADR 0121.

**Getting approved.** The path from the sandbox to production in short steps, with the detail in the integration guide (guide block). What you need before you ask. What reviewers check. Who approves: one moderator, or two different ones for a platform. Separate approvals: Log in with OPEN, and submitting matches with no Event. How long: OPEN promises no time, because reviewers are volunteers. What happens after: approval by email. A rejection records a reason, but at v0.1.3 OPEN sends no email about it and the API does not show it: the request closes, and you may ask again. The page says so. Asking for a wider Scope Set goes back to review. Suspension can be undone, revocation is permanent, and both end every token at once. There is no hosted sandbox: production credentials never work there, and sandbox credentials never work in production.

**Security and data handling.** What OPEN does: https only with HSTS; names, birth year and month, gender division, and two-factor secrets encrypted field by field; client secrets stored only as hashes; an audit log whose entries the database refuses to change or delete; signed release files; one-hour tokens and rotating refresh tokens; PKCE with S256 only; exact redirect URIs. How to report a vulnerability: the security policy, `security@openpb.org`, and `https://api.openpb.org/.well-known/security.txt`. How OPEN tells partners about an incident: it aims for 72 hours after confirming it. What a partner must do: secret on the server only, PKCE and state, exact https redirect URIs, rotate secrets, end a leaked one at once, store refresh tokens safely, ask for only the scopes it needs, stop using a player's tokens when they unlink, report a problem, and keep a working security contact.

**How OPEN treats submitted matches.** Statuses, who confirms, the trial period for a new Organizer (that it exists, not how it ends), duplicates (an exact one is refused, a near one is recorded and both matches are held; moderators do not settle single duplicates or disputes at v0.1.3, ADR 0034), disputes, corrections and voids (append-only: nothing is edited or deleted), ratings replayed after a change, and demonstration ratings. Defenses: duplicate detection, score confirmation, organizer verification, review of unusual submissions, moderators who may void. Each with what it protects against, and one sentence on why the details are not published.

**Support and status.** A table: ask a question (GitHub Discussions), report a bug in the API (backend issues) or on this site (partner-docs issues), a security problem (privately), service status (`status.openpb.org`). Include the `X-Request-ID` response header in a report. Never post a secret, a token, or a real player's data. Replies may take a few days, because volunteers answer. `GET /api/v1/status/ratings` shows the engine version, and network stats are planned (openpickleball/backend#580).

## Risks

- **A page says something false.** The riskiest step. The check covers names and numbers, not sentences. Review reads each claim against the code at v0.1.3, and `CONTRIBUTING.md` says which backend files to reread when the release moves.
- **A page reveals a defense.** The backend's ADRs hold thresholds next to the facts these pages use (trial length, flag counts, hold days). Copy none of them.
- **Promising too much.** The versioning policy binds only once a partner is in production, and no approval time is promised.
- **Two copies of one fact.** The integration guide has a scopes table and the throttling numbers. They stay, because a reader of the guide needs them there. The new pages are the full reference. The limits check does not read the guide.
- **Held guides.** A link outside a guide block breaks the held build, which `tests/test_build.py` runs.

Not done here: rendering each release's `changelog.md` on this site (ADR 0121 names it as its own follow-up), and a check of the prose.

## Proof

- Criterion 1: build tests with the guides held and published find each page, its URL in `llms.txt`, and its link on the home page.
- Criterion 2: unit tests for each way the check fails: a missing, extra, or renamed operation, a wrong scope, a wrong answer schema, a missing and an extra field, a missing object, an unknown scope, a wrong number, a missing setting, a setting the file does not define, a wrong bulk or page size, a link at another tag, and a missing table. One test runs the link check on the real pages offline. `uv run python -m collection_check pages` runs everything on the real pages.
- Criteria 3 to 5: read by review, against the backend at v0.1.3.
- Gate: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, and `uv run python -m collection_check` with `openapi`, `skill`, `csv`, and `pages`.
- Live drive: serve `site/`, open each page from the navigation and the home page, and read the wide tables at desktop and phone width.

Measured on the default branch:

- Baseline `uv run pytest`: 246 passed. `uv run python -m builder`: "No issues found".
- The v0.1.3 document has 14 operations that accept `PartnerAuth`, each with its scopes in `security`.
- `PartnerBulkSubmissionIn.matches` has `maxItems` 100. `limit` has default 20 and maximum 100 on both paged operations.
- Seven of the eight settings are one line of the form `NAME = _helper("NAME", number)`. `OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS` spans three lines, hence `ast`.
- `config/settings.py` at v0.1.3 does not set `DATA_UPLOAD_MAX_MEMORY_SIZE`.
- v0.1.2 has no `changelog.md` asset. v0.1.3 has one.

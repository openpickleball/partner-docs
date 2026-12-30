# Contributing to the partner docs site

This guide adds to the [organization contributing guide](https://github.com/openpickleball/.github/blob/main/CONTRIBUTING.md). Read both. If you use AI tools, follow its [AI-assisted contributions](https://github.com/openpickleball/.github/blob/main/CONTRIBUTING.md#ai-assisted-contributions) section, which also explains `CLAUDE.md`.

## Build and check

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs Python 3.13 and the pinned packages, [Zensical](https://zensical.org) among them. Run the same checks CI runs, in the same order:

```bash
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run python -m builder
```

The last command builds the site into `site/`. The host runs the same command with `--locked`: `uv run --locked python -m builder`. Preview the result with `python -m http.server -d site`.

## How the build works

`python -m builder` (the `builder/` package):

1. Reads `site.toml`.
2. Copies the pages in `pages/` to `build/docs/`. The guides are published. If `guides.publish` is set to false, it leaves out `pages/guides/` and the text in every guide block (see [Integration guides](#integration-guides)).
3. Writes the API reference into `build/docs/api/`. With no release in `api.releases`, that is one page that says no API release is published yet. Otherwise, for each release, it downloads `openapi.json` and `openapi.sigstore.json` from the backend's GitHub release, checks them with [cosign](https://github.com/sigstore/cosign) against the backend's release workflow at that tag, and renders one page from the document. It also publishes both files next to the page. A failed check fails the build.
4. Writes `build.mkdocs.yml` from `mkdocs.yml`, with one entry per release and without the guides when the switch holds them, and fails when a page and the navigation disagree.
5. Runs `zensical build --strict` into `site/`, which fails on a link to a missing page or anchor.
6. Puts `<!--email_off-->` and `<!--/email_off-->` around each email address in the built pages, or around the whole link that holds it. Without them, the host's Cloudflare edge hides the address from a reader with no JavaScript. The build finds the addresses itself: a new address needs no markup.
7. Writes `site/llms.txt` and `site/llms-full.txt`. Both open with the status notice from `overrides/main.html`. A held page is never in them.
    - `llms.txt` is an index. It links each page in navigation order, each release's reference and `openapi.json`, each skill in `skills/`, and the tools in `TOOLS` in `builder/pages.py`. A new skill is listed with no edit, by the `name` and `description` in its `SKILL.md`.
    - `llms-full.txt` holds the full text of each page, except the per-release reference pages. Instead of those, it has one section with the operations a partner uses in the latest release, and the schemas they use. Those are the operations that accept a partner token, and those under the tags in `SETUP_TAGS` in `builder/openapi_markdown.py`. The build fails when the latest release has no operation for one of these rules. A test fails when the file is over 500,000 bytes.

## Writing pages

- Pages live in `pages/`. Add each page to `nav` in `mkdocs.yml`. `pages/api/` is generated: never add a page there.
- Each page starts with front matter holding a one-sentence `description`, then a `# ` title. `/llms.txt` lists both.
- Plain, short sentences. No emojis and no em dashes. Prefer "player", "match", and "organizer" over generic words like "user".
- Load nothing from another host: no web fonts, CDN scripts, or remote images. The site must load while every OPEN service is down.
- Describe the pinned release: the backend release in `api.releases` and `collection.toml`. Never describe unreleased backend `main`. Check a rule against the code at that tag.
- Keep the status notice, word for word: "No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do." `overrides/main.html` holds it, and a test in `tests/test_pages.py` compares every copy with it. When a new page repeats the notice, add the page to the list in that test.
- A page that explains the pilot links [The pilot](https://partner.openpb.org/#the-pilot) on Home, which has the full explanation. Say together that matches carry over and that ratings can change. Say "confirmed" matches, because no other match counts. Name the pilot's month on Home only.
- Do not tell partners to show players the word "provisional". The label "Pilot rating" and the reliability level already say it. Keep the API's `provisional` and `established` fields where a page describes an answer.

## Drawings

A drawing is one hand-written SVG file in `pages/images/`, or in `pages/guides/images/` when a guide shows it, so that it is held with the guides. `tests/test_drawings.py` checks most of these rules.

- Show it with Markdown image syntax, with alt text and with a `width` and `height` in the ratio of its `viewBox`. The words beside it carry the same meaning.
- Each box and arrow says what its page says. When the page's text changes, change the drawing in the same pull request.
- One file serves light and dark mode, through `prefers-color-scheme` in its `<style>`. It follows the site's own switch in the browsers we measured (Chrome and Firefox). It paints its own background, so it stays readable in a browser that follows the system setting instead.
- The `viewBox` is 360 units wide, so one unit is about one pixel on a phone. No text is below 13 units. System fonts differ in width, so leave at least 10 percent of a box's inner width free.
- Copy the `<style>` and `<defs>` from another drawing, so that all of them look alike. Color never carries a meaning alone.
- It loads nothing: no script, font, link, or image.
- Name no month, no release version, and no switch that will change, such as rating cards being off.
- Look at it at 390 and 1280 pixels wide, in both modes, before you open a pull request.

## Integration guides

The guides live in `pages/guides/` and are listed under "Guides" in `mkdocs.yml`. They are published, with the owner's sign-off. `guides.publish` in `site.toml` is the one switch. Setting it to `false` holds every guide again: out of the site, its navigation, `/llms.txt`, and `/llms-full.txt`. Changing it either way is a reviewed pull request with the owner's sign-off.

A page outside `pages/guides/` links a guide only inside a guide block, or the link breaks the build when the guides are held. Put each marker alone on its line:

```markdown
<!-- guides:start -->
Read the [integration guide](guides/integration.md).
<!-- guides:end -->
```

The build always removes the markers. When the guides are held, it removes the text between them too. A page can have more than one block. A start with no end, an end with no start, or a block inside a block fails the build. So does a comment that mentions "guide" and is not an exact marker alone on its line. The check reads one line at a time, and does not catch a comment that misspells "guide" itself.

## The Start here page

`pages/start-here.md` is for readers with no coding background. Explain each term the first time, or leave it out. Keep its headings: other pages link them. It repeats facts from other pages and from the pilot notice in short form, so when a fact changes, check this page too. A short form must keep the condition that applies to a newcomer, or link the full rule instead of repeating it. Link a guide from it only inside a guide block.

## The glossary

`pages/glossary.md` says what the site's words mean, in plain sentences and in alphabetical order. Each term is a heading, and other pages link to it, so keep the headings. Keep an entry short and link the page that has the full rule. When a page for non-technical readers uses a new term, explain it there or link its entry on first use. Say "new organizer review period" or "new application review period" at first use on those pages, then "review period", so that nobody takes it for the moderators' review. Name "trial period" once (the API's term; the OPEN app says "trial"): `pages/submission-format.md` and `pages/error-codes.md` follow the backend's words. Do not link a guide from the glossary, except inside a guide block.

## The submission format

`pages/submission-format.md` is an API specification, not a guide. It lives outside `pages/guides/`, and the build publishes it whatever `guides.publish` says. It must not link to a page under `guides/`: the page must stand on its own when the guides are held.

The page is adapted from the backend's `docs/partners/match-payload.md` and `docs/csv-format.md`. Those stay the working copies, next to the code. When the site moves to a backend release that changes one of them, bring the change here in a pull request.

## The match results CSV

`pages/match-results-csv.md` explains the results CSV for organizers. Like the submission format, it is published outside the guide gate and must not link to a page under `guides/`. `pages/match-results-template.csv` is the backend's `docs/csv-results-template.csv`, byte for byte: never edit it by hand. Check both with:

```bash
uv run python -m collection_check csv
```

It downloads the backend's template and `docs/csv-format.md` at the commit in `collection.toml`. It fails when:

- the template differs from the backend's,
- the page's column table differs from the template's header, or a line of the page's `csv` example is not in the template,
- the codes in the page's "What went wrong" table differ from the backend's "Common errors" table plus the codes that table omits (`CODES_BACKEND_TABLE_OMITS` in `collection_check/results_csv.py`),
- `docs/csv-format.md` is not the version in `csv_format_sha256`, the one the page was last reviewed against.

The page's other text is not checked. That includes the OPEN app's screens and labels it describes: when a screen the page describes changes, follow the changed steps in the app, run locally against the sandbox, and update the page. If you can only read a step in the app's source, say so in the pull request. Read the app at the commit that is live, which can be newer than its latest `v*` tag, because a backend release deploys the app too.

When the `csv_format_sha256` check fails, read the changes in the backend's file, update the page (and "CSV columns" in the submission format), and only then change `csv_format_sha256`. CI runs the check in `.github/workflows/collection.yml`. The offline parts also run in `uv run pytest`.

## The error codes

`pages/error-codes.md` is an API specification, published outside the guide gate like the submission format, and must not link to a page under `guides/`.

It is copied from the backend's `docs/partners/error-codes.md`, which the backend generates from its code (`manage.py export_error_codes`, with a CI check that fails when the file is stale). Only the front matter and the license note at the top are this site's own. Everything below the note is the backend file's text, without its "generated" comment. When the site moves to a backend release that changes the file, copy that release's text here in a pull request, and edit nothing below the note by hand.

## The pages about working with OPEN

`pages/scopes.md`, `pages/limits.md`, `pages/versioning.md`, `pages/getting-approved.md`, `pages/security.md`, `pages/submitted-matches.md`, and `pages/support.md` are listed under "Working with OPEN" in `mkdocs.yml`. They are the terms a partner decides on, so they are published outside the guide gate. Link a guide from them only inside a guide block, and make sure the page reads well without it. They explain the API and do not specify it, so they are CC BY 4.0. Check them with:

```bash
uv run python -m collection_check pages
```

It downloads and verifies the release's OpenAPI document like the collection check, and downloads the backend's `config/settings.py` at the commit in `collection.toml`, which it reads and never runs. It fails when:

- the scopes page's "Operation" table differs from the operations that accept a partner token, their scopes, or the objects they return,
- its "Object" table differs from the objects and fields those operations return, or its "Scope" table differs from the scopes they use,
- a default in the limits page's "Limit" table differs from the backend setting the row names, or one of the settings in `SETTINGS` in `collection_check/partner_pages.py` is missing,
- the requests a minute and a day in the limits page's intro differ from their settings,
- a size in its "Request" table differs from the document,
- any of the seven pages links a backend file, names a release in the text of a link to the API reference, or names a tag in a command, at another tag than the one in `collection.toml`.

CI runs the check in `.github/workflows/collection.yml`. The offline parts also run in `uv run pytest`.

The sentences on these pages and in the glossary are not checked. Some numbers on the limits page are in sentences and are checked by review only, such as the body size (2.5 MiB), the request line (8190 bytes), and the number of IDs in the `external_id` filter (100). When `collection.toml` moves to a new release, read what changed in these backend files since the last one, and update the pages in the same pull request:

| Page | Backend files to reread |
| --- | --- |
| Scopes | `apps/partners/scopes.py`, `apps/players/sharing.py`, `docs/adr/0123-players-aged-13-to-17-in-partner-sharing.md`, and `docs/partners/rating-card.md` |
| Limits | `config/settings.py`, `config/throttling.py`, `config/body_limits.py`, `config/api_errors.py`, `gunicorn.conf.py`, `apps/matches/partner_reads.py`, and `docs/partners/rating-card.md` |
| Versioning | `docs/adr/0121-partner-api-versioning-and-deprecation.md`, and the release's `changelog.md` |
| Getting approved | `apps/partners/registration.py`, `apps/partners/approval.py`, and `docs/adr/0064-organizer-and-application-vetting.md` |
| Security | `config/settings.py`, and the organization's `SECURITY.md` and `docs/security/incident-response.md` |
| Submitted matches | `docs/partners/match-payload.md`, `apps/matches/`, and `docs/adr/0034-lowest-level-resolution.md` |
| Glossary | `apps/public_ids/codes.py` and `apps/matches/notices.py` |
| Support | the organization's `SUPPORT.md`, and the operations under `/api/v1/status/` |

An ADR can be amended later or differ from the code. The code at the tag wins. Some of these files hold thresholds that protect ratings, such as how long a trial period lasts or what marks a submission as unusual. Never copy one to a page.

No check compares the guides' sentences or sample answers with the backend. The table above does not cover what a page says about a subject outside its row, such as the rating card. When a release changes a partner operation in `openapi.json` (its request, its answer, or its description), or a backend document that a page links or describes, search `pages/`, `skills/`, `collection/`, and `examples/` for the subject, and update every place in the same pull request. Run a guide's changed steps against a sandbox of that release.

## Publishing an API release

Each backend release carries `openapi.json` and its attestation bundle, `openapi.sigstore.json` (the backend's ADR 0120). A release from before ADR 0120 has no bundle and cannot be listed. To publish a release's reference, add its tag to `api.releases` in `site.toml`, such as `releases = ["v0.2.0"]`, in a pull request. CI builds it, which downloads and checks the document. The highest version is shown as the latest.

The build pins cosign by version and sha256 in `site.toml`. To update it, take every checksum from the new release's `cosign_checksums.txt` in the same change. The build keeps the binary in `.cosign/`, so it downloads it once for each checkout, and checks its sha256 on every use.

## The request collection

`collection/` is a Bruno collection of the partner API requests, in the integration guide's order, for the local sandbox. Its `README.md` says how to run it. `collection.toml` names the backend release it is checked against: its tag and commit, the sandbox image by digest, the sha256 of the release's `sandbox/compose.yaml`, and the sha256 of its `docs/csv-format.md` (see [The match results CSV](#the-match-results-csv)). When `site.toml` lists API releases, that tag must be the latest one, and a test fails otherwise. To move to a new release, update every value in `collection.toml` together, run `uv run python -m collection_check csv` and `uv run python -m collection_check pages`, and run both checks:

```bash
uv run python -m collection_check openapi
npm ci --ignore-scripts
uv run python -m collection_check sandbox
```

The first checks every request against the release's OpenAPI document, verified with cosign like the build and also tied to the pinned commit. The second needs Docker: it starts a fresh sandbox from the release's public image, runs every request twice with the Bruno CLI pinned in `package-lock.json`, and removes the sandbox. CI runs both in `.github/workflows/collection.yml`. The environment file holds placeholders only: never commit a sandbox value printed by setup, and never a real credential.

The `overrides` in `package.json` move some of the Bruno CLI's own dependencies to versions without known security problems. Review them whenever you update `@usebruno/cli`: an override also holds a package back, so remove each one that Bruno no longer needs. Four packages have open alerts but are not overridden. Bruno bundles its own copy of `@faker-js/faker`, which an override cannot change. The fixed versions of `domutils`, `css-what`, and `minimatch` break the packages that use them: Bruno's script loader cannot read the fixed `domutils` and `css-what`, and with the fixed `minimatch`, `glob` finds no files and reports no error.

## The example league integration

`examples/league-python/` is a small Python program for a made-up league that submits matches to the sandbox and reads ratings, in the integration guide's order. Its `README.md` says how to run it. It is its own uv project, with its own `pyproject.toml` and `uv.lock`, and every dependency pinned exactly. It names only the sandbox seed's made-up players and `not-linked-player`, and reads credentials from the environment only. Check it from its folder:

```bash
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest
```

The tests need no network: they run against a fake OPEN. From the repository root, with Docker, `uv run python -m collection_check example` runs the program twice against a fresh sandbox of the release in `collection.toml`, with `API_PARTNER_THROTTLE_PER_MINUTE=4` and `OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS=60`. It checks that the failed match is kept with its reasons and skipped on the second run, that a 429 was waited for, that every rating prints with its reliability, and that neither run prints the word "provisional", then runs the sandbox's `sandbox_check` and removes the sandbox. CI runs both in `.github/workflows/example.yml`. Moving `collection.toml` to a new release checks the example against it too.

## The agent skills

`skills/` holds agent skills in the [Agent Skills](https://agentskills.io/specification) format: `SKILL.md`, with front matter, and the reference files it links. Each teaches an AI coding assistant one job:

- `open-match-submission`: the integration guide's path and rules for match submission, with the example league integration as its reference implementation.
- `open-ratings-and-cards`: reading ratings, showing them, and the rating card.
- `open-linking-and-webhooks`: Log in with OPEN, and receiving webhooks.

Each must work without the others. The guide `pages/guides/agent-skill.md` says how to install them.

The skills must not drift from the API:

- A skill holds Markdown files only, and SKILL.md links each one. Every skill has `references/error-codes.md`. One that sends matches also has `references/field-mapping.md`.
- Every code block is at the top level (not indented or quoted), and is one of these, so the check reads it:
    - An `http` block with a request (`POST /api/v1/... HTTP/1.1`, headers, a blank line, and a JSON body), or the answer to the request before it (`HTTP/1.1 200 OK`, and a body when shown).
    - An `http` block with a request that is not in the OpenAPI document: a token request (client credentials exactly once, a code exchange and a refresh at most once), a revoke request, the browser's authorize request and its way back, or a signed webhook delivery. `collection_check/skill_flows.py` has the one form of each. The last three name their `Host`, since they do not go to the API.
    - An `html` block with the rating card's script line and its tags, and nothing else.
- `metadata.api-release` is the tag in `collection.toml`, and the text says `Version <version>, checked against OPEN API release <tag>.`
- In the text, name an operation only as `` `METHOD /api/v1/...` `` and the token endpoint by its path, `/oauth/token/`. Name an error code as ``409 `duplicate_match` `` (a 4xx or 5xx status), ``field code `unmapped_player` ``, ``with code `forbidden` `` (or ``as code``), or ``fails as `duplicate_match` `` (or ``fails with``). The check reads these forms only: a code in other wording is not checked. Two codes that only signed-in account operations answer are allowed, as ``403 `mfa_required` `` and ``403 `agreements_required` ``. No HTML, no command lines, and no JSON outside a code block.
- Credentials are placeholders (`<access token>`, `<player access token>`, `<refresh token>`, `<code>`, `<state>`, `<card value>`, `<client_id>`, `<base64 of client_id:client_secret>`), and every OPEN Code and player is made up. Never write a whole `whsec_` secret, a made-up one included: secret scanners take it for a real one. The signed example uses the key in `EXAMPLE_KEY`, and the skill names it in words.
- Link a file outside the skill by its https URL: an installed skill is only its own folder.
- A line that says rating cards are off in production uses the words `until OPEN turns rating cards on`, so one search finds each line to change.

Check them with:

```bash
uv run python -m collection_check skill
```

It downloads and verifies the release's OpenAPI document like the collection check, then checks:

- each request to the API: a partner operation, its query, its body against the schema, the client's token or a player's, and scopes that token was asked for;
- each answer: a listed status, and its body against the response schema;
- each request that is not in the document, against its one form. The code challenge must fit the code verifier. A webhook delivery's signature must be right, and its event must have the fields of the example in the backend's `docs/partners/webhooks.md` at the release's commit;
- every `METHOD /api/v1/...` and `/api/v1/...` path the text names;
- the field mapping table against the match schema, and the error code table, and each code the text names in one of the forms above, against `pages/error-codes.md`.

The prose is not checked: the steps, their order, the rules, the notes in the tables, and every number in the text. Check them against the guides and the backend by hand, above all what the linking skill says about secrets, tokens, and signatures. The offline parts also run in `uv run pytest`. CI runs the check in `.github/workflows/collection.yml`. When a guide's steps or rules change, update the skills that teach them in the same pull request and raise `metadata.version`. When `collection.toml` moves to a new release, the check moves with it.

## Licenses

The repository has two license files, like the developer site:

- The site's text and its drawings (the `.svg` files in `pages/`) are licensed under CC BY 4.0, in `LICENSE`.
- Apache-2.0, in `LICENSE-APACHE`, covers the code (`builder/`, `collection_check/`, `tests/`, `overrides/`, `.github/`, `mkdocs.yml`, `site.toml`, `collection.toml`, `pyproject.toml`, and `package.json`), the request collection (`collection/`), the example league integration (`examples/`), the agent skills (`skills/`), the published OpenAPI reference (the pages and files the build writes to `api/`), the submission format page (`pages/submission-format.md`), the match results CSV page and template (`pages/match-results-csv.md` and `pages/match-results-template.csv`), and the error codes page (`pages/error-codes.md`), which are API specifications and are published outside the guide gate.

A new script or code file carries an `SPDX-License-Identifier: Apache-2.0` line. Files that cannot hold a comment, such as JSON and the collection's `.bru` files, are covered by the list above instead. A new page that specifies the API, rather than explaining it, says so on the page and is listed above.

## Hard rules

- No real player data, anywhere. Every example uses placeholder credentials and made-up OPEN Codes, such as `P-7K3M-QX9H`.
- Never name another rating system. Say "standard external rating system".
- Never publish an API document the build did not verify, or copy one from the backend's `main` branch by hand.

## Sign off your commits

Every commit needs a [DCO](https://developercertificate.org/) sign-off: `git commit -s`. A check rejects pull requests with unsigned commits.

## Deploys

DigitalOcean App Platform serves the site at [partner.openpb.org](https://partner.openpb.org). It is one of the static sites in the `open-sites` app, whose spec is `.do/sites.yaml` in the backend repository. App Platform builds `main` with `uv run --locked python -m builder` and serves `site/`, with `404.html` as the error page. The build needs no secret. It reaches github.com, and Sigstore through cosign, only when `api.releases` lists a release.

A merge to `main` does not deploy the site. A change goes live when someone deploys `open-sites`. Each deploy builds the head of `main` of every repository in the app, so if `main` here fails its build, the deploy fails for the other sites too. The backend README's [Sites app](https://github.com/openpickleball/backend/blob/main/README.md#sites-app) section says more about the app.

# CLAUDE.md

This file gives Claude Code guidance for working in this repository.

## What this repository is

The partner docs site for OPEN, the Open Pickleball Evaluation Network, served at partner.openpb.org by DigitalOcean App Platform as a static site. A merge does not deploy the site (see `CONTRIBUTING.md` "Deploys"). It is built with [Zensical](https://zensical.org), like the developer site, by the `builder/` package. `CONTRIBUTING.md` explains the build step by step.

- `pages/`: the site's pages. `pages/guides/` holds the integration guides, which are published. Setting `guides.publish` in `site.toml` to false holds them out of the build again. A page outside `pages/guides/` links a guide only inside a guide block (`CONTRIBUTING.md` "Integration guides"). `pages/submission-format.md`, `pages/match-results-csv.md`, and `pages/error-codes.md` are outside the guides: they are API specifications, published whatever `guides.publish` says. `pages/match-results-csv.md` explains the results CSV for organizers, and `pages/match-results-template.csv` is the backend's template, byte for byte: `collection_check csv` checks both. `pages/error-codes.md` is copied from the backend's generated `docs/partners/error-codes.md`; edit nothing below its license note by hand. The "Working with OPEN" pages (`pages/scopes.md`, `pages/limits.md`, `pages/versioning.md`, `pages/getting-approved.md`, `pages/security.md`, `pages/submitted-matches.md`, and `pages/support.md`) are outside the guides too, so they stay published, but they explain the API and do not specify it: they are CC BY 4.0. `collection_check pages` checks the tables on the scopes and limits pages, the two numbers in the limits page's intro, and every backend link and release tag. The rest is checked by review, the body size, request line, and `external_id` filter limits included, against the backend at the pinned tag.
- `site.toml`: the guides switch, the backend releases whose API reference the site publishes, and the cosign pin.
- `builder/`: stages the pages, fetches and verifies each release's OpenAPI document, renders the reference, runs Zensical, and writes `/llms.txt` and `/llms-full.txt`.
- `mkdocs.yml`: the base Zensical config. The build writes `build.mkdocs.yml` from it.
- `overrides/`: the status notice (`main.html`) and the 404 page.
- `collection/`: the partner API request collection (Bruno, plain `.bru` files), checked by `collection_check/` against the release in `collection.toml`. `package.json` and `package-lock.json` pin the Bruno CLI only, and `package.json` overrides some of its dependencies (`CONTRIBUTING.md` "The request collection"). Its environment holds placeholders only.
- `examples/league-python/`: an example league integration in Python (its own `pyproject.toml` and `uv.lock`), checked against the same release by `collection_check example`. It uses made-up sandbox players only, and reads credentials from the environment only.
- `skills/`: three agent skills (Agent Skills format), installed from the guide `pages/guides/agent-skill.md`: `open-match-submission`, `open-ratings-and-cards`, and `open-linking-and-webhooks`. Every code block in them is an `http` block, or an `html` block with the rating card's tag. `collection_check skill` checks each request and answer against the same release, the signed webhook example against the backend's webhook page, the field mapping against the match schema, and the error codes against `pages/error-codes.md`. The rest is prose, checked by review. Each `metadata.api-release` is the tag in `collection.toml`. When a guide's steps or rules change, update the skills that teach them and their `metadata.version` in the same pull request.

## Commands

```bash
uv sync --locked
uv run ruff check . && uv run ruff format --check .
uv run pytest
uv run python -m builder     # the site, in site/
uv run python -m collection_check openapi   # the collection against the release's verified OpenAPI document
npm ci --ignore-scripts && uv run python -m collection_check sandbox   # the collection against a fresh sandbox; needs Docker
uv run python -m collection_check example   # the example league integration, twice, against a fresh sandbox; needs Docker
uv run python -m collection_check skill     # the agent skills against the release's verified OpenAPI document, the error codes page, and the backend's webhook page
uv run python -m collection_check csv       # the match results CSV page and template against the backend's files at the release's commit
uv run python -m collection_check pages     # the scopes page, the limits page, and the backend links against the release's verified OpenAPI document and settings
cd examples/league-python && uv sync --locked && uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run pytest
```

## Hard rules

1. **No real player data, anywhere.** Placeholder credentials and made-up OPEN Codes only, such as `P-7K3M-QX9H`.
2. **Do not name competing rating systems.** Say "standard external rating system".
3. **Never publish an unverified API document.** The reference comes only from a backend release's `openapi.json`, checked with cosign against its attestation bundle, `openapi.sigstore.json`, signed by the backend's release workflow at that release's tag. Never copy the document from the backend's `main` branch.
4. **The guides are published, with the owner's sign-off.** Changing `guides.publish` either way is a reviewed pull request with the owner's sign-off.
5. **Keep the status notice.** No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. The text is in `overrides/main.html`, and a test compares every copy with it.
6. **Load nothing from another host.** The site must load while every OPEN service is down.
7. **Charter limits.** Nothing that conflicts with the [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md).

## Contribution conventions

- Every commit needs a DCO sign-off (`git commit -s`). Commit messages: imperative mood, subject under 72 characters, body explains why.
- One change per pull request, linked to an issue.
- GitHub Actions are pinned by commit SHA with the version in a comment. Every workflow sets top-level read-only `permissions:`. CI runs `uv sync --locked` and `npm ci --ignore-scripts`. Every tool is pinned to an exact version.
- License: the site's text is CC BY 4.0 (`LICENSE`). The code (`builder/`, `collection_check/`, `tests/`, `overrides/`, `.github/`, `mkdocs.yml`, `site.toml`, `collection.toml`, `pyproject.toml`, `package.json`), the request collection (`collection/`), the example league integration (`examples/`), the agent skills (`skills/`), the published OpenAPI reference, the submission format page (`pages/submission-format.md`), the match results CSV page and template (`pages/match-results-csv.md` and `pages/match-results-template.csv`), and the error codes page (`pages/error-codes.md`) are Apache-2.0 (`LICENSE-APACHE`). A new script carries an `SPDX-License-Identifier: Apache-2.0` line. `CONTRIBUTING.md` "Licenses" has the full list.
- The `build` job in `build.yml`, the `sign-off` job in `dco.yml`, and `pull-request / check` are meant to be required status checks on `main`. Renaming a job must also update the ruleset.

## Git exception

This section overrides a contributor's global no-commit rule for the `/work-issue` workflow only.

- The workflow may commit (`git commit -s`, with explicit paths) and push, but only on the `issue-<N>-*` branch it creates or resumes.
- After a rebase it may push that branch with `--force-with-lease`. It never force-pushes any other branch.
- It may open a pull request against `main`, edit its description, and reply to review comments on it.
- It never commits or pushes to `main`, never merges, and never enables auto-merge. A human reviews and merges every pull request.

## Writing style

Plain, short sentences. No emojis and no em dashes. Prefer "player", "match", and "organizer" over generic words like "user".

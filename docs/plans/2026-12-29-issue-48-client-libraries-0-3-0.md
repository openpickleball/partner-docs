# Plan: Update the client libraries page for 0.3.0 (issue #48)

Risk tier: Low. The prose of one page changes. No code, no example, no check and no API contract changes. The automated gate does not run the page's examples, so the live drive is still required.

Domain skills: not applicable. The Django, Celery, React, Expo, payments, email, authentication and design skills all cover code or interfaces, and only Markdown prose changes. `openpickleball-client` and `@openpickleball/client` are OPEN's own packages, checked here from the registries and by running them.

## Acceptance criteria

1. `pages/guides/client-libraries.md` no longer says that the clients are behind the current release, or tells readers to wait for 0.3.0 or to use another HTTP library because of a client's version.
2. Where the page names the current client version, it is 0.3.0, and the release link beside it goes to backend release v0.3.0.
3. The page tells anyone who pinned Python 0.2.0 that it cannot read ratings from production, what error they see, and to move to 0.3.0.
4. The page's install commands and its Python and TypeScript examples run as written against a sandbox of v0.3.0, and install 0.3.0.
5. The pilot warning (line 17, issue #49) and the "provisional" line (line 27, issue #50) are unchanged.

## Files that change

- `pages/guides/client-libraries.md`

## Order of work

1. Delete the whole warning block "The clients are behind the current release" (lines 19 to 23) and one blank line next to it, so one blank line stays between the pilot warning and "## Before you start".
2. In "## Python", directly after the `pip install` block, add this paragraph:

   > If your project pins version 0.2.0, change it to 0.3.0. Version 0.2.0 cannot read ratings from production: each call that reads ratings or a rating history raises `OpenError` with the message "OPEN answered 200 with a body this client cannot read." It is yanked from PyPI, but pip still installs it, with a warning, when a project pins that exact version.

3. In "## Versions", change "version 0.2.0 matches [release v0.2.0](.../tag/v0.2.0)" to "version 0.3.0 matches [release v0.3.0](.../tag/v0.3.0)". Keep the rest of the paragraph.

One commit.

## Risks

- A claim about 0.2.0 that is not true. The live drive runs 0.2.0 too and must show the exact message.
- Conflicts with #49 and #50, which edit nearby lines later. Those lines stay as they are.

Not done here: no check that ties the page's client version to `collection.toml`. The clients are released separately, so such a check would fail each backend release bump until a client follows.

## Proof

No new test: no check reads this prose, and a test for a phrase on the page would prove little.

- Criteria 1, 2, 3 and 5: read the diff. `grep -nE '0\.[23]\.0' pages/guides/client-libraries.md` shows only the pin note and the "Versions" line.
- Criterion 4: the live drive, with a script kept outside the repository that takes the code blocks from the page and runs them unchanged. It starts a fresh sandbox at the commit in `collection.toml`, runs both `Read a rating` and both `Handle an error` examples with freshly installed packages, prints the installed versions, runs the Python read example with 0.2.0 too, and removes the sandbox.
- Gate: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, and `uv run python -m collection_check` with `openapi`, `skill`, `csv` and `pages`. No file the `sandbox` and `example` checks read changes. CI runs them.

Measured before the change, on 2026-12-29:

- PyPI JSON: 0.3.0 uploaded 2026-12-29, not yanked, Python 3.11 or newer. 0.2.0 is yanked. `uv pip install openpickleball-client` gives 0.3.0.
- `npm view @openpickleball/client`: latest 0.3.0, published 2026-12-29, Node 22.18 or newer.
- The installed Python 0.3.0 has `create_rating_cards`, and `include_peaks` on both rating lookups.
- `git grep` finds no client version on any other page.
- `uv run pytest` on `main` (5f7c551): 321 passed.

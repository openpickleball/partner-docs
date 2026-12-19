# Plan: Docs drift review 2026-12-19 (issue #30)

Risk tier: Low. A few sentences in three contributor docs change. No page of the site, no code, and no check changes.

Domain skills: not applicable. Django, React, Expo, API, payments, email, authentication, and design skills all cover code or interfaces, and only Markdown prose changes.

## Acceptance criteria

1. `CLAUDE.md`, `README.md`, and `CONTRIBUTING.md` say in the present tense that the site is served at partner.openpb.org. `CLAUDE.md` and `CONTRIBUTING.md` say that App Platform serves it.
2. `CONTRIBUTING.md` "Deploys" says that a merge does not deploy the site, and that a change goes live when someone deploys the `open-sites` app. `CLAUDE.md` says that a merge does not deploy the site, and points to `CONTRIBUTING.md` "Deploys" for the rest.
3. No page still says the OPEN app has no consent page or no grants screen, or that where to register is still to be decided, and the sandbox guide links `compose.yaml` at the pinned tag. (Already true on `main`, see Proof.)

## Files that change

- `CLAUDE.md`: the first paragraph of "What this repository is".
- `README.md`: the first paragraph.
- `CONTRIBUTING.md`: the "Deploys" section, and the sentence in "Build and check" about the command the host runs.

## Order of work

1. `README.md`: "to be served at" becomes "served at".
2. `CLAUDE.md`: "to be served at partner.openpb.org by" becomes "served at partner.openpb.org by", and one sentence after it: a merge does not deploy the site (`CONTRIBUTING.md` "Deploys").
3. `CONTRIBUTING.md` "Deploys": present tense. The site is one of the static sites in App Platform's `open-sites` app, whose spec is `.do/sites.yaml` in the backend repository. A merge to `main` does not deploy it: a change goes live when someone deploys `open-sites`. Each deploy builds the head of `main` of every repository in the app, so a `main` that fails its build fails the deploy for the other sites too. The build command is `uv run --locked python -m builder`. Keep the rest: `site/` is served, `404.html` is the error page, the build needs no secret, and when it reaches github.com and Sigstore. Link the backend README's "Sites app" section for more about the app (it gives no deploy steps), in place of the bare openpickleball/backend#304.
4. `CONTRIBUTING.md` "Build and check": the host runs the same build command with `--locked`, so this agrees with "Deploys".

Commit all three together.

## Risks

- Saying more about the host than the backend documents. The backend's `README.md` "Sites app" and `.do/sites.yaml` on its `main` are the source. These are repository docs, not partner pages, so the rule about describing the pinned release does not apply.

Not done here:

- The other items in the issue. Pull request #29 fixed them when it moved the site to backend v0.2.0 (see Proof).
- The network stats link from the issue's comment. `GET /api/v1/status/network` is not in v0.2.0. `pages/support.md` says it does not exist yet, which stays right until the next release bump.
- The quick start's note that a rating card switch is coming to the OPEN app. The decision on openpickleball/frontend#754 on 2026-12-19 makes it wrong, but the issue does not name it. Reported to the owner.
- The comment at the top of `.github/workflows/build.yml`. "App Platform builds the site from main" is true.

## Proof

No new test: the change is prose that no check reads, and a test for a phrase in a contributor doc would prove nothing. The gate and a search cover it.

- Criteria 1 and 2: `grep -nE "to be served|will be served" CLAUDE.md README.md CONTRIBUTING.md` finds nothing. The new text is read against `git show origin/main:README.md` ("Sites app") and `.do/sites.yaml` in the backend.
- Gate: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, `uv run python -m collection_check pages`.
- Live drive: skipped, as the Low tier allows. No built page changes.

Measured on the default branch (fbc8c0e):

- `grep -rnE "frontend#(519|520|427)|still to be decided|no consent page|screen for grants" pages`: no match.
- `pages/guides/integration.md` step 11 says the admin enters the `client_id` on the Organizer's platforms page. Step 9 and `pages/getting-approved.md` say the OPEN app has no screen for registration, and to use the API.
- `pages/guides/sandbox.md` line 12 links `blob/v0.2.0/sandbox/compose.yaml`, the tag in `collection.toml`.
- Frontend v1.4.0 has `routes/link/consent`, `routes/link/continue`, and `routes/organizer/platforms/[code]`.
- `GET https://partner.openpb.org/`: 200.

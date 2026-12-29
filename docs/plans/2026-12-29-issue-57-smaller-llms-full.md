# Plan: Make llms-full.txt smaller and llms.txt more useful (issue #57)

Risk tier: High. Starts at Low: a static text file, built from data the build already has, and a real build in the tests covers it. Raised twice: it changes what a published file holds, so an assistant that reads it loses text it had, and it touches more than a few files. No forced-High area: the cosign check and the published `openapi.json` files do not change.

Approval: approved on 2026-12-29 by the owner, through the orchestrator, with the 39 operations (the 4 `platform player links` ones included) and the 500,000-byte limit.

Domain skills: superpowers:test-driven-development: invoke. Django, Ninja, Celery, allauth, FastAPI, React, Expo, Brevo, and frontend design: not applicable, because this is a Python static site builder with no such code and no visual change.

## Background

On `main` at 0a9dda5, `site/llms-full.txt` is 2,440,449 bytes. The site's own pages are about 302 KB of it, and the references of four releases are the rest. `llms.txt` is 5,039 bytes and lists each page and each release's page, but no `openapi.json` and nothing outside the pages.

In v0.3.0, 25 of 160 operations accept a partner's token. A partner also needs some that do not:

- The 10 operations under the document's tag `partner applications`: register an application, ask for production access, rotate the secret, set the card's websites, and the Organizer's grants. The issue asks for the first two.
- The 4 under `platform player links`. The integration guide (step 11) tells partners to have an Organizer's member make these calls, says the OPEN app has no screen for them, and shows no request body.

Rendered with only the schemas they reach, those 39 operations are about 157 KB, so the new file is about 465 KB. The issue's estimate of 390 KB was for partner token operations and fewer pages.

## Acceptance criteria

1. `llms-full.txt` holds every published page, except the per-release reference pages, plus one reference section for the latest release only.
2. That section holds exactly the operations that accept `PartnerAuth`, or whose first tag is `partner applications` or `platform player links`. They are selected by rule from the document the build verified with cosign, with no list of operations in this repository. `register_partner_application` and `request_partner_production_access` are among them.
3. The section holds every schema and security scheme those operations reach, and no other. Every `#schema-` and `#auth-` link in it has its heading.
4. The build fails, and does not write a poorer file, when the document has no operation for one of the three rules, such as after a tag is renamed.
5. The section says what it leaves out, and links the full reference and `openapi.json` of each listed release.
6. `llms.txt` links each listed release's full reference and its `openapi.json`, and names the latest release.
7. `llms.txt` links the agent skill, the example app, the request collection, the CSV template, and the client libraries. Skills come from `skills/*/SKILL.md`, so a new skill is listed with no edit. A test fails when a linked file or page does not exist.
8. Both files open with the status notice, read from `overrides/main.html`, and a link to `/#the-pilot`. No new wording.
9. A test fails when `llms-full.txt` is over 500,000 bytes.
10. The pages under `/api/`, `openapi.json`, and `openapi.sigstore.json` do not change.
11. With the guides held and no release listed, the build still passes, and neither file holds "guides/" or "guides:".
12. `CONTRIBUTING.md` describes what both files hold.

## Files that change

- `builder/openapi_markdown.py`
  - `PARTNER_AUTH = "PartnerAuth"` and `SETUP_TAGS = ("partner applications", "platform player links")`, with a comment that says why each tag is there.
  - `partner_document(document)`: a copy of the document with only the selected operations, the schemas they reach through `$ref` (followed until no new one appears), and the security schemes they name. The input is not changed. `ValueError` when no operation accepts `PartnerAuth`, or a setup tag selects none. Read an operation's security as `auth_of` does, with the document's as the default.
  - Split the body of `render` (authentication, operations, schemas) into a helper, so its output stays byte for byte the same.
  - `render_partner(document, tags, api_url)`: the section. It takes every listed tag, latest first, because criterion 5 asks for links to each release. Title `# API reference <tag>: partner operations`. It keeps the release link, the Apache-2.0 sentence, and the document's `info.description`. It says that it holds only the operations above, and links the full reference and `openapi.json` of each listed release for the rest. It also says that the operations with `SessionTokenAuth` or `SessionAuth` take the session of a person signed in to an OPEN account, not a partner token, and links the account API's OpenAPI document for how to sign in (the JSON, because the HTML page is empty without JavaScript), because the document's own text calls those schemes "OPEN app only".
- `builder/pages.py`
  - `status_notice(template)`: the text of the `announce` block as one line. `PageError` when the block is missing or empty.
  - `Link` (frozen dataclass: title, url, description), and `skill_links(folder)`, which reads each `SKILL.md`'s front matter `name` and `description`, sorted by folder. `PageError` when one is missing. The URL is the raw SKILL.md on `main`, which an assistant can read directly.
  - `TOOLS`: the example app and the request collection (their GitHub folders on `main`), the CSV template on this site, and the clients on PyPI and npm. It links no guide page, so it is the same while the guides are held. It names no version.
  - `llms_index`: after the summary, the notice and the pilot link. Then "Pages" (the per-release pages move out), "API reference" (for each release, the page and `openapi.json`, with the latest named), "Tools and examples", and "Optional" with a true description of `llms-full.txt`. No "API reference" section with no release.
  - `llms_full`: after the summary, the notice, the pilot link, what the file holds and leaves out, and a link to `llms.txt`. Then the pages, then the reference section under its own `<!-- Source: ... -->` line.
- `builder/__main__.py`: `api_pages` takes the site URL, for the section's links, and returns the latest release's section as a `Page`, or `None` with no release. `build` reads the site's name and URL from `mkdocs.yml` first, because `api_pages` needs them. `build` leaves the per-release pages out of the list it gives to the llms functions, and passes the rest. Update the docstring.
- `tests/test_openapi_markdown.py`, `tests/test_pages.py`, `tests/test_build.py`: see Proof. `build_copy` must also copy `skills/`.
- `CONTRIBUTING.md`: step 7 of "How the build works", and one line where a new skill or release is described if it needs one.

Not changed: `pages/index.md`. Its "For tools and agents" text says that `llms-full.txt` has "the full text of every page, the API reference included", which this change makes wrong. Issue #54 owns that page now, and has the new sentence.

## Order of work

1. Failing unit tests, then `partner_document` and `render_partner`.
2. Failing unit tests, then `status_notice`, `skill_links`, `llms_index`, and `llms_full`.
3. Failing build tests, then `__main__.py`.
4. `CONTRIBUTING.md`.

## Risks

- **An assistant loses something it needs.** The riskiest step is the rule for what stays. The section and `llms.txt` say where the rest is. Other operations that pages name are left out: the results file and event operations, which serve organizers in the OPEN app, and the four public status reads, which the support page describes in full.
- **A backend release renames a tag.** The build fails with the tag's name, in the pull request that adds the release.
- **The limit is close.** About 35 KB is left for the glossary and other new pages. Raising the number is a reviewed edit, which is the point of the test.
- **Not chosen:** a list of operation IDs, which can go stale. Shorter error tables or fewer pages, which would drop facts. Including every operation that a page names, found by searching the prose: it hides the rule in page wording.

## Proof

- Criteria 2 to 4: unit tests on a small made-up document, with a schema reached through another schema, a schema nothing reaches, a schema that refers to itself, an operation with document-level security, and each failure.
- Criteria 1, 2, 3, 5, 6, 7, 9: one test on the real build. It works out the expected operations from `site/api/<latest>/openapi.json` in the test's own code, and compares them with the headings in the section. It checks that each `partner.openpb.org` link in `llms.txt` is a file in `site/`, and each GitHub link to this repository is a path in it.
- Criterion 7: `skill_links` run on the committed `skills/` gives each file's own `name` and `description`, read by the test on its own, and a raw link whose path is that file. The live drive fetches the link and compares it with the file on `main`. The two package names in `TOOLS` are the ones `pages/guides/client-libraries.md` installs.
- Criterion 8: both files hold the text of the banner, read by the test on its own.
- Criterion 10: a build on `main` and one on the branch, compared with `diff -r site/api`.
- Criterion 11: the existing tests for held guides, unchanged.
- Live drive (High: failure and edge paths too): build, record the sizes, and serve `site/`. Fetch each link in `llms.txt`. Then answer from `llms-full.txt` alone: how to register, ask for production, link a platform player ID, submit a match, and check a webhook signature. Then see the build fail when the document has a setup tag renamed, and pass with the guides held and with no release listed. Do this in a temporary copy, never in the repository.

Measured on `origin/main` at 0a9dda5: `uv run pytest` passes (394), and its build writes the sizes above. All four references are in `llms-full.txt`, each under its `<!-- Source: https://partner.openpb.org/api/v.../ -->` line. The test that the three older ones are absent therefore fails there, as it should.

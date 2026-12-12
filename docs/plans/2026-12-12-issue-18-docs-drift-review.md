# Plan: Docs drift review 2026-12-12 (issue #18)

Risk tier: Medium. Mostly copy, but it touches more than a few files and changes how the builder stages a page, which decides what is published while the guides are held.

Domain skills: superpowers:test-driven-development for the builder change: invoke. Django, React, Expo, API, payments, email, and authentication code skills: not applicable because the change is Markdown and a small Python build step. frontend-design and impeccable: not applicable because no style or layout changes.

## Acceptance criteria

1. With `guides.publish = true`, the home page links the Integration guide, Account linking, Sandbox, and Agent skill pages, and no longer says guides come later.
2. With `guides.publish = false`, the strict build still passes, and no guide link or guide text is in the site, `/llms.txt`, or `/llms-full.txt`.
3. `CLAUDE.md` and `CONTRIBUTING.md` say the guides are published, and that the switch can hold them again. No text says they are waiting for sign-off.
4. `pages/guides/account-linking.md` says players under 18 cannot link, as in backend v0.1.2.
5. `pages/guides/integration.md` describes the sharing rules accepted with `sharing_rules_accepted` as v0.1.2 states them: no players aged 13 to 17, and none whose data was removed. (Not in the issue. Same cause: the text was taken from unreleased backend main.)
6. `CONTRIBUTING.md` says partner pages describe the pinned release, never unreleased backend main.

## Files that change

- `builder/pages.py`: `stage()` handles guide blocks (below), and its docstrings say so.
- `tests/test_pages.py`, `tests/test_build.py`: tests (see Proof).
- `pages/index.md`: replace line 21 with a guide block.
- `pages/guides/account-linking.md`: "Who can link".
- `pages/guides/integration.md`: the `sharing_rules_accepted` bullet only.
- `CLAUDE.md`: the `pages/` bullet and hard rule 4.
- `CONTRIBUTING.md`: build steps 2 and 4, "Integration guides", "The submission format", "The error codes" (copy from the release the site moves to), and one line under "Writing pages".
- `site.toml`: the comment on `publish` only, if it still reads as not yet published. The value stays `true`.

## Order of work

1. Tests first, red. Then the guide block in `stage()`. A page outside `pages/guides/` may wrap text in two marker lines, each alone on its line: `<!-- guides:start -->` and `<!-- guides:end -->`. Staging always removes the marker lines. While the guides are held, it removes the text between them too. A start with no end, an end with no start, or a nested start raises `PageError` naming the page. So does a comment that mentions "guide" (any case) and is not an exact marker alone on its line, held or published; that error also shows the line. The check reads one line at a time, and does not catch a comment that misspells "guide" itself. More than one block per page works.
2. `pages/index.md`: the block holds a short list of the four guides, each linked by relative path with one plain sentence, under its own `## Guides` heading after "What is here".
3. `account-linking.md`, "Who can link": a player must be 18 or older. Players aged 13 to 17 cannot link until they turn 18. Keep the rest of the paragraph: no player profile, removed birth year and month, the player is told on OPEN's own page, the platform is never told why, and `access_denied` only if the player denies.
4. `integration.md`: the sharing rules text from v0.1.2 (`apps/partners/schemas.py`).
5. `CLAUDE.md` and `CONTRIBUTING.md`. Hard rule 4 becomes: the guides are published with the owner's sign-off; changing `guides.publish` either way is a reviewed pull request with the owner's sign-off. Document the guide block in "Integration guides". Keep the rule that the submission format and error codes pages do not link to guides.

## Risks

- A guide link on the home page breaks a held build. This is the riskiest step, and the reason for the guide block.
- A typo in a marker could publish held text, so unbalanced markers fail the build, and so does a comment that mentions "guide" and is not an exact marker alone on its line. A comment that misspells "guide" itself is not caught.
- Age wording must match v0.1.2, not backend main (ADR 0123, unreleased).

Not done here: the age wording in `integration.md` (line 149), `sandbox.md`, and `SKILL.md` is right for v0.1.2 and stays. `error-codes.md` and `submission-format.md` match v0.1.2 and stay. The skill does not change, so its version does not either.

## Proof

- Criterion 1: a build test with the guides published finds the four guide links in `site/index.html` and no "published here later".
- Criterion 2: `test_build_with_the_guides_held` still passes unedited, and a new assertion in a separate test checks the held home page has no guide section and no marker text.
- `stage()` unit tests: block kept without markers when published, dropped when held, two blocks, and each unbalanced case raising `PageError`. A comment that mentions "guide" and is not an exact marker alone on its line raises it too, naming the page and the line, also when a bare `->` comes before "guide". Prose, and comments that do not mention "guide", pass.
- Criteria 3 to 6: read against `git show v0.1.2:apps/partners/linking.py` and `schemas.py` in the backend.
- Gate: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, `uv run python -m collection_check openapi`, `uv run python -m collection_check skill`.
- Live drive: serve `site/`, open the home page, follow all four guide links, and read "Who can link".

Measured on the default branch:

- Baseline `uv run pytest`: 169 passed.
- A plain relative guide link in `pages/index.md`, then `uv run pytest tests/test_build.py`: `test_build_with_the_guides_held` fails, "Aborted because --strict flag is set". Restored after.
- Backend v0.1.2 `apps/partners/linking.py`: `LINK_NOT_ALLOWED_AGE = "Players under 18 cannot link an account to a partner app."`

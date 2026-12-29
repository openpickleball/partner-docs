# Plan: Stop telling partners to label ratings "provisional" (issue #50)

Risk tier: High. Starts at Low: prose, a console line in an example, and the check that reads it. Raised twice: it reverses published guidance on how to show a rating, and it touches more than a few files. Nothing here runs in production.

Approval: Brad approved this plan as written on 2026-12-29, as a High risk plan, with the four additions to the issue's list: "[Pilot rating]", dropping `Rating.established`, the wording test, and the `CONTRIBUTING.md` line.

The lines marked "(review change)" came after that approval. They do not change the rule.

Domain skills: test-driven-development: invoke, for the example, its check, and the wording test. Django, API, authentication, payments, email, and UI skills: not applicable because no such code changes.

## Decisions

- **The rule:** show the rating, the label "Pilot rating", and the reliability or its level. Do not show players the word "provisional". Home's [What you may show players](../../pages/index.md#what-you-may-show-players) is the full rule. The quick start's status notice and the integration guide's section already link it, so the changed lines do not repeat it.
- **What `established: false` means** is checked against the backend at v0.3.0. `apps/ratings/reliability.py`: the level is `reliable` only when the reliability is 60 or more and the rating is established, so a rating that is not established is always `new` or `building`.
- **The API fields stay** in every sample answer, in the scopes tables, and in `pages/submitted-matches.md:75`, which describes the field `provisional: true` and tells nobody to show a word.
- **The example drops `Rating.established`.** Only the removed label read it. The test data keeps the field, because the API sends it.
- **The example keeps "may change at the next full replay"** for `provisional: true`. It is plain words, and the issue does not ask to remove it.
- **The example prints "[Pilot rating]"**, not "[pilot rating]", so that it shows the label as Home gives it.
- **Not here:** the published API reference still says "Show a rating that is not established labeled as provisional". It is generated from the backend's signed v0.3.0 document and is never edited by hand. The backend's descriptions need the change, in an issue there. `CLAUDE.md` is not edited. The status notice is not changed.

## Acceptance criteria

1. No page, skill file, or example tells a partner to label a rating provisional.
2. The quick start, the integration guide, and the skill say what `established: false` means, that it needs no label of its own, and that players are not shown the word "provisional".
3. The `provisional` and `established` fields stay wherever pages describe API answers.
4. The example prints no "provisional". It prints each rating with its reliability and level, and the label "Pilot rating".
5. `collection_check example` accepts that output, and fails when the example prints "provisional" or a rating without its reliability next to it.
6. The skill's `metadata.version` and its version line are both 0.6.0, and `collection_check skill` passes.
7. A test fails when the old instruction comes back.

## Files that change

- `pages/guides/quick-start.md`, "Show reliability next to every rating":
  - > - `established`: false means OPEN cannot call the rating reliable yet, so its `reliability_level` is `new` or `building`. The level already says this, so add no other label. (review change)
  - > - `provisional`: true means the rating holds updates a full replay has not confirmed yet, and can change. This is a field for your code. Do not show players the word "provisional": the label "Pilot rating" already says that the rating can change.
  - After the sample answer: > Show `rating` with the label "Pilot rating" and its `reliability` (or `reliability_level`) next to it. This player is not `established`. The level `new` already says so, so add no other label.
- `pages/guides/integration.md`, "Showing OPEN ratings": the same two bullets as the quick start.
- `pages/guides/client-libraries.md`, "Before you start": > - Any app that shows an OPEN rating must show its reliability next to it, and the label "Pilot rating" while ratings are pilot ratings. See [Showing OPEN ratings](integration.md#showing-open-ratings).
  - (review change) The Python and TypeScript samples print "(Pilot rating)", not "(pilot rating)".
- `skills/open-match-submission/SKILL.md`: the same two bullets. The sentence about saying it "in other words than 'provisional'" goes, because there are no longer two labels to keep apart. Version 0.6.0 in both places.
- `examples/league-python/league_example/report.py`: `rating_line` without the label, and "[Pilot rating]".
- `examples/league-python/league_example/ratings.py`: no `established`.
- `examples/league-python/README.md`, line 26: > A rating is printed with its `reliability` and `reliability_level`, with a note when it may change, and with the label "Pilot rating". A player OPEN does not find or share prints no rating.
- `examples/league-python/tests/test_report.py`: see Proof.
- `collection_check/example.py`: `WITH_RELIABILITY` loses the optional label. `check_runs` reports `Run N printed the word "provisional", which players should not see.` when a run's output holds it, in any case.
- `tests/test_collection_check.py`: the sample runs in the new format, and a new test for that problem.
- `tests/test_pages.py`: the wording test. (review change) Also a test that a printed label reads "Pilot rating".
- `CONTRIBUTING.md`, "Writing pages": > - Do not tell partners to show players the word "provisional". The label "Pilot rating" and the reliability level already say it. Keep the API's `provisional` and `established` fields where a page describes an answer. (review change)
- `CONTRIBUTING.md`, "The example league integration": (review change) the list of what `collection_check example` checks also says that neither run prints the word "provisional".

## Order of work

1. Change the tests, see them fail for the expected reasons, and commit them alone.
2. The example and `collection_check/example.py`.
3. The pages, the skill, the README, and `CONTRIBUTING.md`.
4. The gate, then the live drive.

## Risks

- **Losing a true signal.** A partner may think `established` is now useless. The bullets still say what it means.
- **A reliability number without its level.** An old stored rating can hold a reliability of 60 or more and not be established. The number alone would not show that. The issue allows the number or the level, and the bullet says what the level is, so a partner can tell. (review change) The bullet says that the level, not the reliability, already says it.
- **The check's regular expression.** Too loose, it would accept a rating without its reliability. The existing test for that stays.
- **The skill's strict text rules.** `collection_check skill` reads the new sentences.
- **#58, #55 and #53 edit nearby lines later.** They come after this one.

## Proof

- Criteria 1 and 7: `test_no_place_labels_a_rating_provisional` in `tests/test_pages.py` searches the tracked files of `READER_PLACES` for `as provisional`, `labeled provisional`, or `(provisional)`, whitespace and case ignored.
- (review change) `test_a_printed_label_reads_as_home_gives_it` searches the same files for "pilot rating" in brackets, in small letters.
- Criterion 2: read the three places in the built site and the skill.
- Criterion 3: the diff removes no field from a sample answer or table, and `collection_check pages` passes.
- Criterion 4: `test_report.py`: a rating line is the same for `established` true and false, holds no "provisional" in either `provisional` state, and ends with "[Pilot rating]".
- Criterion 5: `tests/test_collection_check.py`, and `collection_check example` against a fresh sandbox.
- Criterion 6: `uv run python -m collection_check skill`.
- Live drive: serve `site/`, open the quick start, the integration guide, and the client libraries page, and check the changed text and its links. Read the example's real output from the sandbox run.
- Gate, in order: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, `uv run python -m collection_check` with `openapi`, `skill`, `csv`, `pages`, `sandbox` (after `npm ci --ignore-scripts`), and `example`; then in `examples/league-python`, `uv sync --locked`, `ruff check`, `ruff format --check`, `mypy`, and `pytest`.

Measured on the default branch (bc8c524):

- `uv run pytest`: the first run, in a new worktree with empty caches, had 2 failed and 369 passed. The names of the two were not kept, so their cause is not known. A second run on the same commit, with nothing changed: 371 passed. If one fails again, find its cause before calling it a flake.
- `git grep -n -i -E 'as provisional|labeled provisional|\(provisional\)'` in `READER_PLACES`: 10 lines in 7 files, every one a line this plan changes. No API sample or table matches.
- `established` true and false print differently today: `rating_line` adds " (provisional)" only for false, so the "same line" test fails before the change, as it should.

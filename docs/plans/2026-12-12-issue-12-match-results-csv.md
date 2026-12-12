# Plan: Publish the match results CSV format and template (issue #12)

Risk tier: Medium. It only adds (a page, a file, a check), but it touches more than a few files, and whether the page is clear and true is not something a unit test can fully show.

Domain skills: superpowers:test-driven-development for the check: invoke. humanizer for the page's text: invoke. Django, React, Expo, API, payments, email, and authentication code skills: not applicable because the change is Markdown, a CSV file, and a small Python check. frontend-design and impeccable: not applicable because no style or layout changes.

## Acceptance criteria

1. The site publishes "Match results CSV" at `/match-results-csv/`, whatever `guides.publish` says. It is in the navigation, on the home page, and in `/llms.txt`.
2. The page gives the 22 columns in order, which are required, an example, the rules, and the errors a row or a whole file can get. It is written for organizers: plain words first, details after.
3. The page links the template as a download, served at `/match-results-template.csv`. Its bytes equal the backend's `docs/csv-results-template.csv` at the commit in `collection.toml`.
4. CI fails when the template differs from the backend's at that commit, when the page's columns differ from the template's header, when the page's row error codes differ from the backend's "Common errors" table plus the codes that table omits (today only `not_won_by_two`, which the backend returns for 11-10 with a target of 11, so an organizer can get it), when an example line is not in the template, or when the backend's `docs/csv-format.md` at that commit is not the version this page was last reviewed against.
5. The page describes release v0.1.2. It does not mention win by 1, a score cap, or the 30 day upload window, which are unreleased.
6. No competing rating system is named, and every name and ID is made up.

Not in this pull request: the upload form's links (`CSV_FORMAT_URL` and `CSV_TEMPLATE_URL` in openpickleball/frontend). They change in that repository once the page is live, as the issue's comment says. So this pull request says `Part of #12` and does not close the issue.

## Files that change

- `pages/match-results-csv.md`: the page.
- `pages/match-results-template.csv`: the template, copied byte for byte from the backend at commit `df70478b166acaa0da5beb487603436fb349650c` (sha256 `936346c131de0e5554f229aed52dc37c2f18223a1e43997ca01391ac194ef8bf`).
- `mkdocs.yml`: a nav entry after "Submission format", and the copyright line.
- `pages/index.md`: one bullet, and the license sentence.
- `pages/submission-format.md`: one sentence under "CSV columns" that links the new page for organizers.
- `collection.toml`: `csv_format_sha256 = "d7071bf12ff02a52ef9f53d63256ec0cc701d13e1832979343bccf01c463cc14"`, with a comment: change it only after reading the backend file's changes and updating the page.
- `collection_check/config.py`: the new pin, validated like `compose_sha256`.
- `collection_check/results_csv.py`: the check. `collection_check/__main__.py`: the `csv` command.
- `tests/test_results_csv.py`, `tests/test_build.py`, `tests/test_collection_check.py` (the pin only).
- `.github/workflows/collection.yml`: a `csv` job, like `skill`.
- `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`: the page, the command, and the license lists.

## Order of work

1. Tests first, red. Then the pin and `results_csv.py`:
   - Offline, from the repository's files: the backticked names in the first cell of the page's column table, in order, equal the template's header. Every line of the page's `csv` example is a line of the template, with the header first.
   - Online: download both backend files from `raw.githubusercontent.com` at the pinned commit with `builder.releases.download`. Compare the template's bytes. Compare the sha256 of `csv-format.md` with the pin. Compare the set of codes in its "Common errors" table with the set in the page's row error table. The page must also have each code in a small named constant: codes the backend's code returns but its table omits (`not_won_by_two`, from `_game_issue` in `apps/matches/services.py`). The check still passes if the backend adds one to its table later.
   - Each problem is one plain line on stderr, and the command exits 1. A missing table or section is a problem, never a pass.
2. The template and the page, in this order: what the file is for and the download link; a quick start (get each player's OPEN player ID, fill the template, save as UTF-8 CSV, upload it to the Event, read the report); the example; the columns; the rules (players and IDs, dates, scores, file); what you choose at upload (Event, location, game target, and confirming every player is 13 or older); what the report says (recorded, duplicate, failed, and the two warnings); fixing a row (the error table: what went wrong, how to fix it, the code); when the whole file is refused; the license and source note, last.
   - Say "standard external rating system" once, for the shared 22 column layout. Say another system's player IDs do not work.
   - Say that the same file can be uploaded again after a fix: rows already recorded show as duplicates.
   - No link to a page under `guides/`.
3. The nav, home page, submission format sentence, CI job, and docs.

The page is Apache-2.0, like the submission format, because it is adapted from the same backend document. The template is Apache-2.0 too.

## Risks

- The page drifts from the backend. The check covers names, codes, and bytes. Prose is covered only by the `csv_format_sha256` pin, which forces a person to look when the release moves.
- Describing unreleased rules. Backend `main` already differs, so read `docs/csv-format.md` at the pinned commit only.
- The strict build does not catch a broken link to a CSV file (measured below), so a build test follows the link.
- Riskiest step: the page's wording. It simplifies rules, and a simplification can be false. Review checks each rule against `apps/matches/csv_format.py` and `apps/matches/results_files.py` at the pinned commit.

Not done here: the CSV section of `pages/submission-format.md` stays. It is the partner specification, it maps columns to API fields, and it matches v0.1.2.

## Proof

- Criterion 1: build tests with the guides held and published find the page, and find its URL in `llms.txt`.
- Criteria 2 and 4: unit tests for each way the check fails: a renamed, missing, or reordered column, a changed example line, changed template bytes, an extra and a missing code, a missing code that the backend's table omits, the same code once the backend lists it, a changed format document, and a missing table. One test runs the offline checks on the real files, and one finds `not_won_by_two` on the real page.
- Criterion 3: a build test resolves the page's template link to a file in `site/` and compares its bytes with `pages/match-results-template.csv`. `collection_check csv` compares those with the backend's.
- Criteria 5 and 6: read by review.
- Gate: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, `uv run python -m collection_check openapi`, `uv run python -m collection_check skill`, `uv run python -m collection_check csv`.
- Live drive: serve `site/`, open the page from the home page, download the template, and read the tables at desktop and phone width.

Measured on the default branch:

- Baseline `uv run pytest`: 211 passed.
- A CSV in `pages/` linked with `{ download="match-results-template.csv" }`, then `uv run python -m builder`: the link keeps its `download` attribute, and the file in `site/` is byte-identical.
- The same link pointed at a file that does not exist: the strict build still reports "No issues found".
- `diff` of the backend files at the pinned commit and at `main`: the template is the same. `csv-format.md` differs (win by, score cap, upload window, age confirmation).

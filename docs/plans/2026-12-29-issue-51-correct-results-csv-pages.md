# Plan: Correct the results CSV pages and describe the app's own steps (issue #51)

Risk tier: Medium. Starts at Low (no code that runs in production). Raised once: the main risk is a wrong statement about how the app behaves, which no unit test can catch and which organizers act on. The work is two pages, one constant in a check, and its tests.

Domain skills: none apply. Django, Celery, allauth, Ninja, React, Expo, email, and API skills cover code this repository does not have. Design skills: no layout changes. `humanizer`: not needed, the repository's writing rules and review cover the prose.

## What production runs

- Backend: v0.3.0 (`7e9f316f`), the tag in `collection.toml`.
- App: frontend commit `aaa22880289fd94af9e8fa3d653181c72a2ed426`. App Platform's active deployment of 2026-12-27 17:06 UTC names it. A backend release deploys the app too, from the head of the frontend's `main`.
- The newest frontend tag, v1.4.0, is older and has no win by or score cap field. Do not read the app at that tag. Read `aaa22880`.

A copy of both trees is in `/tmp/claude-1000/s/766423134795/scratchpad/i51/` (`fe/app` and `be`). If it is gone, make it again with `git archive` from the checkouts next to this one (`OPEN-frontend`, `OPEN-backend`). Never change those checkouts.

## Acceptance criteria

1. Neither page says the app's upload form lacks win by or a score cap. `pages/match-results-csv.md` lists both under "What you choose when you upload", and its score rules cover win by 1 and a score cap. `pages/submission-format.md` keeps the values and defaults, without the two false sentences.
2. "What went wrong" explains `above_score_cap` and `capped_score_unreachable`, which an upload with a score cap can now return, and the `csv` check fails without them. The rows for `not_won_by_two` and `played_past_target` are right for win by 1 and win by 2.
3. Checking, listing, and voiding a file give the app's steps first. The API operations stay on the page, for developers, after the steps.
4. The page says what comes before the upload, in order, and links each screen: create an account, create an organizer, turn on two-factor sign-in, get verified (a club must allow the organizer first), and create the Event.
5. The page says that every player needs their own OPEN account, that the app calls the OPEN player ID the player's OPEN Code, and where a player finds it.
6. Near the top, the page says that uploading a CSV needs no partner application.
7. Each step was followed in the app before it was written, or the PR says it was only read. The PR has a table of steps with "followed" or "read" for each.
8. Existing headings keep their anchors. `#two-matches-on-one-day`, `#the-file`, and `#before-you-upload-a-file-again` are linked from other places.

## Files that change

- `pages/match-results-csv.md`
- `pages/submission-format.md`: the "Win by" and "Score cap" items in "Values set once per upload" only
- `collection_check/results_csv.py`: `CODES_BACKEND_TABLE_OMITS` and its comment
- `tests/test_results_csv.py`
- `CONTRIBUTING.md`, "The match results CSV": added after review, so that a later change of the app's screens updates the page
- This plan, when the work departs from it

## Order of work

### 1. Follow the steps in the app

Do this first. The page's wording comes from what the screens show, not from this plan.

Write one Playwright script, outside the repository, in the scratch directory above. It uses the app at `aaa22880` with `pnpm dev` on port 5173 (`PUBLIC_API_MOCK` unset, so off), and the sandbox of v0.3.0 on port 8000. Install the app's packages in the scratch copy with `pnpm install --frozen-lockfile --ignore-scripts`. The app asks for Node 26. Start the sandbox through `collection_check/sandbox.py`, which pins the image and the compose file. The script starts both, drives the app, saves a screenshot and the visible text of each screen, and always tears both down. Run the whole script under the shared lock from the machine notes (`flock -w 1800 .../run/sandbox.lock`), in the background if it could pass 10 minutes.

Use made-up people and `.invalid` or `example.com` addresses only. Leave City empty at sign-up: the field asks an outside service. Never open app.openpb.org for any of this.

Steps to drive, with what the source says to expect:

1. Create an account at `/account/signup` (two screens), then open the link in the email. The sandbox worker prints emails to its log.
2. Find the player's OPEN Code on Home, with its copy button.
3. Settings, "Become an organizer" (`/organizer/new`): enter a name, "Create organizer". The app then opens "Apply for verification", which asks for two-factor first.
4. Turn on two-factor: Settings, "Password and security", "Two-factor authentication" (`/profile/two-factor`). Work out the code from the shown secret in the script.
5. Create a club (Settings, "Create a club", `/clubs/new`), then on its "Organizers" page enter the organizer's OPEN Code and "Allow organizer". The organizer's code starts with `G` and is on Organize.
6. Fill in "Apply for verification" and "Send for review".
7. Verification is a moderator's act, with no screen in the app. In the sandbox, stand in for the moderator with `manage.py shell` in the web container, calling `apps.clubs.services.verify_organizer` with `evidence_level="basic"` and a separate staff actor. Record this step as "stood in for", not "followed".
8. Organize, "New Event", "Create Event".
9. On the Event, "Upload results": choose a file, the game target, open "Win by and score cap", set win by 1 and a score cap, and "Check the file". Note the review: "Nothing is recorded yet.", the tabs "Ready", "Duplicates", and "Can't record", "Record N matches", and "Cancel".
   - Build the file from the template's header with the seeded players' OPEN Codes, dated within the last 30 days.
   - Check a file with cap 15 and target 11 that has rows of 15-14, 16-14, and 15-12, and note the codes and messages. Check that a cap not above the target is refused on the form.
   - Check one with win by 1: 12-11 passes and 13-11 fails.
10. "Record", confirm two-factor if asked, and read the report. Note when the app asks.
11. Open the Event again, find "Uploads", open the upload, and note what the page shows: "Matches", "Rows that failed", "Report".
12. "Void this upload", a reason, "Void the upload", wait for "The void finished", and note the link to upload the right file.

If a step cannot be driven after three honest attempts, read it in the source and mark it "read".

If the drive shows a defect in the app, do not work around it on the page. Report it to the coordinator.

What the drive changed in this plan:

- After the first sign-in the app offers a passkey. The script chose "Not now". The page does not mention it.
- The app asked to confirm "it's you" once, for the password, when two-factor was turned on. It did not ask for a code at "Send for review", "Record", or "Void the upload", because the last confirmation was minutes old. So those prompts are read, not followed, and the page keeps its sentence that OPEN "may" ask again.
- The page names what needs two-factor sign-in (apply, create Events, upload) instead of "everything an organizer does after that". The club's admin needs it too, and the page says so.
- The verification form also asks the organizer to confirm three statements, and needs the club's OPEN Code, which starts with `C`. The page lists both.
- Simple view has no OPEN Code on Home. "Your players" says how to go back to the standard view. Followed in a second drive.
- Only the member who uploaded a file sees why its rows failed. The page says so. A second member opened the upload in the second drive. That member was added in the shell, not by an invite.
- The app shows reasons in words, never the codes, and has no "Record" button when no row is ready. The page says both.
- The setup section says that a new organizer starts in a trial period, and links what the report says about it.
- Review changed how the page explains a duplicate. "What the report says" is the one definition, and "Check a file first" links it. Read in the backend, not followed.
- After #52 merged, the intro also says that the organizer must be verified, as `pages/getting-approved.md` does, and the setup section gives `info@openpb.org` for help.
- The check happens on the upload form, so the quick start has one more step: check, review and record, then the report.

### 2. Tests first

In `tests/test_results_csv.py`:

- Parametrize `test_a_page_without_a_code_the_backend_table_omits_fails` over `not_won_by_two`, `above_score_cap`, and `capped_score_unreachable`. The fixture page needs a row for each.
- Extend `test_the_real_page_explains_a_game_not_won_by_two` to the two new codes.
- Add a test that neither real page contains "no choice yet" or "does not offer this choice yet".

See them fail, then freeze them.

### 3. The check

Add `above_score_cap` and `capped_score_unreachable` to `CODES_BACKEND_TABLE_OMITS`, and say in the comment that `_game_issue` returns them for a file uploaded with a score cap. Leave `csv_format_sha256` alone.

### 4. `pages/submission-format.md`

- **Win by.** "1 or 2 points. The default is 2."
- **Score cap.** Keep the definition and "The default is no cap." Drop the last sentence.

### 5. `pages/match-results-csv.md`

Write for a club owner with no developer. Use the labels the app shows, in bold. Plain, short sentences.

- **Intro.** After the first paragraph: you need no partner application, no API key, and no developer. An application is only for software that sends matches or reads ratings through the API (link `getting-approved.md`).
- **New section "Before you start"**, above "Quick start". A numbered list, each step with a link to its screen on `https://app.openpb.org`:
  1. Create an account (`/account/signup`) and confirm your email address.
  2. Create your organizer (`/organizer/new`; in the app, Settings, then "Become an organizer"). An organizer is the league, club, or group that runs the events.
  3. Turn on two-factor sign-in (`/profile/two-factor`). OPEN needs it for everything an organizer does after that.
  4. Have a club allow your organizer. An admin of the club enters your organizer's OPEN Code, which starts with `G`, on the club's Organizers page. If the club is not on OPEN yet, create it (`/clubs/new`).
  5. Apply for verification from Organize (`/organizer`). List what the form asks for: links to public event listings, how many events and matches, how you send results, and the club's OPEN Code. A moderator reviews it, may ask a question, and there is no set time for a decision.
  6. Create the Event once you are verified: Organize, "New Event", with the start and end dates.

  Then one sentence for somebody who joins an existing organizer: an admin invites you, you turn on two-factor sign-in, and you may have to wait before you can upload.
- **New subsection "Your players"** under it. Every player needs their own OPEN account. OPEN cannot take a row for a player without one. The app calls the OPEN player ID an "OPEN Code". A player finds it on Home in the app after signing in, next to a copy button. It starts with `P`.
- **Quick start.** Step 1 points to "Your players". Steps 4 and 5 become: open Organize, choose "Upload results" on the Event, choose the file and options, "Check the file", read the review, "Record", and read the report.
- **Scores.** Replace the wrong sentence. State the default rule (target 11, win by 2: 11-4, 11-9, 13-11 valid, 11-10 and 15-10 not). Then win by 1: with target 11, 11-10 and 12-11 are valid and 13-11 is not. Then a score cap: the game ends at the cap, so with target 11, win by 2, and cap 15, 15-14 and 15-13 are valid, and 16-14 and 15-12 are not.
- **What you choose when you upload.** Add "Win by" (2 unless you change it) and "Score cap" (optional, above the game target). Say they are behind "Win by and score cap" on the form. Matches played by different rules need a file each.
- **Error table.** Add rows for `above_score_cap` and `capped_score_unreachable`. Reword `not_won_by_two` (only when win by is 2) and `played_past_target` (the winner did not win by exactly the win by margin), with "or choose the right options".
- **Check a file first.** The app always checks a file before it records it. Give its steps, then keep the paragraphs about what a check means, adjusted. Move the operation to the end of the section, after "For developers:".
- **See an Event's files.** App steps first (Organize, the Event, "Uploads", one upload), then the existing facts, then the two operations after "For developers:".
- **Void a file.** App steps first ("Void this upload", the reason, "Void the upload", wait for it to finish), then the existing conditions, then the operation after "For developers:".
- Keep every other sentence. Keep the words "trial period": #55 rewords them.

Do not copy how long a trial or a new member's wait lasts, or how many matches end a trial (`CONTRIBUTING.md`, "The pages about working with OPEN"), even though the app shows some of them.

### 6. Gate

`uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, and `uv run python -m collection_check` with `openapi`, `skill`, `csv`, and `pages`. The `sandbox` and `example` checks do not read these files, so CI runs them.

## Risks

- **The page describes a screen that has moved on.** The app deploys on its own schedule. The page uses the labels at `aaa22880` and links by address. No check reads them later. The PR and `CONTRIBUTING.md` say so.
- **Unreleased behavior.** Frontend `main` is ahead of production. Only `aaa22880` counts.
- **The local sandbox differs from production.** Emails print to a log, and a moderator step is stood in for. The PR says which steps.
- **Two pages in work elsewhere.** #52 changes `pages/getting-approved.md`, which this plan only links. #49 changes the status banner, not these pages. #55 rewords "trial period" here later, and #53 links this page.
- **The club step.** The issue does not list it. The app's form says a moderator can verify an organizer only when a club it names has allowed it, so leaving it out would strand a reader at "get verified".

Not done: no change to the backend's `docs/csv-format.md`, no change to the template, and no new screenshots on the page.

## Proof

- Criteria 1 and 2: the tests in step 2, and `collection_check csv`.
- Criteria 3 to 6: the drive in step 1, compared line by line with the page.
- Criterion 7: the table in the PR.
- Criterion 8: `builder` runs a strict build, which fails on a link to a missing anchor.
- Live drive of the result: serve the built `site/`, open both pages, and follow each new link's target against the routes at `aaa22880`.

Measured on the default branch (5f7c551):

- `grep -nE "no choice yet|does not offer this choice yet" pages/*.md pages/guides/*.md`: three matches, `match-results-csv.md:84` and `submission-format.md:515` and `:516`. So the phrase test fails before the fix.
- `grep -cE "above_score_cap|capped_score_unreachable" pages/match-results-csv.md`: 0. So the two code tests fail before the fix.

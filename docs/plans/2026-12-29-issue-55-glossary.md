# Plan: Add a glossary and clear up confusing words (issue #55)

Risk tier: High. It is docs text and tests only, but it starts at Low and rises twice: no unit test can show that a reader with no coding background understands the words or that each sentence is true, and it changes existing text in more than a few files. It touches no API, credential, workflow file, or signature check.

Approval: approved on 2026-12-29 by the orchestrator of the backlog run, under the delegation the owner gave it for High plans that change only docs and tests. It asked for two changes, which are in this text: the full name "new organizer review period" at first use, told apart from the moderators' review, and an email sentence that holds in ordinary cases.

Domain skills:

- humanizer: invoke, on the new sentences, within the wording rules below.
- frontend-design, impeccable, a11y-debugging: not applicable, because the page uses the site's theme and adds no new markup. The live drive checks the page at phone width.
- Django, Celery, allauth, FastAPI, React, Expo, email, and Claude API skills: not applicable, because only Markdown, the navigation, and two Python test files change.

## Acceptance criteria

1. The site has a page "Glossary" at `/glossary/`, after Start here in the navigation, in `/llms.txt`, with one entry of a few plain sentences for each term, in alphabetical order.
2. It covers every term the issue lists, except "provenance", which Home stops using, and the words from the issue's comment. The issue's "production", "Scope Set", and "trial period" are entries or named in one.
3. Home, Start here, Getting approved, Match results CSV, and How OPEN treats submitted matches link a term to its entry on first use, where the page does not already link the word or explain it on the spot.
4. The CSV page says that an "OPEN player ID" is the player's OPEN Code.
5. Getting approved, How OPEN treats submitted matches, and the CSV page say "review period" and name the API's term, "trial period", once each. The submission format and the error codes page do not change.
6. The integration guide's heading is "Adding OPEN to an existing integration", its link on the contents line follows, and "Sending each match to both systems" does not change.
7. The CSV page answers what test readers asked: where to choose UTF-8, how big 1 MiB is, how a player confirms a match and that OPEN emails them, how one person who runs both a club and a league sets up, and what to do with no public page for events. "Void" and "withdraw" are told apart.
8. The pilot is described only in the words that Home, Start here, and `overrides/main.html` use. No rating is called provisional. No other rating system is named.
9. The build passes with the guides published and with them held. `llms-full.txt` stays under 500,000 bytes, and the glossary is under 10 KB.
10. No heading on Start here, How OPEN treats submitted matches, Getting approved, or the CSV page changes, because other pages and issue #56 use them.

## Decisions

- **"Review period"** replaces "trial period". The issue suggests "new organizer review period". An application has one too, so the shared name is "review period". At first use, each page says "new organizer review period" or "new application review period", and that it starts after OPEN has verified the organizer or approved the application, because the pages also use "review" for what moderators do before that. "Review period" alone is fine after that. The glossary says that it is neither the pilot nor that review. "Newly verified Organizer" stays where the page has it, because #56 uses it.
- `pages/guides/sandbox.md`, `pages/guides/integration.md`, `pages/versioning.md`, and the skill keep "trial period". They are for developers, link the submission format, and are not in the issue's list.
- Each term is a heading, so that a link can point to it.
- Checked in the code. Backend v0.3.0: the first letters of an OPEN Code (`apps/public_ids/codes.py`); a pending match from a new organizer, single or in a file, asks each player with an active account by email to confirm, with a link to the match. The email waits for an hourly run, or for the next day when the daily email budget is used up. It is dropped when somebody on the player's team has confirmed already, and the player cannot turn it off. So the pages say "normally" (`apps/matches/notices.py`, `apps/matches/digest.py`, `templates/matches/email/confirmation_request_message.txt`); the verification form needs 1 to 5 `https` links to public listings of past or upcoming events (`apps/clubs/schemas.py`). App at `aaa22880`, the live commit: the player confirms the score on the match's page (`status-panel.svelte`), a match that waits for the player's team has the tag "Needs your confirmation" in their matches (`features/matches/format.ts`, `match-row.svelte`), Settings says that emails asking to confirm a match are always sent (`features/players/email-copy.ts`), and the form refuses to be sent with no link (`verification-copy.ts`). These were read in the source and not driven in the app.
- OPEN emails a confirmation request only for a match that an organizer or an application sent, never for a match that a player reported (backend v0.3.0 `apps/matches/services.py`, ADR 0013). So the pages and the glossary name the sender.
- The names of the Excel and Google Sheets choices are from general knowledge of those programs. Two web searches confirmed that Google Sheets saves CSV files as UTF-8, and found no Microsoft page with the exact Excel label. So the page says "current versions of Excel".

## Files that change

- `pages/glossary.md` (new, CC BY 4.0 like the other explaining pages)
- `pages/index.md`, `pages/start-here.md`, `pages/getting-approved.md`, `pages/match-results-csv.md`, `pages/submitted-matches.md`, `pages/guides/integration.md`
- `mkdocs.yml` (navigation)
- `tests/test_pages.py`
- `tests/test_build.py` (two Home tests, see "Tests", and one for the CSV page's steps)
- `CONTRIBUTING.md` (one short section)

Not `CLAUDE.md`: its list of pages is the owner's to change, and the run's report proposes the wording.

## Order of work

1. In `tests/test_pages.py`, add `"pages/glossary.md"` to `NOTICE_COPIES` in alphabetical order, and add the two tests under "Tests" below. They fail. This is new text and not a defect, so nothing is frozen.
2. Add `pages/glossary.md` with the text below, and `- Glossary: glossary.md` after `- Start here: start-here.md` in `mkdocs.yml`.
3. Make the edits below, page by page. Keep every other word.
4. In `CONTRIBUTING.md`, after "## The Start here page", add:

   > ## The glossary
   >
   > `pages/glossary.md` says what the site's words mean, in plain sentences and in alphabetical order. Each term is a heading, and other pages link to it, so keep the headings. Keep an entry short and link the page that has the full rule. When a page for non-technical readers uses a new term, explain it there or link its entry on first use. Say "new organizer review period" or "new application review period" at first use on those pages, then "review period", so that nobody takes it for the moderators' review. Name "trial period" once (the API's term; the OPEN app says "trial"): `pages/submission-format.md` and `pages/error-codes.md` follow the backend's words. Do not link a guide from the glossary, except inside a guide block.

5. Commit with sign-off. Then the gate and the live drive.

### Tests

- `test_the_glossary_is_in_alphabetical_order`: the `## ` headings of `pages/glossary.md`, compared with `str.casefold`, are sorted, unique, and not empty.
- `test_a_plain_page_names_the_trial_period_once`: for each of `pages/getting-approved.md`, `pages/match-results-csv.md`, and `pages/submitted-matches.md`, remove link targets (`\]\([^)]*\)`), then the word `trial` (any case) appears exactly once, in "trial period".
- Found by the gate: `test_the_home_page_compares_every_option` and `test_the_home_page_links_every_resource` in `tests/test_build.py` read the HTML of Home, where the options table and the resource list now hold glossary links. The first now compares the text of each option's name, and the second leaves out links to glossary entries. What they check stays the same: the options, and the resources, in order.

### Edits

A link below is written `[text](glossary.md#anchor)`. An edit adds the link to the words already there unless it says otherwise.

**`pages/index.md`**

1. "**New to OPEN? Read [Start here](start-here.md).** It explains ... You need no technical background." Add after it, in the same paragraph: "The [glossary](glossary.md) says what the words on this site mean."
2. In the options table, first uses only: `**Upload a [CSV file](#csv-file)**`, `each player's [tokens](#access-token)`, `OPEN verifies your [organizer](#organizer)`, `every player's [OPEN Code](#open-code)`, `**Show a [rating card](#rating-card)**`, `[Production](#production) access` and `[Log in with OPEN](#log-in-with-open)` in the rating card row, `**[Webhooks](#webhook)**`, `A developer who knows [OAuth](#oauth)`.
3. The bullet "To show ratings before cards are on": `its [reliability](#reliability)`.
4. "Send matches" under "What a developer builds": `corrections, and [voids](#void)`.
5. "Request collection" under Resources: `the partner [API](#api) requests, ready to run against the [sandbox](#sandbox)`. "API reference" there: `every operation and [schema](#schema)`.
6. "The pilot": `[Confirmed](#confirmed) matches sent during the pilot`, in the bullet "Matches carry over".
7. "Why partner with OPEN": `the [rating spec](#rating-spec) is published`.
8. "What is here": after the Start here item, add `- [Glossary](glossary.md): what the words on this site mean, in plain sentences.` In the submission format item, `the one match [payload](#payload)` and `[endpoints](#endpoint)`. In the API reference item, `that release's [OpenAPI document](#openapi-document)`, and replace "The build checks each document's provenance before it publishes it." with "Before the build publishes a document, it checks that OPEN's own release process signed it."
9. "Working with OPEN": `what each [scope](#scope-and-scope-set) lets your application do`.
10. The guides list: `install a Python or TypeScript [client](#client-library)`, and `install a [skill](#agent-skill)`.

**`pages/start-here.md`** (small edits only, because #56 adds a diagram to it)

1. End of the intro paragraph, add: "The [glossary](glossary.md) has each word again, in one place."
2. First uses: `as long as it is [confirmed](#confirmed)`, `The [sandbox](#sandbox) is a practice copy`, `Each player then has an [OPEN Code](#open-code)`, `an [organizer](#organizer) that OPEN has verified`, `A [club](#club) on OPEN must also allow`, `for [Log in with OPEN](#log-in-with-open)`, `OPEN's [moderators](#moderator)`.

**`pages/getting-approved.md`**

1. First uses: `OPEN's [moderators](#moderator)`, `the [production](#production) [API](#api)`, `only an [Organizer](#organizer) that OPEN has verified`, `Never email a [client secret](#client-id-and-client-secret), an [access token](#access-token)`, `to run the [sandbox](#sandbox)` (the paragraph "Build and test first"), `**Turn on [two-factor authentication](#two-factor-sign-in)**`, `[Redirect URIs](#redirect-uri), if you will use [Log in with OPEN](#log-in-with-open)`, `OPEN's [rating cards](#rating-card)`, `10 exact https [origins](#origin)`, `[Confirmed](#confirmed) matches stay in OPEN`, `also [voids](#void) your matches`, `**Submitting matches with no [Event](#event).**`. "Scope Set" already links the scopes page.
2. "Your application then starts in a trial period, when its matches wait for the players. The [submission format](...) says what it allows and how the trial ends." becomes "Once it is approved, your application starts in a [new application review period](glossary.md#review-period), when its matches wait for the players. The [submission format](submission-format.md#matches-with-no-event) calls it the trial period, and says what it allows and how it ends."

**`pages/submitted-matches.md`** (keep the headings, because #56 adds a diagram to it)

1. First paragraph: `verified [Organizer](#organizer)`, `disputed, [held](#held), or [voided](#void) later`.
2. In the status table, `voided`: "Withdrawn, or replaced by a correction. It stays on record." becomes "Cancelled, or replaced by a correction. It stays on record."
3. `A match for a verified Organizer's [Event](#event)`.
4. "**A match for an Organizer in its trial period** starts as `pending`. ... an OPEN moderator releases it." becomes "**A match for an Organizer in its [new organizer review period](glossary.md#review-period)**, which begins when OPEN verifies it, starts as `pending`. ... an OPEN [moderator](glossary.md#moderator) releases it."
5. "while your application is in its own trial period" becomes "... its own review period". "After the trial, most are confirmed" becomes "After that period, most are confirmed".
6. "Every newly verified Organizer has a trial period, and so does every application newly approved to submit matches directly. It is the same step for everyone and not a penalty." becomes "Every newly verified Organizer has a review period, and so does every application newly approved to submit matches directly. The submission format calls it the trial period. It is the same step for everyone and not a penalty."
7. After "If nobody confirms a pending match within 30 days ...", nothing changes. Before that paragraph, add: "When a match that an Organizer or an application sent has to wait for its players, OPEN normally emails each of them a link to it, where they confirm or dispute the score. The match is also in their matches in the OPEN app, marked **Needs your confirmation**, until somebody on their team confirms it."
8. "The people behind each match can [vouch](#vouch) for it. After your application's trial, you can" becomes "... After your application's review period, you can".
9. "After the trial period, a player's report" becomes "After the review period, a player's report". The link text "after the trial period" becomes "after the review period", and its target stays.
10. Disputes: `The player [withdraws](#withdraw) it.` "during its trial period" becomes "during its review period". "after your application's trial, you can void" becomes "after your application's review period, you can void".
11. "For an Organizer in its trial period, for a match recorded during it, and for a match with no Event while your application is in its trial," becomes the same with "review period" twice.
12. "During your application's trial, you cannot" becomes "During your application's review period, you cannot".
13. `This is a [replay](#replay).` `its own [OPEN Code](#open-code)`, under Corrections and voids.
14. "Organizer verification, then a trial period" becomes "Organizer verification, then a review period".

**`pages/match-results-csv.md`** (Apache-2.0, as now; its headings and tables of codes stay)

1. First uses: `[Organizers](#organizer) can send`, `no [API key](#api-key)`, `through the [API](#api)`, `create [Events](#event)` ("After that, you only create Events and upload files"), `**Turn on [two-factor sign-in](#two-factor-sign-in).**`, `separate from a [club](#club) on OPEN` (the sentence that edit 2 adds), `your organizer's [OPEN Code](#open-code)`, `OPEN may [void](#void) your results`, `A [moderator](#moderator) reads it`, `counted in [UTC](#utc)` (Dates), `The people behind both matches [vouch](#vouch) for them` (`possible_duplicate`), `[holds](#held) both as possible duplicates`.
2. Step 2, after "An organizer is the league, club, or group that runs the events.", add: "It is separate from a club on OPEN, so if you run both a club and a league, you create a club and an organizer."
3. Step 4, "That can be you." becomes "That can be you: if you run the club too, create it and allow your own organizer."
4. Step 5, the item "links to public pages that list your events, at least one," becomes "links to public pages that list your past or upcoming events, at least one, each starting with `https://`,". After the list, as a paragraph in step 5: "You cannot send the form without a link. If no public page lists your events, put one up first, or email `info@openpb.org` and ask what you can use." Leave a blank line after it, or Markdown puts step 6 inside step 5. `test_the_csv_page_shows_each_setup_step_in_its_own_item` in `tests/test_build.py` checks this.
5. "A newly verified organizer starts in a trial period. Its matches do not count until a player on each team confirms them or a moderator releases them." becomes "A newly verified organizer starts in a [new organizer review period](glossary.md#review-period), which the OPEN app and the API call a trial period. Its matches do not count until a player on each team confirms them or a moderator releases them." Then a new paragraph: "OPEN normally emails each player a link to the match, where they confirm or [dispute](glossary.md#dispute) the score. The email can take an hour or more, and players cannot turn it off. The match is also in their matches in the OPEN app, marked **Needs your confirmation**, until somebody on their team confirms it."
6. Your players: "This page says "OPEN player ID". The app calls it the player's **OPEN Code**." becomes "An OPEN player ID is the player's **OPEN Code**. This page and the file use the first name, and the app uses the second."
7. Quick start, step 1: "Get the OPEN player ID of every player in your results." becomes "Get the OPEN player ID of every player in your results. That is their OPEN Code."
8. Quick start, step 3: "Save the file as CSV, with UTF-8 encoding." becomes "Save the file as CSV, with [UTF-8](glossary.md#utf-8) encoding. In current versions of Excel, choose the file type **CSV UTF-8** when you save. Google Sheets always uses UTF-8 when you download a CSV file."
9. The file: "up to 1 MiB" becomes "up to 1 MiB (about 1 million characters)". In the whole-file section, "larger than 1 MiB" stays.
10. "There are two exceptions ...: while your organizer is in its trial period," becomes "... its review period,". "While an organizer is in its trial period, its recorded matches" becomes "While an organizer is in its review period, its recorded matches".
11. Void a file: "during your organizer's trial period" and "During your organizer's trial period" become the same with "review period".

**`pages/guides/integration.md`**

1. The heading becomes "## Adding OPEN to an existing integration".
2. On the contents line, `[moving an existing integration](#moving-an-integration-from-a-standard-external-rating-system)` becomes `[adding OPEN to an existing integration](#adding-open-to-an-existing-integration)`.

### The page

````markdown
---
description: What the words on this site mean, in one or two plain sentences each, for clubs, leagues, and developers who are new to OPEN.
---

# Glossary

What the words on this site mean. If you are new to OPEN, read [Start here](start-here.md) first.

## Access token

A temporary pass that software sends with its requests to OPEN's API. It lasts one hour.

## Agent skill

Instructions that teach an AI coding assistant one job, such as sending matches to OPEN.

## API

The way software talks to OPEN, for example to read ratings or send matches. You do not need it to upload a CSV file.

## API key

A secret code that some services give to software. OPEN does not use one: an application has a [client ID and client secret](#client-id-and-client-secret) instead.

## Application

Software that is registered with OPEN to use the API. This site also says "partner application" and "app".

## Client ID and client secret

An application's name and password for the API. You can share the client ID (`client_id`), but never the client secret.

## Client library

Ready-made code that a developer adds to an app, so that they write less of their own to use the API.

## Club

A place or group where people play. On OPEN, a club does not send results: it allows an [organizer](#organizer) to run events for it.

## Confirmed

A confirmed match is one that players on both teams agree with, or that OPEN trusts. When a match that an organizer or an application sent waits for its players, OPEN normally emails each of them a link to it. A match that waits for a player's team is also in that player's matches in the OPEN app, marked **Needs your confirmation**. See [Who confirms a match](submitted-matches.md#who-confirms-a-match).

## CSV file

A spreadsheet saved as plain text. OPEN's has [one row for each match](match-results-csv.md).

## Dispute

A player's statement that a match they are in is wrong. The match does not count until the dispute ends. See [Disputes](submitted-matches.md#disputes).

## Endpoint

One address in the API, for one kind of request. The token endpoint is the one that gives out access tokens.

## Event

A tournament, a league, or other organized play, with a start date and an end date. An organizer creates it on OPEN and sends its matches under it.

## Held

A held match may be a copy of another one. It does not count until that question is settled. See [Duplicates](submitted-matches.md#duplicates).

## Log in with OPEN

The way a player connects their OPEN account to an app. The player signs in to OPEN and agrees, and the app never sees their password.

## Moderator

One of the volunteers who look after the network. Moderators review organizers and applications.

## OAuth

The common standard behind Log in with OPEN and access tokens.

## OPEN Code

The ID that OPEN gives to each player, organizer, club, Event, and match. The first letter says which: `P` is a player, `G` an organizer, `C` a club, `E` an Event, and `M` a match. The CSV page's "OPEN player ID" is the player's OPEN Code, such as `P-7K3M-QX9H`.

## OpenAPI document

A file that lists every request an API takes and every answer it gives, in a form that tools can read.

## Organizer

The league, club, or group that runs events and sends their results. One person can be an organizer too. An organizer and a [club](#club) are separate on OPEN: the club allows the organizer to run events for it, and then OPEN can verify the organizer. If you run both, you create both. See [Before you start](match-results-csv.md#before-you-start).

## Origin

The start of a website's address, with no page after it, such as `https://www.example.org`.

## Payload

The data inside a request, such as the players and scores of one match.

## Pending

A pending match is on record and waits for its players to confirm it. It does not count yet.

## Pilot

The first time that leagues and partner apps send real match results to OPEN. No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. See [The pilot](index.md#the-pilot).

## Production

The real OPEN, with real players and matches. The [sandbox](#sandbox) is the practice copy.

## Rating

A number that says how well somebody plays. OPEN works it out from the results of their matches.

## Rating card

A small panel that OPEN provides for web pages. It shows a player's rating, its label, and its reliability. See [What you may show players](index.md#what-you-may-show-players).

## Rating spec

The published document that says how OPEN works out ratings.

## Redirect URI

The address in your app that a player comes back to after Log in with OPEN.

## Reliability

How sure OPEN is of a rating.

## Replay

Working out the ratings again from every match that counts, for example after a match is corrected. A player's rating can change this way when they have not played.

## Review period

The time after OPEN verifies an organizer, or approves an application to send matches with no Event. In that time, the organizer's matches, or the application's matches with no Event, wait for the players to confirm them. The OPEN app calls it a trial, and the API calls it a trial period. It is neither [the pilot](#pilot) nor the moderators' review of a request. See [Who confirms a match](submitted-matches.md#who-confirms-a-match).

## Sandbox

A practice copy of OPEN, with made-up players, that a developer runs on their own computer.

## Schema

The list of fields in one kind of request or answer, and what each may hold.

## Scope and Scope Set

A scope is one thing an application may do, such as read ratings. A Scope Set is the group of scopes that OPEN approved it for. See [The scopes](scopes.md#the-scopes).

## Two-factor sign-in

Signing in with your password and a second proof, such as a code from an app on your phone. It is also called two-factor authentication.

## UTC

The world's standard time. OPEN counts days in UTC, so its day can end some hours before or after yours.

## UTF-8

The usual way to save text so that every letter reads correctly, accents included. [Quick start](match-results-csv.md#quick-start) on the CSV page says how to choose it.

## Void

To void a match is to cancel it. It stays on record and does not count. To take back a dispute is to [withdraw](#withdraw) it.

## Vouch

To tell OPEN that a [held](#held) match is a separate match, not a repeat of another one. A vouch cannot be undone.

## Webhook

A message that OPEN sends to an app's server when something changes, so the app does not have to keep asking.

## Withdraw

A player withdraws their own dispute when they no longer say that the match is wrong. This does not [void](#void) the match.
````

## Risks

- **A definition that is not true.** The riskiest part. Each entry reuses the words of the page that has the full rule, or was checked in the code (see Decisions). An entry that leaves out a condition links that page.
- **Conflict with #56,** which adds diagrams to three of these pages. The edits stay inside sentences and rename no heading.
- **Too many links.** Only first uses are linked, and a page that already links or explains a word keeps that.
- **Old links to the renamed heading.** Nothing in this repository links it but the contents line. A link from outside still opens the guide, at the top.
- **The held build.** The glossary links no guide, so it stays valid with `guides.publish = false`.

Not done: no check that every term on every page has an entry, because review does that better than a word list. No tooltip or automatic linking, because it needs new code.

## Proof

- Criterion 1: `test_the_glossary_is_in_alphabetical_order`, `test_every_page_in_pages_is_in_the_nav` in `tests/test_pages.py`, and the built `site/glossary/index.html` and `site/llms.txt`.
- Criterion 5: `test_a_plain_page_names_the_trial_period_once`, and `git diff --stat origin/main` with no change to the submission format or the error codes page.
- Criterion 8: `NOTICE_COPIES` and the existing word tests.
- Criteria 3, 6, and 10: the strict build fails on a link to an anchor that does not exist. `git diff origin/main` shows no changed heading except the integration guide's.
- Criterion 9: `tests/test_build.py` for the size limit, and a build with the guides held.
- Criteria 2, 4, and 7: review, and the live drive.

Measured on `origin/main` (4e87ca0): the word `trial`, outside link targets, is on Getting approved 2 times, on the CSV page 5 times, and on How OPEN treats submitted matches 13 times. `llms-full.txt` is 469,408 bytes. These two counts were made with a script and a build of that commit.

Live drive: serve `site/`, open `/glossary/`, `/`, `/start-here/`, `/match-results-csv/`, `/getting-approved/`, and `/submitted-matches/`, follow glossary links from each to the right entry, and check `/glossary/` and the options table on Home at 390 px width with no sideways page scroll. As the edge path, build with the guides held and check that `/glossary/` and its links still work.

# Plan: Add a plain "Start here" page (issue #53)

Risk tier: Medium. One new docs page with its navigation entry, one test list entry, and one line in `CONTRIBUTING.md`. It starts at Low and rises one tier, because no unit test can show that a reader with no coding background understands the page or that each statement is true. It adds a page and changes no behavior, API, or credential, so High is not reached.

Approval: approved as written on 2026-12-29 by the orchestrator of the backlog run, under the delegation the owner gave it for Medium plans.

Domain skills:

- humanizer: invoke, on the page's text, within the wording rules below.
- frontend-design, impeccable, a11y-debugging: not applicable, because the page uses the site's existing theme and no new markup. The live drive checks the table at phone width.
- Django, Celery, allauth, FastAPI, React, Expo, email, and Claude API skills: not applicable, because only Markdown prose and one test list change.

## Acceptance criteria

1. The site has a page "Start here" at `/start-here/`, second in the navigation after Home, and listed in `/llms.txt`.
2. It covers, in this order: what OPEN is and is not yet; what the pilot is; which option fits; what is needed first, including an OPEN account for every player; the rating card as the recommended way for apps to show ratings, on a player's profile, once the player has signed in with OPEN and connected their account; what happens next and whom to email; a short FAQ; a short note to forward to a developer, with links to the quick start and the sandbox.
3. It says once, plainly, that partners may use other rating systems too and that OPEN does not ask to be the only one.
4. It says that rating cards are off in production for now, where it recommends the card.
5. It repeats the status notice word for word, is in `NOTICE_COPIES`, links [The pilot](../../pages/index.md) on Home, and does not name the pilot's month.
6. Each term is explained the first time or left out: rating, reliability, moderator, organizer, confirmed match, sandbox, CSV, OPEN Code, rating card, Log in with OPEN.
7. It names no other rating system, invents no partner, number, or quote, does not say how many partners OPEN has or needs, never uses the word "provisional", and does not suggest that match quality is relaxed. It links the pilot notice.
8. It reads well, and the build passes, with the guides held (`guides.publish = false`).
9. Fresh reader test: a new agent that sees only the non-technical pages can say what OPEN and the pilot are, whether their matches count later, which option they would choose, and their next step.

## Files that change

- `pages/start-here.md` (new, CC BY 4.0 like the other explaining pages)
- `mkdocs.yml` (navigation)
- `tests/test_pages.py` (`NOTICE_COPIES`)
- `CONTRIBUTING.md` (one short section on the page)

## Order of work

1. Add `"pages/start-here.md"` to `NOTICE_COPIES`, in alphabetical order (after `pages/scopes.md`). Run `uv run pytest tests/test_pages.py`: it fails, because the page does not exist. This is a new feature and not a defect, so nothing is frozen.
2. Add the page with the text below, and `- Start here: start-here.md` after `- Home: index.md` in `mkdocs.yml`. The tests pass.
3. In `CONTRIBUTING.md`, before "## The submission format", add:

   > ## The Start here page
   >
   > `pages/start-here.md` is for readers with no coding background. Explain each term the first time, or leave it out. Keep its headings: other pages link them. It repeats facts from other pages and from the pilot notice in short form, so when a fact changes, check this page too. A short form must keep the condition that applies to a newcomer, or link the full rule instead of repeating it. Link a guide from it only inside a guide block.

4. Commit steps 1 to 3 together, with sign-off. Then the gate and the live drive.

The headings are stable names that #54, #55, and #56 link or build on: "What OPEN is", "What the pilot means", "Choose an option", "What you need first", "Show ratings in your app", "What happens next", "Questions and answers", "A note for your developer".

### The page

````markdown
---
description: A plain introduction to OPEN and its pilot for club owners, league organizers, and founders, with which option fits you, what you need first, and what to do next.
---

# Start here

This page is for people who run a club, a league, or an app that players use. You need no technical background to read it.

## What OPEN is

OPEN, the Open Pickleball Evaluation Network, is a free pickleball rating network run by volunteers. A rating is a number that says how well somebody plays. OPEN works it out from the results of their matches. Next to each rating, OPEN shows its **reliability**: how sure OPEN is of that number.

No company owns OPEN, and its code and its rating method are public. Results from every club, league, and app that sends them count toward the same ratings.

**What it is not yet:** OPEN is in early development, and it has no official ratings yet. Players can already record matches in the OPEN app, and the ratings they see there are pilot ratings.

## What the pilot means

The pilot is the first time that leagues and partner apps send real match results to OPEN. [Home](index.md#the-pilot) says when it opens.

!!! warning "Pilot ratings only"

    No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do.

In other words:

- **Your matches count later.** A match you send during the pilot also counts toward official ratings once those start, as long as it is confirmed. Confirmed means that players on both teams agree with the result, or that OPEN trusts whoever sent it. When you are new, your matches wait for the players first.
- **The ratings can change.** Please do not use a pilot rating to decide who can enter an event.
- **Practice matches never count.** The sandbox is a practice copy of OPEN, with made-up players, that a developer runs on their own computer.
- **Results stay on record.** A wrong match can stop counting, but OPEN keeps the record of it.

## Choose an option

| Option | Choose it if | Who does the work |
| --- | --- | --- |
| **Upload a CSV file** | You run a club or a league, and you have your results in a spreadsheet. A CSV file is a spreadsheet saved as plain text. | You. No developer needed. |
| **Show a rating card** | You have an app or a website where players have a profile, and you want to show their rating there. A rating card is a small panel that OPEN provides for web pages. | A web developer |
| **Read ratings** | You want the rating numbers inside your own screens. | A developer |
| **Send matches from your software** | Your software already holds the results, and you want it to send them to OPEN by itself. | A developer. This is the most work. |

You can use more than one. If you have no developer, upload a CSV file.

## What you need first

**For every option, each player needs their own OPEN account.** OPEN cannot take a match when one of its players has none, and it has no rating for somebody without an account. Players [sign up](https://app.openpb.org/account/signup) for free and must be 13 or older. Each player then has an OPEN Code, such as `P-7K3M-QX9H`, which tells OPEN who played.

**To upload a CSV file,** you also need an organizer that OPEN has verified. An organizer is the league, club, or group that runs the events. A club on OPEN must also allow your organizer. If you run the club too, you create both and allow it yourself. You create your organizer in the OPEN app, and [Before you start](match-results-csv.md#before-you-start) has each step. One rule to know early: no player in your events may be under 13.

**For the other three options,** you also need a developer, and OPEN's approval for your app. [Getting approved](getting-approved.md) is written for your developer. To send matches, you also need permission from each organizer whose results you send.

**A rating card needs a second approval,** for Log in with OPEN. That is how a player connects their OPEN account to your app. Your developer [asks for it separately](getting-approved.md#approvals-you-ask-for-separately).

## Show ratings in your app

We recommend OPEN's rating card, on a player's profile in your app. It shows the player's current rating, with the label "Pilot rating" and the reliability.

A player's card appears once the player has signed in with OPEN from your app and connected their OPEN account to it. This is Log in with OPEN. Until then, show no card, and offer the player a way to connect.

**Rating cards are off for now.** Until OPEN turns them on, every card in a live app says "Rating not available". Your developer can build and test yours today.

If you show the number yourself, put the label "Pilot rating" and the reliability next to it. Never present it as an official OPEN rating. [What you may show players](index.md#what-you-may-show-players) has the full rules.

## What happens next

Clubs, leagues, and apps are welcome to ask to join the pilot. OPEN's moderators, the volunteers who look after the network, review each request, because ratings are only as good as the matches behind them. The [pilot notice](https://github.com/openpickleball/.github/blob/main/PILOT.md) says more about the pilot and your data.

**If you run a club or a league:**

1. Email `info@openpb.org` and say that you would like to join the pilot.
2. Ask your players to sign up, and share the pilot notice's [sign-up note](https://github.com/openpickleball/.github/blob/main/PILOT.md#sign-up-note-for-leagues-and-partners) with them. It says what happens to their data.
3. [Set up your organizer](match-results-csv.md#before-you-start). One of the steps asks OPEN to verify it. Your email does not replace that step. You can do all of this now.
4. When [the pilot](index.md#the-pilot) opens, upload your results. At first, each match waits until a player on each team confirms it or a moderator releases it. A match that nobody confirms within 30 days does not count.

**If you have an app:**

1. Send your developer [the note below](#a-note-for-your-developer). They can build and test on their own computer now, with no approval.
2. Your developer registers your app and asks for approval, as [Getting approved](getting-approved.md) says. The OPEN account that registers the app owns it, and OPEN sends its emails there. So decide first who registers it, and never share an account's password. This request is how an app asks to join the pilot. For a rating card, they also ask for Log in with OPEN.
3. Once your app is approved, it can read ratings. It can send real results when [the pilot](index.md#the-pilot) has opened. Its rating cards show ratings when OPEN turns cards on.

If you have a question, or no developer yet, email `info@openpb.org`. Never put a password or a player's details in an email.

## Questions and answers

### What does it cost?

Nothing. Joining, sending matches, and reading ratings are free, and OPEN's [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out paid tiers.

### Can we use other rating systems too?

Yes. OPEN does not ask to be your only one.

### Can we send last season's results?

No. OPEN takes a match only within 30 days of the day it was played. Do not save up results while you wait for the pilot to open.

### What if a result is wrong?

A player in the match can dispute it, and it does not count while they do. A new organizer can do little about it alone. You cannot correct a match at first. You can only [void the whole upload](match-results-csv.md#void-a-file), which takes back the matches in it that still wait for their players, and then upload a fixed file, if its matches are still within 30 days. So check the results before you upload them. [How OPEN treats submitted matches](submitted-matches.md) says more.

### What does OPEN tell apps about our players?

An app that OPEN has approved can read a player's OPEN Code, their ratings and rating history, and a link to their OPEN profile. This includes players aged 13 to 17. OPEN never gives an app a player's name, email address, or city. It gives their age and gender division only if the player allows it. [Scopes and data shared](scopes.md) has the full list.

### Where do players see their rating?

In the [OPEN app](https://app.openpb.org/), after they sign in. Your club or league needs no website or app of its own.

## A note for your developer

Copy this into an email or a message:

> We are looking at OPEN, a free, open-source pickleball rating network. Its ratings are pilot ratings for now: they are unofficial and can change. Could you look at these pages and tell us how much work it would be for us?
>
<!-- guides:start -->
> - Quick start, about 15 minutes on your own computer: [partner.openpb.org/guides/quick-start](guides/quick-start.md)
> - Sandbox, a practice copy of OPEN with made-up players: [partner.openpb.org/guides/sandbox](guides/sandbox.md)
<!-- guides:end -->
> - Going live, and what OPEN checks: [partner.openpb.org/getting-approved](getting-approved.md)
> - Everything else: [partner.openpb.org](index.md)
>
> You need no approval to build and test. To show ratings, OPEN recommends its rating card, on a player's profile, once the player has connected their OPEN account. Cards are off in live apps for now. Do not send real match results until the pilot opens.
````

Small wording changes for reading ease are fine. A change of a fact is not.

## Risks

- **A statement goes stale.** The page names no date and links Home for the opening. The card being off is on several pages already: `grep -rn "turns rating cards on"` finds them all when that changes, and this page uses "Until OPEN turns them on".
- **The page and its sources disagree.** Every fact is taken from a page at this commit or the pilot notice: Home (pilot, card, cost), Getting approved (approval, contact), the CSV page (steps, 30 days, trial), Submitted matches (confirmed, disputes), Scopes (what is never shared), PILOT.md (13 or older, no entry decisions, records stay, volunteers). That players see ratings in the OPEN app is from the app's `ratings-card.svelte` and "Pilot rating" label on its `main`.
- **"Practice matches never count" and the trial period.** The API's word "trial period" is left out on purpose: #55 says that readers mistake it for the pilot.
- **Unusual guide block inside a quote.** The marker lines hold no `>`, so they are alone on their line as the build requires, and the quote stays whole once the build removes them. Check it with the guides published and held.

Chosen wording: the issue proposes "A moderator reviews each request". Two moderators review a platform, so the page says "OPEN's moderators ... review each request".

Not done here:

- Home's link to this page and its options table (#54), the glossary (#55), and the diagram (#56).
- `CLAUDE.md` lists the pages by group and is not wrong without this page. It is changed only with the owner's direct approval, so the final report proposes a line for it.

## Review changes

Made after the approval. The approval of 2026-12-29 covered the first text of the page (commit `c22ddf5`), not these changes. The review found one cause behind several findings: a short summary dropped the condition that applies to a newcomer. So the whole page was swept, and the text above is the page as it now is.

- **Front matter:** the description is one sentence.
- **What OPEN is:** it says that results from every sender count toward the same ratings, and that players can already record matches in the OPEN app.
- **What the pilot means:** a new sender's matches wait for the players first. A wrong match "can stop counting", because a new organizer cannot correct one.
- **What you need first, and the app steps:** a rating card needs a second approval, for Log in with OPEN. An approved app can read ratings before the pilot opens.
- **Choose an option:** the table is the first place that names the rating card, so the explanation moved there from "Show ratings in your app". It says that the card is for web pages.
- **Show ratings in your app:** "always" is gone, because cards are off for now.
- **What you need first, for a CSV file:** a club must allow the organizer, and no player may be under 13.
- **The app steps:** the OPEN account that registers the app always owns it (`apps/partners/registration.py` at v0.3.0) and gets OPEN's emails, so the team decides first who registers it. The page also says never to share an account's password.
- **The club steps:** they link the pilot notice's sign-up note, say that the email does not replace asking for verification, and say that an unconfirmed match stops waiting after 30 days and does not count.
- **What if a result is wrong?:** it gives the limits of the trial period. A new organizer cannot correct a match or void a single one. It can only void a whole upload, which takes back the matches that still wait for their players (backend ADR 0154 at v0.3.0). The fixed file works only for matches still within 30 days. The first review text wrongly said that it could withdraw a single waiting match.
- **What does OPEN tell apps about our players?:** it says what an approved app can read, players aged 13 to 17 included, before what it never gets.
- **`CONTRIBUTING.md`:** it names the pilot notice as a source, and says that a short form keeps a newcomer's condition or links the full rule.

On 2026-12-29 the orchestrator read the page at 0e9c0e8, accepted the changes since the approval, and approved the next round of fixes.

From here the page does not grow. When a summary cannot be short and true, shorten it and link the full rule.

These are changes to prose, so no test was added: a test that repeats a sentence proves nothing.

## Proof

- Criteria 1 and 5: `uv run pytest`, which has `test_every_page_in_pages_is_in_the_nav`, `test_every_place_repeats_the_banner[pages/start-here.md]`, and the tests for the month, the old wording, and the labels. `grep start-here site/llms.txt` finds the page.
- Criteria 2, 3, 4, 6, and 7: read the built page. `grep -ci provisional pages/start-here.md` is 0.
- Criterion 8: build with `guides.publish = false` in a scratch copy of the worktree, never in the worktree. The build finds no issues, and the note reads well.
- Criterion 9: the coordinator runs the reader test with a fresh agent on the built text of Start here, Home, Match results CSV, Getting approved, and Support, and puts the answers in the pull request.
- Live drive: serve `site/`, open `/start-here/` at 1280 and 390 pixels wide, in light and dark mode. The table can be read, the page does not scroll sideways, the note is one quote, and every link on the page opens.
- The full gate: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, and `collection_check` `openapi`, `skill`, `csv`, and `pages`. Then `collection_check` `sandbox` and `example`, under the sandbox lock.

Measured on the default branch (29aacaa): `uv run pytest`: 384 passed. No planned test asserts that two inputs behave alike or that a new phrase is absent.

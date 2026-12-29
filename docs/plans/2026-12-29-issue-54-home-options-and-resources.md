# Plan: Put an options table and a resources list near the top of Home (issue #54)

Risk tier: Medium. Only Markdown and tests change. It starts at Low and rises one tier, because no unit test can show that each cell of the table is true or that a founder can compare the options from it.

Approval: approved on 2026-12-29 by the orchestrator of the backlog run, under the delegation the owner gave it for Medium plans, with two changes that are in the text below: the order of "What a developer builds", and the label and reliability in the note about reading ratings.

Domain skills:

- humanizer: invoke, on the new text, within the repo's wording rules.
- frontend-design, impeccable, a11y-debugging: not applicable, because the page uses the site's theme and adds no new markup. The live drive checks the table at phone width.
- Django, Celery, allauth, FastAPI, React, Expo, email, and Claude API skills: not applicable, because only prose and Python tests change.

## Acceptance criteria

1. The top of Home points new readers to "Start here", and its opening names clubs and leagues as well as platforms. The end of "Why partner with OPEN" points to "Start here" first, and to "Getting approved" for developers.
2. Between "Current status" and "The pilot", Home has an options table with six options: upload a CSV file, show a rating card, read ratings, webhooks, link accounts, and send matches. Its columns are effort, who can do it, approval, and the hard part. Every cell is true for v0.3.0.
3. Home marks the rating card as the recommended way to show ratings, on a player's profile, once the player has signed in with OPEN and connected their account. It links "What you may show players" and does not repeat its rules. It says that cards are off in production for now.
4. Home answers the test readers' questions on #54: roughly what each option takes to build, with no invented number of hours or days; what works before cards are on; and what to do in a phone app.
5. Home has a resources list near the top: sandbox, quick start, client libraries, example app, request collection, CSV template, agent skill, llms files, API reference, status page, and support.
6. Links to guides are inside guide blocks. The page builds and reads well with the guides held too.
7. Everything already below stays. The pilot section, the status notice, and "What you may show players" keep their text and their anchors. The one exception is a sentence in "For tools and agents", about what llms-full.txt holds.
8. The new text never says "provisional", names no other rating system, and names the pilot's month nowhere new. `builder/` does not change.

## Files that change

- `pages/index.md`
- `pages/start-here.md`: one sentence that links the comparison
- `tests/test_build.py`: two tests

## Order of work

1. In `tests/test_build.py`, next to the other Home tests, add the two tests under "Proof". They fail, because Home has neither section. This is a new feature and not a defect, so nothing is frozen.
2. Edit `pages/index.md` and `pages/start-here.md` with the text below. The tests pass.
3. Commit steps 1 and 2 together, with sign-off. Then the gate and the live drive.

### `pages/index.md`

The front matter description becomes:

> What this site is for, the state of OPEN, the ways to work with it and what each one takes, why to partner with it, and where to find the API reference.

The first paragraph becomes these two:

```markdown
OPEN, the Open Pickleball Evaluation Network, is a free, open-source, community-governed pickleball rating network. This site is for everyone who wants to send match results to OPEN or show OPEN ratings: clubs, leagues, tournament organizers, and the apps and platforms that players use.

**New to OPEN? Read [Start here](start-here.md).** It explains OPEN and its pilot in plain words, helps you choose an option, and says what to do next. You need no technical background.
```

Between "Current status" and "The pilot", add:

```markdown
## Compare the options

| Option | Effort | Who can do it | Approval you need | The hard part |
| --- | --- | --- | --- | --- |
| **Upload a CSV file** of results | Low | Anyone with a spreadsheet | OPEN verifies your organizer | Getting every player's OPEN Code. Each player needs an OPEN account. |
| **Show a rating card**, the way we recommend to show ratings | Medium | A web developer | Production access, and Log in with OPEN | Each player must connect their OPEN account first. Cards are off in production for now. |
| **Read ratings** | Low to medium | A developer | Production access | Knowing each player's OPEN Code |
| **Webhooks**: OPEN tells your server when something changes | Medium | A developer | Production access | Checking signatures, and handling an event that arrives twice |
| **Link accounts** with Log in with OPEN | Medium to high | A developer who knows OAuth | Production access, and Log in with OPEN | Keeping each player's tokens fresh |
| **Send matches from your software** | High | A developer | Production access, and permission from each organizer | Matching your players to OPEN's, corrections, and duplicates |

[Match results CSV](match-results-csv.md#before-you-start) says how OPEN verifies an organizer. [Getting approved](getting-approved.md) explains production access, and the [separate approval](getting-approved.md#approvals-you-ask-for-separately) for Log in with OPEN.

- **To show ratings, we recommend OPEN's rating card,** on a player's profile, once the player has signed in with OPEN and connected their account to your app. [What you may show players](#what-you-may-show-players) has the rules.
- **To show ratings before cards are on, read them.** That needs production access only. Show each number with the label "Pilot rating" and its reliability. Until OPEN turns cards on, every card in production says "Rating not available".
- **In a phone app, read ratings too, through your server.** The card is made for web pages, on https websites that you register. OPEN has no card for native phone apps.
- **To send match results, wait for [the pilot](#the-pilot) to open.** This goes for a CSV file and for your software.

### What a developer builds

Use this to ask for an estimate. The time depends on your software, so the table compares the options and gives no number of days.

- **Show a rating card:** a way for players to sign in with OPEN, which is most of the work. Then a request from your server each time it builds the page, and two lines of HTML.
- **Read ratings:** two requests from your server, one for an access token and one for the ratings, and a place to show them.
- **Webhooks:** a public https address on your server that checks each event and answers quickly. Events about a rating come only for players who are linked to your app, usually through Log in with OPEN.
- **Link accounts:** the same sign-in that a rating card needs, and a safe place for each player's tokens. An access token lasts one hour, so your server renews it.
- **Send matches:** a link between your player IDs and OPEN's players, the requests that send matches, and a job that reads them again and handles refusals, corrections, and voids.

<!-- guides:start -->
The guides have the steps for each one: [the rating card](guides/quick-start.md#step-2-show-the-rating-card), [reading ratings](guides/integration.md#3-read-one-players-ratings), [webhooks](guides/quick-start.md#step-4-receive-a-webhook), [linking accounts](guides/account-linking.md), and [sending matches](guides/integration.md#5-submit-one-match).
<!-- guides:end -->

## Resources

<!-- guides:start -->
- [Quick start](guides/quick-start.md): connect an app in about 15 minutes, on your own machine.
- [Sandbox](guides/sandbox.md): a practice copy of OPEN with made-up players, to build and test against.
- [Client libraries](guides/client-libraries.md): for Python and TypeScript.
- [Agent skill](guides/agent-skill.md): teaches an AI coding assistant to build match submission.
<!-- guides:end -->
- [Example app](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python): a small Python program that sends a made-up league's matches and reads its players' ratings.
- [Request collection](https://github.com/openpickleball/partner-docs/tree/main/collection): the partner API requests, ready to run against the sandbox with Bruno.
- [CSV template](match-results-template.csv){ download="match-results-template.csv" }: the file to fill in with match results.
- [API reference](api/index.md): every operation and schema.
- [llms.txt](https://partner.openpb.org/llms.txt) and [llms-full.txt](https://partner.openpb.org/llms-full.txt): for AI tools.
- [Status page](https://status.openpb.org): whether OPEN is working.
- [Support](support.md): where to ask a question or report a problem.
```

The last line of "Why partner with OPEN" becomes:

> To start, read [Start here](start-here.md). If you are a developer, [Getting approved](getting-approved.md) has the steps from the sandbox to production.

"What is here" gets a first item:

> - [Start here](start-here.md): OPEN and its pilot in plain words, for clubs, leagues, and founders, with which option fits you and what to do next.

In "For tools and agents", the words about llms-full.txt change from "the full text of every page, the API reference included." to these, which are true before and after #57 merges:

> the text of the site's pages with the API operations that partners use.

### `pages/start-here.md`

After "You can use more than one. If you have no developer, upload a CSV file.", in the same paragraph:

> Home [compares how much work each option is](index.md#compare-the-options).

## Choices

- **The rating card's effort is "Medium", not the draft's "Low to medium".** At v0.3.0 a card shows a rating only for a player who came through Log in with OPEN (`card_player` in the backend's `apps/embed/cards.py`), so the partner must build that sign-in. It is less than "Link accounts", because a card needs the player's consent and no token, so there are no tokens to keep fresh.
- **"A verified organizer" becomes "OPEN verifies your organizer"**, because the reader's own organizer is what OPEN verifies.
- **No hours or days.** Nothing in the repo or the backend supports a number. "What a developer builds" gives a founder something to ask for an estimate with.
- **The options and resources go above "The pilot".** The status notice stays above both and links to the pilot section.
- **"Compare the options"**, because Home already has a section "Working with OPEN" and Start here has "Choose an option".
- **The resources repeat links from lower sections.** The issue asks for the list and for the detail below to stay.
- **The llms line in Resources does not describe the files**, because #57 is changing that now.

Checked at v0.3.0 (7e9f316): `docs/partners/rating-card.md` (needs, origins, a server, iframe), `docs/partners/webhooks.md` ("Which events you get"), `apps/partners/scopes.py` (Scope Sets), `apps/players/sharing.py` (who a partner can read), and `config/settings.py` (`RATING_CARDS_ENABLED` is off by default).

## Risks

- A cell goes wrong at the next release. #61 already lists this table. A comment there will add the bullet about cards.
- #57 changes what llms-full.txt holds, and does not touch Home. This plan rewords the one sentence in "For tools and agents" that describes the file, so that it is true whichever merges first.
- A five-column table is wide for a phone. The theme scrolls a wide table inside its own box. The live drive checks that the page itself does not scroll sideways and that the text can be read.
- The guide block markers sit inside a list. The build removes marker lines, so the list must come out as one list in both modes. The live drive checks both.

## Proof

Two tests in `tests/test_build.py`, which build the site with `build_copy` and read the `<article>` of Home:

- `test_the_home_page_compares_every_option`: the section with `id="compare-the-options"` comes before `id="the-pilot"`, and its table has exactly the six options, in order (criterion 2).
- `test_the_home_page_links_every_resource`, for `publish` true and false: the part between `id="resources"` and `id="the-pilot"` is one `<ul>`, and links every resource in criterion 5. The four guides are there only when published (criteria 5 and 6). The CSV template link has the `download` attribute.

Existing tests cover criteria 7 and 8 in part: the status notice, the pilot's month, the word "provisional", and the held build. The strict build fails on a broken page link or anchor. Truth, criteria 1, 3 and 4, and "nothing below was cut" are checked in review and by the verifier.

Live drive: serve the built site and read Home and Start here at 1280 and 390 pixels wide, in light and dark mode. Check that the page does not scroll sideways, every new link opens, and the template downloads. Build once in a copy with `guides.publish = false` and read Home again.

Baseline on `origin/main` (0a9dda5): `uv run pytest` gives 394 passed.

# Plan: Say what the pilot means everywhere the status notice appears (issue #49)

Risk tier: Medium. Starts at Low: almost all prose, and no code that runs in production. Raised once: about 18 files change, and the text tells partners whether their matches count, which no unit test can show to be true and clear.

Domain skills: test-driven-development: invoke, for the notice tests. Django, API, authentication, payments, and email skills: not applicable because no such code changes. UI skills: not applicable because the pages keep the theme's own admonition, headings, and lists.

## Decisions

- **One source for the notice.** The announce block in `overrides/main.html` holds the canonical text. Every other place repeats it word for word, and a test compares each with the block. A static site has no include for Markdown, and the skill and READMEs are read outside the site, so checked copies are the simplest form of one source.
- **One place that explains the pilot.** `pages/index.md` gets the sections "The pilot" (`#the-pilot`) and "What you may show players" (`#what-you-may-show-players`). Other pages link them. The month is there and nowhere else.
- **`CLAUDE.md` is not changed here.** The issue lists its hard rule 5. That file directs agents, and the maintainer has not approved an edit to it in this run. The pull request gives the exact line to paste, and says "Part of #49" and not "Closes #49". Its old line is the one place left with "for testing", so the new test leaves that file out and says why.
- The "provisional" label lines next to the changed ones stay as they are: #50 changes them.
- `PILOT.md` in `openpickleball/.github` stays as it is. Its "for testing" is not repeated here.
- **Text around the notice.** Before the notice test counts as done, read the text around every copy, and search every page for a sentence that contradicts the notice, such as one that says matches or ratings are only a test. Fix each one found and name it here. Found: besides the lines listed below, only the integration guide's list "Before your first production match", which did not say to wait for the pilot. It gets a fourth step.

## Acceptance criteria

1. The banner on every page is exactly the issue's notice: "No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do."
2. The same words are in every other place the issue lists, except `CLAUDE.md`, and in `pages/match-results-csv.md`.
3. Home explains the pilot: when it launches, that partners wait for it to open before they send match results to production, that they can build in the sandbox now, that confirmed matches carry over and pending, disputed, and voided ones do not count, that ratings are unofficial and can change, and that sandbox matches never carry over. It links the pilot notice.
4. Home says what a partner may show: the recommended rating card, on a player's profile, once the player has signed in with OPEN and connected their account. Before that, no card, and a way to connect. A partner that shows the number itself adds the label "Pilot rating" and the reliability. It also says that cards are off in production for now.
5. The CSV page tells organizers to set up now and to wait for the pilot to open before they send match results, before the setup steps and again where the quick start records matches.
6. `pages/getting-approved.md` links the pilot where it says "During the pilot", and tells an approved partner to wait for the pilot to open before it sends match results.
7. No page says or implies that an official OPEN rating is live. "January 2027" is in one tracked file outside `docs/plans/`.
8. The skill's `metadata.version` and its version line are 0.5.0, and `collection_check skill` passes.
9. A test fails when "for testing" returns, or when a copy of the notice differs from the banner.
10. The site builds with the guides published and held.

## Files that change

NOTICE below means the four sentences of criterion 1, exactly.

- `overrides/main.html`: the announce block becomes NOTICE.
- `pages/index.md`:
  - "Current status": the admonition is titled "Pilot ratings only" and reads "OPEN is in early development. NOTICE [What the pilot means](#the-pilot) says more."
  - After it, "## The pilot":
    > OPEN's pilot launches in January 2027. A few leagues and partner platforms will send in real match results. The [pilot notice](https://github.com/openpickleball/.github/blob/main/PILOT.md) has the details, and [Announcements](https://github.com/openpickleball/.github/discussions/categories/announcements) will give the opening date.
    >
    > - **Matches carry over, and ratings can change.** Confirmed matches sent during the pilot count toward official OPEN ratings once those start. The ratings you see until then are pilot ratings: they are unofficial and can change.
    > - **Only confirmed matches count.** Pending, disputed, and voided matches do not. [Match statuses](submitted-matches.md#match-statuses) explains each one.
    > - **Wait for the pilot to open before you send match results to production.** You can build and test in the sandbox now.
    > - **Sandbox matches never carry over.** They are made up.
    > - **Nothing is erased when the pilot opens.** Accounts and matches already in OPEN stay.
  - Under it, "### What you may show players":
    > We recommend OPEN's rating card, on a player's profile in your app, once the player has signed in with OPEN and connected their account to your app. [Log in with OPEN](getting-approved.md#approvals-you-ask-for-separately) makes that connection.
    >
    > - **Before a player connects,** show no card. Offer them a way to connect.
    > - **The card** already shows the label "Pilot rating" and how reliable each rating is. In production, every card says "Rating not available" until OPEN turns rating cards on.
    > - **If you show the number yourself,** put the label "Pilot rating" and the rating's reliability next to it.
    > - **Never present a pilot rating as an official OPEN rating.**

    then a guide block linking `guides/quick-start.md#step-2-show-the-rating-card`.
  - The paragraph before "To start, read": "No official OPEN rating is live yet. You can build and test your integration in the sandbox now. Before you send match results or show a rating, read [what the pilot means](#the-pilot)."
- `pages/scopes.md`, `pages/submitted-matches.md`, and in `pages/guides/` `quick-start.md`, `client-libraries.md`, `integration.md`, `account-linking.md`: the admonition keeps its title and reads "NOTICE Every rating the API serves is a pilot rating (`demonstration: true`). Read [what you may show players](<path to index.md>#what-you-may-show-players)." On `submitted-matches.md` the second sentence is "The ratings these matches produce today are pilot ratings." and it links `index.md#the-pilot` too.
- `pages/guides/agent-skill.md`: the admonition reads "NOTICE The skill tells the assistant never to present a pilot rating as an official OPEN rating. [What the pilot means](../index.md#the-pilot) says more."
- `pages/guides/integration.md`:
  - the peak ratings line "No OPEN rating is live, so" becomes "No official OPEN rating is live, so";
  - step 11 opens with "Wait for [the pilot](../index.md#the-pilot) to open before you send match results to production.";
  - the `demonstration` bullet: "true for a pilot rating, which is unofficial and can change. Every rating is one today. Show the label "Pilot rating" next to it, and never present it as an official OPEN rating.";
  - the rating card paragraph after that list starts "We recommend OPEN's own rating card ... on a player's profile, once the player has connected their account", keeps what it says now, and links `../index.md#what-you-may-show-players`.
- `pages/guides/quick-start.md`: in the "On your real website" list, one bullet: put the card on a player's profile once they have connected their account, before that offer a way to connect, with the same link.
- `pages/getting-approved.md`: "During [the pilot](index.md#the-pilot) we expect ..."; the "Approved." bullet gets "Wait for [the pilot](index.md#the-pilot) to open before you send match results."
- `pages/match-results-csv.md`: at the start of "Before you start", an admonition titled "Set up now, and send results when the pilot opens": "You can do these steps now. Wait for [the pilot](index.md#the-pilot) to open before you send match results. OPEN cannot take a match more than 30 days after it was played, so do not save up older results while you wait. NOTICE" Quick start step 5 gets "Do this only once [the pilot](index.md#the-pilot) has opened." after the sentence about recording. No link to a guide.
- `skills/open-match-submission/SKILL.md`: version 0.5.0 in both places. Line 14: "NOTICE Every rating the API serves is a pilot rating (`demonstration: true`). Never present one to players as an official OPEN rating. [The pilot](https://partner.openpb.org/#the-pilot) says more." The `demonstration` bullet as in the integration guide, plus the recommendation of the card with `https://partner.openpb.org/#what-you-may-show-players`. In section 1, a bullet: do not send match results to production until the pilot opens.
- `collection/README.md`, `examples/league-python/README.md`: the quote is "NOTICE Every rating the API serves is a pilot rating." The example's adds "Never present one to players as an official OPEN rating."
- `examples/league-python/league_example/report.py`: `PILOT_NOTICE` is NOTICE, then "Every rating below is a pilot rating: never present one to players as an official OPEN rating."
- `README.md`: "**Project status:** OPEN is in early development. NOTICE"
- `CONTRIBUTING.md`, "Writing pages": the status notice bullet says to keep the notice, quotes NOTICE, says that `overrides/main.html` holds it and that a test compares the copies, that a page that explains the pilot links Home's section, says together that matches carry over and that ratings can change, and says "confirmed" matches, and that the month is on Home only.
- `tests/test_pages.py`: the tests under Proof.

## Order of work

1. Write the tests and see them fail.
2. Change `overrides/main.html`, then Home, then the other places.
3. Run the gate, then the live drive.

## Risks

- **A wrong promise.** Every fact is from the issue, confirmed by the maintainer, except "Nothing is erased when the pilot opens", which is from the published pilot notice. The live Terms still say otherwise: openpickleball/frontend#778 tracks that.
- **Pages that must stand without the guides.** Home, scopes, submitted matches, getting approved, and the CSV page link a guide only in a guide block. The held build proves it.
- **The skill's strict text rules.** `collection_check skill` reads the new sentences.
- **The example's printed notice changes.** `collection_check example` and the example's tests cover the report.

## Proof

- Criteria 1, 2, 9: `test_the_banner_is_the_status_notice` compares the announce block with the literal sentences. `test_every_place_repeats_the_banner` looks for them in each listed file, one test per file, after joining Python string pieces and collapsing whitespace. `test_the_old_pilot_wording_does_not_come_back` finds no `for testing` in the tracked files of the places the "pilot rating" test uses, `CLAUDE.md` left out.
- Criterion 7: `test_the_pilot_month_is_in_one_place` finds "January 2027" in `pages/index.md` only.
- Criterion 8: `uv run python -m collection_check skill`.
- Criterion 10: `tests/test_build.py` builds both ways.
- Criteria 3 to 6: a live drive. Serve `site/` and check in a browser the banner on Home, a guide, and the CSV page, both new sections, each new link and its anchor, and a narrow phone width for the longer banner.
- Gate, in order: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest`, `uv run python -m builder`, `uv run python -m collection_check` with `openapi`, `skill`, `csv`, `pages`, `sandbox` (after `npm ci --ignore-scripts`), and `example`; then in `examples/league-python`, `uv sync --locked`, `ruff check`, `ruff format --check`, `mypy`, and `pytest`.

Measured on the default branch (619cf44):

- `uv run pytest`: 353 passed.
- `git grep -l "for testing" -- . ':!docs/plans'`: 16 files, `CLAUDE.md` among them. Every hit is the status notice or the `demonstration` field, so the phrase has no other use to protect.
- `git grep -l "January 2027" -- . ':!docs/plans'`: none.

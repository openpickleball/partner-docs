# Plan: Recommend a screen where organizers manage submitted matches (issue #76)

Risk tier: Medium, docs-only. Starts at Low: prose and one test. Raised once: whether a partner or an AI assistant is led right is something a unit test cannot fully show. Nothing here runs in production.

Approval: approved by Brad on 2026-12-29.

Domain skills: superpowers:test-driven-development: invoke, for the test. superpowers:writing-skills: not applicable, because `CONTRIBUTING.md` "The agent skills" sets the skill's rules, format, and checks. Django, API, authentication, payments, email, and UI skills: not applicable, because no such code changes.

## Acceptance criteria

1. `pages/guides/integration.md` has a section after step 7 that recommends a screen where the person who submitted the matches can do the issue's seven actions, each with its operation, or with "kept by your app" where OPEN has none.
2. The section says each rule the issue lists: what a correction and a void do, a correction instead of "void and send again" and why, every status and `held` read again after submitting, the `reason` for a disputed match, the 409 `conflict` that the players settle, and that the partner's app decides who may act.
3. `pages/submitted-matches.md` ("Corrections and voids") and the "Send matches" item on `pages/index.md` mention the screen. They link the guide only inside a guide block, and read well without it.
4. `skills/open-match-submission/SKILL.md` gives the same advice. `metadata.version` and the version line are both 0.8.0. `collection_check skill` passes.
5. Every place words it as a strong recommendation, and the guide and the skill say it is not a condition of production approval. No design is required.
6. Every rule agrees with `pages/submission-format.md`, which does not change.

## Decisions

- **An unnumbered section between steps 7 and 8.** A numbered step would renumber steps 8 to 12, which other pages link by anchor and name by number. The skill's section is unnumbered too, because its text names sections 5 to 8 by number.
- **One addition to the issue's list:** `GET /api/v1/partner/matches` lists the matches the application submitted for every Organizer it still acts for, and those with no Event. An app that shows the whole list would show one organizer another's matches. The section on who may act says so.
- **A 409 `conflict` also means the match is already voided** (`submission-format.md` "Reasons"). So the text says to read the match first. In the application's own trial period the match need not be disputed, so the text says both that the players settle a dispute and that a player can dispute a wrong match.
- **A match that fails with `duplicate_external_id` has an ID that OPEN already has,** such as when a batch is sent again after a lost answer. The row on failed matches says to show both versions, and that a person decides when the players, date, or score differ. OPEN can hold the match as it was before a fix, and then a correction is right. Or the app gave two different matches one ID, and then a correction would void a valid match. The row links the rules and does not repeat them.
- **A change can also get a 404,** when the application may no longer act for the match. The reads can still list a match whose Organizer lost its verification, so an organizer can meet this on the screen. The text explains it next to the 409.
- **A `reason` is refused on a match that is not disputed.** The text says to ask for one only then.
- **`submitted-matches.md` says "review period", not "trial period".** A test holds that page to one use. The new text there names neither.
- **Not here:** `pages/guides/agent-skill.md` lists the skills' rules, and this is a recommendation, so it does not change. `examples/league-python/` is a command line program with no screen. No API change, no component, no design.

## Files that change

### `pages/guides/integration.md`

Between step 7 ("Read the statuses again") and "## 8. Revoke a token":

> ## Give organizers a screen to manage their matches
>
> We strongly recommend a screen in your app where the person who submitted the matches can manage them. Without one, an organizer may not learn that a match failed, is disputed, or does not count, and cannot fix it in the app they used. The design is yours. The screen is not a condition of production approval.
>
> On it, let them:
>
> | Action | How |
> | --- | --- |
> | See which matches can be sent, and why the others cannot | `POST /api/v1/partner/matches/bulk/check` ([Check the batch](#check-the-batch)) |
> | Submit | `POST /api/v1/partner/matches` or `POST /api/v1/partner/matches/bulk` |
> | See submitted matches, and whether each one counts now | `GET /api/v1/partner/matches`, with the `status` and `held` filters |
> | See failed matches and their reasons, fix them, and send them again | Kept by your app, because OPEN does not store a failed match. Send a fixed match again with the same `external_id`, within 30 days of the date played. When a submission fails with `duplicate_external_id`, OPEN already has a match with that ID: read it, and show it with its `status` beside yours. If the players, date, or score differ, a person decides what to do. [Idempotency](#idempotency) has the rules. |
> | Correct a match | `PATCH /api/v1/partner/matches/{code}` |
> | Void a match | `DELETE /api/v1/partner/matches/{code}` |
> | Leave a match out | In your app only: do not send it |
>
> - **Do not show only "Success".** Show whether each match is `pending`, `confirmed`, `disputed`, or `voided`, and whether it is `held`. It counts now only when it is `confirmed` and not `held`. Read the matches again after submitting, because this can change.
> - **Say what each button does.** A correction voids the old match and records a new one with a new OPEN Code. A void keeps the match on record. Neither edits or deletes it.
> - **Offer a correction for a wrong score, not "void and send again".** OPEN takes a new match only within 30 days of the date played, but a correction may keep the match's own date, however old. A voided match also keeps its `external_id`, so OPEN refuses a new match with that ID.
> - **Ask for a `reason` when the match is disputed,** and only then. A person writes it, and it must not name a player: OPEN keeps it in a log that cannot be erased.
> - **Explain a 409 [`conflict`](../error-codes.md#409-conflict).** Read the match again first, because a match that is already voided gets it too. Otherwise a trial period does not allow the change, and it is up to the players. Tell the organizer that the players settle a dispute, and that a player can dispute a wrong match. [Reasons](../submission-format.md#reasons) has the rules.
> - **Explain a 404 too.** Your application may no longer change the match, such as after its Organizer removed the grant or lost its verification. [Who may change a match](../submission-format.md#who-may-change-a-match) has the rules.
> - **Decide who may do this.** OPEN authorizes your application, not the person using it. The list mixes the matches of every Organizer your application acts for. So your app must decide who may see, submit, correct, and void each match, such as the person who submitted it and the event's organizers.

In "The steps", the sentence after the list starts: "Between steps 7 and 8, the guide recommends [a screen where organizers manage their matches](#give-organizers-a-screen-to-manage-their-matches)." Then "After the steps, ..." as today.

### `pages/submitted-matches.md`

At the end of "Corrections and voids":

> If your app sends matches, we strongly recommend a screen where the person who submitted them can see whether each match counts, correct it, or void it. OPEN checks your application, not the person using it, so your app must decide who may do this.
>
> <!-- guides:start -->
> The integration guide says [what the screen needs](guides/integration.md#give-organizers-a-screen-to-manage-their-matches).
> <!-- guides:end -->

### `pages/index.md`

"Send matches" under "What a developer builds" gains: "We strongly recommend a screen too, where organizers see, correct, and void the matches they sent." The guide block below gains: "For sending matches, it also says what to put on [a screen for organizers](guides/integration.md#give-organizers-a-screen-to-manage-their-matches)." with "The integration guide" as its subject.

### `skills/open-match-submission/SKILL.md`

Version 0.8.0 in both places. A new section between sections 7 and 8, "## Give organizers a screen to manage their matches": the guide's advice for an assistant. It opens "Recommend this screen to the platform's developer, and build it when they agree. OPEN strongly recommends it, and it is not a condition of production approval. The design is the platform's." The actions are a table with the same operations. The rules are the guide's, short, and point to rule 4 and sections 5 to 7 instead of repeating them. It ends with a link to the guide's section.

### `tests/test_skill.py`

Five tests, over the guide and the skill. The first: the section exists, names the five match operations (check, submit, list, correct, void), the four statuses and `held`, and says "strongly recommend" and "not a condition of production approval". The second, added after review, holds the conditions that the first text dropped: the section names `duplicate_external_id`, and says "acts for" and "can dispute". The third, also added after review: the section names the 404, and the failed matches row names the 30 days. The fourth, also added after review: the advice on `duplicate_external_id` names the players, the date, and the score. The fifth, also added after review: that advice says that a person decides.

## Order of work

1. The test, red because the section is missing. Commit it with the text that makes it pass, or alone.
2. The guide, then the skill, then the two pages.
3. The full gate, then the live drive.

## Risks

- **A rule that disagrees with the specification.** The riskiest part. Review checks each sentence against `pages/submission-format.md`.
- **A recommendation read as a requirement,** above all by an assistant that then builds a screen nobody asked for. The skill says to build it when the developer agrees.
- **Broken text with the guides held.** The live drive builds both ways.
- **Size.** `llms-full.txt` must stay under the 500,000 bytes that `tests/test_build.py` checks.

## Proof

| Criterion | Proof |
| --- | --- |
| 1, 5 | The new test, review |
| 2, 6 | Review against `pages/submission-format.md`, `git diff --stat` without that page |
| 3 | The site built with `guides.publish` true and false |
| 4 | `tests/test_skill.py`, `collection_check skill` |

Live drive: serve the built site, open the three pages, follow each new link to its heading, and check that the table fits a phone's width. Build once with `guides.publish = false`, look for the new links and for sentences left hanging, then restore `site.toml`.

Nothing here asserts that two inputs behave alike or that a phrase is absent, so nothing was measured on the default branch.

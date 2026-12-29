# Plan: Fix the gaps in the match submission skill (issue #58)

Risk tier: High, docs-only. Starts at Low: prose, sample answers, and tests. Raised twice: it reverses an instruction that integrations follow, and whether an assistant is led right is something a unit test cannot fully show. It also touches more than a few files. Nothing here runs in production.

Approval: approved on 2026-12-29 by the orchestrator, under Brad's delegation for docs-only plans, with two limits on the voided case and the organizer named in the integration guide's sentence. Both are in the text below.

Domain skills: test-driven-development: invoke, for the tests. superpowers:writing-skills: not applicable, because the skill's rules, format, and checks are set in `CONTRIBUTING.md` "The agent skill". Django, API, authentication, payments, email, and UI skills: not applicable, because no such code changes.

## Acceptance criteria

1. No file of the skill says to mark a match recorded after `duplicate_external_id`. Each place that gives the advice says to read the match's `status` first, and one section says what each status means, voided included.
2. One place says that an application submits for a verified Organizer's Events, or with no Event after a separate approval, and how to ask for each. The field mapping points to it.
3. "Trial period" is explained once, before or where it is first used, with the API's word kept.
4. The skill shows the full answer to a single submission and to a correction, says that a correction answers with the new match, and shows the 204 of a void.
5. The skill shows the `reason` body of a void, and says when a `reason` is required and refused.
6. The skill says how early to renew a token, and links the rate limits.
7. Section 8 links the exact sections of the sandbox guide that start it and print its values. The skill gains no command lines.
8. The skill names both client libraries and links their guide.
9. Rule 1 names the label "Pilot rating" and the reliability. Section 3 says which fields a peak rating has, and which it does not.
10. `metadata.version` and the version line are both 0.7.0. `collection_check skill` passes. The status notice does not change, and no text tells a partner to show the word "provisional".
11. The integration guide, the client libraries page, and the example's README agree with the skill on criterion 1.

## Measured in the v0.3.0 sandbox (2026-12-29)

A made-up application, with matches it sent itself. `POST /api/v1/partner/matches` with an `external_id` used before:

| Earlier match | Single | Bulk and check | `existing_code` names |
| --- | --- | --- | --- |
| `confirmed` | 409 | 200, in `failed` | that match |
| `pending` (no Event) | 409 | 200, in `failed` | that match |
| `disputed` | 409 | 200, in `failed` | that match |
| voided, then corrected | 409 | 200, in `failed` | the correction |
| `voided` | 409 | 200, in `failed` | that match |
| corrected, and the correction voided | 409 | 200, in `failed` | the latest voided one |
| `voided` after a dispute | 409 | 200, in `failed` | that match |

Every answer has code `duplicate_match` and one item with the field code `duplicate_external_id`. `apps/matches/services.py` `_external_id_match` at the tag agrees: the match that is not voided comes first, else the latest voided one.

- A voided match sent again with a new `external_id`: 201, `confirmed`, also when the void ended a dispute. With the same scores as a match disputed now, a new `external_id` gets 409 `duplicate_match`.
- Correction: 200 with the new match: a new `code`, the same `external_id`, `correction` null. The old match then reads `voided`, with the new code in `correction`.
- Void: 204, no body. A second void or correction: 409 `conflict`.
- Disputed match, no `reason`: 422 with field code `reason_required`. With `{"reason": "..."}`: 204, or 200 for a correction. A `reason` on a `confirmed` match: 422 with field code `reason_refused`. On a voided match: 409 `conflict`, with or without a `reason`.
- A match with no Event while the application is in its trial period: `pending`. Correcting or voiding it: 409 `conflict`.
- `PartnerPeakRatingOut` has `rating`, `reliability`, `spec_version`, `official`, and `demonstration` only. `PartnerOrganizerOut` has no field for the trial period.
- OPEN's clients at 0.3.0 renew a token `min(60 seconds, a tenth of expires_in)` early (`_tokens.py`, `tokens.ts`).

## Decisions

- **Voided:** the match does not count, and no other match with that ID does. The skill says never to send it again automatically, because somebody or a rule voided it. A person can decide otherwise in two cases only: the application itself voided the match by mistake, or to move it to another Event. In both, no player had disputed it. Then the result may go once as a new match, with a new `external_id`, within 30 days of the date played. The new ID becomes the match's current ID in the platform's records, because the old one stays voided forever, so a second new ID would count the result twice.
- **Section 5 of the skill is the one place that states this rule.** Section 7's bullet on another Event and the 409 row point to it. Before, section 7 allowed the move with no conditions, so a disputed match could be voided with a `reason` and sent again.
- **Two limits on that: only the application's own void, and never after a dispute.** This is narrower than the first version, which allowed any void made by mistake. OPEN and the Organizer also void matches for reasons the API does not show: the end of a duplicate hold, an expired or settled dispute, or a void in OPEN that a player disputes and the Organizer then records again, as a match the application's list never shows. A new match could then count twice or override a dispute, so only the application's own record of the void can decide. OPEN does not stop it: in `apps/matches/services.py` at the tag (`_rest_on_players`, `repeats_unsettled`, `record_match`), a repeat with no Event is `pending` when the earlier match was recorded in a trial period, or disputed and not withdrawn, voided ones included. For an Event past its Organizer's trial period there is no such rule: the sandbox recorded the repeat `confirmed` after a dispute.
- **Rate limits are linked, not copied.** `collection_check pages` checks the limits page. Nothing would check a copy in the skill.
- **The trial's numbers are not copied** either: OPEN may change them. The skill links the page.
- **Links go to partner.openpb.org**, like the skill's other links, and a new test checks that each names a real page and heading.
- **Version 0.7.0:** new content and a changed instruction, as in 0.6.0.
- **Not here:** `pages/error-codes.md` and `pages/submission-format.md` are the backend's text. openpickleball/backend#906 covers them. `CLAUDE.md` is not edited.

## Files that change

### `skills/open-match-submission/SKILL.md`

Version 0.7.0 in both places.

**Rule 1:**

> 1. **Show the label "Pilot rating" and the reliability next to every rating.** Wherever the platform shows an OPEN rating, a peak rating included, show the label and its `reliability` next to it. For a current rating, `reliability_level` can stand in for the number. Section 3 lists what each rating field means.

**Rule 2,** after "so a retry with a new ID counts the match twice.":

> OPEN refuses an ID your application already used, even when the earlier match is voided: section 5 says what to do then.

**Reference implementation:** "reliability printed next to every rating" becomes "the reliability and the label "Pilot rating" printed next to every rating". Then a new section:

> ## Client libraries
>
> OPEN publishes a client for Python, `openpickleball-client`, and one for TypeScript, `@openpickleball/client`. Version 0.3.0 of each is built from API release v0.3.0. Each gets and renews the token, waits `Retry-After` once after a 429 when it is at most 60 seconds, the default limit, and raises one error type with OPEN's `code`. Your code still keeps the other rules above. [Client libraries](https://partner.openpb.org/guides/client-libraries/) says how to install and use them. You do not need one: every request in this skill works with any HTTP library.

**Section 1:** the bullet "The application submits only for the Events..." becomes:

> - **Matches for an Event.** The application submits only for the Events of a verified Organizer that owns it or granted it access. To ask for a grant, give the Organizer's admin your `client_id`: the admin adds it in the OPEN app. `GET /api/v1/partner/organizers` lists these Organizers, with `relation` and `verified`.
> - **Matches with no Event.** The application may send these only after a second approval, which comes after the production approval. To ask for it, open an issue in the [partner docs repository](https://github.com/openpickleball/partner-docs/issues), or email `info@openpb.org` if you have no GitHub account. Give the `client_id`, what the application does, and which kinds of matches it would send. Never put a client secret or a player's data in either. Without this approval, a match with no Event gets 403 `forbidden`. [Matches with no Event](https://partner.openpb.org/submission-format/#matches-with-no-event) has the rules.
>
> **The trial period.** Every newly verified Organizer starts in a trial period. So does every application newly approved to send matches with no Event, for those matches only. A match recorded during it has the status `pending`, and does not count until a player on each team confirms it in OPEN or an OPEN moderator releases it. The end of the trial period does not confirm it, and OPEN voids a match that stays `pending` for 30 days. So tell the organizer that the players must confirm or, for a match with no Event, tell the players in your own app. The trial period ends without a request from you, but only once enough of its matches are confirmed and enough days have passed. No partner API read shows it. The `status` of a new match does: `pending` during it, and normally `confirmed` after it. [The trial period](https://partner.openpb.org/submission-format/#the-trial-period) has the rules for an application, and [Who confirms a match](https://partner.openpb.org/submitted-matches/#who-confirms-a-match) covers an Organizer.

**Section 2,** the "Reuse one token" bullet:

> - Reuse one token for every request, and get a new one shortly before `expires_in` runs out: 60 seconds early, or a tenth of `expires_in` early when that is shorter. Never ask for a token per request: the token endpoint has its own limit. [Limits](https://partner.openpb.org/limits/) lists every rate limit.

**Section 3:** the paragraph before the list ends "Show each one with the label "Pilot rating" and its reliability (rule 1). Each rating in `ratings` has:". The `peak_ratings` bullet leaves the list and becomes a paragraph after it:

> `peak_ratings` holds the player's highest singles and doubles ratings. A peak rating has only `rating`, `reliability`, `spec_version`, `official`, and `demonstration`. It has no `reliability_level`, `established`, `provisional`, or `reliability_path`, so show the number in `reliability` next to it, with the label "Pilot rating".

followed by the bullet's other sentences, unchanged, from "`peaks` holds only matches".

**Section 5, One match:** the 201 answer gets `Content-Type: application/json` and a full `SubmittedMatchOut` for the request above it, in the shape the sandbox gave: `status` `confirmed`, `held` false, `match_type` `league`, `best_of` 3, `correction` null, and made-up codes. "After the trial period, a player's report" becomes "After the trial period (section 1), a player's report".

**Section 5, Many matches:** "Mark it recorded. With the same IDs, no match is recorded twice." becomes "Read that match's `status` before you mark yours, as the next part says. With the same IDs, no match is recorded twice." The same bullet's "to see whether OPEN has it" gains "and its `status`".

**Section 5, new last part:**

> ### An `external_id` OPEN already has
>
> OPEN refuses an `external_id` your application already used, whatever the earlier match's status, voided included. One match answers 409 `duplicate_match`. A bulk request or a check lists it in `failed` with code `duplicate_match`. The item in `errors` has the field code `duplicate_external_id`, and the earlier match's OPEN Code in `existing_code`. A check leaves `existing_code` out when the ID repeats inside the same request: then your own batch holds the ID twice, so fix the batch.
>
> This says that OPEN has a match with this ID. It does not say that the match counts. List the refused matches by `external_id`, up to 100 in one request (section 6). For each one, take the row whose `code` is the `existing_code`, store that code, and look at its `status`. If no row has it, keep the match as failed and show it to the organizer.
>
> - `confirmed`: recorded. It counts, unless `held` is true.
> - `pending`: recorded, but it does not count until a player on each team confirms it. An OPEN moderator can release only a match recorded during a trial period.
> - `disputed`: recorded, but it does not count now. Show it to the organizer, and do not send it again. Your code must never settle a dispute on its own: a person decides, and writes the `reason`, unless the trial period leaves it to the players (section 7).
> - `voided`: it does not count, and no match with this ID does. When there is a correction that is not voided, `existing_code` names the correction instead. Show the organizer that the match is voided, and never send it again automatically.
>
> A person can decide to send the result of a voided match as a new match, with a new `external_id`, in two cases only: your own application voided the match by mistake, or it voided the match to move it to another Event. In both cases, no player had disputed the match, and it was played at most 30 days ago. Do this once: before you send it, make the new ID the match's current ID in your records, keep the old one beside it, and use the new one for every retry and read. Read `status` and `held` in the answer: a new match with no Event can be `pending` when it repeats an earlier one, also a voided one.
>
> When anybody else voided the match, or a player had disputed it, do not send it again, even though OPEN may accept it. The API does not say who voided a match, or why, so your own record of the void decides.

**Section 7:** the 200 answer to the correction gets a full body: the corrected `league-2026-week1-1`, with a new `code`, the same `external_id`, the new score, and `correction` null. After it:

> The answer is the new match, not the old one. It has a new `code` and keeps the `external_id`. Store the new code. A read of the old code now shows the `status` `voided`, and the new code in `correction`.

The plain `DELETE` voids the correction, M-6J9P-2RV4-XE7G, so that the section's requests work in order. The disputed bullet becomes, before the bullets, a request that voids a disputed match, with a code used nowhere else, with `{"reason": "Score entered for the wrong court."}` and its 204, introduced by:

> A disputed match needs a `reason` in the body, to be voided as here or to be corrected:

and the bullets:

> - Send a `reason` only for a disputed match. Without one, a disputed match fails with the field code `reason_required`. With one, a `pending` or `confirmed` match fails with the field code `reason_refused`. A voided match gets 409 `conflict` either way. Never name a player in it: it is kept in an audit log that cannot be erased.
> - The trial period (section 1) limits changes. While the Event's Organizer is in it, or for a match recorded during it, a disputed match gets 409 `conflict`: its players settle it. While your application is in its own, every correction or void of a match with no Event gets 409 `conflict`.

The bullet on a second correction or void stays. The bullet on moving a match to another Event becomes:

> - To move a match to another Event, void it and send it as a new match, under the conditions at the end of section 5: a person decides, no player had disputed it, and it was played at most 30 days ago. Check them before you void it.

**Section 8:** "Start it as the sandbox guide says: ... `docker compose logs setup`." becomes:

> Follow three sections of the sandbox guide, in order: [What you need](https://partner.openpb.org/guides/sandbox/#what-you-need), for Docker, `compose.yaml`, and the image to name in `OPEN_SANDBOX_IMAGE`; [Start the sandbox](https://partner.openpb.org/guides/sandbox/#start-the-sandbox); and [Get the credentials](https://partner.openpb.org/guides/sandbox/#get-the-credentials), for the values setup prints. Keep `OPEN_SANDBOX_IMAGE` set for every `docker compose` command.

New bullet: "The application may also [send a match with no Event](https://partner.openpb.org/guides/sandbox/#send-a-match-with-no-event). It stays in its trial period, so these matches are `pending`. Name their players by OPEN Code: the seeded platform player IDs count only for the Event." The closing sentence ends "print each rating with its reliability and the label "Pilot rating"".

### `skills/open-match-submission/references/error-codes.md`

- 409 `duplicate_match`: "OPEN already has a match with this `external_id`, or this result. Look at the field code: the `duplicate_external_id` row below says to act on the earlier match's `status`, and the `duplicate_match` row says when to send a match once more. Use `existing_code` when the item has it: OPEN names the earlier match only when your application may know it. Do not send the match again as it is, and never under a new `external_id`, except as section 5 of the skill allows for a voided match."
- field `duplicate_external_id`: "Your application already used this `external_id`, for example in a request whose answer you lost. The earlier match can have any status, voided included. Read it with `existing_code`, and act on its `status`, as section 5 of the skill says. With no `existing_code`, your own check request holds the ID twice."
- field `too_old`: "an earlier request may have recorded it" gains ", so read its `status`".

(The first row's second sentence changed while building: test 1 needs `status` or `voided` on every line that names `duplicate_external_id`.) `Retry?` stays as on the error codes page.

### `skills/open-match-submission/references/field-mapping.md`

The `event` note: "The OPEN Code of an Event of a verified Organizer that owns or granted your application. Leave it out only when OPEN approved your application to send matches with no Event: without that approval, such a match gets 403 `forbidden`. Section 1 of the skill says how to ask for each."

### Pages and README

- `pages/guides/integration.md` "Idempotency": "then means your first request was recorded" becomes "then means OPEN already has a match with that ID, normally from your first request. It can be voided, so read its `status` before you count on it." The bullet "Never reuse an `external_id` for a different match..." gains: "A voided match does not count. If your own application voided it by mistake, or to move it to another Event, and no player had disputed it, the organizer can decide to have the result sent as a new match with a new `external_id`, once, within the same 30 days. From then on, use the new ID for that match. Your code must never do this on its own. When anybody else voided the match, do not send it again."
- `pages/guides/integration.md` bulk bullet on a lost answer gains: "Read their `status` too, as below: one may have been voided since."
- `pages/guides/client-libraries.md` "Nothing else is sent again": "then means the first request was recorded" becomes "then means OPEN already has a match with that ID, normally from the first request. It can be voided, so read its `status`."
- `pages/guides/agent-skill.md`: the first rule becomes "Show the label "Pilot rating" and the rating's reliability next to it, wherever a rating is shown."
- `examples/league-python/README.md` "Idempotent recovery" gains: "The program then reads its status, because the earlier match may be voided." (True today: step 5 of the program's `sync.py` reads every recorded match.)

### `tests/test_skill.py`

1. No file of a committed skill matches `mark (it|the match) recorded`, and each line that names `duplicate_external_id` also names `status` or `voided`. Red on main.
2. In the committed skill, the answers to `POST /api/v1/partner/matches` and to the `PATCH` have JSON bodies with a `code` and a `status`, the correction's `code` differs from the code in its path, and one `DELETE` has a `reason`. Red on main.
3. Each `https://partner.openpb.org/` link in a committed skill names a page in `pages/`, and its `#anchor` a heading of that page. A guard: links to `/llms.txt` and the site root are handled.

4. In SKILL.md, read in order, no `PATCH` or `DELETE` names a match code that an earlier one already corrected or voided. Red at 6c08eb9.
5. In the integration guide, the client libraries page, and the example's README, each line that names `duplicate_external_id` also names the `status`. Red at 6c08eb9 on the client libraries page.

Test 3 also accepts a link to a folder whose page is `pages/<folder>/index.md`.

## Order of work

1. Tests 1 and 2, red, in one commit, then frozen. 2. The skill's three files, with test 3. 3. The guide, the skill's page, and the example's README. 4. The gate, then the live drive.

## Risks

- **A new ID for a voided match could be read as a general way out.** The text ties it to `voided`, to a person's decision, and keeps rule 2.
- **A sample answer could drift.** `collection_check skill` checks each body against the release's schema.
- **#53 runs in parallel** on other files. #55 may reword "trial period" on pages, and test 3 then catches a broken link from the skill.

## Proof

- Criteria 1, 4, 5: tests 1 and 2, `collection_check skill`, and the live drive. Criterion 7: test 3. Criterion 10: `collection_check skill` and the existing notice and "provisional" tests. The others: review.
- Live drive, in one throwaway v0.3.0 sandbox under the lock: send the skill's own http blocks, with today's date and the sandbox's codes, and compare each answer's status and keys with the skill's: the submission, the bulk request, the correction, the void, a void with a `reason` of a disputed match, and a repeat of an ID in each status. Follow each new statement on `voided` with a new ID.
- Measured on main at 29aacaa: `grep -rniE "mark (it|the match) recorded" skills` finds SKILL.md's bulk bullet and the `duplicate_external_id` row of `error-codes.md`, so test 1 fails there for the right reason. The 201 and 200 answers have no body, and no `DELETE` has one, so test 2 fails too.

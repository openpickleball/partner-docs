# Plan: Give partners a contact without GitHub, and an approval estimate (issue #52)

Risk tier: Medium. Copy on four pages (three when approved; review change) and no code, but one raise from Low: it replaces a published statement about reviews with an estimate and publishes a new contact address, and no unit test can show that such text is true and clear. It touches no authentication code, so High is not forced.

Approval: the plan as first committed ("Add the plan for issue 52") was approved as written on 2026-12-29 by the orchestrator of the backlog run, under the delegation the owner gave it for Medium plans. The review changes marked below came after that approval.

Domain skills: humanizer, not applicable, because the wording is a few plain sentences set below and in the issue. Django, React, Expo, API, payments, email sending, authentication, and design skills are not applicable: only Markdown prose changes.

## Acceptance criteria

1. `pages/support.md` gives `info@openpb.org` to anyone without a GitHub account.
2. `pages/getting-approved.md` says near the top that a partner can email `info@openpb.org` for help with registering, and that an organizer who only uploads a CSV can skip the page.
3. `pages/getting-approved.md` no longer says "does not promise how long a review takes". It says: "During the pilot we expect to review a request within a few days. That is an estimate, not a promise."
4. `pages/guides/account-linking.md` links straight to how to ask for Log in with OPEN, not to Home, and a reader without GitHub finds an answer there.
5. The warning never to send secrets or player data covers email too.
6. Security reports still go to `security@openpb.org` only, and the text about the new address says so.

## Files that change

- `pages/support.md`
- `pages/getting-approved.md`
- `pages/guides/account-linking.md`
- `pages/submission-format.md` ("Approval to submit directly" only; review change)

## Order of work

Write each address in backticks, as the site already does. Do not work around Cloudflare's hiding of addresses: #60 does that.

1. `pages/support.md`
   - New table row after "Report a mistake or a gap on this site": "Get help without a GitHub account" | "Email `info@openpb.org`. Do not send security reports there."
   - Replace "Discussions and issues are public. Never post:" with "Discussions and issues are public, and email is not a safe place for a secret. Never post or email:". The list stays as it is.
   - Replace "If you posted a client secret by mistake, deleting the post is not enough:" with "If you posted or emailed a client secret by mistake, deleting the message is not enough:". The link stays.
2. `pages/getting-approved.md`
   - New paragraph after the first one: "This page is for apps and platforms that connect to OPEN's API. If you are an organizer and only [upload a CSV file of results](match-results-csv.md), you can skip it: you need no partner application, only an Organizer that OPEN has verified." (Review change: "partner" and the words after "application".)
   - New paragraph after that: "If you want help with registering, or have no developer yet, email `info@openpb.org`. Never email a client secret, an access token, or a real player's details. [Support and status](support.md#what-to-put-in-a-report) has the full list. Do not send a security problem there: [report it privately](security.md#report-a-vulnerability) instead." (Review change: the last sentence.)
   - Under "Who approves", the last paragraph becomes: "The reviewers are volunteers. During the pilot we expect to review a request within a few days. That is an estimate, not a promise."
   - Under "Approvals you ask for separately", after the two list items on where to ask: "If you have no GitHub account, email `info@openpb.org` for either one, with the same details." (Review change: "with the same details".) The sentence before the list already says never to post the client secret: make it "never post or email".
   - Under "After the decision", "Not approved": "Ask about the reason in GitHub Discussions, or email `info@openpb.org`."
3. `pages/guides/account-linking.md`, "Before you start", item 4: the last sentence becomes "Until there is, [ask as Getting approved says](../getting-approved.md#approvals-you-ask-for-separately)."
4. (Review change: all of this step.) `pages/submission-format.md`, "Approval to submit directly", the "To ask for it" paragraph only:
   - After the link to the partner docs repository, add ", or email `info@openpb.org` if you have no GitHub account".
   - The last sentence becomes: "The issue is public, and email is not a safe place for a secret: never put a client secret or any player's data in either."

Commit the first three together, with sign-off. The changes marked "review change" come in later commits. Reason: review found that the first wording was incomplete and that the submission format page disagreed with it. It then found that naming only the security address was narrower than the security page, which also offers GitHub's private form.

## Risks

- **The address must work.** `openpb.org` has mail routing (MX records), but whether `info@openpb.org` reaches someone cannot be checked from here. The pull request asks the owner to confirm it.
- **The address is hidden from readers without JavaScript until #60 is fixed.** The merge was held for this. The build now marks every address so that Cloudflare should leave it readable (pull request #63, merged on 2026-12-29), so the hold ended. #60 stays open until the live site is deployed and checked.
- **Overpromising.** The estimate is the issue's wording, limited to the pilot, and says it is not a promise.
- **Other branches.** #49 later edits line 13 of the account linking guide, and #51 edits the CSV page and lines near 515 of the submission format page (review change). Neither touches these lines.

Not done here:

- No new test. A test that repeats a sentence of the page proves nothing the review does not. The build checks every link and anchor.
- Home's "Help and security" section. It links the support page, which now has the address.
- The agent skill. No step or rule of the integration guide changes.
- What the pilot means (#49), the app steps for a CSV (#51), and a "Start here" page (#53).

## Proof

- Criteria 1, 2, 3, 5, and 6: read the built `support`, `getting-approved`, and `submission-format` (review change) pages in `site/`, and see each sentence there, and the security row unchanged. `grep -rn "does not promise how long" pages site` finds nothing.
- Criterion 4: the build passes with `invalid_links` and `invalid_link_anchors` on, and in the served site the link in "Before you start" opens "Approvals you ask for separately".
- `uv run python -m collection_check pages` passes: it covers the two "Working with OPEN" pages.
- The full gate passes: ruff check, ruff format check, pytest, the build, and `collection_check` `openapi`, `skill`, `csv`, `pages`, `sandbox`, and `example`.

Measured on the default branch (5f7c551):

- `grep -rn -c "does not promise how long" pages/getting-approved.md`: 1, so its absence shows the change.
- `grep -rn "help-and-security" pages skills collection examples`: one hit, `pages/guides/account-linking.md:34`.
- `uv run pytest`: 321 passed. `uv run python -m builder`: "No issues found".

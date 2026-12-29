# Plan: Add four diagrams to the partner docs, and one small one (issue #56)

Risk tier: High. Only Markdown, SVG files, and tests change, and nothing in the build. It starts at Low, rises one tier because no unit test can show that a drawing is true or readable, and rises again because it touches more than a few files (four pages, five drawings).

Approval: approved on 2026-12-29 by the orchestrator of the backlog run, under the delegation the owner gave it for plans that change only docs and tests, with changes that are in the text below: the condition on verification in drawing 2, and what a correction does in drawing 3.

Domain skills:

- a11y-debugging: invoke, for the alt text, the contrast, and the text size.
- humanizer: invoke, on the new sentences, within the repo's wording rules.
- dataviz: not applicable, because the drawings are flow charts and hold no data.
- frontend-design, impeccable: not applicable, because the drawings use the site's plain theme and add no layout to it.
- Django, Celery, allauth, FastAPI, React, Expo, email, and Claude API skills: not applicable, because only prose, SVG, and Python tests change.

## Acceptance criteria

1. Five drawings are on the site, each in the place named below: choosing an option, how an organizer gets verified, a match becomes a rating, from sandbox to production, and the Log in with OPEN flow.
2. Every box and arrow matches what the page beside it says, for v0.3.0.
3. Each drawing is a file in this repository and loads nothing from another host: no script, no font file, no link, no image.
4. Each can be read at 390 and 1280 pixels wide, in light and dark mode, with no sideways scrolling. No text overlaps, is cut off, or shows smaller than about 12 pixels at 390. The drawing follows the site's own light and dark switch.
5. Each has alt text, and text beside it with the same meaning.
6. The text in the drawings never says "trial period" or "provisional", names no month and no release version, and says nothing about rating cards being off.
7. No heading is renamed or moved. Existing sentences stay, except where "Pages" below says otherwise.
8. `llms-full.txt` holds the text and the alt text, never SVG markup, and stays under 500,000 bytes. The limit does not change.

## Files that change

- `pages/images/choose-an-option.svg`, `pages/images/verify-an-organizer.svg`, `pages/images/match-to-rating.svg`, `pages/images/sandbox-to-production.svg`: new
- `pages/guides/images/log-in-with-open.svg`: new, in the guides so that it is held with them
- `pages/start-here.md`, `pages/submitted-matches.md`, `pages/getting-approved.md`, `pages/guides/account-linking.md`
- `tests/test_drawings.py`: new
- `tests/test_build.py`: one assertion
- `CONTRIBUTING.md`: a short "Drawings" section, and the license line

## Approach

Each drawing is one hand-written SVG file, shown with Markdown image syntax. So the page and `llms-full.txt` hold one line of alt text, and the build does not change.

One file serves both modes. Its `<style>` has a `@media (prefers-color-scheme: dark)` block. The site's theme sets the CSS property `color-scheme` from its own switch, and an SVG in an `<img>` follows the `color-scheme` of the page around it. Measured on 2026-12-29 in Chrome 159 and Firefox (see "Proof"). Each file also paints its own opaque background, so in a browser that follows the system setting instead, the drawing is still readable.

One upright layout serves both widths. The `viewBox` is 360 units wide, close to the 358 pixels a page has at 390, so one unit is about one pixel on a phone.

### Rules for every file

- Root: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 H" width="360" height="H">`, then the comment `<!-- SPDX-License-Identifier: CC-BY-4.0 -->`, a `<title>`, and one `<style>`. The five files share the same style block, class names, and look.
- Elements: only `title`, `desc`, `style`, `defs`, `marker`, `g`, `rect`, `path`, `line`, `polygon`, `circle`, `text`, and `tspan`.
- Font: `system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`. No text below 13 units. System fonts differ in width, so every line of text leaves at least 10 percent of its box's inner width free. Break lines by hand with `tspan`.
- Background: a rounded `rect` over the whole `viewBox`, `#ffffff` in light mode and `#1e2129` in dark mode, with a thin border.
- Text contrast is at least 4.5 to 1 in both modes, and lines and borders at least 3 to 1. Color never carries a meaning alone: a word says it too.
- Arrows have a visible head, start and end at a box edge, and cross no text.

### The drawings

The words below are the words to draw. Shorten a line only when it does not fit, and keep its conditions.

**1. `choose-an-option.svg`.** Top box: "What do you want to do?" It splits in two groups, one under the other.

- Group "Send match results to OPEN":
    - "You run a club or a league, with results in a spreadsheet" leads to "Upload a CSV file", "No developer needed".
    - "Your software already holds the results" leads to "Send matches from your software", "A developer. The most work."
- Group "Show ratings":
    - "Players have a profile in your app or website" leads to "Show a rating card", "A web developer".
    - "You want the numbers inside your own screens" leads to "Read ratings", "A developer".
- Last line: "You can use more than one."

**2. `verify-an-organizer.svg`.** Four boxes in a line down, each with who acts as a small label above the action:

1. "You": "Create your organizer", "The league, club, or group that runs the events"
2. "A club on OPEN": "Allows your organizer", "If you run the club too, you do this yourself"
3. "You": "Ask OPEN to verify your organizer"
4. "OPEN": "A moderator reviews your request"

Then the result, drawn differently: "Once OPEN has verified it, you can upload results when the pilot opens". Verification is not automatic, so no box says that a review ends in it.

**3. `match-to-rating.svg`.** Heading: "A match for an Organizer's Event".

- "You send a match" leads to "OPEN records it", which splits in two:
    - Left, "Established Organizer": straight to `confirmed`.
    - Right, "Newly verified Organizer": to `pending`, "Waits for the players". From there, "A player on each team confirms it, or a moderator releases it" leads to `confirmed`, and "Nobody confirms it within 30 days" leads to `voided`, "Does not count".
- `confirmed` leads to "It counts, unless it is held", then "OPEN updates the players' ratings".
- Below, a separate step, "Later, a match that counts can change", with two lines: "Disputed, held, or voided: it stops counting." and "Corrected: a new match takes its place." Both lead to "OPEN calculates the ratings again". It does not say that the new match counts at once, and the text beside it gives the rule for a match recorded while its Organizer was newly verified: an application can correct it while it is not disputed, and the correction waits for the players, but a member of the Organizer cannot correct it.

**4. `sandbox-to-production.svg`.** The numbers are the page's step numbers. Four bands, each with a label:

- "On your own machine": 1 "Build against the sandbox", "No approval or account needed"
- "With your OPEN account": 2 "Create an account and verify its email address", 3 "Turn on two-factor authentication", 4 "Register your application", 5 "Ask for production access"
- "OPEN reviews": 6 "Moderators review your request", "One if a verified Organizer owns the application, two for a platform". It leads to "Not approved: fix the problem and ask again", with an arrow back to 5, and to "Approved: OPEN emails you, and your application can get tokens".
- "In production": 7 "Get access to Organizers", "If you submit matches: each Organizer's admin grants your application, unless that Organizer owns it", then "Send match results once the pilot is open".

**5. `log-in-with-open.svg`.** A sequence drawing with three columns, in this order: "Your server", "Player's browser", "OPEN". The numbers are the guide's step numbers.

- 1, at your server: "Make a PKCE pair and a state"
- 2, your server to the browser to OPEN: "Send the player to OPEN"
- At OPEN: "The player signs in and allows"
- 3, OPEN to the browser to your server: "Back with a code, the state, and iss". At your server: "Check the state and iss"
- 4, your server to OPEN: "Code, verifier, and client secret". Back: "Access and refresh tokens"
- 5, your server to OPEN: "GET /api/v1/me". Back: "The player's OPEN Code"
- 6, your server to OPEN: "PUT /api/v1/me/platform-link", "Your own player ID"
- After a divider, "Later": 7, your server to OPEN: "Refresh the access token before it ends". 8, your server to OPEN: "Revoke the tokens when the player unlinks"

### Pages

Each image line has this shape, with `width` and `height` in the ratio of the `viewBox`, so that the page does not jump when it loads:

`![<alt>](images/<file>.svg){ width="440" height="<440 * H / 360, rounded>" }`

**`pages/start-here.md`, "Choose an option"**, after the table and the paragraph "You can use more than one", because the table explains the terms first:

> The drawing shows the choice in the table. Two options send match results to OPEN, and two show ratings.

Alt: "Choosing an option. To send match results, upload a CSV file or send matches from your software. To show ratings, show a rating card or read ratings. The table above has the details."

**`pages/start-here.md`, "What you need first"**, after the paragraph "To upload a CSV file", as its own paragraph and image:

> The steps go in this order: you create your organizer, a club allows it, you ask OPEN to verify it, and a moderator reviews your request. Moderators are the volunteers who look after the network. Once OPEN has verified it, you can upload results when [the pilot](index.md#the-pilot) opens. These are only the main steps: [Before you start](match-results-csv.md#before-you-start) has the full list.

Alt: "The main steps to verify an organizer: you create it, a club on OPEN allows it, you ask OPEN to verify it, and a moderator reviews your request. Once OPEN has verified it, you can upload results when the pilot opens."

**`pages/submitted-matches.md`, end of "Match statuses"**, after "Voided is final.":

> The drawing shows the usual path of a match for an Organizer's Event. An established Organizer's match is confirmed when OPEN records it. A newly verified Organizer's match waits for the players first, and OPEN voids it if it is not confirmed within 30 days. Later, a match that counts can stop counting, or a correction can take its place.
>
> For a match recorded while its Organizer was newly verified, your application's correction waits for the players, even if they had confirmed the match. The Organizer cannot correct such a match in the OPEN app, and while it is disputed, neither can you. [Who confirms a match](#who-confirms-a-match), [Disputes](#disputes), [Corrections and voids](#corrections-and-voids), and [What happens to ratings](#what-happens-to-ratings) say more.

Alt: "How a match becomes a rating. OPEN records the match. It is confirmed at once, or it waits as pending until a player on each team confirms it or a moderator releases it. A confirmed match counts, unless it is held, and OPEN updates the ratings."

**`pages/getting-approved.md`, "The steps"**. Step 7 gains one sentence at its end: "An Organizer that owns your application does not need to grant it." Then, after the numbered list and before "The OPEN app has no screen":

> The drawing shows the same steps. If your application is not approved, OPEN does not email you yet: [After the decision](#after-the-decision) says how to find out, and how to ask again. Once it is approved, wait for [the pilot](index.md#the-pilot) to open before you send match results.

Alt: "From sandbox to production, in seven steps: build in the sandbox, create an account, turn on two-factor authentication, register, ask for production access, wait for the review, and get access to Organizers."

**`pages/guides/account-linking.md`, "The flow"**, after the numbered list and before "The examples use placeholder values":

> In steps 2 and 3, the player's browser goes to OPEN and comes back to your server with a code. From step 4 on, your server talks to OPEN directly, and no token passes through the browser.

Alt: "The Log in with OPEN flow between your server, the player's browser, and OPEN. The browser carries the player to OPEN and back with a code. Then your server exchanges the code for tokens and makes every later request itself."

### `CONTRIBUTING.md`

A section "Drawings" after "Writing pages": where the files live, one file for both modes and why it paints its own background, 360 units wide with no text below 13, the words beside the drawing carry the same meaning, change the drawing in the same pull request when the page's text changes, name no month, release version, or switch that will change, and look at it at 390 and 1280 pixels in both modes. In "Licenses", the site's text and its drawings are CC BY 4.0.

## Order of work

1. Write `tests/test_drawings.py`. It fails, because there are no drawings. This is a new feature, not a defect, so nothing is frozen.
2. Draw the five files, add the page text, and the assertion in `tests/test_build.py`. Look at each one while drawing it.
3. Edit `CONTRIBUTING.md`.
4. Commit with sign-off. Then the gate and the live drive.

## Risks

- **A drawing that is wrong or goes stale.** The riskiest part. Each is short, uses the page's own words, and is checked box by box against the page.
- **#55 changes words on the same pages.** The drawings avoid "trial period". "Newly verified Organizer" is a phrase the page already uses. A merge from main may be needed.
- **Fonts differ between systems.** The 10 percent rule covers this.
- **Safari was not measured.** If it follows the system setting and not the site's switch, the drawing has the other mode's colors on its own background, and is still readable.

Not done: no diagram library, which would add a script. No second file for each mode. No wide layout for desktop. No picture of the rating card, which the founders asked for: it can be only in a guide block, and #61 will change what the page says about cards. No step in the drawings for matches with no Event: the text sends readers to the rules.

## Proof

- `tests/test_drawings.py`, for every `.svg` under `pages/`: it parses, uses only the elements listed and a short list of attributes (no `style`, `href`, or event attribute), has one `<style>`, and holds nothing in a parsed attribute value or the style text that could load something: no backslash, `//`, `@import`, `@font-face`, or image function, and no `url(` other than `url(#...)` (criterion 3). The same check must refuse a list of bad inputs that hide a link in an escape or a character reference. Also: the `viewBox` is 360 wide, every font size is 13 or more, and a dark mode block is there (4); exactly one page shows it, with alt text, and with a width and height in its ratio (1, 5); its text holds none of the words in criterion 6; the five share one `<style>`.
- `tests/test_build.py`: each drawing that a built page shows is in `site/`, at the address the page gives (1), and `llms-full.txt` has no `<svg` (8). The existing size test covers the rest of 8.
- Live drive: serve `site/` and look at each drawing at 390 and 1280 pixels, in light and dark mode with the site's own switch, and with the system setting opposite to the switch. A script checks that each line of text fits its box with 10 percent free and overlaps no other text, and that the page has no sideways scrolling. The network log shows no request to another host. Report the size of `llms-full.txt` against 469,408 before.
- Each box and arrow against its page: a finder and the verifier.

Measured before the plan, with a test SVG in an `<img>` inside an element with `color-scheme: dark` and one with `color-scheme: light`: Chrome 159 headless, with the system preference set each way, and Firefox headless, drew the dark colors in the first and the light colors in the second. The theme's CSS has `[data-md-color-scheme=slate]{color-scheme:dark}` and `[data-md-color-scheme=default]{color-scheme:light}`.

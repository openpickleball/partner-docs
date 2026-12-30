---
description: What this site is for, the state of OPEN, the ways to work with it and what each one takes, why to partner with it, and where to find the API reference.
---

# OPEN for partners

OPEN, the Open Pickleball Evaluation Network, is a free, open-source, community-governed pickleball rating network. This site is for everyone who wants to send match results to OPEN or show OPEN ratings: clubs, leagues, tournament organizers, and the apps and platforms that players use.

**New to OPEN? Read [Start here](start-here.md).** It explains OPEN and its pilot in plain words, helps you choose an option, and says what to do next. You need no technical background. The [glossary](glossary.md) says what the words on this site mean.

## Current status

!!! warning "Pilot ratings only"

    OPEN is in early development. No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. [What the pilot means](#the-pilot) says more.

## Compare the options

| Option | Effort | Who can do it | Approval you need | The hard part |
| --- | --- | --- | --- | --- |
| **Upload a [CSV file](glossary.md#csv-file)** of results | Low | Anyone with a spreadsheet | OPEN verifies your [organizer](glossary.md#organizer) | Getting every player's [OPEN Code](glossary.md#open-code). Each player needs an OPEN account. |
| **Show a [rating card](glossary.md#rating-card)**, the way we recommend to show ratings | Medium | A web developer | [Production](glossary.md#production) access, and [Log in with OPEN](glossary.md#log-in-with-open) | Each player must connect their OPEN account first. Cards are off in production for now. |
| **Read ratings** | Low to medium | A developer | Production access | Knowing each player's OPEN Code |
| **[Webhooks](glossary.md#webhook)**: OPEN tells your server when something changes | Medium | A developer | Production access | Checking signatures, and handling an event that arrives twice |
| **Link accounts** with Log in with OPEN | Medium to high | A developer who knows [OAuth](glossary.md#oauth) | Production access, and Log in with OPEN | Keeping each player's [tokens](glossary.md#access-token) fresh |
| **Send matches from your software** | High | A developer | Production access, and permission from each organizer | Matching your players to OPEN's, corrections, and duplicates |

[Match results CSV](match-results-csv.md#before-you-start) says how OPEN verifies an organizer. [Getting approved](getting-approved.md) explains production access, and the [separate approval](getting-approved.md#approvals-you-ask-for-separately) for Log in with OPEN.

- **To show ratings, we recommend OPEN's rating card,** on a player's profile, once the player has signed in with OPEN and connected their account to your app. [What you may show players](#what-you-may-show-players) has the rules.
- **To show ratings before cards are on, read them.** That needs production access only. Show each number with the label "Pilot rating" and its [reliability](glossary.md#reliability). Until OPEN turns cards on, every card in production says "Rating not available".
- **In a phone app, read ratings too, through your server.** The card is made for web pages, on https websites that you register. OPEN has no card for native phone apps.
- **To send match results, wait for [the pilot](#the-pilot) to open.** This goes for a CSV file and for your software.

### What a developer builds

Use this to ask for an estimate. The time depends on your software, so the table compares the options and gives no number of days.

- **Show a rating card:** a way for players to sign in with OPEN, which is most of the work. Then a request from your server each time it builds the page, and two lines of HTML.
- **Read ratings:** two requests from your server, one for an access token and one for the ratings, and a place to show them.
- **Webhooks:** a public https address on your server that checks each event and answers quickly. Events about a rating come only for players who are linked to your app, usually through Log in with OPEN.
- **Link accounts:** the same sign-in that a rating card needs, and a safe place for each player's tokens. An access token lasts one hour, so your server renews it.
- **Send matches:** a link between your player IDs and OPEN's players, the requests that send matches, and a job that reads them again and handles refusals, corrections, and [voids](glossary.md#void). We strongly recommend a screen too, where organizers see, correct, and void the matches they sent.

<!-- guides:start -->
The guides have the steps for each one: [the rating card](guides/quick-start.md#step-2-show-the-rating-card), [reading ratings](guides/integration.md#3-read-one-players-ratings), [webhooks](guides/quick-start.md#step-4-receive-a-webhook), [linking accounts](guides/account-linking.md), and [sending matches](guides/integration.md#5-submit-one-match). For sending matches, the integration guide also says what to put on [a screen for organizers](guides/integration.md#give-organizers-a-screen-to-manage-their-matches).
<!-- guides:end -->

## Resources

<!-- guides:start -->
- [Quick start](guides/quick-start.md): connect an app in about 15 minutes, on your own machine.
- [Sandbox](guides/sandbox.md): a practice copy of OPEN with made-up players, to build and test against.
- [Client libraries](guides/client-libraries.md): for Python and TypeScript.
- [Agent skills](guides/agent-skill.md): teach an AI coding assistant to send matches, show ratings, or link accounts.
<!-- guides:end -->
- [Example app](https://github.com/openpickleball/partner-docs/tree/main/examples/league-python): a small Python program that sends a made-up league's matches and reads its players' ratings.
- [Request collection](https://github.com/openpickleball/partner-docs/tree/main/collection): the partner [API](glossary.md#api) requests, ready to run against the [sandbox](glossary.md#sandbox) with Bruno.
- [CSV template](match-results-template.csv){ download="match-results-template.csv" }: the file to fill in with match results.
- [API reference](api/index.md): every operation and [schema](glossary.md#schema).
- [llms.txt](https://partner.openpb.org/llms.txt) and [llms-full.txt](https://partner.openpb.org/llms-full.txt): for AI tools.
- [Status page](https://status.openpb.org): whether OPEN is working.
- [Support](support.md): where to ask a question or report a problem.

## The pilot

OPEN's pilot launches in January 2027. A few leagues and partner platforms will send in real match results. The [pilot notice](https://github.com/openpickleball/.github/blob/main/PILOT.md) has the details, and [Announcements](https://github.com/openpickleball/.github/discussions/categories/announcements) will give the opening date.

- **Matches carry over, and ratings can change.** [Confirmed](glossary.md#confirmed) matches sent during the pilot count toward official OPEN ratings once those start. The ratings you see until then are pilot ratings: they are unofficial and can change.
- **Only confirmed matches count.** Pending, disputed, and voided matches do not. [Match statuses](submitted-matches.md#match-statuses) explains each one.
- **Wait for the pilot to open before you send match results to production.** You can build and test in the sandbox now.
- **Sandbox matches never carry over.** They are made up.
- **Nothing is erased when the pilot opens.** Accounts and matches already in OPEN stay.

### What you may show players

We recommend OPEN's rating card, on a player's profile in your app, once the player has signed in with OPEN and connected their account to your app. [Log in with OPEN](getting-approved.md#approvals-you-ask-for-separately) makes that connection.

- **Before a player connects,** show no card. Offer them a way to connect.
- **The card** already shows the label "Pilot rating" and how reliable each rating is. In production, every card says "Rating not available" until OPEN turns rating cards on.
- **If you show the number yourself,** put the label "Pilot rating" and the rating's reliability next to it.
- **Never present a pilot rating as an official OPEN rating.**

<!-- guides:start -->
The quick start shows how to [add the rating card](guides/quick-start.md#step-2-show-the-rating-card).
<!-- guides:end -->

## Why partner with OPEN

**For your platform**

- **It is free.** Reading ratings and sending matches cost nothing, and the [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out paid tiers.
- **You can check how it works.** The code is open source and the [rating spec](glossary.md#rating-spec) is published. No company owns OPEN.
- **You can try it before you ask for anything.** The sandbox runs on your own machine, with no OPEN account and no approval.
- **Changes come with notice.** Once OPEN approves the first partner application for production, the [versioning policy](versioning.md) promises at least six months before OPEN removes something you use. Security and privacy fixes are the exception.

**For your players**

- **Their matches count in one place.** Results from every platform that sends matches to OPEN go toward the same singles and doubles ratings.
- **They can link their account.** With Log in with OPEN, which needs [its own approval](getting-approved.md#approvals-you-ask-for-separately), your app knows which OPEN player it is talking to and never matches people by name.
- **Their personal details stay private.** OPEN never gives you a player's name, email, or city. You get their age and gender division only if they allow it. See [what OPEN never shares](scopes.md#what-open-never-shares).

**For the organizers you serve**

- **Less work after an event.** Your application can send an Organizer's results once the Organizer grants it access.
- **The same match counts once.** OPEN [checks for duplicates](submitted-matches.md#duplicates) when a match also arrives from a player or another platform.

No official OPEN rating is live yet. You can build and test your integration in the sandbox now. Before you send match results or show a rating, read [what the pilot means](#the-pilot).

To start, read [Start here](start-here.md). If you are a developer, [Getting approved](getting-approved.md) has the steps from the sandbox to production.

## What is here

- [Start here](start-here.md): OPEN and its pilot in plain words, for clubs, leagues, and founders, with which option fits you and what to do next.
- [Glossary](glossary.md): what the words on this site mean, in plain sentences.
- [Submission format](submission-format.md): the one match [payload](glossary.md#payload) every partner path uses, version 1, with its fields, rules, errors, [endpoints](glossary.md#endpoint), and CSV columns.
- [Match results CSV](match-results-csv.md): for organizers, how to fill in and upload a file of match results, with a template to download and how to fix a row that fails.
- [Error codes](error-codes.md): every error code the partner operations and the token endpoint return, with whether a retry can succeed and what to do.
- [API reference](api/index.md): every operation and schema of the OPEN API, one page per backend release, rendered from that release's [OpenAPI document](glossary.md#openapi-document). Before the build publishes a document, it checks that OPEN's own release process signed it.
- [Interactive API docs](https://api.openpb.org/api/v1/docs): the reference the production API serves. Try it out sends only GET requests there. To try every operation, use the sandbox.
- [OPEN for developers](https://dev.openpb.org/): how OPEN works inside, from its architecture to how a match becomes a rating.

## Working with OPEN

- [Scopes and data shared](scopes.md): what each [scope](glossary.md#scope-and-scope-set) lets your application do, every field you can get, and what OPEN never shares about a player.
- [Limits](limits.md): how many requests you can send, how large they can be, and what to do when you reach a limit.
- [Versioning and changelog](versioning.md): what OPEN promises not to break, how much notice you get, and where the changes are listed.
- [Getting approved](getting-approved.md): the steps from the sandbox to production, what reviewers check, and who approves.
- [Security and data handling](security.md): how OPEN protects players' data, what your integration must do, and how to report a vulnerability.
- [How OPEN treats submitted matches](submitted-matches.md): confirmation, duplicates, disputes, corrections, and how ratings follow.
- [Support and status](support.md): where to ask, where to report a bug, and how to see whether OPEN is working.

<!-- guides:start -->
## Guides

- [Quick start](guides/quick-start.md): connect your app in about 15 minutes, on your own machine. Read a rating, show the rating card, link a player, and receive a webhook.
- [Integration guide](guides/integration.md): go from the sandbox to production, with ratings reads, match submission, and the display rules.
- [Account linking](guides/account-linking.md): let a player link their OPEN account to your platform with Log in with OPEN.
- [Sandbox](guides/sandbox.md): run the OPEN backend on your own machine, with made-up data, to build and test.
- [Client libraries](guides/client-libraries.md): install a Python or TypeScript [client](glossary.md#client-library) that handles tokens, waiting, and errors for you.
- [Agent skills](guides/agent-skill.md): install a [skill](glossary.md#agent-skill) that teaches an AI coding assistant to send matches, show ratings and rating cards, or link accounts and receive webhooks.

<!-- guides:end -->

## For tools and agents

This site serves [/llms.txt](https://partner.openpb.org/llms.txt), an index of its pages, and [/llms-full.txt](https://partner.openpb.org/llms-full.txt), the text of the site's pages with the API operations that partners use. Both are built from the same sources as the pages.

## Free, always

The [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out paid tiers and premium features. Reading ratings and sending matches cost nothing, for every partner.

## Help and security

[Support and status](support.md) says where to ask a question and where to report a bug in the API or a problem with this site. Report a security problem privately, as the [security policy](https://github.com/openpickleball/.github/blob/main/SECURITY.md) describes.

The site's text is licensed under [CC BY 4.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE). The API reference, the submission format, the error codes, the match results CSV page and its template, and the site's code are licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE).

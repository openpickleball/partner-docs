---
description: What this site is for, the state of OPEN, why to partner with it, and where to find the API reference.
---

# OPEN for partners

OPEN, the Open Pickleball Evaluation Network, is a free, open-source, community-governed pickleball rating network. This site is for partners: platforms, club systems, and tournament tools that send matches to OPEN or show OPEN ratings in their app.

## Current status

!!! warning "No OPEN rating is live"

    OPEN is in early development and publishes no OPEN ratings yet. Any rating the API serves is a pilot rating: it is for testing and can change. Do not show it to players as an OPEN rating.

## Why partner with OPEN

**For your platform**

- **It is free.** Reading ratings and sending matches cost nothing, and the [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out paid tiers.
- **You can check how it works.** The code is open source and the rating spec is published. No company owns OPEN.
- **You can try it before you ask for anything.** The sandbox runs on your own machine, with no OPEN account and no approval.
- **Changes come with notice.** Once OPEN approves the first partner application for production, the [versioning policy](versioning.md) promises at least six months before OPEN removes something you use. Security and privacy fixes are the exception.

**For your players**

- **Their matches count in one place.** Results from every platform that sends matches to OPEN go toward the same singles and doubles ratings.
- **They can link their account.** With Log in with OPEN, which needs [its own approval](getting-approved.md#approvals-you-ask-for-separately), your app knows which OPEN player it is talking to and never matches people by name.
- **Their personal details stay private.** OPEN never gives you a player's name, email, or city. You get their age and gender division only if they allow it. See [what OPEN never shares](scopes.md#what-open-never-shares).

**For the organizers you serve**

- **Less work after an event.** Your application can send an Organizer's results once the Organizer grants it access.
- **The same match counts once.** OPEN [checks for duplicates](submitted-matches.md#duplicates) when a match also arrives from a player or another platform.

No OPEN rating is live yet. Today you can build and test your integration, but you cannot show players a real OPEN rating.

To start, read [Getting approved](getting-approved.md).

## What is here

- [Submission format](submission-format.md): the one match payload every partner path uses, version 1, with its fields, rules, errors, endpoints, and CSV columns.
- [Match results CSV](match-results-csv.md): for organizers, how to fill in and upload a file of match results, with a template to download and how to fix a row that fails.
- [Error codes](error-codes.md): every error code the partner operations and the token endpoint return, with whether a retry can succeed and what to do.
- [API reference](api/index.md): every operation and schema of the OPEN API, one page per backend release, rendered from that release's OpenAPI document. The build checks each document's provenance before it publishes it.
- [Interactive API docs](https://api.openpb.org/api/v1/docs): the reference the production API serves. Try it out sends only GET requests there. To try every operation, use the sandbox.
- [OPEN for developers](https://dev.openpb.org/): how OPEN works inside, from its architecture to how a match becomes a rating.

## Working with OPEN

- [Scopes and data shared](scopes.md): what each scope lets your application do, every field you can get, and what OPEN never shares about a player.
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
- [Client libraries](guides/client-libraries.md): install a Python or TypeScript client that handles tokens, waiting, and errors for you.
- [Agent skill](guides/agent-skill.md): install a skill that teaches an AI coding assistant to build match submission.

<!-- guides:end -->

## For tools and agents

This site serves [/llms.txt](https://partner.openpb.org/llms.txt), an index of its pages, and [/llms-full.txt](https://partner.openpb.org/llms-full.txt), the full text of every page, the API reference included. Both are built from the same sources as the pages.

## Free, always

The [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out paid tiers and premium features. Reading ratings and sending matches cost nothing, for every partner.

## Help and security

[Support and status](support.md) says where to ask a question and where to report a bug in the API or a problem with this site. Report a security problem privately, as the [security policy](https://github.com/openpickleball/.github/blob/main/SECURITY.md) describes.

The site's text is licensed under [CC BY 4.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE). The API reference, the submission format, the error codes, the match results CSV page and its template, and the site's code are licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE).

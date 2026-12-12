---
description: What this site is for, the state of OPEN, and where to find the API reference.
---

# OPEN for partners

OPEN, the Open Pickleball Evaluation Network, is a free, open-source, community-governed pickleball rating network. This site is for partners: platforms, club systems, and tournament tools that send matches to OPEN or show OPEN ratings in their app.

## Current status

!!! warning "No OPEN rating is live"

    OPEN is in early development and publishes no ratings yet. Any rating the API serves is a demonstration rating. Do not show it to players as an OPEN rating.

## What is here

- [Submission format](submission-format.md): the one match payload every partner path uses, version 1, with its fields, rules, errors, endpoints, and CSV columns.
- [Match results CSV](match-results-csv.md): for organizers, how to fill in and upload a file of match results, with a template to download and how to fix a row that fails.
- [Error codes](error-codes.md): every error code the partner operations and the token endpoint return, with whether a retry can succeed and what to do.
- [API reference](api/index.md): every operation and schema of the OPEN API, one page per backend release, rendered from that release's OpenAPI document. The build checks each document's provenance before it publishes it.

<!-- guides:start -->
## Guides

- [Integration guide](guides/integration.md): go from the sandbox to production, with ratings reads, match submission, and the display rules.
- [Account linking](guides/account-linking.md): let a player link their OPEN account to your platform with Log in with OPEN.
- [Sandbox](guides/sandbox.md): run the OPEN backend on your own machine, with made-up data, to build and test.
- [Agent skill](guides/agent-skill.md): install a skill that teaches an AI coding assistant to build match submission.

<!-- guides:end -->

## For tools and agents

This site serves [/llms.txt](https://partner.openpb.org/llms.txt), an index of its pages, and [/llms-full.txt](https://partner.openpb.org/llms-full.txt), the full text of every page, the API reference included. Both are built from the same sources as the pages.

## Free, always

The [mission charter](https://github.com/openpickleball/.github/blob/main/CHARTER.md) rules out paid tiers and premium features. Reading ratings and sending matches cost nothing, for every partner.

## Help and security

Ask questions or report a problem with this site in [its issues](https://github.com/openpickleball/partner-docs/issues). Report a security problem privately, as the [security policy](https://github.com/openpickleball/.github/blob/main/SECURITY.md) describes.

The site's text is licensed under [CC BY 4.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE). The API reference, the submission format, the error codes, the match results CSV page and its template, and the site's code are licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE).

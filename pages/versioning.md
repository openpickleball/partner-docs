---
description: What OPEN promises not to break in the partner API, how much notice you get before a change, and where each release's changelog is.
---

# Versioning and changelog

OPEN gives partners at least six months' notice before it removes something they use. The promise starts when OPEN approves the first partner application for production. Until then, a breaking change needs only a changelog entry. Release v0.3.0 removed a field from the rating answers this way.

No partner operation or field is deprecated in the release [v0.3.0](api/index.md).

## What the promise covers

- Every operation that accepts a partner's access token. The [scopes page](scopes.md#what-each-operation-returns) lists them all.
- The token endpoint, `/oauth/token/`.
- The [error codes](error-codes.md) those operations and the token endpoint return.
- The [submission format](submission-format.md).

The API reference also lists operations the OPEN app uses, such as the ones that register an application or request production access. They are outside the promise and can change with the app.

## What counts as a breaking change

| Breaking | Not breaking |
| --- | --- |
| Removing or renaming an operation, a field, or an enum value | Adding an operation |
| Adding a required input field | Adding an optional input field |
| Tightening validation | Loosening validation |
| Changing what a field means | Adding a field to an answer |
| Adding an HTTP status to an operation | Adding an enum value to an answer |
| Changing an error code's status, meaning, or retry rule | Adding an error code under a status the operation already lists |

## What your code must tolerate

Changes that are not breaking can come in any release, with no notice. So your code must:

- ignore fields it does not know in an answer
- accept an enum value it does not know, such as a new match status, without failing
- handle an error code it does not know by its HTTP status
- never read meaning from a `message`, whose text can change at any time

## How much notice you get

- **A deprecated operation or field** keeps working for at least six months after the notice. Most changes happen this way inside `/api/v1/`: OPEN adds the new operation or field beside the old one.
- **A new API version**, `/api/v2/`, is only for a change to many operations at once. `/api/v1/` then stays up for at least twelve months after `/api/v2/` ships.
- **A security or privacy fix** can break the promise with no notice period. OPEN emails production partners as soon as it is safe to tell them, and records the change in the changelog.

## How you hear about it

When OPEN deprecates something, you will see:

- a `Deprecation` header and a `Sunset` header on answers from a deprecated operation. `Sunset` holds the date it can stop working.
- `deprecated: true` in the OpenAPI document
- an entry in the changelog
- an email to the owner and the security contact of every production application

Nothing is deprecated today, so no answer carries these headers yet. Log them if you see them.

## The changelog

Each release is on the backend's [releases page](https://github.com/openpickleball/backend/releases). From v0.1.3 on, it has release notes in plain language and a generated file, `changelog.md`, with every change to the partner operations since the release before. Read the notes too: some changes to a rule do not show in the generated file. In v0.3.0, these are among them:

- Two `external_id` values are two matches, and both normally count, even with the same teams, date, and scores.
- After the trial period, a match is normally recorded beside a player's unconfirmed report and counts, where it confirmed the report before. [Two matches on one day](submission-format.md#two-matches-on-one-day) has the full rules.
- Webhook events are now version 2, without `imported_reliability`.
- A page with the first rating card, `/embed/v1/card.js`, now always shows "Rating not available".
- A player with only self-reported matches now stays below a reliability of 60.

Compare versions by the release tag, such as `v0.3.0`. Do not use `info.version` in the OpenAPI document: it does not change from release to release.

### Check that the changelog is genuine

OPEN's release workflow signs `changelog.md` and `openapi.json`. To check a changelog, download `changelog.md` and `openapi.sigstore.json` from the release, install [cosign](https://github.com/sigstore/cosign), and run:

```bash
cosign verify-blob-attestation --bundle openapi.sigstore.json --type slsaprovenance1 --certificate-identity https://github.com/openpickleball/backend/.github/workflows/release.yml@refs/tags/v0.3.0 --certificate-oidc-issuer https://token.actions.githubusercontent.com changelog.md
```

Put the release's own tag after `refs/tags/`. The command fails if the file is not the one the workflow signed. To check the OpenAPI document, name `openapi.json` at the end instead. This site runs the same check before it publishes a release in its [API reference](api/index.md).

## The full policy

The policy and its reasons are in the backend's [decision record 0121](https://github.com/openpickleball/backend/blob/v0.3.0/docs/adr/0121-partner-api-versioning-and-deprecation.md).

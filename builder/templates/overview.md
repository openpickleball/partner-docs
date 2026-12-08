---
description: The OPEN API reference, one page per backend release, and how to check a release's OpenAPI document.
---

# API reference

The latest release is [{latest}]({latest}/index.md).

Each page is rendered from the OpenAPI document of one release of the OPEN backend. Pick the release your app was built against.

{versions}

## Check a document

Each release carries its OpenAPI document, `openapi.json`, and the Sigstore bundle of that document's build provenance attestation, `openapi.sigstore.json`. The attestation is signed by the backend's release workflow at the release's tag. This site's build checks it before it publishes a release, and fails if the check fails. To check a copy yourself, download both files and run [cosign](https://github.com/sigstore/cosign) with the release's tag:

```bash
cosign verify-blob-attestation --bundle openapi.sigstore.json --type slsaprovenance1 --certificate-identity https://github.com/openpickleball/backend/.github/workflows/release.yml@refs/tags/{latest} --certificate-oidc-issuer https://token.actions.githubusercontent.com openapi.json
```

Or, signed in to the GitHub CLI, with the document alone:

```bash
gh attestation verify openapi.json --repo openpickleball/backend --signer-workflow openpickleball/backend/.github/workflows/release.yml --source-ref refs/tags/{latest}
```

Both fail on a file that differs from the one the attestation names.

The API reference is part of the OPEN API specification and is licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE).

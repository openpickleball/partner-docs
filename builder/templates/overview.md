---
description: The OPEN API reference, one page per backend release, and how to check a release's OpenAPI document.
---

# API reference

The latest release is [{latest}]({latest}/index.md).

Each page is rendered from the OpenAPI document of one release of the OPEN backend. Pick the release your app was built against.

{versions}

## Check a document

Each release carries its OpenAPI document, `openapi.json`, and that document's SLSA provenance, `openapi.intoto.jsonl`. This site's build checks the provenance before it publishes a release, and fails if the check fails. To check a copy yourself, download both files and run [slsa-verifier](https://github.com/slsa-framework/slsa-verifier) with the release's tag:

```bash
slsa-verifier verify-artifact openapi.json --provenance-path openapi.intoto.jsonl --source-uri github.com/openpickleball/backend --source-tag {latest}
```

It fails on a file that differs from the one the provenance names.

The API reference is part of the OPEN API specification and is licensed under [Apache-2.0](https://github.com/openpickleball/partner-docs/blob/main/LICENSE-APACHE).

# OPEN partner API request collection

A ready-made collection of the partner API requests, in the order the integration guide teaches them. Run it against the [partner sandbox](../pages/guides/sandbox.md) on your own machine to go from credentials to working calls in minutes.

It is a [Bruno](https://www.usebruno.com) collection, stored as plain `.bru` files. It is licensed under Apache-2.0 (`LICENSE-APACHE` at the top of this repository).

> No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating.

## The requests

| # | Request | Guide step |
| --- | --- | --- |
| 1 | Get an access token (`POST /oauth/token/`) | 2 |
| 2 | Read one player's ratings | 3 |
| 3 | Look up ratings for many players (`GET`) | 4 |
| 4 | Look up ratings with a JSON body (`POST`) | 4 |
| 5 | Submit one match | 5 |
| 6 | Submit the same match again (409 `duplicate_match`) | 5 |
| 7 | Read one match | 6 |
| 8 | List matches by external ID | 6 |
| 9 | Correct a match | 6 |
| 10 | Void a match | 6 |
| 11 | Check a bulk batch | 7 |
| 12 | Submit a bulk batch | 7 |
| 13 | Read the batch statuses again | 7 |
| 14 | Void the batch match (clean-up) | none |
| 15 | Revoke the token | 8 |
| 16 | Use the revoked token (401 `unauthorized`) | 8 |

The token request keeps the token for every later request, and each request after it keeps the OPEN Codes the next ones need. Run them in order. Each request asserts the answer it expects, so a run also tells you whether the sandbox behaves as the guide says. Every external ID ends with a new suffix on each run, so you can run the whole collection again without a reset. Request 14 voids the batch match, so a run does not leave it counting.

## Run it

1. Start the sandbox and print its values, as the sandbox guide says:

    ```bash
    OPEN_SANDBOX_IMAGE=ghcr.io/openpickleball/backend:<commit> docker compose up -d --wait
    docker compose logs setup
    ```

2. In the `sandbox` environment (`environments/sandbox.bru`), replace each placeholder with the value setup printed: `client_id`, `client_secret`, the Organizer code, the Event code, and the OPEN Code of `sandbox-player-1`. Change nothing else. The OPEN Codes change after each sandbox reset.

3. Run it:

    - In the Bruno app: open this folder as a collection, select the `sandbox` environment, and run the collection.
    - With the Bruno CLI pinned in this repository. From the repository root, install it once with `npm ci --ignore-scripts`, then run, from this folder, without editing the environment file:

        ```bash
        ../node_modules/.bin/bru run --env sandbox --env-var client_id=<client_id> --env-var client_secret=<client secret> --env-var organizer=<Organizer code> --env-var event=<Event code> --env-var player=<OPEN Code of sandbox-player-1>
        ```

## Other request tools

Most request tools import an OpenAPI document. Each backend release publishes its document, `openapi.json`, on the [backend's Releases page](https://github.com/openpickleball/backend/releases). Import it, set the server to `http://localhost:8000`, and get a token from `http://localhost:8000/oauth/token/` with the client credentials grant, as request 1 does.

## Checks

`collection.toml` at the top of this repository names the backend release the collection is checked against. CI runs two checks on every pull request (`.github/workflows/collection.yml`):

- `uv run python -m collection_check openapi` downloads that release's `openapi.json`, verifies it with cosign as the site build does (also that the release workflow signed it at the pinned commit), and fails when a request does not match an operation, its query parameters, its request body schema, its scopes, or its listed status codes. The two OAuth endpoints are not in the document and are checked against a fixed shape.
- `uv run python -m collection_check sandbox` downloads `sandbox/compose.yaml` at that release's commit (checked by sha256), checks that the release's public image still has the pinned digest, starts a fresh sandbox from it, runs every request twice with the Bruno CLI pinned in `package-lock.json`, and removes the sandbox again. It needs Docker and `npm ci --ignore-scripts` first. The sandbox's database and Valkey images come from the backend's `compose.yaml`, which names them by tag (`postgres:18`, `valkey/valkey:8`), not by digest.

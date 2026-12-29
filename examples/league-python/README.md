# Example league integration (Python)

A small Python program for a made-up league platform. It sends the league's results to OPEN and reads its players' ratings, against the [partner sandbox](../../pages/guides/sandbox.md) on your own machine. It follows the [integration guide](../../pages/guides/integration.md) step by step, with plain HTTP calls (httpx), so you can copy its parts into your own platform.

> No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches sent during the pilot carry over and count toward official ratings. Sandbox matches never do. Every rating the API serves is a pilot rating. Never present one to players as an official OPEN rating.

## What it does

Each run:

1. Gets one access token with the client credentials grant and reuses it. It asks for a new one before the old one expires.
2. Checks that OPEN lists the Organizer, verified. Otherwise it stops.
3. Reads, through the ratings lookup, which of its platform player IDs a confirmed link of the Organizer resolves. `not-linked-player` has no link, so the program warns about it.
4. Checks the matches it has not recorded yet with the bulk check.
5. Submits only the matches the check passed, with the bulk request, and keeps each OPEN Code.
6. Reads the status of every recorded match again, page by page, and follows a voided match to its correction.
7. Prints each match's outcome and each player's ratings, every rating with its reliability.

## The rules it shows

- **One token.** A token is reused until it is close to expiry: a minute before, or a quarter of its lifetime for a short token. After a 401, it gets one new token and sends the request once more. A second 401 stops the run.
- **429.** It waits the `Retry-After` seconds, then sends the same request once more. One wait per request, also across a resend after a 401: a second 429 stops the run. It does not loop. A missing `Retry-After`, or one over `--max-wait` (300 seconds by default), stops the run without waiting.
- **Failures are kept.** A match OPEN refuses is kept in the state file with OPEN's reasons: the code, the message, and each field error. The next run does not send it again while its payload is unchanged, and says so, unless it failed only for a missing link that is now confirmed.
- **Idempotent recovery.** A match whose `external_id` OPEN already recorded (field code `duplicate_external_id`) is marked recorded, with the earlier match's OPEN Code from `existing_code`. The program then reads its status, because the earlier match may be voided.
- **At most 100.** Bulk bodies, lookups, and status reads send at most 100 values a request.
- **Reliability next to every rating.** A rating is printed with its `reliability` and `reliability_level`, with a note when it may change, and with the label "Pilot rating". A player OPEN does not find or share prints no rating.
- **Credentials from the environment only.** Nothing is written to a file or a log except the outcome of each match.

## Run it

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and Docker.

1. Start the sandbox and print its values, as the [sandbox guide](../../pages/guides/sandbox.md#start-the-sandbox) says:

    ```bash
    OPEN_SANDBOX_IMAGE=ghcr.io/openpickleball/backend:<commit> docker compose up -d --wait
    docker compose logs setup
    ```

2. Put the values setup printed in your shell:

    ```bash
    export OPEN_BASE_URL=http://localhost:8000
    export OPEN_CLIENT_ID='<client_id from setup>'
    export OPEN_CLIENT_SECRET='<client secret from setup>'
    export OPEN_ORGANIZER='<Organizer code from setup>'
    export OPEN_EVENT='<Event code from setup>'
    ```

    `OPEN_BASE_URL` defaults to `http://localhost:8000`. A missing value stops the program with exit code 2 and its name.

3. From this folder:

    ```bash
    uv run python -m league_example
    ```

Run it again: it sends nothing it already recorded, skips the failed match, and reads the statuses and ratings again.

To see a 429 and a token renewal, start the sandbox with lower limits, as in [Lower the limits](../../pages/guides/sandbox.md#lower-the-limits):

```bash
API_PARTNER_THROTTLE_PER_MINUTE=4 OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS=60 docker compose up -d --wait
```

Then run the sandbox's advisory check:

```bash
docker compose exec web python manage.py sandbox_check --client-id open-sandbox-client
```

Exit codes: 0 when the run finished (a failed match is kept, not an error), 1 when OPEN stopped the run or answered something the program cannot read (the state is kept), when the state file cannot be read (the file is left as it is), or when it cannot be saved, such as in a read-only folder or on a full disk, 2 when a value is missing or not valid.

## The state file

The program keeps the platform's record in `league-platform.json` in the current folder (`--state PATH` to change it). A real platform keeps the same in its database. For each match it holds:

- `recorded`: the OPEN Code, the status last read (`pending`, `confirmed`, `disputed`, or `voided`), `held`, the correction's code, and `listed`, false when OPEN no longer lists the match (for example after a sandbox reset). Such a match is reported as needing attention.
- `failed`: OPEN's reasons, and the sha256 fingerprint of the payload that failed.

It also keeps the day the results were built from, so every run builds the same payloads.

## Fix and resend a failed match

The league's fourth match names `not-linked-player`, which has no confirmed link, so OPEN refuses it with `unmapped_player`. OPEN did not store it, so the same `external_id` is right when you send it again. The program sends a failed match again in two cases only:

- Its payload changed, such as a corrected score: the fingerprint no longer matches.
- It failed only with `unmapped_player`, and every platform player ID it names now resolves in the run's link read: the Organizer confirmed the missing link. The payload is the same, and the program says the link is now confirmed.

Any other failure with an unchanged payload stays skipped, with its reasons. To start over, delete the state file and reset the sandbox.

## Tests

The tests need no network: they run against a fake OPEN on `httpx.MockTransport`.

```bash
uv sync --locked
uv run ruff check . && uv run ruff format --check .
uv run mypy .
uv run pytest
```

`uv run python -m collection_check example`, from the repository root, runs this program twice against a fresh sandbox of the release in `collection.toml`, with the lower limits, checks the result, and runs `sandbox_check`. CI runs it in `.github/workflows/example.yml`.

## License

Apache-2.0, in `LICENSE-APACHE` at the top of this repository ([`../../LICENSE-APACHE`](../../LICENSE-APACHE)). Every player in it is made up.

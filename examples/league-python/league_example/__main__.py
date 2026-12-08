# SPDX-License-Identifier: Apache-2.0
"""Run the example league against OPEN.

From this folder, with the five values the sandbox setup printed in the
environment:

    uv run python -m league_example

Exit codes: 0 when the run finished (failed matches are kept, not an
error), 1 when OPEN stopped the run, 2 when a value is missing.
"""

from __future__ import annotations

import argparse
import logging
import math
import os
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

from league_example import report, store, sync
from league_example.client import DEFAULT_MAX_WAIT, ApiError, OpenClient
from league_example.config import ConfigError, from_env
from league_example.league import season

logger = logging.getLogger("league_example")


def seconds(value: str) -> float:
    """A --max-wait value: a finite number of seconds, zero or more."""
    try:
        number = float(value)
    except ValueError:
        number = math.nan
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError(f"{value!r} is not a number of seconds, 0 or more.")
    return number


def main(argv: list[str] | None = None, transport: httpx.BaseTransport | None = None) -> int:
    """Run once. `transport` replaces the network, for tests."""
    parser = argparse.ArgumentParser(prog="python -m league_example")
    parser.add_argument(
        "--state",
        type=Path,
        default=Path("league-platform.json"),
        help="the platform's state file (default: league-platform.json)",
    )
    parser.add_argument(
        "--max-wait",
        type=seconds,
        default=DEFAULT_MAX_WAIT,
        help="the longest Retry-After to wait for, in seconds (default: 300)",
    )
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    # httpx logs each request at INFO. The example logs its own steps.
    logging.getLogger("httpx").setLevel(logging.WARNING)

    try:
        config = from_env(os.environ)
    except ConfigError as error:
        logger.error("%s", error)
        return 2

    try:
        state = store.load(args.state)
    except store.StateError as error:
        # The file is left as it is, for the operator to fix or remove.
        logger.error("%s", error)
        return 1
    if state.season_day is None:
        # UTC, the server's time zone: a match must not be played in the future.
        state.season_day = datetime.now(UTC).date().isoformat()
    matches = season(date.fromisoformat(state.season_day))

    def save() -> None:
        store.save(args.state, state)

    with httpx.Client(base_url=config.base_url, timeout=30.0, transport=transport) as http:
        client = OpenClient(config, http, max_wait=args.max_wait)
        try:
            result = sync.run(
                client,
                organizer=config.organizer,
                event=config.event,
                matches=matches,
                state=state,
                save=save,
            )
        except store.SaveError as error:
            logger.error("%s", error)
            return 1
        except (ApiError, sync.SyncError, httpx.HTTPError) as error:
            # Report why the run stopped first, then any failure to keep the state.
            logger.error("The run stopped: %s.", error)
            try:
                save()
            except store.SaveError as save_error:
                logger.error("%s", save_error)
                return 1
            logger.error("The state is kept in %s.", args.state)
            return 1
    try:
        save()
    except store.SaveError as error:
        logger.error("%s", error)
        return 1
    print(report.render(result, state))
    return 0


if __name__ == "__main__":
    sys.exit(main())

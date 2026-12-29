# SPDX-License-Identifier: Apache-2.0
"""Run the example league integration against a fresh local sandbox.

Starts a sandbox of the release in collection.toml, the same way the
collection check does, with lower limits so a run meets a 429 and a short
token lifetime. Runs examples/league-python twice on one state file, checks
what it kept and printed, runs the sandbox's own sandbox_check, and removes
the sandbox again.
"""

from __future__ import annotations

import json
import logging
import re
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from collection_check import sandbox
from collection_check.config import ReleasePin

logger = logging.getLogger(__name__)

PROJECT = "open-example-check"
# Low enough that the two runs meet a 429, and that a token is renewed.
LIMITS = {"API_PARTNER_THROTTLE_PER_MINUTE": "4", "OAUTH_ACCESS_TOKEN_EXPIRE_SECONDS": "60"}
BASE_URL = "http://localhost:8000"
RECORDED = ("example-league-1", "example-league-2", "example-league-3", "example-league-5")
FAILED = "example-league-4"
WAITED = "OPEN answered 429: waiting"
# A printed rating, and the same with its reliability next to it.
RATING = re.compile(r"^\s+(singles|doubles) [0-9.]+")
WITH_RELIABILITY = re.compile(r"^\s+(singles|doubles) [0-9.]+, reliability [0-9.]+ \(")
SANDBOX_PASSES = ("Submitted matches of its own", "Handled a 429")


def example_env(values: Mapping[str, str], base: Mapping[str, str]) -> dict[str, str]:
    """The example's environment: the caller's, with the five values setup printed."""
    env = {name: value for name, value in base.items() if name != "VIRTUAL_ENV"}
    env.update(
        {
            "OPEN_BASE_URL": BASE_URL,
            "OPEN_CLIENT_ID": values["client_id"],
            "OPEN_CLIENT_SECRET": values["client_secret"],
            "OPEN_ORGANIZER": values["organizer"],
            "OPEN_EVENT": values["event"],
        }
    )
    return env


def check_runs(state: dict[str, Any], first: str, second: str) -> list[str]:
    """What the two runs should have kept and printed."""
    problems = []
    matches = state.get("matches", {})
    for external_id in RECORDED:
        record = matches.get(external_id) or {}
        if record.get("outcome") != "recorded" or not str(record.get("code", "")).startswith("M-"):
            problems.append(f"{external_id} is not kept as recorded with an OPEN Code.")
    failed = matches.get(FAILED) or {}
    codes = [e.get("code") for e in (failed.get("failure") or {}).get("errors", [])]
    if failed.get("outcome") != "failed" or "unmapped_player" not in codes:
        problems.append(f"{FAILED} is not kept as failed with unmapped_player.")
    if f"{FAILED}: not sent" not in second:
        problems.append(f"The second run did not skip {FAILED}, which failed unchanged.")
    if WAITED not in first + second:
        problems.append("Neither run waited for Retry-After after a 429.")
    for number, output in ((1, first), (2, second)):
        ratings = [line for line in output.splitlines() if RATING.match(line)]
        if not ratings:
            problems.append(f"Run {number} printed no rating with its reliability.")
        for line in ratings:
            if not WITH_RELIABILITY.match(line):
                shown = RATING.match(line)
                assert shown is not None
                problems.append(
                    f"Run {number} printed a rating without its reliability: "
                    f"{shown.group(0).strip()}"
                )
        if "provisional" in output.lower():
            problems.append(
                f'Run {number} printed the word "provisional", which players should not see.'
            )
    return problems


def check_sandbox_report(report: str) -> list[str]:
    """The sandbox_check lines the example must pass."""
    lines = report.splitlines()
    return [
        f"sandbox_check did not pass: {name}"
        for name in SANDBOX_PASSES
        if not any(line.startswith(f"[pass] {name}") for line in lines)
    ]


def _run_example(example: Path, state: Path, env: Mapping[str, str]) -> tuple[int, str]:
    """Run the example once, showing its output as it comes."""
    command = ["uv", "run", "--locked", "python", "-m", "league_example", "--state", str(state)]
    lines = []
    with subprocess.Popen(
        command,
        cwd=example,
        env=dict(env),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    ) as process:
        assert process.stdout is not None
        for line in process.stdout:
            sys.stdout.write(line)
            lines.append(line)
        code = process.wait()
    return code, "".join(lines)


def run(pin: ReleasePin, workdir: Path, example: Path, base_env: Mapping[str, str]) -> int:
    """Start the sandbox, run the example twice, check it, and stop the sandbox."""
    state = workdir / "league-platform.json"
    state.unlink(missing_ok=True)
    problems: list[str] = []
    with sandbox.started(pin, workdir, project=PROJECT, env=LIMITS) as box:
        env = example_env(box.values, base_env)
        outputs = []
        for attempt in (1, 2):
            logger.info("Run %d of the example against %s", attempt, pin.image)
            code, output = _run_example(example, state, env)
            if code != 0:
                print(f"Run {attempt} of the example exited {code}.", file=sys.stderr)
                return 1
            outputs.append(output)
        problems += check_runs(json.loads(state.read_text(encoding="utf-8")), *outputs)
        command = ["exec", "-T", "web", "python", "manage.py", "sandbox_check"]
        report = box.compose(*command, "--client-id", box.values["client_id"])
        print(report.stdout, end="")
        if report.returncode != 0:
            problems.append(f"sandbox_check exited {report.returncode}: {report.stderr}")
        problems += check_sandbox_report(report.stdout)
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print(f"The example ran twice against {pin.tag} and followed the rules.")
    return 0

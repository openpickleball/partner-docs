# SPDX-License-Identifier: Apache-2.0
"""Run the request collection against a fresh local sandbox.

Checks that the pinned image digest is the one the commit's tag names,
downloads the backend's sandbox/compose.yaml at the pinned commit and checks
its sha256, starts the sandbox with the pinned image (by digest), reads the
values its setup step prints, runs the collection twice with the pinned Bruno
CLI, and removes the sandbox and its data again.
"""

from __future__ import annotations

import logging
import os
import re
import subprocess
from pathlib import Path

from builder.releases import ReleaseError, download, sha256_of
from collection_check.config import ReleasePin

logger = logging.getLogger(__name__)

PROJECT = "open-collection-check"
LOG_VALUES = {
    "client_id": re.compile(r"^client_id:\s+(\S+)$", re.MULTILINE),
    "client_secret": re.compile(r"^client_secret:\s+(\S+)$", re.MULTILINE),
    "organizer": re.compile(r"^Organizer code:\s+(\S+)$", re.MULTILINE),
    "event": re.compile(r"^Event code:\s+(\S+)$", re.MULTILINE),
    "player": re.compile(r"^\s+sandbox-player-1\s+(P-\S+)\s", re.MULTILINE),
}


class SandboxError(Exception):
    """The sandbox did not start, or its setup output could not be read."""


def setup_values(log: str) -> dict[str, str]:
    """The environment values the collection needs, read from setup's output."""
    values = {}
    for name, pattern in LOG_VALUES.items():
        found = pattern.findall(log)
        if len(found) != 1:
            raise SandboxError(f"setup printed {len(found)} values for {name}, not one.")
        values[name] = found[0]
    return values


def fetch_compose(pin: ReleasePin, workdir: Path) -> Path:
    compose = workdir / "compose.yaml"
    download(pin.compose_url, compose, max_bytes=1024 * 1024)
    if sha256_of(compose) != pin.compose_sha256:
        raise ReleaseError("sandbox/compose.yaml does not have the sha256 in collection.toml.")
    return compose


def check_image(pin: ReleasePin) -> None:
    """Refuse an image digest that is not the one the commit's tag names now."""
    name, _, digest = pin.image.partition("@")
    command = [
        "docker",
        "buildx",
        "imagetools",
        "inspect",
        name,
        "--format",
        "{{.Manifest.Digest}}",
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0 or result.stdout.strip() != digest:
        found = result.stdout.strip() or result.stderr.strip()
        raise SandboxError(f"{name} is not {digest} (found {found}).")


def _compose(compose: Path, image: str, *args: str) -> subprocess.CompletedProcess[str]:
    command = ["docker", "compose", "-f", str(compose), "-p", PROJECT, *args]
    env = {**os.environ, "OPEN_SANDBOX_IMAGE": image}
    return subprocess.run(command, env=env, capture_output=True, text=True, check=False)


def run(pin: ReleasePin, workdir: Path, collection: Path, bru: Path, report: Path) -> int:
    """Start the sandbox, run the collection twice, and stop it. Returns bru's exit code."""
    check_image(pin)
    compose = fetch_compose(pin, workdir)
    try:
        started = _compose(compose, pin.image, "up", "-d", "--wait")
        if started.returncode != 0:
            logs = _compose(compose, pin.image, "logs", "--no-color").stdout
            raise SandboxError(f"The sandbox did not start:\n{started.stderr}\n{logs[-4000:]}")
        log = _compose(compose, pin.image, "logs", "--no-color", "--no-log-prefix", "setup")
        values = setup_values(log.stdout)
        # Twice, to prove a second run needs no reset.
        for attempt in (1, 2):
            command = [str(bru), "run", "--env", "sandbox", "--reporter-json", str(report)]
            for name, value in values.items():
                command += ["--env-var", f"{name}={value}"]
            logger.info("Run %d of the collection against %s", attempt, pin.image)
            code = subprocess.run(command, cwd=collection, check=False).returncode
            if code != 0:
                return code
        return 0
    finally:
        _compose(compose, pin.image, "down", "-v")

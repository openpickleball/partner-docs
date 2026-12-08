# SPDX-License-Identifier: Apache-2.0
"""Check the request collection in collection/.

Run it from the repository root:

    uv run python -m collection_check openapi
    uv run python -m collection_check sandbox
    uv run python -m collection_check example

`openapi` downloads the OpenAPI document of the release in collection.toml,
verifies it with cosign as the site build does, and checks every request
against it. `sandbox` starts a fresh local sandbox from that release, runs
the collection with the pinned Bruno CLI (npm ci first), and removes the
sandbox again. `example` starts a fresh sandbox the same way, with lower
limits, runs the example league integration in examples/league-python twice,
checks what it kept and printed and the sandbox's own sandbox_check, and
removes the sandbox. Both need Docker; `example` also needs uv.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import tomllib
from pathlib import Path

from builder import config as site_config
from builder import releases
from builder.config import ConfigError
from builder.releases import ReleaseError
from collection_check import bru, config, example, openapi, sandbox

ROOT = Path(__file__).resolve().parent.parent
COLLECTION = ROOT / "collection"
ENVIRONMENT = COLLECTION / "environments" / "sandbox.bru"
WORKDIR = ROOT / "build" / "collection"
BRU = ROOT / "node_modules" / ".bin" / "bru"
EXAMPLE = ROOT / "examples" / "league-python"


def check_openapi(pin: config.ReleasePin) -> int:
    site = site_config.load(ROOT / "site.toml")
    binary = releases.verifier(site.verifier, ROOT / ".cache" / "cosign")
    document = releases.fetch(pin.tag, WORKDIR / "releases", binary, pin.commit)
    requests = bru.collection(COLLECTION)
    problems = openapi.check(requests, document, openapi.environment_names(ENVIRONMENT))
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print(f"All {len(requests)} requests match the OpenAPI document of {pin.tag}.")
    return 0


def check_sandbox(pin: config.ReleasePin) -> int:
    if not BRU.exists():
        print("The Bruno CLI is not installed: run npm ci first.", file=sys.stderr)
        return 1
    WORKDIR.mkdir(parents=True, exist_ok=True)
    return sandbox.run(pin, WORKDIR, COLLECTION, BRU, WORKDIR / "report.json")


def check_example(pin: config.ReleasePin) -> int:
    workdir = ROOT / "build" / "example"
    workdir.mkdir(parents=True, exist_ok=True)
    return example.run(pin, workdir, EXAMPLE, os.environ)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m collection_check")
    parser.add_argument("check", choices=["openapi", "sandbox", "example"])
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        pin = config.load(ROOT / "collection.toml")
        if args.check == "openapi":
            return check_openapi(pin)
        if args.check == "example":
            return check_example(pin)
        return check_sandbox(pin)
    except (
        ConfigError,
        ReleaseError,
        sandbox.SandboxError,
        bru.BruError,
        tomllib.TOMLDecodeError,
    ) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

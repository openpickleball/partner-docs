# SPDX-License-Identifier: Apache-2.0
"""Check the request collection in collection/.

Run it from the repository root:

    uv run python -m collection_check openapi
    uv run python -m collection_check sandbox
    uv run python -m collection_check example
    uv run python -m collection_check skill
    uv run python -m collection_check csv
    uv run python -m collection_check pages

`openapi` downloads the OpenAPI document of the release in collection.toml,
verifies it with cosign as the site build does, and checks every request
against it. `sandbox` starts a fresh local sandbox from that release, runs
the collection with the pinned Bruno CLI (npm ci first), and removes the
sandbox again. `example` starts a fresh sandbox the same way, with lower
limits, runs the example league integration in examples/league-python twice,
checks what it kept and printed and the sandbox's own sandbox_check, and
removes the sandbox. Both need Docker; `example` also needs uv. `skill`
checks the agent skills in skills/ against the same verified document,
the error codes page, and the backend's webhook documentation at that
commit (collection_check.skill). `csv` checks the
match results CSV page and template against the backend's files at the
release's commit (collection_check.results_csv). `pages` checks the facts on
the "Working with OPEN" pages against the same verified document and the
backend's settings at that commit (collection_check.partner_pages).
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import tomllib
from pathlib import Path
from typing import Any

import yaml

from builder import config as site_config
from builder import releases
from builder.config import ConfigError
from builder.releases import ReleaseError
from collection_check import (
    bru,
    config,
    example,
    openapi,
    partner_pages,
    results_csv,
    sandbox,
    skill,
)

ROOT = Path(__file__).resolve().parent.parent
COLLECTION = ROOT / "collection"
ENVIRONMENT = COLLECTION / "environments" / "sandbox.bru"
WORKDIR = ROOT / "build" / "collection"
BRU = ROOT / "node_modules" / ".bin" / "bru"
EXAMPLE = ROOT / "examples" / "league-python"
SKILLS = ROOT / "skills"
ERROR_CODES = ROOT / "pages" / "error-codes.md"
RESULTS_PAGE = ROOT / "pages" / "match-results-csv.md"
RESULTS_TEMPLATE = ROOT / "pages" / "match-results-template.csv"
SCOPES_PAGE = ROOT / "pages" / "scopes.md"
LIMITS_PAGE = ROOT / "pages" / "limits.md"
# The "Working with OPEN" pages, in navigation order.
PARTNER_PAGES = (
    SCOPES_PAGE,
    LIMITS_PAGE,
    ROOT / "pages" / "versioning.md",
    ROOT / "pages" / "getting-approved.md",
    ROOT / "pages" / "security.md",
    ROOT / "pages" / "submitted-matches.md",
    ROOT / "pages" / "support.md",
)
# The check reads these files of a skill: the error codes it names, in every
# skill, and the field mapping table, in a skill that sends matches.
SKILL_CODES = "references/error-codes.md"
SKILL_MAPPING = "references/field-mapping.md"


def check_openapi(pin: config.ReleasePin) -> int:
    site = site_config.load(ROOT / "site.toml")
    binary = releases.verifier(site.verifier, releases.VERIFIER_CACHE)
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


def skill_problems(
    pin: config.ReleasePin, document: dict[str, Any] | None, webhooks: str | None = None
) -> list[str]:
    """Every problem in the skills. Without a document, only the offline checks."""
    folders = sorted(p.parent for p in SKILLS.glob("*/SKILL.md"))
    if not folders:
        return [f"no skill in {SKILLS.name}/"]
    problems: list[str] = []
    for folder in folders:
        found = skill.check_structure(folder, pin.tag)
        codes, mapping = folder / SKILL_CODES, folder / SKILL_MAPPING
        needed = [codes, mapping] if skill.shows_match_submission(folder) else [codes]
        missing = [path for path in needed if not path.is_file()]
        found += [f"{path.relative_to(folder).as_posix()} is missing" for path in missing]
        if missing:
            problems += [f"{folder.name}/{problem}" for problem in found]
            continue
        found += skill.check_error_codes(codes, ERROR_CODES)
        found += skill.check_error_mentions(folder, ERROR_CODES)
        if document is not None:
            found += skill.check_requests(folder, document, webhooks)
            found += skill.check_account_codes(folder, document)
            if mapping.is_file():
                found += skill.check_field_mapping(mapping, document)
        problems += [f"{folder.name}/{problem}" for problem in found]
    return problems


def check_skill(pin: config.ReleasePin) -> int:
    site = site_config.load(ROOT / "site.toml")
    binary = releases.verifier(site.verifier, releases.VERIFIER_CACHE)
    document = releases.fetch(pin.tag, WORKDIR / "releases", binary, pin.commit)
    downloaded = WORKDIR / "skill" / "webhooks.md"
    releases.download(pin.webhooks_url, downloaded)
    problems = skill_problems(pin, document, downloaded.read_text(encoding="utf-8"))
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    count = sum(len(skill.messages(p.parent)) for p in SKILLS.glob("*/SKILL.md"))
    print(
        f"All {count} requests and answers in {SKILLS.name}/"
        f" match the OpenAPI document of {pin.tag}."
    )
    return 0


def check_csv(pin: config.ReleasePin) -> int:
    missing = [path for path in (RESULTS_PAGE, RESULTS_TEMPLATE) if not path.is_file()]
    for path in missing:
        print(f"{path.name} is missing", file=sys.stderr)
    if missing:
        return 1
    page = RESULTS_PAGE.read_text(encoding="utf-8")
    template = RESULTS_TEMPLATE.read_bytes()
    backend_format = WORKDIR / "csv" / "csv-format.md"
    backend_template = WORKDIR / "csv" / "csv-results-template.csv"
    releases.download(pin.csv_format_url, backend_format)
    releases.download(pin.csv_template_url, backend_template)
    problems = results_csv.check_page(page, template)
    problems += results_csv.check_backend(
        page,
        template,
        backend_template.read_bytes(),
        backend_format.read_bytes(),
        pin.csv_format_sha256,
    )
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print(f"The match results CSV page and template match the backend's files at {pin.tag}.")
    return 0


def check_pages(pin: config.ReleasePin) -> int:
    missing = [path for path in PARTNER_PAGES if not path.is_file()]
    for path in missing:
        print(f"{path.name} is missing", file=sys.stderr)
    if missing:
        return 1
    site = site_config.load(ROOT / "site.toml")
    binary = releases.verifier(site.verifier, releases.VERIFIER_CACHE)
    document = releases.fetch(pin.tag, WORKDIR / "releases", binary, pin.commit)
    downloaded = WORKDIR / "pages" / "settings.py"
    releases.download(pin.settings_url, downloaded)
    settings = downloaded.read_text(encoding="utf-8")
    problems: list[str] = []
    for path in PARTNER_PAGES:
        page = path.read_text(encoding="utf-8")
        found: list[str] = []
        if path == SCOPES_PAGE:
            found += partner_pages.check_scopes(page, document)
        if path == LIMITS_PAGE:
            found += partner_pages.check_limits(page, document, settings)
        found += partner_pages.check_links(page, pin.tag)
        problems += [f"{path.name}: {problem}" for problem in found]
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print(f"The scopes, limits, and backend links on the partner pages match {pin.tag}.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m collection_check")
    parser.add_argument("check", choices=["openapi", "sandbox", "example", "skill", "csv", "pages"])
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        pin = config.load(ROOT / "collection.toml")
        if args.check == "openapi":
            return check_openapi(pin)
        if args.check == "example":
            return check_example(pin)
        if args.check == "skill":
            return check_skill(pin)
        if args.check == "csv":
            return check_csv(pin)
        if args.check == "pages":
            return check_pages(pin)
        return check_sandbox(pin)
    except (
        ConfigError,
        ReleaseError,
        sandbox.SandboxError,
        bru.BruError,
        skill.SkillError,
        yaml.YAMLError,
        tomllib.TOMLDecodeError,
    ) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

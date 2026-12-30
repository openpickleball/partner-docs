# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_every_locked_copy_of_an_overridden_package_is_at_its_exact_version() -> None:
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))
    overrides: dict[str, str] = package.get("overrides", {})
    assert overrides, "package.json overrides no package"

    # A nested copy's path ends the same way: node_modules/a/node_modules/b.
    locked: dict[str, dict[str, str]] = {}
    for path, entry in lock["packages"].items():
        if path:
            name = path.rpartition("node_modules/")[2]
            locked.setdefault(name, {})[path] = entry["version"]

    for name, version in overrides.items():
        assert re.fullmatch(r"\d+\.\d+\.\d+", version), f"{name}: {version} is not exact"
        assert name in locked, f"{name} is overridden but not locked"
        assert set(locked[name].values()) == {version}, f"{name}: {locked[name]}"

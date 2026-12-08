# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from builder import releases
from builder.config import VerifierPin


def test_asset_url() -> None:
    assert releases.asset_url("v1.2.3", "openapi.json") == (
        "https://github.com/openpickleball/backend/releases/download/v1.2.3/openapi.json"
    )


def test_download_refuses_http(tmp_path: Path) -> None:
    with pytest.raises(releases.ReleaseError):
        releases.download("http://example.com/openapi.json", tmp_path / "x")


def test_verifier_refuses_a_wrong_checksum(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(releases, "platform_name", lambda: "linux-amd64")
    monkeypatch.setattr(
        releases,
        "download",
        lambda url, dest, max_bytes: (
            dest.parent.mkdir(parents=True, exist_ok=True) or dest.write_bytes(b"not the binary")
        ),
    )
    pin = VerifierPin(version="v3.1.6", sha256={"linux-amd64": "0" * 64})
    with pytest.raises(releases.ReleaseError, match="wrong sha256"):
        releases.verifier(pin, tmp_path)
    assert not (tmp_path / "v3.1.6" / "cosign-linux-amd64").exists()


def test_verifier_accepts_the_pinned_binary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    body = b"made-up binary"
    monkeypatch.setattr(releases, "platform_name", lambda: "linux-amd64")
    monkeypatch.setattr(
        releases,
        "download",
        lambda url, dest, max_bytes: (
            dest.parent.mkdir(parents=True, exist_ok=True) or dest.write_bytes(body)
        ),
    )
    pin = VerifierPin(version="v3.1.6", sha256={"linux-amd64": hashlib.sha256(body).hexdigest()})
    path = releases.verifier(pin, tmp_path)
    assert path.read_bytes() == body


def test_verifier_download_allows_a_full_size_cosign(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # cosign-linux-amd64 v3.1.6 is 147143814 bytes.
    limits: list[int] = []
    body = b"made-up binary"

    def download(url: str, dest: Path, max_bytes: int) -> None:
        limits.append(max_bytes)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(body)

    monkeypatch.setattr(releases, "platform_name", lambda: "linux-amd64")
    monkeypatch.setattr(releases, "download", download)
    pin = VerifierPin(version="v3.1.6", sha256={"linux-amd64": hashlib.sha256(body).hexdigest()})
    releases.verifier(pin, tmp_path)
    assert limits == [releases.VERIFIER_MAX_BYTES]
    assert releases.VERIFIER_MAX_BYTES > 147143814


def fake_downloads(monkeypatch: pytest.MonkeyPatch, document: dict[str, Any]) -> list[str]:
    urls: list[str] = []

    def download(url: str, dest: Path) -> None:
        urls.append(url)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(document) if dest.name == "openapi.json" else "{}")

    monkeypatch.setattr(releases, "download", download)
    return urls


def test_fetch_runs_cosign_with_the_tag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, document: dict[str, Any]
) -> None:
    urls = fake_downloads(monkeypatch, document)
    calls: list[list[str]] = []

    def run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, "PASSED", "")

    monkeypatch.setattr(subprocess, "run", run)
    parsed = releases.fetch("v9.9.9", tmp_path, Path("/made/up/cosign"))
    assert parsed["info"]["version"] == "9.9.9"
    assert [u.rsplit("/", 1)[1] for u in urls] == ["openapi.json", "openapi.sigstore.json"]
    assert calls == [
        [
            "/made/up/cosign",
            "verify-blob-attestation",
            "--bundle",
            str(tmp_path / "v9.9.9" / "openapi.sigstore.json"),
            "--type",
            "slsaprovenance1",
            "--certificate-identity",
            "https://github.com/openpickleball/backend/.github/workflows/release.yml"
            "@refs/tags/v9.9.9",
            "--certificate-oidc-issuer",
            "https://token.actions.githubusercontent.com",
            str(tmp_path / "v9.9.9" / "openapi.json"),
        ]
    ]


def test_fetch_fails_when_verification_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, document: dict[str, Any]
) -> None:
    fake_downloads(monkeypatch, document)
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda command, **kwargs: subprocess.CompletedProcess(command, 1, "", "FAILED: digest"),
    )
    with pytest.raises(releases.ReleaseError, match="FAILED: digest"):
        releases.fetch("v9.9.9", tmp_path, Path("/made/up/cosign"))


def test_fetch_with_a_commit_pins_the_workflow_sha(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, document: dict[str, Any]
) -> None:
    fake_downloads(monkeypatch, document)
    calls: list[list[str]] = []

    def run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, "PASSED", "")

    monkeypatch.setattr(subprocess, "run", run)
    releases.fetch("v9.9.9", tmp_path, Path("/made/up/cosign"), commit="a" * 40)
    assert calls[0][-3:] == [
        "--certificate-github-workflow-sha",
        "a" * 40,
        str(tmp_path / "v9.9.9" / "openapi.json"),
    ]

# SPDX-License-Identifier: Apache-2.0
"""Fetch a backend release's OpenAPI document and verify its attestation.

Each backend release carries `openapi.json` and the Sigstore bundle of its
build provenance attestation, `openapi.sigstore.json` (openpickleball/backend
ADR 0120). The build downloads both and runs cosign, pinned to one version
and checked against a sha256 in site.toml. The bundle must be signed by the
backend's release workflow at the release's own tag. A document that fails
verification fails the build: the site never publishes an unverified copy.
"""

from __future__ import annotations

import hashlib
import json
import logging
import platform
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

from builder.config import VerifierPin

logger = logging.getLogger(__name__)

BACKEND = "openpickleball/backend"
DOCUMENT = "openapi.json"
ATTESTATION = "openapi.sigstore.json"
SIGNER = f"https://github.com/{BACKEND}/.github/workflows/release.yml"
ISSUER = "https://token.actions.githubusercontent.com"
MAX_BYTES = 32 * 1024 * 1024
# cosign's release binaries are 100 to 150 MB, far above the cap for a
# release document. The sha256 pin still decides what runs.
VERIFIER_MAX_BYTES = 256 * 1024 * 1024
TIMEOUT_SECONDS = 60
# Not under .cache/: Zensical uses that folder too, and a clean build empties
# it, so each build would download cosign again.
VERIFIER_CACHE = Path(__file__).resolve().parent.parent / ".cosign"


class ReleaseError(Exception):
    """A release's files could not be fetched or did not verify."""


class _HttpsOnly(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only to another https URL."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise ReleaseError(f"Refused a redirect away from https: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url: str, dest: Path, max_bytes: int = MAX_BYTES) -> None:
    """Download url to dest over https, refusing anything over max_bytes."""
    if not url.startswith("https://"):
        raise ReleaseError(f"Refused a URL that is not https: {url}")
    opener = urllib.request.build_opener(_HttpsOnly)
    request = urllib.request.Request(url, headers={"User-Agent": "partner-docs-build"})
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read(max_bytes + 1)
    except OSError as error:
        raise ReleaseError(f"Could not download {url}: {error}") from error
    if len(body) > max_bytes:
        raise ReleaseError(f"{url} is larger than {max_bytes} bytes.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(body)


def asset_url(tag: str, name: str) -> str:
    return f"https://github.com/{BACKEND}/releases/download/{tag}/{name}"


def platform_name() -> str:
    """The cosign asset suffix for this machine, such as linux-amd64."""
    system = platform.system().lower()
    machine = platform.machine().lower()
    arch = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}
    if system not in ("linux", "darwin") or machine not in arch:
        raise ReleaseError(f"No pinned cosign for {system} {machine}.")
    return f"{system}-{arch[machine]}"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verifier(pin: VerifierPin, cache: Path) -> Path:
    """Return a cosign binary whose sha256 matches the pin."""
    name = platform_name()
    expected = pin.sha256.get(name)
    if expected is None:
        raise ReleaseError(f"site.toml pins no cosign checksum for {name}.")
    path = cache / pin.version / f"cosign-{name}"
    if not path.exists() or sha256_of(path) != expected:
        url = f"https://github.com/sigstore/cosign/releases/download/{pin.version}/cosign-{name}"
        download(url, path, VERIFIER_MAX_BYTES)
    if sha256_of(path) != expected:
        path.unlink()
        raise ReleaseError(f"cosign {pin.version} for {name} has the wrong sha256.")
    path.chmod(0o755)
    return path


def identity(tag: str) -> str:
    """The signer a release's bundle must name: the release workflow at its tag."""
    return f"{SIGNER}@refs/tags/{tag}"


def verify(
    binary: Path, document: Path, attestation: Path, tag: str, commit: str | None = None
) -> None:
    """Run cosign on a release's document. Raise if it fails.

    With a commit, the bundle must also have been signed by a run of the
    release workflow at that commit.
    """
    command = [
        str(binary),
        "verify-blob-attestation",
        "--bundle",
        str(attestation),
        "--type",
        "slsaprovenance1",
        "--certificate-identity",
        identity(tag),
        "--certificate-oidc-issuer",
        ISSUER,
        *(["--certificate-github-workflow-sha", commit] if commit else []),
        str(document),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        output = (result.stdout + result.stderr).strip()
        raise ReleaseError(f"cosign refused {DOCUMENT} of {tag}:\n{output}")
    logger.info("Verified %s of %s", DOCUMENT, tag)


def fetch(tag: str, workdir: Path, binary: Path, commit: str | None = None) -> dict[str, Any]:
    """Download and verify one release's document, then return it parsed."""
    folder = workdir / tag
    document = folder / DOCUMENT
    attestation = folder / ATTESTATION
    download(asset_url(tag, DOCUMENT), document)
    download(asset_url(tag, ATTESTATION), attestation)
    verify(binary, document, attestation, tag, commit)
    try:
        parsed = json.loads(document.read_bytes())
    except ValueError as error:
        raise ReleaseError(f"{DOCUMENT} of {tag} is not JSON.") from error
    if not isinstance(parsed, dict) or not str(parsed.get("openapi", "")).startswith("3."):
        raise ReleaseError(f"{DOCUMENT} of {tag} is not an OpenAPI 3 document.")
    return parsed

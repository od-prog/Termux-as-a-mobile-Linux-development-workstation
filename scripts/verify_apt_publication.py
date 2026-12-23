#!/usr/bin/env python3
"""Verify custom-prefix APT signatures against the source-controlled trust anchor."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


class VerificationError(ValueError):
    pass


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as exc:
        raise VerificationError(f"cannot read {path}: {exc}") from exc
    return digest.hexdigest()


def verify_publication(
    inrelease: Path,
    release: Path,
    signature: Path,
    published_keyring: Path,
    source_keyring: Path,
    expected_keyring_sha256: str,
    gpgv: str = "gpgv",
) -> dict:
    if not shutil.which(gpgv):
        raise VerificationError(f"gpgv executable not found: {gpgv}")
    for path in (inrelease, release, signature, published_keyring, source_keyring):
        if not path.is_file():
            raise VerificationError(f"required publication file is missing: {path}")
    source_hash = sha256(source_keyring)
    published_hash = sha256(published_keyring)
    if source_hash != expected_keyring_sha256:
        raise VerificationError("source keyring does not match the pinned SHA-256")
    if published_hash != source_hash:
        raise VerificationError("published keyring differs from the source-controlled trust anchor")

    commands = (
        [gpgv, "--keyring", str(source_keyring), str(inrelease)],
        [gpgv, "--keyring", str(source_keyring), str(signature), str(release)],
    )
    outputs = []
    for command in commands:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "no verifier output").strip()
            raise VerificationError(f"signature verification failed: {detail}")
        outputs.append((result.stdout + result.stderr).strip())

    return {
        "result": "PASS",
        "source_keyring_sha256": source_hash,
        "published_keyring_sha256": published_hash,
        "inrelease_sha256": sha256(inrelease),
        "release_sha256": sha256(release),
        "release_signature_sha256": sha256(signature),
        "verified_signatures": ["InRelease", "Release.gpg"],
        "verifier": gpgv,
        "details": outputs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inrelease", type=Path, required=True)
    parser.add_argument("--release", type=Path, required=True)
    parser.add_argument("--signature", type=Path, required=True)
    parser.add_argument("--published-keyring", type=Path, required=True)
    parser.add_argument("--source-keyring", type=Path, required=True,
                        help="Keyring checked out from the pinned termux-app source commit")
    parser.add_argument("--expected-keyring-sha256", required=True)
    parser.add_argument("--gpgv", default="gpgv")
    args = parser.parse_args()
    try:
        result = verify_publication(
            args.inrelease, args.release, args.signature,
            args.published_keyring, args.source_keyring,
            args.expected_keyring_sha256, args.gpgv,
        )
    except VerificationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Exercise real PQ functions using OpenSSL; never print test private keys."""
from __future__ import annotations

import argparse
import hmac
import json
from pathlib import Path
import platform
import re
import subprocess
import tempfile
import time

TESTED_OPENSSL = "3.6.3"


def run(openssl: str, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    """Use argument arrays, bounded execution, and captured output."""
    return subprocess.run(
        [openssl, *map(str, args)], capture_output=True, timeout=30, check=check
    )


def version(openssl: str) -> str:
    result = run(openssl, "version").stdout.decode().strip()
    match = re.match(r"OpenSSL (\d+)\.(\d+)\.(\d+)", result)
    if not match or tuple(map(int, match.groups())) < (3, 5, 0):
        raise RuntimeError("OpenSSL >=3.5 required; tested with 3.6.3")
    return result


def keypair(openssl: str, directory: Path, algorithm: str) -> tuple[Path, Path]:
    private = directory / f"{algorithm}.pem"
    public = directory / f"{algorithm}.pub.der"
    run(openssl, "genpkey", "-algorithm", algorithm, "-out", private)
    run(openssl, "pkey", "-in", private, "-pubout", "-outform", "DER", "-out", public)
    return private, public


def exercise(openssl: str = "openssl") -> dict:
    """Check agreement, implicit rejection, tampered messages, and wrong keys."""
    result = {"openssl": version(openssl), "python": platform.python_version(),
              "tested_openssl": TESTED_OPENSSL, "algorithms": []}
    # The temporary directory is private and removed even when an operation fails.
    with tempfile.TemporaryDirectory(prefix="tce-pqc-") as temp:
        d = Path(temp)
        private, public = keypair(openssl, d, "ML-KEM-768")
        ct, shared, recovered = d / "ct", d / "shared", d / "recovered"
        run(openssl, "pkeyutl", "-encap", "-pubin", "-inkey", public,
            "-out", ct, "-secret", shared)
        run(openssl, "pkeyutl", "-decap", "-inkey", private,
            "-in", ct, "-secret", recovered)
        if not hmac.compare_digest(shared.read_bytes(), recovered.read_bytes()):
            raise AssertionError("KEM shared secrets differ")
        damaged = bytearray(ct.read_bytes())
        damaged[0] ^= 1
        ct.write_bytes(damaged)
        run(openssl, "pkeyutl", "-decap", "-inkey", private,
            "-in", ct, "-secret", recovered)
        # ML-KEM implicit rejection: same-length corrupt ciphertext returns a
        # fallback secret, not a visible validity signal. Never log the secret.
        fallback = recovered.read_bytes()
        if len(fallback) != 32 or hmac.compare_digest(shared.read_bytes(), fallback):
            raise AssertionError("Unexpected implicit-rejection behavior")
        result["algorithms"].append({
            "algorithm": "ML-KEM-768", "public_spki_der_bytes": public.stat().st_size,
            "ciphertext_bytes": len(damaged), "shared_secret_bytes": len(fallback),
            "agreement": True, "implicit_rejection": True})
        message, altered, signature = d / "message", d / "altered", d / "signature"
        message.write_bytes(b"TCE synthetic firmware release 1")
        altered.write_bytes(b"TCE synthetic firmware release 2")
        for algorithm in ("ML-DSA-65", "SLH-DSA-SHA2-128s"):
            private, public = keypair(openssl, d, algorithm)
            # Keep the second key in a separate directory to avoid overwriting.
            wrong_dir = d / algorithm
            wrong_dir.mkdir()
            _, wrong_public = keypair(openssl, wrong_dir, algorithm)
            start = time.perf_counter()
            run(openssl, "pkeyutl", "-sign", "-rawin", "-inkey", private,
                "-in", message, "-out", signature)
            elapsed = time.perf_counter() - start
            verify_args = ("pkeyutl", "-verify", "-rawin", "-pubin")
            run(openssl, *verify_args, "-inkey", public, "-in", message,
                "-sigfile", signature)
            for key, msg in ((public, altered), (wrong_public, message)):
                invalid = run(openssl, *verify_args, "-inkey", key, "-in", msg,
                              "-sigfile", signature, check=False)
                if invalid.returncode == 0:
                    raise AssertionError("Invalid signature accepted")
            result["algorithms"].append({
                "algorithm": algorithm, "public_spki_der_bytes": public.stat().st_size,
                "signature_bytes": signature.stat().st_size,
                "sign_wall_seconds_including_cli": round(elapsed, 6),
                "valid_verified": True, "altered_message_rejected": True,
                "wrong_key_rejected": True})
    result["measurement_note"] = (
        "Public-key sizes include SPKI DER framing. Timings include process startup; "
        "parameter sets have different security categories and are not a ranking. "
        "These checks are educational, not implementation validation or a security audit.")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openssl", default="openssl")
    args = parser.parse_args()
    print(json.dumps(exercise(args.openssl), indent=2))

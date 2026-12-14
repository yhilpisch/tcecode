#!/usr/bin/env python3
"""Verify a local hybrid handshake and reject a classical-only peer."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import socket
import subprocess
import tempfile
import time

from pqc_functions import run, version

GROUP = "X25519MLKEM768"


def negotiated_group(output: str) -> str | None:
    """Accept only an explicit negotiated-group line, never a cipher suite."""
    match = re.search(r"Negotiated TLS1\.3 group:\s*(\S+)", output)
    if match:
        return match.group(1)
    match = re.search(r"(?:Server|Peer) Temp Key:\s*(X25519MLKEM768)\b", output)
    return match.group(1) if match else None


def exercise(openssl: str = "openssl") -> dict:
    library = version(openssl)
    with tempfile.TemporaryDirectory(prefix="tce-tls-") as temp:
        d = Path(temp)
        cert, key = d / "localhost.pem", d / "localhost.key"
        run(openssl, "req", "-x509", "-newkey", "ec", "-pkeyopt",
            "ec_paramgen_curve:P-256", "-noenc", "-keyout", key, "-out", cert,
            "-days", "1", "-subj", "/CN=localhost", "-addext",
            "subjectAltName=DNS:localhost")
        with socket.socket() as reserve:
            reserve.bind(("127.0.0.1", 0))
            port = reserve.getsockname()[1]
        # Server logs go to a file, preventing pipe deadlocks; only loopback binds.
        with (d / "server.log").open("wb") as server_log:
            server = subprocess.Popen(
                [openssl, "s_server", "-accept", f"127.0.0.1:{port}",
                 "-cert", str(cert), "-key", str(key), "-tls1_3", "-groups",
                 GROUP, "-www"], stdout=server_log, stderr=server_log)
            try:
                for _ in range(100):
                    if server.poll() is not None:
                        raise RuntimeError("Local TLS server failed to start")
                    try:
                        with socket.create_connection(("127.0.0.1", port), timeout=.1):
                            break
                    except OSError:
                        time.sleep(.02)
                else:
                    raise RuntimeError("Local TLS server readiness timeout")
                results = []
                for offered, expected in ((GROUP, True), ("X25519", False)):
                    proc = subprocess.run(
                        [openssl, "s_client", "-connect", f"127.0.0.1:{port}",
                         "-servername", "localhost", "-verify_hostname", "localhost",
                         "-verify_return_error", "-CAfile", str(cert), "-tls1_3",
                         "-groups", offered, "-brief"],
                        input=b"GET / HTTP/1.0\r\n\r\n", capture_output=True, timeout=15)
                    transcript = (proc.stdout + proc.stderr).decode(errors="replace")
                    group = negotiated_group(transcript)
                    if expected and (proc.returncode != 0 or group != GROUP
                                     or "Verification: OK" not in transcript):
                        raise AssertionError(f"Hybrid handshake evidence missing: {transcript}")
                    if not expected and (proc.returncode == 0
                                         or "alert handshake failure" not in transcript
                                         or server.poll() is not None):
                        raise AssertionError("Expected a live-server no-common-group rejection")
                    results.append({"offered_group": offered, "returncode": proc.returncode,
                                    "negotiated_group": group,
                                    "peer_verified": "Verification: OK" in transcript,
                                    "policy_result": "accepted" if expected else "rejected",
                                    "transcript": transcript})
            finally:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait(timeout=5)
    return {"openssl": library, "required_group": GROUP, "cases": results,
            "authentication": "Classical EC self-signed fixture trusted explicitly; not PQ authentication.",
            "scope": "Loopback demonstration, not evidence about any deployed service."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openssl", default="openssl")
    args = parser.parse_args()
    print(json.dumps(exercise(args.openssl), indent=2))

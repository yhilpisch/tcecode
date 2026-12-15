#!/usr/bin/env python3
"""
Crypto Engineering Notes – AEAD

Authenticating a protocol message with HMAC over header and body fields.

© Dr. Yves J. Hilpisch | The Python Quants GmbH
Research, structuring, drafting, and visualizations were assisted by different
LLMs as co-writing tools under human direction.
"""

import hmac
from hashlib import sha256


def mac_message(key: bytes, header: bytes, body: bytes) -> bytes:
    """Compute an HMAC tag over header and body."""
    mac = hmac.new(key, digestmod=sha256)
    mac.update(header)
    mac.update(body)
    return mac.digest()


def main() -> None:
    tag = mac_message(b"lab-key", b"hdr", b"body")
    print("tag:", tag.hex())


if __name__ == "__main__":
    main()


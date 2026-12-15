#!/usr/bin/env python3
"""
Crypto Engineering Notes – AEAD

Chunked AEAD encryption with derived nonces and associated data.

© Dr. Yves J. Hilpisch | The Python Quants GmbH
Research, structuring, drafting, and visualizations were assisted by different
LLMs as co-writing tools under human direction.
"""

from typing import Iterable, Iterator, List, Tuple

from cryptography.exceptions import InvalidTag  # type: ignore
from cryptography.hazmat.primitives.ciphers.aead import AESGCM  # type: ignore


def derive_nonce(stream_id: bytes, index: int) -> bytes:
    # Truncating a longer prefix would drop the counter and repeat nonces.
    if len(stream_id) != 8:
        raise ValueError("stream_id must be exactly 8 bytes")
    return stream_id + index.to_bytes(4, "big")


def _chunk_aad(stream_id: bytes, index: int, final: bool) -> bytes:
    # The final-chunk flag lives in the associated data so a truncated
    # stream cannot authenticate: dropping the last chunk removes the only
    # record that says the stream ended.
    return (
        b"stream:" + stream_id
        + b";index:" + index.to_bytes(4, "big")
        + b";final:" + (b"1" if final else b"0")
    )


def encrypt_chunks(
    dek: bytes, stream_id: bytes, chunks: Iterable[bytes]
) -> Iterator[Tuple[int, bytes]]:
    aesgcm = AESGCM(dek)
    it = iter(chunks)
    chunk = next(it, None)
    index = 0
    while chunk is not None:
        nxt = next(it, None)
        final = nxt is None
        nonce = derive_nonce(stream_id, index)
        ciphertext = aesgcm.encrypt(nonce, chunk, _chunk_aad(stream_id, index, final))
        yield index, ciphertext
        chunk = nxt
        index += 1


def decrypt_chunks(
    dek: bytes, stream_id: bytes, chunks: Iterable[Tuple[int, bytes]]
) -> bytes:
    # A chunk decrypts under exactly one final flag, so the receiver learns
    # from the associated data whether the sender declared the stream ended.
    # If the last decrypted chunk is not final, the stream was truncated.
    aesgcm = AESGCM(dek)
    parts: List[bytes] = []
    final_seen = False
    for index, ciphertext in chunks:
        if final_seen:
            raise ValueError("chunks after the final chunk")
        nonce = derive_nonce(stream_id, index)
        plaintext = None
        for final in (False, True):
            try:
                plaintext = aesgcm.decrypt(
                    nonce, ciphertext, _chunk_aad(stream_id, index, final)
                )
                final_seen = final
                break
            except InvalidTag:
                pass
        if plaintext is None:
            raise InvalidTag(f"chunk {index} failed authentication")
        parts.append(plaintext)
    if not final_seen:
        raise ValueError("stream truncated: final chunk missing")
    return b"".join(parts)


def main() -> None:
    dek = b"\x00" * 32
    stream_id = b"stream-1"
    encrypted = list(encrypt_chunks(dek, stream_id, [b"a", b"b", b"c"]))
    for idx, ct in encrypted:
        print(idx, ct.hex())
    print("Round-trip:", decrypt_chunks(dek, stream_id, encrypted))
    truncated = encrypted[:-1]  # attacker drops the final chunk
    try:
        decrypt_chunks(dek, stream_id, truncated)
    except ValueError as exc:
        print("Truncation rejected:", exc)


if __name__ == "__main__":
    main()


"""Standard-library monotonic ULID generator using Crockford Base32."""
from __future__ import annotations

import os
import threading
import time

CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def _encode_base32(value: int, length: int) -> str:
    chars = ["0"] * length
    for idx in range(length - 1, -1, -1):
        chars[idx] = CROCKFORD[value & 31]
        value >>= 5
    return "".join(chars)


class MonotonicULID:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._last_ms = -1
        self._last_rand = 0

    def next_id(self) -> str:
        with self._lock:
            now_ms = time.time_ns() // 1_000_000
            if now_ms == self._last_ms:
                self._last_rand = (self._last_rand + 1) & ((1 << 80) - 1)
            else:
                self._last_ms = now_ms
                self._last_rand = int.from_bytes(os.urandom(10), "big")
            return _encode_base32(self._last_ms, 10) + _encode_base32(self._last_rand, 16)

"""The public disc's empty files of Linn's (LIN-021, EXP-0168).

The disc has them at the size and place of hers, so that a player's own set can fill
them later. An empty pack answers each call into it and does nothing. Byte 0x17 of a
pack is 1 when it is filled (``LINS.Z``), or when her theme is on the disc (``LINN.Z``).
"""

from __future__ import annotations

import zlib
from collections.abc import Mapping

SIZES = {
    "LINN.Z": 731_590,
    "LINS.Z": 173_924,
    "S3F0.MUS": 2_433_024,
    "S3F1.MUS": 13_533_184,
}
ENTRIES = {"LINN.Z": (0,), "LINS.Z": (0, 8, 0xC, 0x10)}
RETURN = bytes.fromhex("000B0009")  # rts; nop


def number(name: str, label: str) -> int:
    """What the game knows a pack by, at its byte 4. ``label`` is the release."""
    return zlib.crc32(f"{name} {label}".encode())


def files(label: str) -> dict[str, bytes]:
    out = {name: bytearray(size) for name, size in SIZES.items()}
    for name, entries in ENTRIES.items():
        for at in entries:
            out[name][at : at + 4] = RETURN
        out[name][4:8] = number(name, label).to_bytes(4, "big")
    return {name: bytes(data) for name, data in out.items()}


def check(full: Mapping[str, bytes]) -> None:
    for name, data in full.items():
        if len(data) != SIZES[name]:
            raise ValueError(f"{name} is {len(data)} bytes, not {SIZES[name]}")

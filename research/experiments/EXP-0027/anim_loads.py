"""Identify the fighter archives and overlays in a probe_replay.sh driver.

usage: anim_loads.py DRIVER-DIR CATALOG

The driver holds the RAM reads that EXP-0017 replay_probe.sh takes at the
first in-fight screenshot: low work RAM (1 MiB from 0x00200000), the two
published archive pointers at 0x0604F35C, both overlay regions, and the
cartridge RAM when a cart is fitted. Each pointer and overlay is matched
in full against the candidate Track 1 payloads, as in EXP-0019.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

reader = import_module("research.experiments.EXP-0009.analyze_residency")
ARCHIVES = ("PP10_CHA.BIN", "PL10_CHA.BIN", "PL09_CHA.BIN")
OVERLAYS = {
    "p1-overlay.bin": ("PL1F0.Z", "PL100.Z"),
    "p2-overlay.bin": ("PL090.Z", "PL091.Z"),
}


def region(driver: Path, pointer: int) -> bytes:
    if 0x00200000 <= pointer < 0x00300000:
        return (driver / "workraml.bin").read_bytes()[pointer - 0x00200000 :]
    if 0x02400000 <= pointer < 0x02800000 and (driver / "cart.bin").exists():
        return (driver / "cart.bin").read_bytes()[pointer - 0x02400000 :]
    return b""


def match(data: bytes, files: dict[str, bytes], names) -> str:
    found = [name for name in names if data[: len(files[name])] == files[name]]
    return ",".join(found) or "none"


def main() -> None:
    driver, catalog = Path(sys.argv[1]), Path(sys.argv[2])
    names = {*ARCHIVES, *(n for group in OVERLAYS.values() for n in group)}
    files = reader.disc_files(catalog, names)
    pointers = struct.unpack(">2I", (driver / "pointers.bin").read_bytes())
    for side, pointer in zip(("P1", "P2"), pointers, strict=True):
        data = region(driver, pointer)
        print(f"{side} archive {pointer:#010x} {match(data, files, ARCHIVES)}")
    for filename, candidates in OVERLAYS.items():
        data = (driver / filename).read_bytes()
        print(f"{filename} {match(data, files, candidates)}")


if __name__ == "__main__":
    main()

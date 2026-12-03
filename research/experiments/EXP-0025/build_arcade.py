"""Build the private Gold image that lets unlocked Cammy enter Arcade.

SELECT.Z picks Cammy's roster table in Arcade as it already does in
Training. 0.BIN routes a Cammy win past the per-fighter victory screen,
whose tables end at fighter 1D, onto the stock skip-demo path.
"""

import argparse
import hashlib
import shutil
import sys
from importlib import import_module
from pathlib import Path

from tools.disc import build_noop

ROOT = Path(__file__).resolve().parents[3]
SELECT = "SELECT.Z"
SELECT_BASE = 0x06066000
SELECT_LBA = 1930
STOCK_SELECT = "9573ad6248f6adf9a99d3cdc806ae7735ba46d6ef88b179ff2cc2b2834637813"
PROGRAM = "0.BIN"
PROGRAM_BASE = 0x06008000
PROGRAM_LBA = 30
STOCK_PROGRAM = "01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d"
USER = 2048
RAW = 2352

# Tail of the roster-table chooser, reached only with the Cammy unlock set.
# r2=0x0604F384, r4=stock table, r5=Training byte (0x0604F3B4),
# r7=Akuma byte (0x0604F3B8), r14=Survival byte (0x0604F3B7).
GATE = 0x06068FD2
STOCK_GATE = bytes.fromhex(
    "6EEE 2EE8 8B0C 655E 2558 8902 D516 A011 0009 677E 2778 A00D 6543"
    "6EEE 2EE8 8901 A003 0009 655E 2558 8901 A003 6543 677E 2778 6543"
)
ARCADE_GATE = (
    bytes.fromhex(
        "2EE8"  # 06068FD2 tst r14,r14       Survival keeps the stock table.
        "8B0A"  # 06068FD4 bf 06068FEC
        "2558"  # 06068FD6 tst r5,r5         Training keeps its stock Cammy table.
        "8B05"  # 06068FD8 bf 06068FE6
        "2778"  # 06068FDA tst r7,r7         Akuma keeps the stock table.
        "8B06"  # 06068FDC bf 06068FEC
        "E02F"  # 06068FDE mov #0x2F,r0
        "002C"  # 06068FE0 mov.b @(r0,r2),r0 Versus byte at 0x0604F3B3.
        "2008"  # 06068FE2 tst r0,r0
        "8B02"  # 06068FE4 bf 06068FEC       Versus keeps the stock table.
        "D514"  # 06068FE6 mov.l @(0x06069038),r5  Cammy table 0x06082978.
        "A00D"  # 06068FE8 bra 06069006
        "0009"  # 06068FEA nop
        "A00B"  # 06068FEC bra 06069006      Also the unlock-clear path.
        "6543"  # 06068FEE mov r4,r5
    )
    + bytes.fromhex("0009") * 11
)  # 06068FF0..06069005 unreachable.


# State-3 (round result) substate table entry 1 starts the victory screen.
VICTORY_ENTRY = 0x06049AA8
VICTORY = 0x060207E8
# Free program bytes that stay 0xFF at runtime, after the Gen Music cave.
CAVE = 0x0600BF40
VICTORY_GATE = bytes.fromhex(
    "E051"  # 0600BF40 mov #0x51,r0
    "4000"  # 0600BF42 shll r0               r0 = 0xA2, fighter ID offset
    "005C"  # 0600BF44 mov.b @(r0,r5),r0     r5 = winner's player state
    "881E"  # 0600BF46 cmp/eq #0x1E,r0       Cammy has no victory-screen entry.
    "8902"  # 0600BF48 bt 0600BF50
    "D003"  # 0600BF4A mov.l @(0x0600BF58),r0
    "402B"  # 0600BF4C jmp @r0               Stock victory screen.
    "0009"  # 0600BF4E nop
    "D002"  # 0600BF50 mov.l @(0x0600BF5C),r0
    "402B"  # 0600BF52 jmp @r0               Stock skip-demo exit: next state,
    "0009"  # 0600BF54 nop                   substate 11, then return.
    "0009"  # 0600BF56 nop                   Literal alignment.
    "060207E8"  # 0600BF58
    "06020680"  # 0600BF5C
)


def replace(data: bytearray, base: int, address: int, old: bytes, new: bytes) -> None:
    offset = address - base
    if data[offset : offset + len(old)] != old or len(old) != len(new):
        raise ValueError(f"unexpected original bytes at {address:#x}")
    data[offset : offset + len(new)] = new


def patch_program(program: bytes) -> bytes:
    if hashlib.sha256(program).hexdigest() != STOCK_PROGRAM:
        raise ValueError("0.BIN does not match the pinned program")
    patched = bytearray(program)
    replace(
        patched,
        PROGRAM_BASE,
        VICTORY_ENTRY,
        VICTORY.to_bytes(4, "big"),
        CAVE.to_bytes(4, "big"),
    )
    replace(patched, PROGRAM_BASE, CAVE, b"\xff" * len(VICTORY_GATE), VICTORY_GATE)
    return bytes(patched)


def patch_select(select: bytes) -> bytes:
    if hashlib.sha256(select).hexdigest() != STOCK_SELECT:
        raise ValueError("SELECT.Z does not match the pinned overlay")
    patched = bytearray(select)
    replace(patched, SELECT_BASE, GATE, STOCK_GATE, ARCADE_GATE)
    return bytes(patched)


def build_image(
    source: Path, output: Path, files: list[tuple[int, bytes, bytes]]
) -> Path:
    """Rewrite changed user-data sectors of same-size files in place."""
    sys.path.insert(0, str(ROOT.parent / "sor_collection_saturn/tools/disc"))
    sector = import_module("iso_to_bin")
    cue = build_noop.build_noop(source, output)
    try:
        with (output / build_noop.COMPONENTS[0].filename).open("r+b") as track:
            for start, stock, patched in files:
                if len(stock) != len(patched):
                    raise ValueError("patched files must keep their stock extents")
                write_sectors(track, sector, start, stock, patched)
    except BaseException:
        shutil.rmtree(output)
        raise
    return cue


def write_sectors(track, sector, start: int, stock: bytes, patched: bytes) -> None:
    for offset in range(0, len(stock), USER):
        original = stock[offset : offset + USER]
        payload = patched[offset : offset + USER]
        if payload == original:
            continue
        lba = start + offset // USER
        track.seek(lba * RAW)
        raw = track.read(RAW)
        sector.verify_mode1_sector(raw, lba)
        if raw[16 : 16 + len(original)] != original:
            raise ValueError(f"stock track differs from the catalog at LBA {lba}")
        raw = sector.encode_mode1_sector(
            payload + raw[16 + len(payload) : 16 + USER], lba
        )
        sector.verify_mode1_sector(raw, lba)
        track.seek(lba * RAW)
        track.write(raw)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("catalog", type=Path)
    args = parser.parse_args()

    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    files = reader.disc_files(args.catalog, {SELECT, PROGRAM})
    select = patch_select(files[SELECT])
    program = patch_program(files[PROGRAM])
    cue = build_image(
        args.source,
        args.output,
        [
            (PROGRAM_LBA, files[PROGRAM], program),
            (SELECT_LBA, files[SELECT], select),
        ],
    )
    print(f"{PROGRAM} {hashlib.sha256(program).hexdigest()}")
    print(f"{SELECT} {hashlib.sha256(select).hexdigest()}")
    print(cue)


if __name__ == "__main__":
    main()

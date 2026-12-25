"""The art gallery of the 1996 Saturn Alpha 2, for Gold's leftover viewer (GAL-001).

Gold keeps the viewer, ``OMAKE.Z``, but not its 100 pictures, ``SS001.PAK`` to
``SS100.PAK``. Gold's CD library lists at most 460 files and a build has 453, so the
pictures go on the disc as one file, ``SSALL.PAK``. The viewer opens ``SS001.PAK``. It
first sets the sector of that file from the picture's number and the file after it.
"""

import struct
from pathlib import Path

from tools.disc.iso9660 import Track, primary_volume, walk

VIEWER, FIRST, ALL = "OMAKE.Z", "SS001.PAK", "SSALL.PAK"
TEMPLATE = "TITLE.PAK;1"  # a stock name of the same length
COUNT, SIZE = 100, 81920  # 40 sectors each
BASE = 0x06066000
MAKE_NAME, MAKE_NAME_END = 0x06066CB8, 0x06066D1E  # r4 number, r5 the name's place
NAME = 0x06067204
NAME_TO_ID = 0x06038C7C
FILES = 0x0605F558  # the CD library's list: 24 bytes a file, its sector first
STOCK_START = bytes.fromhex("4F22E653D229E764")

ROUTINE = bytes.fromhex(
    "4F22"  # sts.l pr,@-r15
    "2F46"  # mov.l r4,@-r15
    "D30A"  # mov.l NAME_TO_ID,r3
    "430B"  # jsr @r3
    "6453"  # mov r5,r4
    "6103"  # mov r0,r1
    "4100"  # shll r1
    "310C"  # add r0,r1
    "4108"  # shll2 r1
    "4100"  # shll r1             24 bytes a file
    "D207"  # mov.l FILES,r2
    "321C"  # add r1,r2
    "5326"  # mov.l @(24,r2),r3   the sector of SSALL.PAK
    "64F6"  # mov.l @r15+,r4
    "74FF"  # add #-1,r4
    "E128"  # mov #40,r1          sectors a picture
    "0417"  # mul.l r1,r4
    "011A"  # sts macl,r1
    "313C"  # add r3,r1
    "2212"  # mov.l r1,@r2
    "4F26"  # lds.l @r15+,pr
    "000B"  # rts
    "0009"  # nop
    "0009"
) + struct.pack(">2I", NAME_TO_ID, FILES)

# Mode Select's table of what its rows start, which Dramatic Battle's replaces.
ACTION = 0x0604CC64
STOCK_ACTIONS = struct.pack(
    ">7I", 0x0602756A, 0x06027630, 0x06027682, 0x060276D2, 0x0602779C, 0x06027724,
    0x06027734,
)  # fmt: skip
OPEN = bytes.fromhex(
    "4F22"  # sts.l pr,@-r15
    "D303"  # mov.l LOAD_PROGRAM,r3
    "430B"  # jsr @r3
    "E408"  # mov #8,r4          the viewer; OPTION's code is the same, with 7
    "D402"  # mov.l BASE,r4
    "D203"  # mov.l START_TASK,r2
    "422B"  # jmp @r2
    "4F26"  # lds.l @r15+,pr
) + struct.pack(">3I", 0x0600DDA8, BASE, 0x0600F20E)


def patch_viewer(data: bytes) -> bytes:
    out = bytearray(data)
    start, end, name = (at - BASE for at in (MAKE_NAME, MAKE_NAME_END, NAME))
    if (
        out[start : start + 8] != STOCK_START
        or out[name : name + 14] != b" " * 13 + b"\0"
    ):
        raise ValueError("unexpected picture viewer")
    out[start:end] = ROUTINE.ljust(end - start, b"\0")
    out[name : name + 14] = FIRST.encode().ljust(14, b"\0")
    return bytes(out)


def menu_edits() -> list[tuple[int, bytes, bytes]]:
    """Mode Select's GALLERY row (EXP-0112): places in 0.BIN, old and new bytes."""
    return [
        (ACTION, STOCK_ACTIONS, OPEN),
        # Ten lines do not fit on the screen, so the row takes the heading's place.
        (0x0604CC84, b" MODE SELECT@\0", b"GALLERY@".ljust(14, b"\0")),
        (0x0604CCEC, struct.pack(">4H", 9, 1, 8, 1), struct.pack(">4H", 15, 19, 10, 1)),
        (0x06027F2E, b"\xe5\x08", b"\xe5\x09"),  # mov #8,r5: the last row
    ]


def pictures(disc: Path) -> bytes:
    """All 100 pictures, in order, from the older disc's Track 1."""
    with disc.open("rb") as handle:
        track = Track(handle, disc.stat().st_size)
        volume = primary_volume(track)
        root = int(str(volume["root_lsn"])), int(str(volume["root_size"]))
        found = {e.path.split(";")[0]: e for e in walk(track, *root)}
        parts = []
        for number in range(1, COUNT + 1):
            entry = found[f"SS{number:03}.PAK"]
            if entry.size_bytes != SIZE:
                raise ValueError(f"unexpected size of {entry.path}")
            parts.append(track.read(entry.lsn, SIZE))
    return b"".join(parts)

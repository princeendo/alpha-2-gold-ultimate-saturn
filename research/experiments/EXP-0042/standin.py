"""Print the demo_trace.py pokes for the CAM-008 data-only stand-in demo.

usage: standin.py FILES

FILES is the extracted Track 1 of the default (v0.1.0) image. The output is
``poke OFFSET HEX`` pairs for EXP-0041 demo_trace.py, offsets from
0x06000000. Rose's pack (ID 09) stands in for Cammy's: her name and
transfer pointers and a copy of her portrait layout are placed after the
DEMO_DATA blob at 0x06070000, outside her 0x3000-byte portrait chunk, and
the three table literals are pointed so that index 1E reads them. Only data
changes: the EXP-0026 skip literal goes back to the stock scene routine,
scene index 1E becomes 09, scene 09's speaker string becomes Bison's five
turns, and Cammy's P1 final list entries point at the DEMO_DATA records.
Part 1b adds the fifth lookup: the blob also carries Rose's second portrait
record (relocated), and the 0x0604EDF4 literal at 0x06032038 is pointed so
that index 1E reads an appended halfword holding its offset.
Part 1c adds the sixth lookup, 0x0604ECC0[ID][k]: the blob also carries
copies of Rose's final-opponent (+0x1C) and rival (+0x44) records, and the
literal at 0x06031F2C is pointed so that index 1E reads four appended
halfwords that select the same records as Rose's entry (0, +0x1C, +0x44,
+0x44), relative to the copied layout.

Before printing, it checks that the image still holds the stock values these
pokes replace.
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import constants as c
import demo_data as dd

ROSE = 0x09
ROSE_NAME = 0x06042280  # "BDMUS09.PAK"
ROSE_XFER = 0x06045658  # Chunk 2 is 0x3000 bytes.
ROSE_LAYOUT = 0x06071F84  # In chunk 4.
ROSE_OFFSET = 0x0070  # 0x0604EDF4[09]: her second record is at layout + 0x70.
ROSE_FRAMES = (0x0000, 0x001C, 0x0044, 0x0044)  # 0x0604ECC0[09].
LAYOUT_CHUNK = 0x06071000  # Chunk 4 destination.
OVERLAY = 0x060A2C00  # PLxx0.Z load address.
CAMMY_LIST = 0x060A8040  # Cammy's P1 record list.
# Stock list entries +0x70..+0x83 (final slots and the first Shin Akuma slot).
STOCK_FINAL_ENTRIES = (0x060A7FB4, 0x060A7FC8, 0x060A7FDC, 0x060A7FF0, 0x060A8004)
FINAL_SPEAKERS = 0x0604B5D0  # + 5 * scene index.
STOCK_ROSE_SPEAKERS = bytes.fromhex("00010001FF00")  # Plus scene 0A's first byte.


def check(what: str, found: object, expected: object) -> None:
    if found != expected:
        raise SystemExit(f"{what}: found {found!r}, expected {expected!r}")


def main() -> None:
    files = Path(sys.argv[1])
    program = (files / "0.BIN").read_bytes()

    def u32(address: int) -> int:
        return struct.unpack_from(">I", program, address - c.PROGRAM)[0]

    def raw(address: int, size: int) -> bytes:
        return program[address - c.PROGRAM : address - c.PROGRAM + size]

    # Stock values the pokes replace or rely on.
    check("names literal", u32(c.LOADER_LITERAL), c.NAMES)
    check("transfer literal", u32(c.XFER_LITERAL), c.XFERS)
    check("layout literal", u32(c.PORTRAIT_LITERAL), c.LAYOUTS)
    check("skip literal", u32(c.GUARD_LITERAL), c.DEMO_GUARD_CODE)
    check("scene literal", u32(c.SCENE_LITERAL), c.BASE_MAP)
    check("scene index 1E", raw(c.SCENES + c.CAMMY, 1)[0], c.CAMMY)
    check("Rose scene index", raw(c.SCENES + ROSE, 1)[0], c.FINAL_INDEX)
    speakers_at = FINAL_SPEAKERS + 5 * c.FINAL_INDEX
    check("scene 09 speakers", raw(speakers_at, 6), STOCK_ROSE_SPEAKERS)
    check("Rose name pointer", u32(c.NAMES + 4 * ROSE), ROSE_NAME)
    check("Rose transfer pointer", u32(c.XFERS + 4 * ROSE), ROSE_XFER)
    check("Rose layout pointer", u32(c.LAYOUTS + 4 * ROSE), ROSE_LAYOUT)
    check("offsets literal", u32(c.OFFSETS_LITERAL), c.OFFSETS)
    rose_offset = struct.unpack(">h", raw(c.OFFSETS + 2 * ROSE, 2))[0]
    check("Rose second-record offset", rose_offset, ROSE_OFFSET)
    check("frames literal", u32(c.FRAMES_LITERAL), c.FRAMES)
    rose_frames = struct.unpack(">4h", raw(c.FRAMES + 8 * ROSE, 8))
    check("Rose portrait offsets", rose_frames, ROSE_FRAMES)
    name = raw(ROSE_NAME, 12).split(b"\0")[0].decode("ascii")
    check("Rose pack name", name, "BDMUS09.PAK")

    # Chunks start on 2,048-byte boundaries; find chunk 4 from the list.
    chunks, at = [], ROSE_XFER
    while True:
        size, dest = u32(at), u32(at + 4)
        chunks.append((size, dest & 0x7FFFFFFF))
        at += 8
        if dest & 0x80000000:
            break
    check("Rose chunk 2 size", chunks[1][0], 0x3000)
    check("Rose chunk 4 destination", chunks[3][1], LAYOUT_CHUNK)
    offset = sum((size + 0x7FF) & ~0x7FF for size, _ in chunks[:3])
    pack = (files / name).read_bytes()
    chunk4 = pack[offset : offset + chunks[3][0]]
    check("Rose chunk 4 size", len(chunk4), 0x20C0)
    rose = dd.decode_layout(chunk4, LAYOUT_CHUNK, ROSE_LAYOUT)
    rose_block = dd.decode_block(chunk4, LAYOUT_CHUNK, ROSE_LAYOUT + ROSE_OFFSET)
    extra = sorted(set(ROSE_FRAMES) - {0})  # 0x1C final opponent, 0x44 rival.
    portraits = tuple(
        dd.decode_layout(chunk4, LAYOUT_CHUNK, ROSE_LAYOUT + k) for k in extra
    )

    # Cammy's P1 overlay list (found as demo_scenes.py does).
    overlay = (files / f"PL{c.CAMMY:02X}0.Z").read_bytes()
    key = overlay.index(struct.pack(">I", 0x0600C1A4), 0, 0x400)
    check("Cammy list", struct.unpack_from(">I", overlay, key - 4)[0], CAMMY_LIST)
    at = CAMMY_LIST + 0x70 - OVERLAY  # The overlay loads unchanged at OVERLAY.
    entries = struct.unpack_from(f">{len(dd.TURNS)}I", overlay, at)
    check("Cammy list +0x70 entries", entries, STOCK_FINAL_ENTRIES)

    demo = dd.demo_data(c.DEMO_DATA, rose, block=rose_block, portraits=portraits)
    copies = {0: demo.layout} | dict(zip(extra, demo.portraits, strict=True))
    frames = [copies[k] - demo.layout for k in ROSE_FRAMES]
    words_at = c.DEMO_DATA + len(demo.blob)
    halfword_at = words_at + 12  # Even: the blob and the three words are 4-aligned.
    frames_at = words_at + 16
    tail = struct.pack(
        ">3Ihh4h", ROSE_NAME, ROSE_XFER, demo.layout, demo.offset, 0, *frames
    )
    end = words_at + len(tail)
    if end > LAYOUT_CHUNK:
        raise SystemExit(f"stand-in data ends at {end:08X}, past {LAYOUT_CHUNK:08X}")
    shift = 4 * c.CAMMY
    pokes = [
        (c.DEMO_DATA, demo.blob + tail),
        (c.GUARD_LITERAL, struct.pack(">I", c.BASE_MAP)),
        (c.SCENES + c.CAMMY, bytes([c.FINAL_INDEX])),
        (speakers_at, dd.SPEAKERS),
        (c.LOADER_LITERAL, struct.pack(">I", words_at - shift)),
        (c.XFER_LITERAL, struct.pack(">I", words_at + 4 - shift)),
        (c.PORTRAIT_LITERAL, struct.pack(">I", words_at + 8 - shift)),
        (CAMMY_LIST + 0x70, demo.blob[: 4 * len(dd.TURNS)]),  # The record array.
        (c.OFFSETS_LITERAL, struct.pack(">I", halfword_at - 2 * c.CAMMY)),
        (c.FRAMES_LITERAL, struct.pack(">I", frames_at - 8 * c.CAMMY)),
    ]
    print(" ".join(f"poke {a - 0x06000000:X} {d.hex().upper()}" for a, d in pokes))


if __name__ == "__main__":
    main()

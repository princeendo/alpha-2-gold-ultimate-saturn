"""Replay a transfer list from an extracted image into VDP2 VRAM and the CRAM
shadow, and render the three panel windows of the NBG0 plane.

usage: offline.py FILES-DIR OUT-DIR [ID]

ID is the table entry whose list is read: 1E (the default) or, on images with
EXP-0070's option, 1F for classic Cammy. Writes panel-N.ppm (magenta =
transparent).
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

e = import_module("research.experiments.EXP-0054.ending")
plane = import_module("research.experiments.EXP-0053.plane")

files, out = Path(sys.argv[1]), Path(sys.argv[2])
fighter = int(sys.argv[3], 16) if len(sys.argv) > 3 else e.CAMMY
program, ending = (files / "0.BIN").read_bytes(), (files / "ENDING.Z").read_bytes()
pack = (files / e.PACK).read_bytes()
transfers = e.u32(program, 0x0600E540, e.PROGRAM_BASE)  # the repointed literal
entry = e.u32(ending, transfers + 4 * fighter, e.ENDING_BASE)
vram, cram, offset = bytearray(0x80000), bytearray(0x1000), 0
while True:
    size, dest = struct.unpack_from(">II", ending, entry - e.ENDING_BASE)
    data, target = pack[offset : offset + size], dest & 0x0FFFFFFF
    if target == 0x06053C0C:
        cram[:size] = data
    elif 0x05E00000 <= target < 0x05E80000:
        vram[target - 0x05E00000 : target - 0x05E00000 + size] = data
    offset = (offset + size + 2047) // 2048 * 2048
    entry += 8
    if dest & 0x80000000:
        break
out.mkdir(parents=True, exist_ok=True)
for n, (x0, y0) in enumerate(e.PANEL_ORIGINS, 1):
    w, h = e.PANEL_COLS * e.TILE, e.PANEL_ROWS * e.TILE
    body = b""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            i = plane.pixel(bytes(vram), x, y)
            body += bytes(plane.rgb555(bytes(cram), i)) if i % 16 else b"\xff\x00\xff"
    (out / f"panel-{n}.ppm").write_bytes(b"P6 %d %d 255\n" % (w, h) + body)
print("ok", offset == len(pack))

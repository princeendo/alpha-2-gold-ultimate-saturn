"""Photograph the title with and without its GOLD badge (ULT-001).

usage: title.py RUN

RUN is a run of ../EXP-0093/start.sh with the checkpoint t11.mc0, taken at the CAPCOM
screen before the title. The badge is there twice: as sprites, from the tiles at
0x002CCC00, and in 57 background tiles together with what it covers. Without: both
blanked in memory. Writes s-NAME.png (with) and NAME.png (without) into RUN, and
sprites.bin, the badge's sprite tiles and commands.
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))

import play

SPRITES, SIZE = 0xCCC00, 0x980  # in low work RAM; 0x11C00 in VDP1 RAM
MIRRORED = 0xCA80  # one more tile, borrowed from other art
NAMES = (0xB400, 0xBC00)


def main() -> None:
    run = Path(sys.argv[1])
    session = play.Play(run)
    agent, pad = session.agent, session.pad
    for tag, wait, start in (("sky", 60, True), ("fire", 490, False)):
        for stock in (True, False):
            session.load(run / "t11.mc0")
            if not stock:
                agent.write("workraml", SPRITES, bytes(SIZE))
            if start:
                session.press("start", 2)
            pad.advance(wait)
            if stock and start:  # the fire scene has other sprites
                vram = agent.read("vdp1vram", 0, 0x12580)
                (run / "sprites.bin").write_bytes(vram)
            if not stock:
                names = agent.read("vdp2vram", 0, NAMES[1])
                for at in range(*NAMES, 4):
                    palette, tile = struct.unpack_from(">2H", names, at)
                    if 0x11 <= palette <= 0x15 and 0x3850 <= tile <= 0x3890:
                        agent.write("vdp2vram", tile * 32, bytes(32))
                agent.write("vdp1vram", MIRRORED, bytes(128))
            for shot in range(3 if start else 1):
                pad.advance(20 if start else 5)
                path = run / f"{'s-' if stock else ''}{tag}{shot}.png"
                path.unlink(missing_ok=True)
                agent.screenshot(path)


if __name__ == "__main__":
    main()

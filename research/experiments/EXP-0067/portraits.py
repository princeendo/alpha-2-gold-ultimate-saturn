"""Capture the VS screen, any pre-fight exchange and the next fight's banks.

usage: portraits.py RUN-DIR LABEL CHECKPOINT [poke OFFSET HEX]... [p2mark]
                    [paint BANK]...

Restores CHECKPOINT.mc0 (a live round) in a launch.sh run, applies the pokes
(offset from 0x06000000), wins the match on time (the CPU's life and the round
timer set to 1, as EXP-0026 observe.py does) and follows the game to the next
live round. ``p2mark`` keeps P2's classic mark (0x0604FAA3) at 1. ``paint``
keeps the CRAM bank magenta (0xFC1F) while a screen is up, for finding out
whether it draws anything. Prints and saves:

  LABEL-vs.png    60 frames after the VS screen's palette loader 0x0602AB4C ran
  LABEL-demoN.png in an exchange (its setup 0x06024528 ran), every 150 frames
  LABEL-fight.png 60 frames into the next round

with, for each shot, the CRAM shadow banks 0x6B-0x7F (0x06053C0C) and, for the
VDP1 sprites, how many use each bank from 0x6B up.
"""

import struct
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

ACTIVE = (1, 2, 2, 1)
SHADOWS = (0x53C0C, 0x54C0C)
BANKS = range(0x6B, 0x80)


def sprites(vram: bytes) -> list[tuple[int, int, int, int]]:
    """(bank, CMDSRCA, x, y) of each VDP1 sprite command, in list order."""
    at, back, seen, out = 0, None, set(), []
    while at not in seen and at + 32 <= len(vram):
        seen.add(at)
        ctrl, link, _, colour, source, _, x, y = struct.unpack_from(">4H2H2h", vram, at)
        if ctrl & 0x8000:
            break
        jump = ctrl >> 12 & 7
        if not jump & 4 and ctrl & 15 < 3:
            out.append((colour >> 4 & 0x7F, source, x, y))
        if jump & 3 == 1:
            at = link * 8
        elif jump & 3 == 2:
            back, at = at + 32, link * 8
        elif jump & 3 == 3 and back is not None:
            at = back
        else:
            at += 32
    return out


def main() -> None:
    run, label, checkpoint = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
    rest = sys.argv[4:]
    at = 0
    while at < len(rest):
        at += {"poke": 3, "p2mark": 1, "paint": 2}.get(rest[at], len(rest) + 1)
    if at != len(rest):
        raise SystemExit(__doc__)
    p2mark = "p2mark" in rest
    paint = [int(rest[i + 1], 16) for i, w in enumerate(rest) if w == "paint"]
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    for i, word in enumerate(rest):
        if word == "poke":
            agent.write("workramh", int(rest[i + 1], 16), bytes.fromhex(rest[i + 2]))
    agent.clear_events()
    agent.command("bpmode log", "bp pc 06024528-06024528 0602AB4C-0602AB4C")
    print("start", fight.snapshot(agent), rest, flush=True)

    def shot(name: str) -> None:
        path = run / f"{label}-{name}.png"
        path.unlink(missing_ok=True)
        agent.screenshot(path)
        shadow = agent.read("workramh", SHADOWS[0], 0x1000)
        drawn = Counter(
            bank for bank, *_ in sprites(agent.read("vdp1vram", 0, 0x80000))
        )
        ids = agent.read("workramh", 0x4F626, 1) + agent.read("workramh", 0x4FA26, 1)
        marks = agent.read("workramh", 0x4F6A3, 1) + agent.read("workramh", 0x4FAA3, 1)
        print("shot", name, "ids", ids.hex(), "marks", marks.hex(), flush=True)
        print("drawn", {f"{b:02X}": n for b, n in sorted(drawn.items()) if b >= 0x6B})
        for bank in BANKS:
            print(f"bank {bank:02X}", shadow[bank * 32 : bank * 32 + 32].hex())

    left, taken, vs_at, demo, demo_at = False, False, 0, 0, 0
    begin = fight.snapshot(agent)["frame"]
    won: set[int] = set()
    while True:
        state = fight.snapshot(agent)
        frame, now = state["frame"], state["main"]
        if frame - begin > 12000:
            raise SystemExit(f"budget {state}")
        if p2mark:
            agent.write("workramh", 0x4FAA3, b"\1")
        if (vs_at or demo_at) and now != ACTIVE:
            for shadow in SHADOWS:
                for bank in paint:
                    agent.write("workramh", shadow + 32 * bank, b"\xfc\x1f" * 16)
            if paint:
                agent.write("workramh", 0x53C07, b"\1")
        for line in agent.events():
            if "PC=06024528" in line:
                demo_at = demo_at or frame
            elif "PC=0602AB4C" in line:
                vs_at = vs_at or frame
        if now[:3] == (1, 2, 1):
            left = True
            if vs_at and not taken and frame >= vs_at + 60:
                shot("vs")
                taken = True
        elif now == ACTIVE and left:
            pad.advance(60)
            shot("fight")
            print("end", state, flush=True)
            return
        elif now == ACTIVE:
            turn = agent.read("workramh", 0x4F3C7, 1)[0]
            if turn not in won:
                won.add(turn)
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
        elif demo_at and demo < 8 and frame >= demo_at + 150 * (demo + 1):
            demo += 1
            shot(f"demo{demo}")
        pad.advance(5)


if __name__ == "__main__":
    main()

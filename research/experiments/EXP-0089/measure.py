"""Play probe.py's states and report time per game loop (DRA-002).

usage: measure.py RUN-DIR STATE.mc0 [STATE.mc0 ...]

RUN-DIR is a live run started by run.sh. Every state plays the same 300 frames
of P1 input. A loop is one pass of the game's main loop; at full speed there is
one per frame. Times are shares of a frame, from the CPU's own timer:

- spare: the wait for the next frame. The loop's other wait, for a fixed point
  in the frame, is not counted as spare.
- stock, third: the update of both real fighters, and of the third.
- left: spare time if the third also cost half of everything else the game does
  in that frame. That overstates it, since stage and effects are included.

"moves" counts distinct (state, animation script) pairs of P1 and the third.
"""

import struct
import sys
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
import pads  # noqa: E402
import probe  # noqa: E402

FRAMES, STEP = 300, 5
TICKS = 59_833  # timer counts in one NTSC frame, clock / 8 (measured)
KEYS = (  # one entry per STEP frames, repeated; jumps, normals, specials
    *("x", "", "right", "right", "a", "", "down+right", "x", "b", ""),
    *("down", "down+right", "right+z", "", "", "up+right", "", "c", "", ""),
    *("right", "down", "down+right+c", "", "", "a", "z", "", "left", ""),
)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    pad = pads.Pad(run)
    agent = pad.agent
    print("shares of a frame in %: lowest or highest, then median", flush=True)
    for name in sys.argv[2:]:
        state = Path(name).resolve()
        agent.run()
        agent.command(f"loadstate {state}", "pause")
        moves: tuple[set[bytes], set[bytes]] = (set(), set())
        for step in range(FRAMES // STEP):
            key = KEYS[step % len(KEYS)]
            if key:
                pad.keys(key, 1)
            pad.advance(STEP - 1)
            if key:
                pad.keys(key, 0)
            pad.advance(1)
            for seen, base in zip(moves, (probe.P1, probe.THIRD), strict=True):
                slot = agent.bus_read(base, 0x90)
                seen.add(slot[4:8] + slot[0x88:0x8C])
        (count,) = struct.unpack(">I", agent.bus_read(probe.COUNT, 4))
        rows = list(struct.iter_unpack(">8H", agent.bus_read(probe.LOG, count * 16)))
        assert 2 < count <= probe.LOG_ROWS, count
        rows = rows[2:]  # the first rows straddle the load
        spare = [r[0] / TICKS * 100 for r in rows]
        stock = [r[2] / TICKS * 100 for r in rows]
        third = [r[3] / TICKS * 100 for r in rows]
        rest = [100 - sum(r[:4]) / TICKS * 100 for r in rows]
        left = [a - b / 2 for a, b in zip(spare, rest, strict=True)]
        print(
            f"{state.stem}: loops {count}/{FRAMES}",
            f"spare {min(spare):.1f} {median(spare):.1f}",
            f"stock {max(stock):.1f} {median(stock):.1f}",
            f"third {max(third):.1f} {median(third):.1f}",
            f"left {min(left):.1f} {median(left):.1f}",
            f"moves {len(moves[0])} {len(moves[1])}",
            flush=True,
        )
        (run / f"{state.stem}.log").write_bytes(
            b"".join(struct.pack(">8H", *r) for r in rows)
        )
        agent.screenshot(run / f"{state.stem}.png")


if __name__ == "__main__":
    main()

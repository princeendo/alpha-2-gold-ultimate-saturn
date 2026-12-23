"""Which colour variant each confirm button gives Cammy (CAM-021).

usage: variant_probe.py RUN-DIR

RUN-DIR is an EXP-0028 ``launch.sh`` run halted at its first agent poll. Goes
to Alpha Cammy on the Arcade roster and saves there. With the stock ID mask
(``0x0601698C`` = 5F000000) and then with her bit cleared (1F000000, RAM only),
confirms with each button and prints slot byte ``+0xCC``. Also saves the VDP2
RAM after PLAYER.COL (``0x7D880`` on) at the roster.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

MASK, ID, VARIANT = 0x1698C, 0x4F626, 0x4F650
AFTER = (0x7D880, 0x80000 - 0x7D880)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    pad = pads.Pad(run)
    agent = pad.agent
    fight = pads.fight

    def tap(key: str, rest: int) -> None:
        pad.hold(key, 6)
        pad.advance(rest)

    def until(state: tuple[int, ...], limit: int, key: str = "") -> None:
        for _ in range(0, limit, 15):
            if fight.snapshot(agent)["main"] == state:
                return
            if key:
                pad.hold(key, 6)
            pad.advance(15 if not key else 84)
        raise RuntimeError(f"never reached {state}: {fight.snapshot(agent)}")

    def after(name: str) -> None:
        data = agent.read("vdp2vram", *AFTER)
        (run / f"after-{name}.bin").write_bytes(data)
        print(name, "bytes set after PLAYER.COL", sum(map(bool, data)), "of", len(data))

    until((1, 1, 2, 0), 9000, "start")
    pad.advance(360)
    for key in ("right", "right", "down", "down", "down"):
        tap(key, 14)
    tap("start", 40)
    tap("start", 40)
    assert agent.read("workramh", ID, 1)[0] == 0x1E, "not Cammy"
    after("roster")
    agent.run()
    agent.savestate(run / "roster.mc0")
    agent.pause()
    for mask in (0x5F, 0x1F):
        found = []
        for key in "xyzabc":
            if key not in pads.PAD:
                found.append(f"{key} unbound")
                continue
            agent.run()
            agent.command(f"loadstate {run / 'roster.mc0'}", "pause")
            assert agent.read("workramh", MASK, 4)[1:] == bytes(3)
            agent.write("workramh", MASK, bytes([mask]))
            tap(key, 20)
            found.append(f"{key} {agent.read('workramh', VARIANT, 1)[0]}")
        print(f"mask {mask:02X}000000:", ", ".join(found), flush=True)


if __name__ == "__main__":
    main()

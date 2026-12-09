"""Trace one Training fighter from the M. Bison roster cell, with N Start presses.

usage: form_trace.py RUN-DIR LABEL CHECKPOINT PRESSES

CAM-012 Task 2 (EXP-0046). RUN-DIR is an EXP-0028 ``launch.sh`` run of the
stock image; CHECKPOINT.mc0 is a Training roster with P1's cursor on the
M. Bison cell. The leg restores it, logs the file loaders (``0x06016BF0``,
``0x060169FE``, name at R4) and the SH-2 exception vectors, presses Start
PRESSES times (6 frames, 45 idle; 0 gives ``0A``, 1 gives ``18``), then
confirms as EXP-0029 ``select_gate.py``'s Training leg does (X six times,
70 frames apart: fighter, Manual and speed, then the dummy's), waits for
the Training menu, picks NORMAL MODE (A), and waits until P1 has control
(main state ``1.2.2.1``) plus 30 frames.

At the live round it prints the files loaded, saves ``LABEL-live.png`` and
dumps work RAM H (1 MiB at ``0x06000000``) to
``build/EXP-0046/ram-LABEL.bin``. Then it enters two inputs with the
EXP-0044 ``e4_trace.py`` timings, facing the dummy:

  special  charge away 70 frames, then toward + heavy punch (Z) 4 frames
           (M. Bison's Psycho Shot);
  super    P1's meter (+0xBF) set to 0x90, then away 70, toward 6, away 6,
           toward + Z 4 (the Psycho Crusher super).

For each it saves ``LABEL-MOVE-fNN.png`` on frames 0-60 after the last
input frame, and prints P1's slot bytes +0x00..+0x3F at frames 0, 20 and 40
and any files loaded. Exceptions stop the run.
"""

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
import pads  # noqa: E402

fight = pads.fight
P1, P2 = 0x0604F584, 0x0604F984
X_OFFSET = 0x10  # Slot X position word (EXP-0044).
LOADERS = ("060169FE", "06016BF0")
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
TRAINING_MENU = (1, 2, 2, 0)
ACTIVE = (1, 2, 2, 1)  # P1 has control (the FIGHT! intro is over).
RAM = (0x06000000, 0x100000)


def files(agent) -> list[str]:
    names = []
    for line in agent.events():
        fields = dict(i.split("=", 1) for i in line.split() if "=" in i)
        pc = fields.get("PC", "")
        if pc in EXCEPTIONS:
            raise SystemExit(f"exception {line[:160]}")
        if pc in LOADERS:
            raw = agent.bus_read(int(fields["R4"], 16), 16)
            names.append(raw.split(b"\0")[0].decode("ascii", "replace"))
    agent.clear_events()
    return names


def main() -> None:
    if len(sys.argv) != 5:
        raise SystemExit(__doc__.split("\n\n")[0])
    run = Path(sys.argv[1]).resolve()
    label, checkpoint, presses = sys.argv[2], sys.argv[3], int(sys.argv[4])
    pad = pads.Pad(run)
    agent = pad.agent

    def tap(name: str, rest: int) -> None:
        pad.hold(name, 6)
        pad.advance(rest)

    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    pad.advance(2)
    ranges = " ".join(f"{pc}-{pc}" for pc in (*EXCEPTIONS, *LOADERS))
    agent.command("bpmode log", f"bp pc {ranges}")
    agent.clear_events()
    for _ in range(presses):
        tap("start", 45)
    fighter = agent.read("workramh", 0x4F626, 1)[0]
    print(f"{label} presses {presses} fighter {fighter:02x}", flush=True)
    for _ in range(6):
        tap("x", 70)
    for _ in range(0, 3000, 15):
        if fight.snapshot(agent)["main"] == TRAINING_MENU:
            break
        pad.advance(15)
    pad.advance(120)
    tap("a", 120)
    for _ in range(0, 1200, 5):  # NORMAL MODE: wait out the FIGHT! intro.
        if fight.snapshot(agent)["main"] == ACTIVE:
            break
        pad.advance(5)
    pad.advance(30)
    state = fight.snapshot(agent)
    print(f"{label} live {state}", flush=True)
    print(f"{label} files {' '.join(files(agent))}", flush=True)
    agent.screenshot(run / f"{label}-live.png")
    out = ROOT / "build/EXP-0046" / f"ram-{label}.bin"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(
        b"".join(
            agent.read("workramh", offset, 0x10000)
            for offset in range(0, RAM[1], 0x10000)
        )
    )
    print(f"{label} ram {out.name} {out.stat().st_size}", flush=True)

    x1 = struct.unpack(">h", agent.bus_read(P1 + X_OFFSET, 2))[0]
    x2 = struct.unpack(">h", agent.bus_read(P2 + X_OFFSET, 2))[0]
    toward = "right" if x2 > x1 else "left"
    away = "left" if toward == "right" else "right"
    print(f"{label} x {x1} {x2} toward {toward}", flush=True)
    moves = {
        "special": [(away, 70), (toward + "+z", 4)],
        "super": [(away, 70), (toward, 6), (away, 6), (toward + "+z", 4)],
    }
    for move, steps in moves.items():
        if move == "super":
            agent.write("workramh", P1 - 0x06000000 + 0xBF, b"\x90")
        for names, frames in steps:
            pad.hold(names, frames)
        for frame in range(61):
            agent.screenshot(run / f"{label}-{move}-f{frame:02d}.png")
            if frame in (0, 20, 40):
                slot = agent.bus_read(P1, 0x40).hex(" ")
                print(f"{label} {move} f{frame:02d} slot {slot}", flush=True)
            pad.advance(1)
        print(f"{label} {move} files {' '.join(files(agent))}", flush=True)
        pad.advance(180)
    print(f"{label} done {fight.snapshot(agent)}", flush=True)


if __name__ == "__main__":
    main()

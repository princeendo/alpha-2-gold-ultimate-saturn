"""Log the roster Start-press count and fighter byte, optionally to a live round.

usage: press_trace.py RUN-DIR CHECKPOINT PRESSES [--cell XX] [--state ADDR]
                      [--rest REST] [--confirm LABEL]

CAM-014 Task 1 (EXP-0047). RUN-DIR is an EXP-0028 ``launch.sh`` run;
CHECKPOINT.mc0 is a Training roster (P1). The leg restores it, moves P1's
cursor to cell XX if given (EXP-0028 ``pads.py`` ``cell`` walk), waits 30
frames, then presses Start PRESSES times (6 frames, then REST idle frames;
``--rest REST``, default 45, so one press takes 7 + REST frames).

A PC breakpoint on the chooser ``0x06068F9A`` gives the select state
(``r4``) on the first press, or ``--state ADDR`` (hex) gives it before the
first press so that press's writers are logged too. A write watch on the press count
(``state+0x64``) and on P1's fighter byte ``0x0604F626`` gives the writer
PCs. After each press the leg prints the count, the fighter byte, the state
bytes ``+0x60..+0x65`` and the writer PCs.

``--confirm LABEL`` then confirms as EXP-0046 ``form_trace.py`` does (X six
times, 70 frames apart; Training menu; A for NORMAL MODE; P1 control
``1.2.2.1`` plus 30 frames). Every frame it reads the state bytes
``+0x00..+0xFF``, P1 slot ``+0xA0..+0xA3`` and ``+0x110``, and prints each
change with its frame and main state. Hits on the two ``+0xA2`` stores
(``0x06068414``, ``0x0606B424``) are printed. At the live round it prints the
state bytes and dumps work RAM H to ``build/EXP-0047/ram-LABEL.bin``.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
import pads  # noqa: E402

fight = pads.fight
CHOOSER = 0x06068F9A
COUNT = 0x64  # Offset of the press count in the select state.
P1 = 0x0604F584
FIGHTER = P1 + 0xA2
STORES = ("06068414", "0606B424")  # mov.b r4,@(r0,r2) with r0 = 0xA2.
TRAINING_MENU = (1, 2, 2, 0)
ACTIVE = (1, 2, 2, 1)
STATE_LEN = 0x100


def bus(agent, address: int, length: int) -> bytes:
    return agent.read("workramh", address - 0x06000000, length)


def hits(agent) -> list[dict[str, str]]:
    out = []
    for line in agent.events():
        out.append(dict(i.split("=", 1) for i in line.split() if "=" in i))
    agent.clear_events()
    return out


def watched(agent) -> dict[str, bytes]:
    return {
        "state": bus(agent, STATE, STATE_LEN),
        "slot": bus(agent, P1 + 0xA0, 4) + bus(agent, P1 + 0x110, 1),
    }


STATE = 0


def main() -> None:
    global STATE
    args = sys.argv[1:]
    if len(args) < 3:
        raise SystemExit(__doc__.split("\n\n")[0])
    run = Path(args[0]).resolve()
    checkpoint, presses = args[1], int(args[2])
    cell = int(args[args.index("--cell") + 1], 16) if "--cell" in args else None
    label = args[args.index("--confirm") + 1] if "--confirm" in args else None
    rest = int(args[args.index("--rest") + 1]) if "--rest" in args else 45
    if "--state" in args:
        STATE = int(args[args.index("--state") + 1], 16)
    pad = pads.Pad(run)
    agent = pad.agent

    def tap(name: str, rest: int) -> None:
        pad.hold(name, 6)
        pad.advance(rest)

    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    pad.advance(2)
    if cell is not None:
        for move in range(48):
            if bus(agent, FIGHTER, 1)[0] == cell:
                break
            tap("down" if move % 8 == 7 else "right", 14)
        else:
            raise SystemExit(f"cursor never reached {cell:02x}")
    pad.advance(30)
    print(f"start fighter {bus(agent, FIGHTER, 1)[0]:02x} {fight.snapshot(agent)}")

    def watch() -> None:
        count = f"{STATE + COUNT:08X}"
        agent.command(f"bp write {count}-{count} {FIGHTER:08X}-{FIGHTER:08X}")
        print(f"state r4 {STATE:08X}, write watch on {count} and {FIGHTER:08X}")

    agent.clear_events()
    agent.command("bpmode log", f"bp pc {CHOOSER:08X}-{CHOOSER:08X}")
    if STATE:
        watch()
    for n in range(1, presses + 1):
        tap("start", rest)
        events = hits(agent)
        calls = [e["R4"] for e in events if e["PC"] == f"{CHOOSER:08X}"]
        writers = sorted({e["PC"] for e in events if e["PC"] != f"{CHOOSER:08X}"})
        if not STATE:
            STATE = int(calls[0], 16)
            watch()
        count = bus(agent, STATE + COUNT, 1)[0]
        fighter = bus(agent, FIGHTER, 1)[0]
        print(
            f"press {n} count {count} fighter {fighter:02x}",
            f"state+60 {bus(agent, STATE + 0x60, 6).hex(' ')}",
            f"chooser r4 {' '.join(calls)} writers {' '.join(writers)}",
            flush=True,
        )
    if label is None:
        return
    if not STATE:
        raise SystemExit("--confirm needs at least one press to find the state")
    agent.command(
        "bp write", "bpmode log", "bp pc " + " ".join(f"{p}-{p}" for p in STORES)
    )
    agent.clear_events()
    before = watched(agent)
    frame = 0

    def step(frames: int) -> None:
        nonlocal before, frame
        for _ in range(frames):
            pad.advance(1)
            frame += 1
            now = watched(agent)
            main_state = fight.snapshot(agent)["main"]
            for name, data in now.items():
                for i, (a, b) in enumerate(zip(before[name], data, strict=True)):
                    if a != b:
                        where = f"state+{i:02X}" if name == "state" else f"slot {i}"
                        print(f"  f{frame:04d} {main_state} {where} {a:02x}->{b:02x}")
            for e in hits(agent):
                print(f"  f{frame:04d} store PC {e['PC']} R4 {e['R4']} R2 {e['R2']}")
            before = now

    def hold(name: str, frames: int) -> None:
        pad.keys(name, 1)
        step(frames)
        pad.keys(name, 0)
        step(1)

    for _ in range(6):
        hold("x", 6)
        step(70)
    for _ in range(0, 3000, 15):
        if fight.snapshot(agent)["main"] == TRAINING_MENU:
            break
        step(15)
    step(120)
    hold("a", 6)
    step(120)
    for _ in range(0, 1200, 5):
        if fight.snapshot(agent)["main"] == ACTIVE:
            break
        step(5)
    step(30)
    print(f"{label} live {fight.snapshot(agent)}")
    print(f"{label} state {bus(agent, STATE, STATE_LEN).hex(' ')}")
    slot = bus(agent, P1 + 0xA0, 4).hex(" ")
    print(f"{label} slot+A0 {slot} +110 {bus(agent, P1 + 0x110, 1).hex()}")
    agent.screenshot(run / f"{label}-live.png")
    out = ROOT / "build/EXP-0047" / f"ram-{label}.bin"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(
        b"".join(
            agent.read("workramh", offset, 0x10000)
            for offset in range(0, 0x100000, 0x10000)
        )
    )
    print(f"{label} ram {out.name} {out.stat().st_size}", flush=True)


if __name__ == "__main__":
    main()

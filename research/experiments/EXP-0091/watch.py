"""Play a state with input for P1 and the third, and log all three fighters.

usage: watch.py RUN-DIR STATE.mc0 LABEL FRAMES P1-KEYS THIRD-KEYS
                [SHOT-FRAME | FIGHTER.FIELD=N | G.time=N ...]

KEYS is a comma list of pad presses, one every 10 frames, repeated ("-" is a
rest, "+" joins buttons). ``toward`` and ``away`` follow the opponent. Each line
of LABEL.tsv is one sample, every 5 frames: x, life, state, throw flag, target,
facing, meter and wins of each fighter, then the KO flags, the seconds left and
the match phase. Prints the changes. ``P2.life=5``, ``G.time=9`` and the like
change the state first; FIELD is x, life, meter or wins.
"""

import gzip
import struct
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "EXP-0028")]
import contact  # noqa: E402
import pads  # noqa: E402

SLOTS = {"P1": contact.P1, "P2": contact.P2, "P3": contact.THIRD}
NAMES = {address: name for name, address in SLOTS.items()}
METER, TIME = 0xBE, 0x48  # TIME is a halfword; the seconds are its low byte
STEP, PRESS = 5, 10
TICKS = 59_833  # timer counts in one NTSC frame (EXP-0089)


def sample(agent) -> dict:  # type: ignore[no-untyped-def,type-arg]
    row = {}
    for name, address in SLOTS.items():
        raw = agent.bus_read(address, 0x160)
        (link,) = struct.unpack_from(">I", raw, contact.LINK)
        row[name] = {
            "x": struct.unpack_from(">h", raw, 0x10)[0],
            "life": struct.unpack_from(">h", raw, contact.LIFE)[0],
            "state": raw[4:7].hex(),
            "throw": raw[contact.THROW],
            "at": NAMES.get(link, hex(link)),
            "side": raw[0x150],
            "meter": struct.unpack_from(">h", raw, METER)[0],
            "wins": raw[0xC6],
        }
    row["ko"] = agent.bus_read(contact.G + 0x4C, 2)[0]
    row["time"] = agent.bus_read(contact.G + TIME, 2)[1]
    row["phase"] = agent.bus_read(contact.G - 0x20, 12).hex(" ", 2)
    (row["loops"],) = struct.unpack(">I", agent.bus_read(contact.base.COUNT, 4))
    return row


def speed(agent, frames: int) -> None:  # type: ignore[no-untyped-def]
    """Loops finished, and the shortest and median % of a frame left over in each."""
    (count,) = struct.unpack(">I", agent.bus_read(contact.base.COUNT, 4))
    kept = min(count, contact.base.LOG_ROWS)
    raw = agent.bus_read(contact.base.LOG, kept * 16)
    rows = list(struct.iter_unpack(">8H", raw))[2:]  # the first straddle the load
    spare = [row[0] / TICKS * 100 for row in rows]
    print(
        f"loops {count}/{frames}, {kept} logged:",
        f"spare {min(spare):.1f} {median(spare):.1f}",
    )


def main() -> None:
    run, state = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    label, frames = sys.argv[3], int(sys.argv[4])
    scripts = [keys.split(",") for keys in sys.argv[5:7]]
    shots = {int(v) for v in sys.argv[7:] if "=" not in v}
    fields = {"x": 0x10, "life": contact.LIFE, "meter": METER}
    start = contact.base.State(state)
    for change in (v for v in sys.argv[7:] if "=" in v):
        name, _, value = change.partition("=")
        fighter, _, field = name.partition(".")
        if fighter == "G":
            old = start.read(contact.G + TIME, 2)
            start.write(contact.G + TIME, bytes([old[0], int(value)]))
            continue
        if field == "wins":
            old = start.read(SLOTS[fighter] + 0xC6, 2)
            start.write(SLOTS[fighter] + 0xC6, bytes([int(value), old[1]]))
            continue
        start.write(SLOTS[fighter] + fields[field], struct.pack(">h", int(value)))
    state = run / f"{label}.mc0"
    state.write_bytes(gzip.compress(bytes(start.data), 1, mtime=0))
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {state}", "pause")
    held, last = "", None
    with (run / f"{label}.tsv").open("w") as log:
        for frame in range(0, frames, STEP):
            row = sample(agent)
            log.write(f"{frame}\t{row}\n")
            for name in SLOTS if last else ():
                for key in ("life", "at", "throw", "wins"):
                    if row[name][key] != last[name][key]:
                        where = (f"{n}:{row[n]['x']}/{row[n]['state']}" for n in SLOTS)
                        old, new = last[name][key], row[name][key]
                        print(f"{frame:5} {name} {key} {old} -> {new}", *where)
            for key in ("ko", "phase") if last else ():
                if row[key] != last[key]:
                    print(f"{frame:5} {key} {last[key]} -> {row[key]}")
            last = row
            if frame % PRESS == 0:
                if held:
                    pad.keys(held, 0)
                keys = []
                for name, prefix, script in zip(
                    ("P1", "P3"), ("", "2"), scripts, strict=True
                ):
                    right = row["P2"]["x"] > row[name]["x"]
                    for key in script[frame // PRESS % len(script)].split("+"):
                        if key in ("toward", "away"):
                            key = "right" if right == (key == "toward") else "left"
                        if key != "-":
                            keys.append(prefix + key)
                held = "+".join(keys)
                if held:
                    pad.keys(held, 1)
            if frame in shots:
                agent.screenshot(run / f"{label}-{frame:05}.png")
            pad.advance(STEP)
    if held:
        pad.keys(held, 0)
    print(label, "end", last)
    speed(agent, frames)


if __name__ == "__main__":
    main()

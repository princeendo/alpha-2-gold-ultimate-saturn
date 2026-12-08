"""Dump the demo objects and VDP1 VRAM at chosen messages of a stand-in replay.

usage: probe_objects.py RUN-DIR CHECKPOINT POKES-FILE LABEL [pc=ADDR]... MESSAGE...

Restores CHECKPOINT.mc0 in a launch.sh run, applies the ``poke OFFSET HEX``
pairs in POKES-FILE (standin.py output), logs the message draw routine
0x0601B1AA, and 90 frames after each listed message number (1-based) saves
LABEL-mNN-vdp1vram.bin and prints the four demo objects (boxes 0x06050B04,
0x06050CB4; portraits 0x06050C24, 0x06050A74), the frame entries at
0x0604ECA8 and 0x0604EDDC, and the sprite counter 0x06056034. In each new
live round it sets the CPU's life words and the timer to 1, as EXP-0041
demo_trace.py ``win`` does. Stops after the last listed message. Diagnostic
only (EXP-0042 Part 1b). Each ``pc=ADDR`` (hex) is also logged; the script
prints how many hits each had since the previous message, with R4 and R5 of
the first one, then the hits per R11 (the object at 0x06012BAC) with the
range of R5 as a signed word (the cell x at 0x0601327C).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

OBJECTS = {
    "box0": 0x06050B04,
    "box1": 0x06050CB4,
    "human": 0x06050C24,
    "opponent": 0x06050A74,
}


def main() -> None:
    run, checkpoint, pokes_file, label = Path(sys.argv[1]).resolve(), *sys.argv[2:5]
    extra = [a[3:].upper() for a in sys.argv[5:] if a.startswith("pc=")]
    wanted = sorted(int(m) for m in sys.argv[5:] if not m.startswith("pc="))
    words = Path(pokes_file).read_text().split()
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    for i, word in enumerate(words):
        if word == "poke":
            agent.write("workramh", int(words[i + 1], 16), bytes.fromhex(words[i + 2]))
    agent.clear_events()
    pcs = " ".join(f"{pc}-{pc}" for pc in ("0601B1AA", *extra))
    agent.command("bpmode log", "bp pc " + pcs)
    hits: dict[str, list[str]] = {pc: [] for pc in extra}
    seen, messages, due, rounds = 0, 0, [], set()
    start = fight.snapshot(agent)["frame"]
    while wanted or due:
        state = fight.snapshot(agent)
        frame = state["frame"]
        if state["main"] == (1, 2, 2, 1):
            key = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if key not in rounds:
                rounds.add(key)
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
        if frame - start > 12000:
            raise SystemExit("budget")
        events = agent.events()
        for line in events[seen:]:
            for pc in extra:
                if f"PC={pc}" in line:
                    hits[pc].append(line)
            if "PC=0601B1AA" in line:
                for pc, lines in hits.items():
                    first = lines[0].split() if lines else []
                    regs = [w for w in first if w.startswith(("R4=", "R5="))]
                    print(f"m{messages + 1:02d} {pc} hits {len(lines)}", *regs)
                    per: dict[str, list[int]] = {}
                    for hit in lines:
                        f = dict(w.split("=", 1) for w in hit.split() if "=" in w)
                        x = int(f["R5"], 16) & 0xFFFF
                        per.setdefault(f["R11"], []).append(x - (x >> 15) * 0x10000)
                    for r11, xs in sorted(per.items()):
                        print(f"    R11={r11} {len(xs)} x {min(xs)}..{max(xs)}")
                    lines.clear()
                messages += 1
                if messages in wanted:
                    wanted.remove(messages)
                    due.append((frame + 90, messages))
        seen = len(events)
        for at, number in list(due):
            if frame >= at:
                due.remove((at, number))
                name = f"{label}-m{number:02d}"
                agent.screenshot(run / f"{name}.png")
                (run / f"{name}-vdp1vram.bin").write_bytes(
                    agent.read("vdp1vram", 0, 0x80000)
                )
                print(name, "frame", frame, flush=True)
                for key, address in OBJECTS.items():
                    raw = agent.bus_read(address, 0x80)
                    print(f"  {key} {address:08X}", raw.hex(" ", 4))
                print("  ECA8", agent.bus_read(0x0604ECA8, 24).hex(" ", 2))
                print("  EDDC", agent.bus_read(0x0604EDDC, 24).hex(" ", 2))
                print("  sprites", agent.bus_read(0x06056034, 2).hex(), flush=True)
        pad.advance(5)


if __name__ == "__main__":
    main()

"""Trace a stock pre-fight boss demo from a checkpoint in a launch.sh run.

usage: demo_trace.py RUN-DIR LABEL CHECKPOINT FRAMES [win] [poke OFFSET HEX]...
       [watch A-B]...

Restores CHECKPOINT.mc0 from RUN-DIR, applies the optional work-RAM-high
pokes (offset from 0x06000000, hex bytes), adds logged write watchpoints
on the bus ranges A-B (hex), and advances 5 frames at a time
for at most FRAMES frames. ``win`` sets the CPU's life words and the round
timer to 1 in each new live round, as EXP-0026 observe.py does, so the
human wins on time. Logged PC breakpoints (no halt):

  0x060243A6  Shin Akuma check        0x0602431C  rival check
  0x0600E2B4  BDMUSxx.PAK loader      0x06024528  demo setup state
  0x06024906  message state           0x0601B1AA  message draw (R4 speaker,
  0x060249FC  demo end state                      R5 record)
  0x06016BF0  pack loader (R4 name)   SH-2 exception vectors (stop)

For each message draw it prints the speaker byte, the record address, its
flag byte and lines, and saves LABEL-mNN.png 90 frames later. At the first
message it also saves VDP1 and VDP2 VRAM (the CRAM read it tries fails on
the pinned agent build, which has no CRAM space). It prints the game
and human fields the challenger checks read whenever the demo flag
(0x0604F408) or the scene index (0x0604F40F) changes, and stops 120 frames
after the demo end state or at the first fight that goes live after a demo.
"""

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

G = 0x0604F384  # Game state (r4 of the challenger checks).
P1, P2 = 0x0604F584, 0x0604F984
ACTIVE = (1, 2, 2, 1)
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
PCS = {
    "060243A6": "shin-check",
    "0602431C": "rival-check",
    "0600E2B4": "bdmus-load",
    "06024528": "demo-setup",
    "06024906": "message",
    "0601B1AA": "draw",
    "060249FC": "demo-end",
    "06016BF0": "pack",
}


def bus_string(agent, address: int) -> str:
    raw = agent.bus_read(address, 40)
    return raw.split(b"\0")[0].decode("latin-1")


def fields(agent) -> str:
    g = agent.bus_read(G, 0x100)
    human = P2 if g[0x1B] & 2 and not g[0x1B] & 1 else P1
    h = agent.bus_read(human, 0x100)
    word = lambda b, o: struct.unpack_from(">H", b, o)[0]  # noqa: E731
    return (
        f"G+1B={g[0x1B]:02X} G+1C={g[0x1C]:02X} G+40={word(g, 0x40):04X} "
        f"G+50={struct.unpack_from('>I', g, 0x50)[0]:08X} G+54={word(g, 0x54):04X} "
        f"G+83={g[0x83]:02X} G+84={g[0x84]:02X} G+8B={g[0x8B]:02X} G+8C={g[0x8C]:02X} "
        f"G+A9={g[0xA9]:02X} | human {human:08X} id={h[0xA2]:02X} A1={h[0xA1]:02X} "
        f"CC={h[0xCC]:02X} D3={h[0xD3]:02X} E4={h[0xE4]:02X} E6={h[0xE6]:02X} "
        f"E9={h[0xE9]:02X} | list0={agent.bus_read(0x0600C0A4, 4).hex().upper()} "
        f"list1={agent.bus_read(0x0600C1A4, 4).hex().upper()}"
    )


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    label, checkpoint, budget = sys.argv[2], sys.argv[3], int(sys.argv[4])
    rest = sys.argv[5:]
    win = "win" in rest
    pokes = [
        (int(rest[i + 1], 16), bytes.fromhex(rest[i + 2]))
        for i, word in enumerate(rest)
        if word == "poke"
    ]
    watches = [rest[i + 1] for i, word in enumerate(rest) if word == "watch"]
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    for offset, data in pokes:
        agent.write("workramh", offset, data)
        print("poke", f"{0x06000000 + offset:08X}", data.hex(), flush=True)
    agent.clear_events()
    agent.command(
        "bpmode log", "bp pc " + " ".join(f"{pc}-{pc}" for pc in (*PCS, *EXCEPTIONS))
    )
    if watches:
        agent.command("bp write " + " ".join(watches))
    seen = 0
    start = fight.snapshot(agent)["frame"]
    print("start", fight.snapshot(agent), fields(agent), flush=True)
    shots: list[tuple[int, str]] = []
    messages = 0
    dumped = False
    end_at = None
    demo_seen = False
    last_fields = None
    done_rounds: set = set()
    while True:
        state = fight.snapshot(agent)
        frame = state["frame"]
        if frame - start >= budget:
            print("budget", state, flush=True)
            return
        events = agent.events()
        for line in events[seen:]:
            f = dict(item.split("=", 1) for item in line.split() if "=" in item)
            pc = f.get("PC")
            if pc in EXCEPTIONS:
                agent.screenshot(run / f"{label}-exception.png")
                raise SystemExit(f"exception {line}")
            note = ""
            if pc == "06016BF0":
                note = bus_string(agent, int(f["R4"], 16))
            if pc == "0601B1AA":
                messages += 1
                record = int(f["R5"], 16)
                raw = agent.bus_read(record, 20)
                lines = [
                    bus_string(agent, struct.unpack_from(">I", raw, 8 + 4 * k)[0])
                    for k in range(3)
                ]
                note = (
                    f"m{messages:02d} speaker={int(f['R4'], 16) & 0xFF:02X} "
                    f"record={record:08X} flag={raw[0]:02X} | "
                    + " / ".join(x.strip() for x in lines if x.strip())
                )
                shots.append((int(f["frame"]) + 90, f"{label}-m{messages:02d}.png"))
            if pc == "060249FC":
                end_at = int(f["frame"]) + 120
            if pc in ("06024528", "060249FC"):
                demo_seen = True
            if pc not in PCS:
                print("data", line[:200], flush=True)
                continue
            print(
                "hit",
                f.get("frame"),
                pc,
                PCS.get(pc, ""),
                "R4",
                f.get("R4"),
                "R5",
                f.get("R5"),
                "PR",
                f.get("PR"),
                note,
                flush=True,
            )
        seen = len(events)
        now = fields(agent)
        key = now.split("G+84=")[1][:2] + now.split("G+8B=")[1][:2]
        if key != last_fields:
            print("fields", frame, state["main"], now, flush=True)
            last_fields = key
        for due, name in list(shots):
            if frame >= due:
                agent.screenshot(run / name)
                print("shot", frame, name, flush=True)
                shots.remove((due, name))
                if not dumped:
                    dumped = True
                    for space in ("vdp1vram", "vdp2vram", "vdp2cram"):
                        try:
                            data = agent.read(
                                space, 0, {"vdp2cram": 0x1000}.get(space, 0x80000)
                            )
                        except Exception as error:  # Space names vary by build.
                            print("dump", space, "failed", error, flush=True)
                            continue
                        (run / f"{label}-m01-{space}.bin").write_bytes(data)
                        print("dump", space, len(data), flush=True)
        if end_at is not None and frame >= end_at and not shots:
            print("end", state, flush=True)
            return
        if win and state["main"] == ACTIVE:
            if demo_seen and not shots:
                print("live after demo", state, flush=True)
                agent.screenshot(run / f"{label}-live.png")
                return
            round_index = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if round_index not in done_rounds:
                done_rounds.add(round_index)
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
                print("round", round_index[1].hex(), "win", state, flush=True)
        pad.advance(5)


if __name__ == "__main__":
    main()

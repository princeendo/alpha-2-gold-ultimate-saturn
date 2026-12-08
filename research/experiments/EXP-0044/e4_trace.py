"""Watch the rival counter (slot +0xE4) through rounds from a checkpoint.

usage: e4_trace.py RUN-DIR LABEL CHECKPOINT FRAMES FINISH [poke OFFSET HEX]...
       [rounds N] [save NAME] [endsave NAME] [nopc PC]... [through]
       [saveat N NAME] [watch A-B]... [delay N] [cpulife HEX] [refill]
       [liveshot]

CAM-011 (EXP-0044). Restores CHECKPOINT.mc0 in a launch.sh run, adds logged
write watchpoints on both human counters (0x0604F668 P1, 0x0604FA68 P2)
and logged PC breakpoints on the static writers and their callers, then
advances 1 frame at a time. FINISH sets how each live round ends; a comma
list (``super,lose,super``) gives one finish per round in order, the last
repeating:

  timeover  CPU life words and the round timer set to 1 (as EXP-0041
            demo_trace.py ``win``): the round ends on time.
  ko        CPU life words set to 1, timer left alone; P1 presses heavy
            punch (Z) every 12 frames and walks toward the CPU, so the
            first hit that lands is a KO.
  special   CPU life words set to 1, timer left alone; P1 repeats Bison's
            Psycho Shot: away 70 frames (charge), then toward + Z for
            4 frames, then 56 frames idle. A hit or chip damage KOs.
  super     CPU life words set to 1 and P1's super meter (+0xBF) to 0x90
            (level 3, MAX), timer left alone; P1 repeats Bison's Psycho
            Crusher super: away 70 frames, toward 6, away 6, toward + Z 4,
            then 81 frames idle. Cammy (ID 1E) uses down, down-toward,
            toward twice + HK (C), 3 frames per step, every 120 frames.
  lose      P1's life words set to 1, timer left alone, no input: the CPU
            wins by KO.
  none      No change and no input.

Logged PCs (no halt):

  0x0601FD48  caller of the increment   0x06028C10  increment function
  0x06028C50  +0xE4 += 1 store          0x060230FC  +0xE4 = rand & 3 store
  0x0602431C  rival check               SH-2 exception vectors (stop)
  0x06028AE8  arms G+0x64 (hit path A)  0x06028B86  arms G+0x64 (hit path B)
  0x06085C4C  KO finish-type block in the battle code loaded at fight1-active
              of the stock Bison run (RAM, not 0.BIN; prints R11 attacker,
              R12 attack record bytes +0x08, +0x15, +0x16 and attacker +0x49)
  0x060854C0  0x060A18B6 += 1 (same battle code; first 12 hits screenshot)

Every logged PC also prints G+0x64 (the timer the caller tests), G+0x6B
and G+0xA8 (the once-per-round gate of both arming functions).

At each 0x06028C10 hit it prints the slot (R4) fields the function reads:
+0x15F, +0x24D, +0xCD, +0xE4, +0xE5 and the slot's fighter ID +0xA2.
``rounds N`` stops after the Nth round result (default: run to FRAMES or
the first rival check). The run also stops at the first rival check, after
printing both counters, because that is the value the check reads.
``save NAME`` writes NAME.mc0 when the first round of the run goes live.
``through`` keeps going past rival checks (each prints both counters), so
one run can cover several matches. ``saveat N NAME`` writes NAME.mc0 and
stops as soon as P1 +0xE4 reaches N.
``cpulife HEX`` sets the CPU's life words to HEX instead of 1 for the KO
finishes. EXP-0044 uses 14 (20 of 144) so a blocked super's chip damage
cannot KO, only a clean one. ``refill`` sets the meter to 0x90 before every
super attempt, not only at the start of the round.
``delay N`` waits N frames into each round before the first super input.
``watch A-B`` adds a logged write watchpoint on bus range A..B (hex).
``endsave NAME`` writes NAME.mc0 at the stop point: the first rival check,
or the end of ``rounds N``.
``liveshot`` saves LABEL-live-IIJJ-rNN.png as each new round goes live
(II, JJ the two fighter IDs, NN the round byte at 0x0604F3C7).
``nopc PC`` drops a logged PC: on the agent build a logged PC breakpoint on
the storing instruction hides the data watch hit for that store (EXP-0044).
"""

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

P1, P2 = 0x0604F584, 0x0604F984
COUNTERS = {"0604F668": "P1+E4", "0604FA68": "P2+E4"}
# Logged write watchpoints: the aligned long around each counter. The
# gate-review follow-up showed this range live (it logs +0xE6 and the
# increment). Whether single-byte ranges log is unsettled (README).
WATCH = ("0604F664-0604F66B", "0604FA64-0604FA6B")
ACTIVE = (1, 2, 2, 1)
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
PCS = {
    "0601FD48": "inc-caller",
    "06028C10": "inc-func",
    "06028C50": "inc-store",
    "060230FC": "rand-store",
    "0602431C": "rival-check",
    "06028AE8": "timer-set-a",
    "06028B86": "timer-set-b",
    "06085C4C": "ko-type",
    "060854C0": "flag-inc",
}
G = 0x0604F384
X_OFFSET = (
    0x10  # Slot X position word (P1 560, P2 752 at the stock fight1-active checkpoint).
)


def slot_fields(agent, slot: int) -> str:
    raw = agent.bus_read(slot, 0x260)
    return (
        f"slot {slot:08X} id={raw[0xA2]:02X} 15F={raw[0x15F]:02X} "
        f"24D={raw[0x24D]:02X} CD={raw[0xCD]:02X} E4={raw[0xE4]:02X} "
        f"E5={raw[0xE5]:02X} E6={raw[0xE6]:02X}"
    )


def counters(agent) -> str:
    out = []
    for name, slot in (("P1", P1), ("P2", P2)):
        raw = agent.bus_read(slot, 0x260)
        out.append(
            f"{name} E4={raw[0xE4]:02X} E5={raw[0xE5]:02X} E6={raw[0xE6]:02X} "
            f"D3={raw[0xD3]:02X} 15F={raw[0x15F]:02X} 24D={raw[0x24D]:02X}"
        )
    g = agent.bus_read(G, 0x100)
    rival_bits = struct.unpack_from(">I", g, 0x50)[0]
    out.append(f"G+1C={g[0x1C]:02X} G+50={rival_bits:08X} G+8B={g[0x8B]:02X}")
    return " | ".join(out)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    label, checkpoint, budget = sys.argv[2], sys.argv[3], int(sys.argv[4])
    plan = sys.argv[5].split(",")
    for name in plan:
        if name not in ("timeover", "ko", "special", "super", "lose", "none"):
            raise SystemExit(f"unknown finish {name!r}")
    finish = plan[0]
    rest = sys.argv[6:]
    pokes = [
        (int(rest[i + 1], 16), bytes.fromhex(rest[i + 2]))
        for i, word in enumerate(rest)
        if word == "poke"
    ]
    rounds = next((int(rest[i + 1]) for i, w in enumerate(rest) if w == "rounds"), None)
    save = next((rest[i + 1] for i, w in enumerate(rest) if w == "save"), None)
    through = "through" in rest
    cpulife = next(
        (int(rest[i + 1], 16) for i, w in enumerate(rest) if w == "cpulife"), 1
    ).to_bytes(2, "big")
    refill = "refill" in rest
    delay = next((int(rest[i + 1]) for i, w in enumerate(rest) if w == "delay"), 0)
    saveat = next(
        ((int(rest[i + 1]), rest[i + 2]) for i, w in enumerate(rest) if w == "saveat"),
        None,
    )
    endsave = next((rest[i + 1] for i, w in enumerate(rest) if w == "endsave"), None)
    liveshot = "liveshot" in rest
    for i, w in enumerate(rest):
        if w == "nopc":  # Leave a PC out, e.g. so a data hit on it is not masked.
            PCS.pop(rest[i + 1].upper())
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
    extra = [rest[i + 1] for i, w in enumerate(rest) if w == "watch"]
    agent.command("bp write " + " ".join((*WATCH, *extra)))
    seen = 0
    start = fight.snapshot(agent)["frame"]
    print("start", fight.snapshot(agent), counters(agent), flush=True)
    done_rounds: set = set()
    results = 0
    last_main = None
    tick = 0
    pressed = False
    while True:
        state = fight.snapshot(agent)
        frame = state["frame"]
        if frame - start >= budget:
            print("budget", state, counters(agent), flush=True)
            return
        events = agent.events()
        for line in events[seen:]:
            f = dict(item.split("=", 1) for item in line.split() if "=" in item)
            pc = f.get("PC")
            if pc in EXCEPTIONS:
                agent.screenshot(run / f"{label}-exception.png")
                raise SystemExit(f"exception {line}")
            if pc in PCS:
                g = agent.bus_read(G, 0x100)
                note = f"G+64={g[0x64]:02X} G+6B={g[0x6B]:02X} G+A8={g[0xA8]:02X} "
                if pc in ("06028C10", "06028C50", "06028AE8", "06028B86"):
                    note += slot_fields(agent, int(f["R4"], 16))
                if pc == "06085C4C":
                    r11, r12 = int(f["R11"], 16), int(f["R12"], 16)
                    rec = agent.bus_read(r12, 0x18)
                    att = agent.bus_read(r11, 0x50)
                    flag = agent.bus_read(0x060A18B6, 1)[0]
                    note += (
                        f"R11={r11:08X} R12={r12:08X} R8={f.get('R8')} "
                        f"rec+08={rec[8]:02X} rec+15={rec[0x15]:02X} "
                        f"rec+16={rec[0x16]:02X} att+08={att[8]:02X} "
                        f"att+49={att[0x49]:02X} 18B6={flag:02X} G+4E={g[0x4E]:02X}"
                    )
                if pc == "060854C0":
                    shot = run / f"{label}-flag-{f.get('frame')}.png"
                    if (
                        not shot.exists()
                        and len(list(run.glob(f"{label}-flag-*"))) < 12
                    ):
                        agent.screenshot(shot)
                        note += f"shot {shot.name}"
                if pc == "060230FC":
                    note += f"R14={f.get('R14')} R4={f.get('R4')}"
                print(
                    "hit",
                    f.get("frame"),
                    pc,
                    PCS[pc],
                    "R4",
                    f.get("R4"),
                    "PR",
                    f.get("PR"),
                    note,
                    flush=True,
                )
                if pc == "0602431C":
                    print("rival-check", frame, counters(agent), flush=True)
                    if endsave and not through:
                        agent.run()
                        agent.savestate(run / f"{endsave}.mc0")
                        agent.pause()
                        print("saved", endsave, flush=True)
                    if not through:
                        print("end", state, flush=True)
                        return
            else:  # A data watchpoint hit: keep the record and name the counter.
                print("data", line[:240], flush=True)
                print("after", f.get("frame"), counters(agent), flush=True)
        seen = len(events)
        if saveat and agent.bus_read(P1 + 0xE4, 1)[0] >= saveat[0]:
            agent.run()
            agent.savestate(run / f"{saveat[1]}.mc0")
            agent.pause()
            print(
                "saveat",
                saveat[0],
                saveat[1],
                fight.snapshot(agent),
                counters(agent),
                flush=True,
            )
            return
        if state["main"] != last_main:
            print(
                "main",
                frame,
                state["main"],
                state["timer"],
                state["life"],
                counters(agent),
                flush=True,
            )
            if last_main == ACTIVE:
                results += 1
                if rounds is not None and results >= rounds:
                    # Let the result screen run so any round-end write lands.
                    for _ in range(600):
                        pad.advance(1)
                    for line in agent.events()[seen:]:
                        print("late", line[:240], flush=True)
                    if endsave:
                        agent.run()
                        agent.savestate(run / f"{endsave}.mc0")
                        agent.pause()
                        print("saved", endsave, flush=True)
                    print(
                        "rounds",
                        results,
                        fight.snapshot(agent),
                        counters(agent),
                        flush=True,
                    )
                    return
            last_main = state["main"]
        if state["main"] == ACTIVE:
            round_index = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if round_index not in done_rounds:
                done_rounds.add(round_index)
                finish = plan[min(len(done_rounds), len(plan)) - 1]
                tick = 0
                if save and len(done_rounds) == 1:
                    agent.run()
                    agent.savestate(run / f"{save}.mc0")
                    agent.pause()
                    print("saved", save, flush=True)
                if finish == "super":
                    agent.write("workramh", P1 - 0x06000000 + 0xBF, b"\x90")
                if finish in ("timeover", "ko", "special", "super"):
                    agent.write("workramh", 0x4F9E0, cpulife * 2)
                if finish == "timeover":
                    agent.write("workramh", 0x4F3CD, b"\x01")
                if finish == "lose":
                    agent.write("workramh", 0x4F5E0, bytes.fromhex("00010001"))
                print("round", round_index[1].hex(), finish, state, flush=True)
                if liveshot:
                    ids = "".join(f"{i:02X}" for i in state["ids"])
                    shot = run / f"{label}-live-{ids}-r{round_index[1].hex()}.png"
                    agent.screenshot(shot)
                    print("shot", frame, shot.name, flush=True)
            if finish == "ko":
                x1 = struct.unpack(">h", agent.bus_read(P1 + X_OFFSET, 2))[0]
                x2 = struct.unpack(">h", agent.bus_read(P2 + X_OFFSET, 2))[0]
                toward = "right" if x2 > x1 else "left"
                if tick % 12 == 0:
                    pad.keys("z", 1)
                    pressed = True
                elif pressed and tick % 12 == 3:
                    pad.keys("z", 0)
                    pressed = False
                away = "left" if toward == "right" else "right"
                pad.keys(away, 0)
                pad.keys(toward, 1 if tick % 12 >= 4 else 0)
                tick += 1
            if finish == "special":
                x1 = struct.unpack(">h", agent.bus_read(P1 + X_OFFSET, 2))[0]
                x2 = struct.unpack(">h", agent.bus_read(P2 + X_OFFSET, 2))[0]
                toward = "right" if x2 > x1 else "left"
                away = "left" if toward == "right" else "right"
                phase = tick % 130
                if phase == 0:
                    pad.keys("z+" + toward, 0)
                    pad.keys(away, 1)  # Charge back.
                elif phase == 70:
                    pad.keys(away, 0)
                    pad.keys(toward + "+z", 1)  # Forward + heavy punch.
                elif phase == 74:
                    pad.keys(toward + "+z", 0)
                tick += 1
            if finish == "super":
                x1 = struct.unpack(">h", agent.bus_read(P1 + X_OFFSET, 2))[0]
                x2 = struct.unpack(">h", agent.bus_read(P2 + X_OFFSET, 2))[0]
                toward = "right" if x2 > x1 else "left"
                away = "left" if toward == "right" else "right"
                if state["ids"][0] == 0x1E:  # Cammy: down, down-toward, toward x2 + HK.
                    period = 120
                    groups = ["down", "down+" + toward, toward] * 2
                    groups[-1] = toward + "+c"
                    steps = {3 * k: [(groups[k - 1], 0)] if k else [] for k in range(7)}
                    for k, group in enumerate(groups):
                        steps[3 * k].append((group, 1))
                    steps[18] = [(groups[-1], 0)]
                else:  # Bison: charge away, toward, away, toward + HP.
                    period = 170
                    steps = {
                        0: [(away, 1)],
                        70: [(away, 0)],
                        71: [(toward, 1)],
                        77: [(toward, 0)],
                        78: [(away, 1)],
                        84: [(away, 0)],
                        85: [(toward + "+z", 1)],
                        89: [(toward + "+z", 0)],
                    }
                phase = (tick - delay) % period if tick >= delay else -1
                if phase == 0:
                    pad.keys("z+c+down+left+right", 0)
                    if refill:
                        agent.write("workramh", P1 - 0x06000000 + 0xBF, b"\x90")
                for names, pressed_now in steps.get(phase, []):
                    pad.keys(names, pressed_now)
                tick += 1
        elif finish in ("ko", "special", "super") and tick:
            pad.keys("z+c+down+left+right", 0)
            pressed = False
            tick = 0
        pad.advance(1)


if __name__ == "__main__":
    main()

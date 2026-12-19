"""Trace classic Cammy's WINNER-screen palette and banks (CAM-027, EXP-0065).

usage: winner_probe.py RUN-DIR STATE [TARGET] [--p2] [--p2-cammy MARK]
                       [--cpu-winner] [--program OLD.BIN NEW.BIN]

From STATE.mc0 (a live Arcade round in a launch.sh run) it writes, once per round,
P1's life words full, P2's to 1 and the timer ``0x0604F3CD`` to 1, so P1 wins
on time. ``--p2`` makes P2 the
human instead (human mask ``0x0604F39F`` = 2; slot bytes ``+0x00B`` and
``+0x150`` set to P1 0, P2 1, without reading them first) and lets P2 win,
for a P2-side WINNER screen. The CPU
flags ``+0xC5`` (P1 1, P2 0) are swapped at the match result below: swapped
at the round start, they reset the game (scratch legs, logs not
kept). ``--cpu-winner`` keeps P2's
``+0xC5`` set, so the WINNER palette loader takes its CPU-winner
(VRAM-mode) entry (inferred from its stock hook copies with mark 1;
what the victory loader ``0x0600DF98`` loads on this leg is not
traced; in EXP-0056 (kept) and EXP-0026 (archived) runs a CPU winner's loads a
``CDMLUSxx.PAK`` pack). The
Arcade challenger flag ``0x0604F425`` selects that branch too, but set at
the match result it skipped the WINNER screen, and set at the round start
it reset the game (hand-poked scratch runs, logs not kept).
``--p2-cammy MARK`` also sets P2's fighter ID ``+0xA2`` to Cammy (``1E``),
variant ``+0xCC`` to 0 and classic mark ``+0x11F`` to MARK through agent
``onhit`` writes at 0x0602044C, just before the match-result code copies the
winner's ID (``mov.b @(r0,r11),r3`` at 0x0602044E, r0 = 0xA2) for the WINNER pack.
A swap
at the round end ``1.2.2.2`` reset the game after a time-over
round (``EXP-0065-swap/s1.log``, archived; the cause offered, that the fighter
code still runs there, is inferred from an unkept read-breakpoint trace), and
one at ``1.2.3.1`` came after the pack was chosen. ``--program`` checks that
work RAM holds OLD.BIN's bytes wherever
NEW.BIN differs (both ``0.BIN``, loaded at 0x06008000) and writes NEW.BIN's
there, so a state saved on one image runs the other image's program. It logs
each main-state change and
every call of the bank copy 0x0601B500 (R4 source, R5 group, R6 bank, PR) until the
main state reaches TARGET (default 1.2.3.5, WINNER). It saves ``prewin.mc0`` at
1.2.3.1; 30 frames after TARGET it saves ``winner.mc0`` and a screenshot,
and prints the VDP1 banks in use with their sprite counts. Without ``--p2``
a WINNER target must follow a match result that P1 Cammy (``1E``) won.
"""

import argparse
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0025"))
import fight  # noqa: E402
import render_vdp1  # noqa: E402
from changes import runs  # noqa: E402

P1, P2 = 0x4F584, 0x4F984
PROGRAM = 0x06008000  # 0.BIN load address.
RESULT = 0x0602044C  # Match result, before the winner's ID is copied.
HUMAN = 0x4F39F  # Bit 0: P1 human, bit 1: P2 (3 in Versus).


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("state")
    parser.add_argument("target", nargs="?", default="1.2.3.5")
    parser.add_argument("--p2", action="store_true", help="P2 human, P2 wins")
    parser.add_argument("--p2-cammy", type=int, choices=(0, 1), help="classic mark")
    parser.add_argument(
        "--cpu-winner", action="store_true", help="keep P2's CPU flag: VRAM entry"
    )
    parser.add_argument("--program", nargs=2, type=Path, metavar=("OLD", "NEW"))
    args = parser.parse_args()
    if args.p2_cammy is not None and not args.p2:
        parser.error("--p2-cammy needs --p2")
    if args.cpu_winner and not args.p2:
        parser.error("--cpu-winner needs --p2")
    run, state = args.run.resolve(), args.state
    target = tuple(int(x) for x in args.target.split("."))
    full, low = bytes.fromhex("00900090"), bytes.fromhex("00010001")
    life = (low, full) if args.p2 else (full, low)
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (state + '.mc0')}", "pause")
    if args.program:
        old, new = (path.read_bytes() for path in args.program)
        for lo, hi in runs(old, new):
            at = PROGRAM - 0x06000000 + lo
            if agent.read("workramh", at, hi - lo) != old[lo:hi]:
                raise SystemExit(f"RAM at {at + 0x06000000:08X} is not OLD's program")
            agent.write("workramh", at, new[lo:hi])
            print(f"program {at + 0x06000000:08X} {hi - lo} bytes", flush=True)
    if args.p2:
        agent.write("workramh", HUMAN, b"\x02")
        for offset in (0x00B, 0x150):
            agent.write("workramh", P1 + offset, b"\x00")
            agent.write("workramh", P2 + offset, b"\x01")
    cammy = args.p2_cammy is not None
    agent.clear_events()
    agent.command("bpmode log", f"bp pc 0601B500-0601B500 {RESULT:08X}-{RESULT:08X}")
    # P1 is the CPU. Swapped mid-round, these flags reset the game (logs not kept).
    if args.p2 and not args.cpu_winner:
        agent.onhit_write(RESULT, 0x06000000 + P1 + 0xC5, b"\x01")
        agent.onhit_write(RESULT, 0x06000000 + P2 + 0xC5, b"\x00")
    if cammy:
        for offset, value in ((0xA2, 0x1E), (0xCC, 0), (0x11F, args.p2_cammy)):
            agent.onhit_write(RESULT, 0x06000000 + P2 + offset, bytes([value]))
    saved, last, results = False, None, 0
    for _ in range(4000):
        snap = fight.snapshot(agent)
        entered = snap["main"] != last
        last = snap["main"]
        if entered:
            print("state", snap, flush=True)
        if entered and snap["main"] == (1, 2, 2, 1):  # Once per round.
            agent.write("workramh", 0x4F5E0, life[0])
            agent.write("workramh", 0x4F9E0, life[1])
            agent.write("workramh", 0x4F3CD, b"\x01")
        if snap["main"] == (1, 2, 3, 1) and not saved:
            agent.run()
            (run / "prewin.mc0").unlink(missing_ok=True)
            agent.savestate(run / "prewin.mc0")
            agent.pause()
            saved = True
            print("saved prewin", snap, flush=True)
        events = agent.events()
        agent.clear_events()  # Keep each read short: the log grows every frame.
        for line in events:
            f = dict(item.split("=", 1) for item in line.split() if "=" in item)
            if f.get("PC") == f"{RESULT:08X}":
                results += 1
                print("result", f["frame"], flush=True)
            if f.get("PC") == "0601B500":
                print(
                    "bank",
                    f["frame"],
                    "R4",
                    f["R4"],
                    "R5",
                    f["R5"],
                    "R6",
                    f["R6"],
                    "PR",
                    f["PR"],
                    flush=True,
                )
        if snap["main"] == target:
            break
        pad.advance(3)
    else:
        raise SystemExit(f"never reached {args.target}")

    # Prove the onhit writes landed: read the fields back at the target.
    def field(slot: int, offset: int) -> int:
        return agent.read("workramh", slot + offset, 1)[0]

    if args.p2:
        if not results:
            raise SystemExit("the match-result breakpoint never fired")
        flags = (field(P1, 0xC5), field(P2, 0xC5))
        if (flags[1] != 1) if args.cpu_winner else (flags != (1, 0)):
            raise SystemExit(f"unexpected CPU flags P1/P2 +0xC5 {flags}")
        print("CPU flags", flags, flush=True)
        lives = fight.snapshot(agent)["life"]
        p1, p2 = (v - 0x10000 if v & 0x8000 else v for v in lives)
        if p2 <= p1:  # The P1 life poke makes P2 win by KO or on time.
            raise SystemExit(f"P2 did not win: lives {p1} {p2}")
        print("P2 won, lives", p1, p2, flush=True)
    elif target == (1, 2, 3, 5):  # A P1 WINNER: P1 Cammy beat the CPU.
        snap = fight.snapshot(agent)
        p1, p2 = (v - 0x10000 if v & 0x8000 else v for v in snap["life"])
        if not results or p1 <= p2 or snap["ids"][0] != 0x1E:
            raise SystemExit(f"not a P1 Cammy win: results {results} {snap}")
        print("P1 Cammy won, lives", p1, p2, flush=True)
    if cammy:
        got = (field(P2, 0xA2), field(P2, 0xCC), field(P2, 0x11F))
        if got != (0x1E, 0, args.p2_cammy):
            raise SystemExit(f"P2 ID, variant, mark {got}")
        print("P2 set to Cammy, mark", args.p2_cammy, flush=True)
    pad.advance(30)
    agent.command("bp pc")
    agent.run()
    (run / "winner.mc0").unlink(missing_ok=True)
    agent.savestate(run / "winner.mc0")
    agent.pause()
    (run / "winner.png").unlink(missing_ok=True)
    agent.screenshot(run / "winner.png")
    vram = agent.read("vdp1vram", 0, 0x80000)
    banks = Counter((c[4] & 0x7F0) >> 4 for c in render_vdp1.commands(vram))
    print("state", fight.snapshot(agent), flush=True)
    print(
        "banks", " ".join(f"{b:02X}:{n}" for b, n in sorted(banks.items())), flush=True
    )


if __name__ == "__main__":
    main()

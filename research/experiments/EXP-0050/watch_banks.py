"""Which colour banks get used during an arcade run? (CAM-017, EXP-0050)

usage: watch_banks.py RUN-DIR CHECKPOINT FRAMES [BANK ...] [w:A-B ...]

Restores CHECKPOINT.mc0 and fills each BANK (hex) in the CRAM shadow with
its own magenta shade (``tag``). It logs every CPU write to those shadow
bytes and writes the shade back after one, so later use stays visible.
It advances 5 frames at a time for FRAMES frames, winning each round on
time as EXP-0041 ``demo_trace.py win`` does. Every 30 frames it takes a
screenshot and prints any bank whose shade is on screen (``seen``). At
each new fighter pair it also prints the banks whose shade is not in
colour RAM (``lost``), from a saved state. A ``w:A-B`` argument (hex bus
addresses) adds a logged write watch on that range with no fill (EXP-0051).
"""

import sys
from collections import Counter
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0041"))
import fight  # noqa: E402
from text_extent import read_png  # noqa: E402

bp = import_module("research.experiments.EXP-0050.bank_probe")

ACTIVE = (1, 2, 2, 1)  # main state of a live round (EXP-0041)


def tag(i: int) -> int:
    """Bank i's shade: B 31, R 31 or 30, G i mod 32 (rare in game art)."""
    return 0x8000 | 31 << 10 | (i % 32) << 5 | (31 - i // 32)


def level(word: int) -> bytes:
    return bytes((word >> s & 31) << 3 for s in (0, 5, 10))


def seen_banks(rows: list[bytes], bpp: int, banks: list[int]) -> dict[int, int]:
    want = {level(tag(i)): b for i, b in enumerate(banks)}
    hits = Counter(
        want[px]
        for r in rows
        for i in range(0, len(r), bpp)
        if (px := r[i : i + 3]) in want
    )
    return dict(hits)


def main() -> None:
    cram = import_module("research.experiments.EXP-0047.palette_live").cram
    run, checkpoint, budget = Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3])
    banks = [int(b, 16) for b in sys.argv[4:] if not b.startswith("w:")]
    extra = [b[2:] for b in sys.argv[4:] if b.startswith("w:")]
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")

    def fill() -> None:
        for i, b in enumerate(banks):
            agent.write("workramh", bp.shadow_offset(b), tag(i).to_bytes(2, "big") * 16)

    fill()
    agent.clear_events()
    lows = [0x06000000 + bp.shadow_offset(b) for b in banks]
    ranges = " ".join([f"{a:08X}-{a + 31:08X}" for a in lows] + extra)
    agent.command("bpmode log", f"bp write {ranges}")
    start = fight.snapshot(agent)["frame"]
    seen, last_ids, rounds, step = 0, None, set(), 0
    shot = run / "wb.png"
    while True:
        state = fight.snapshot(agent)
        frame = state["frame"]
        events = agent.events()
        for line in events[seen:]:
            print("write", line, flush=True)
        if len(events) > seen:
            fill()
        seen = len(events)
        ids = f"{state['ids'][0]:02X},{state['ids'][1]:02X}"
        if step % 6 == 0:
            shot.unlink(missing_ok=True)
            agent.screenshot(shot)
            _, _, bpp, rows = read_png(shot)
            hits = seen_banks(rows, bpp, banks)
            if hits:
                keep = run / f"wb-{frame}.png"
                shot.rename(keep)
                print(
                    f"seen frame {frame} main {state['main']} ids {ids} "
                    + " ".join(f"{b:03X}:{n}" for b, n in sorted(hits.items()))
                    + f" {keep.name}",
                    flush=True,
                )
        if state["ids"] != last_ids:
            saved = run / "wb-check.mc0"
            agent.run()
            agent.savestate(saved)
            agent.pause()
            data = cram(saved)
            lost = [
                f"{b:03X}"
                for i, b in enumerate(banks)
                if data[2 * b : 2 * b + 32] != tag(i).to_bytes(2, "big") * 16
            ]
            print(
                f"pair frame {frame} ids {ids} lost {' '.join(lost) or '-'}", flush=True
            )
            last_ids = state["ids"]
        if frame - start >= budget:
            print("budget", frame, flush=True)
            return
        if state["main"] == ACTIVE:
            key = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if key not in rounds:  # CPU life 1, timer 1: P1 wins on time
                rounds.add(key)
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
        pad.advance(5)
        step += 1


if __name__ == "__main__":
    main()

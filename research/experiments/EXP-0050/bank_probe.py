"""Which CRAM banks change nothing on screen? (CAM-017, EXP-0050)

usage: bank_probe.py RUN-DIR STATE FRAMES [BANK ...]

Loads STATE (in RUN-DIR) paused and runs FRAMES frames twice unpoked (the
two screenshots must match: the run is repeatable). Then, for each BANK (hex
colour number, default every bank 000-7F0), it reloads STATE and, before
each of the FRAMES frames, writes MAGENTA into the bank's 16 words of the
CRAM shadow (``0x06053C0C``, laid out like colour RAM; the game uploads it).
It prints the number of screen pixels that differ from the unpoked run and
whether the bank held MAGENTA in the colour RAM of a state saved at the end
(``uploaded``). A free candidate has ``changed 0 uploaded True``.
"""

import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0041"))
import pads  # noqa: E402
from text_extent import read_png  # noqa: E402

SHADOW = 0x06053C0C
MAGENTA = 0xFC1F  # R 31, G 0, B 31


def shadow_offset(bank: int) -> int:
    """Work-RAM-H offset of colour ``bank`` in the CRAM shadow."""
    return SHADOW - 0x06000000 + 2 * bank


def changed_pixels(a: list[bytes], b: list[bytes], bpp: int) -> int:
    return sum(
        ra[i : i + 3] != rb[i : i + 3]
        for ra, rb in zip(a, b, strict=True)
        for i in range(0, len(ra), bpp)
    )


def bank_in_cram(data: bytes, bank: int) -> bool:
    return data[2 * bank : 2 * bank + 32] == MAGENTA.to_bytes(2, "big") * 16


def main() -> None:
    cram = import_module("research.experiments.EXP-0047.palette_live").cram
    run, state, frames = Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3])
    banks = [int(b, 16) for b in sys.argv[4:]] or list(range(0, 0x800, 0x10))
    pad = pads.Pad(run)
    agent = pad.agent

    def play(bank: int | None, tag: str) -> list[bytes]:
        agent.run()
        agent.command(f"loadstate {run / state}", "pause")
        for _ in range(frames):
            if bank is not None:
                agent.write(
                    "workramh", shadow_offset(bank), MAGENTA.to_bytes(2, "big") * 16
                )
            pad.advance(1)
        shot = run / f"probe-{tag}.png"
        shot.unlink(missing_ok=True)  # mednafen refuses to overwrite
        agent.screenshot(shot)
        return read_png(shot)

    base = play(None, "base")
    again = play(None, "base2")
    w, h, bpp, rows = base
    print(
        f"state {state} frames {frames} size {w}x{h} repeatable "
        f"{changed_pixels(rows, again[3], bpp) == 0}",
        flush=True,
    )
    for bank in banks:
        shot = play(bank, f"{bank:03X}")
        saved = run / "probe-end.mc0"
        agent.run()
        agent.savestate(saved)
        agent.pause()
        held = bank_in_cram(cram(saved), bank)
        print(
            f"bank {bank:03X} changed {changed_pixels(rows, shot[3], bpp)} "
            f"uploaded {held}",
            flush=True,
        )
        (run / f"probe-{bank:03X}.png").unlink()


if __name__ == "__main__":
    main()

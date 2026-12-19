"""Is a CRAM bank free on a screen? Paint it and compare (CAM-027, EXP-0065).

usage: bank_paint.py RUN-DIR STATE BANK [BANK...]

For each saved STATE.mc0 in a launch.sh run: load (which advances 1 frame),
advance SETTLE (20) more frames and take a base screenshot (after a
warm-up load: the first load of a state in a process can differ on screen
from later ones); load again, paint BANK
pure magenta in both CRAM shadows (``0x06053C0C``, ``0x06054C0C``; upload flag
``0x06053C07``, as EXP-0056 ``bank_usage.py``), advance SETTLE frames and
compare: a bank is ``free`` unless some pixel differs from the base and
is pure magenta (a reload can differ by itself in a small box, so other
changes do not count, anywhere: a user drawn blended, shaded or colour-offset
is not seen), else ``changed`` with the box of those pixels; and
``repainted`` instead if either shadow no longer holds the paint at the shot.
STATE may be ``NAME@S`` to first advance from NAME.mc0 until the main
state words equal S (dot-separated; polled every 3 frames), then advance 20
more frames and save NAME-S.mc0.
"""

import sys
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0025"))
import fight  # noqa: E402

SHADOWS, UPLOAD = (0x53C0C, 0x54C0C), 0x53C07
SETTLE = 20  # A reload flickers (a red map marker at 3; unkept scratch run).
PAINT = 0xFC1F  # Pure magenta: on none of the base screens.


def paint_change(base: Image.Image, painted: Image.Image) -> Image.Image:
    """Pixels that differ from base and are the paint colour (pure magenta)."""
    moved = (
        ImageChops.difference(base, painted).convert("L").point(lambda v: 255 * (v > 0))
    )
    r, g, b = painted.split()
    paint = ImageChops.multiply(
        ImageChops.darker(r, b).point(lambda v: 255 * (v >= 0xF0)),
        g.point(lambda v: 255 * (v <= 8)),
    )
    return ImageChops.multiply(moved, paint)


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    run, state = Path(sys.argv[1]).resolve(), sys.argv[2]
    banks = [int(text, 16) for text in sys.argv[3:]]
    if not all(0 <= bank < 0x80 for bank in banks):
        raise SystemExit(f"banks must be 00-7F: {sys.argv[3:]}")
    pad = fight.Pad(run)
    agent = pad.agent

    def load(name: str) -> None:
        agent.run()
        agent.command(f"loadstate {run / (name + '.mc0')}", "pause")
        pad.advance(1)

    def shot() -> Image.Image:
        path = run / "paint-tmp.png"
        path.unlink(missing_ok=True)
        agent.screenshot(path)
        image = Image.open(path).convert("RGB")
        path.unlink()
        return image

    if "@" in state:
        name, target = state.split("@")
        want = tuple(int(x) for x in target.split("."))
        load(name)
        for _ in range(3000):
            if fight.snapshot(agent)["main"] == want:
                break
            pad.advance(3)
        else:
            raise SystemExit(f"never reached {target}")
        pad.advance(20)
        state = f"{name}-{target}"
        agent.run()
        (run / f"{state}.mc0").unlink(missing_ok=True)
        agent.savestate(run / f"{state}.mc0")
        agent.pause()
    for _ in range(2):  # The first load of a state can differ from later ones.
        load(state)
        pad.advance(SETTLE)
    base = shot()
    base.save(run / f"{state}-base.png")
    for bank in banks:
        load(state)
        for offset in SHADOWS:
            agent.write("workramh", offset + bank * 32, PAINT.to_bytes(2, "big") * 16)
        agent.write("workramh", UPLOAD, b"\x01")
        pad.advance(SETTLE)
        box = paint_change(base, shot()).getbbox()
        # A bank the game recopies loses the paint before the shot: not free.
        kept = all(
            agent.read("workramh", offset + bank * 32, 32)
            == PAINT.to_bytes(2, "big") * 16
            for offset in SHADOWS
        )
        result = "free" if box is None else f"changed {box}"
        print(state, f"{bank:02X}", result if kept else "repainted", flush=True)


if __name__ == "__main__":
    main()

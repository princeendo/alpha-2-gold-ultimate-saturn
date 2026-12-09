"""Dump Cammy's VDP1 sprite parts per pose on the built image (CAM-016, EXP-0049).

usage: parts_leg.py RUN-DIR LABEL [alpha]

RUN-DIR is an EXP-0028 ``launch.sh`` run of the CAM-015 default image
(``build/EXP-0048/image``). Cold boot, Training, P1 classic Cammy (three
Start presses on the Bison cell; ``alpha``: two, Alpha Cammy), live round.
For each pose it holds the inputs, pauses, and saves ``LABEL-POSE.vdp1``
(agent ``vdp1vram`` read, 512 KiB), ``.png`` and ``.mc0``, and prints the
census of colour bank 0x700 (P1's body). No byte of the image or RAM code is
poked (EXP-0048 ``Built`` session, load checks only).
"""

import hashlib
import sys
from importlib import import_module
from pathlib import Path

legs = import_module("research.experiments.EXP-0048.built_legs")
cp = legs.cp
fp = import_module("research.experiments.EXP-0049.frame_parts")
draws = import_module("research.experiments.EXP-0040.trace_scene").draws

VDP1_SIZE = 0x80000
BANK = 0x700
# Pose: (keys held, frames held before the dump). "toward" and "away" resolve
# from the fighters' positions, as classic_poke.moves does.
POSES = (
    ("idle", "", 0),
    ("crouch", "down", 12),
    ("jump", "up", 14),
    ("stand-x", "x", 5),
    ("stand-c", "c", 8),
    ("crouch-c", "down+c", 8),
    ("block", "away", 20),
    ("spiral", "spiral", 12),
    ("spike", "spike", 10),
)


def body_parts(vram: bytes) -> tuple[list, list[int], list[int]]:
    """Cammy's body tiles (bank 0x700, priority word 0x3000, 4bpp bank), their
    flips and their indices in draws() order."""
    picked = [
        (n, part, ctrl >> 4 & 3)
        for n, (part, (_a, ctrl)) in enumerate(
            zip(draws(vram), fp.walk(vram), strict=True)
        )
        if fp.mode(part) == 0 and part[2] & 0xF7F0 == 0x3700
    ]
    return [p for _, p, _ in picked], [f for *_, f in picked], [n for n, *_ in picked]


def beret(vram: bytes) -> str:
    parts, flips, index = body_parts(vram)
    owners = fp.body_map(vram, parts, BANK, flips)
    comps = sorted(fp.components(set(owners)), key=lambda c: min(y for _, y in c))
    if not comps:
        return "no body pixels"
    top = comps[0]
    tiles = sorted(index[t] for t in fp.tiles_of(owners, top))
    mixed = sorted(index[t] for t in fp.mixed_tiles(owners, top))
    sizes = [len(c) for c in comps]
    return (
        f"components {sizes} top {len(top)} px rows "
        f"{min(y for _, y in top)}-{max(y for _, y in top)} tiles {tiles} mixed {mixed}"
    )


def dump(s, label: str, pose: str) -> list:
    path = s.run / f"{label}-{pose}.vdp1"
    s.snap(pose)
    state = s.save(pose)  # save() runs a frame; read VRAM after it, paused
    vram = s.agent.read("vdp1vram", 0, VDP1_SIZE)
    path.write_bytes(vram)
    parts = draws(vram)
    rows = fp.census(vram, parts, BANK)
    s.out(
        f"pose {pose} frame {s.frame} parts {len(parts)} bank700 {len(rows)} "
        f"vdp1 {hashlib.sha256(vram).hexdigest()} state {state.name}"
    )
    s.out(f"beret {pose}: {beret(vram)}")
    for r in rows:
        part = parts[r["index"]]
        s.out(
            f"  part {r['index']} src {r['src']:05X} size {r['size'][0]}x"
            f"{r['size'][1]} mode {r['mode']} pmod {part[1]:04X} colr {r['colr']:04X}"
            f" xy {part[6][:2]} body {r['body']} rows {r['rows']}"
        )
    return rows


def main() -> None:
    run, label = Path(sys.argv[1]).resolve(), sys.argv[2]
    alpha = len(sys.argv) > 3 and sys.argv[3] == "alpha"
    s = legs.Built(run, label, control=False)
    s.arm()
    cp.boot(s)
    cp.training_entry(s, "P")
    s.begin("P-pick")
    s.advance(60)
    s.cell(0x0A)
    s.presses(2 if alpha else 3)
    s.begin("P-fight", classic=None if alpha else 1)
    s.check("live round", s.confirm_training())
    s.live("P-live", None if alpha else 1)
    s.advance(60)
    for pose, keys, held in POSES:
        x1, x2 = s.x_of(cp.P1), s.x_of(cp.P2)
        away = "left" if x2 > x1 else "right"
        keys = keys.replace("away", away)
        if keys in cp.MOVES:
            toward = "right" if away == "left" else "left"
            for item in cp.MOVES[keys].split(","):
                k, _, n = item.partition(":")
                k = "+".join(
                    {"toward": toward, "away": away}.get(x, x) for x in k.split("+")
                )
                s.press(k, int(n))
            s.advance(held)
            dump(s, label, pose)
        else:
            if keys:
                s.keys(keys, 1)
                s.advance(held)
            dump(s, label, pose)
            if keys:
                s.keys(keys, 0)
        s.advance(60)
    s.end_phase()
    s.out(f"done frame {s.frame} failures {len(s.failures)}: {'; '.join(s.failures)}")


if __name__ == "__main__":
    main()

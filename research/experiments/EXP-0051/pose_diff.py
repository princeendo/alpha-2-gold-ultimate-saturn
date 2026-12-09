"""Compare per-pose screenshots of two builds (CAM-017 Task 6 Step 1).

usage: pose_diff.py OLD-DIR OLD-LABEL NEW-DIR NEW-LABEL OUT-PNG

Both directories hold EXP-0049 ``parts_leg.py`` runs (``LABEL-POSE.png``).
Prints, per pose, the changed pixels and their bounding box, and writes
OUT-PNG: each pose's old and new screenshots side by side, 2x.
"""

import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0041"))
from text_extent import read_png  # noqa: E402

po = import_module("research.experiments.EXP-0051.poke_overlay")
mcs = import_module("research.experiments.EXP-0047.palette_live").mcs
pl = import_module("research.experiments.EXP-0049.parts_leg")
POSES = [p for p, _k, _h in pl.POSES]


def main() -> None:
    old, old_label, new, new_label, out = sys.argv[1:6]
    rows = []
    for pose in POSES:
        a = read_png(Path(old) / f"{old_label}-{pose}.png")
        b = read_png(Path(new) / f"{new_label}-{pose}.png")
        n, box = po.diff_box(a[3], b[3], a[2])
        print(f"{pose} changed {n} box {box}")
        for ra, rb in zip(a[3], b[3], strict=True):
            line = b"".join(
                (r[x : x + 3]) * 2 for r in (ra, rb) for x in range(0, len(r), a[2])
            )
            rows += [line, line]
    Path(out).write_bytes(mcs.encode_png(len(rows[0]) // 3, len(rows), b"".join(rows)))


if __name__ == "__main__":
    main()

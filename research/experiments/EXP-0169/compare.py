"""usage: compare.py RECIPE ALTERED...   (see altered.py)"""

import sys
from itertools import groupby
from pathlib import Path

from tools.linn_addon import recipe


def owned(steps: list[recipe.Step]) -> dict[int, int]:
    """Place in our bytes -> place in the pack"""
    out, at = {}, 0
    for source, offset, size in steps:
        if source == "ours":
            out |= {offset + i: at + i for i in range(size)}
        at += size
    return out


real = recipe.load(Path(sys.argv[1]).read_bytes())
for path in sys.argv[2:]:
    other = recipe.load(Path(path).read_bytes())
    print(path, "same steps" if other.steps == real.steps else "OTHER STEPS")
    for name, steps in real.steps.items():
        mine, theirs = owned(steps), owned(other.steps[name])
        back = {at: offset for offset, at in theirs.items()}
        bad = [
            at
            for offset, at in mine.items()
            if at in back and real.ours[offset] != other.ours[back[at]]
        ]
        runs = [
            [at for _, at in run]
            for _, run in groupby(enumerate(bad), lambda p: p[1] - p[0])
        ]
        print(" ", name, len(mine), "of ours,", len(bad), "changed, at:")
        print("   ", " ".join(f"{r[0]:X}+{len(r)}" for r in runs[:12]), len(runs))

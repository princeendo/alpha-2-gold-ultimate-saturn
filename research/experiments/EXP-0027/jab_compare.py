"""Compare the jab attack poses of two EXP-0019-style recordings.

usage: jab_compare.py CONTROL.mov TEST.mov

For each of the three jabs, take the poses that jab_measure.py brackets
(non-idle, with the idle set from 2.5-7.5 s) and compare their order and
normalized masks (SHA-256 of the cropped skin mask, as in measure_jab.py).
"""

import sys
from importlib import import_module
from pathlib import Path

jab = import_module("research.experiments.EXP-0019.measure_jab")


def attacks(movie: Path) -> list[tuple[bytes, ...]]:
    poses, _, _ = jab.read_frames(movie, 205)
    idle = set(poses[round(2.5 * jab.REFRESH) : round(7.5 * jab.REFRESH)])
    found = []
    for seconds in jab.JABS:
        expected = round(seconds * jab.REFRESH)
        runs = jab.count_runs(poses[expected - 42 : expected + 42])
        found.append(tuple(pose for _, _, pose in runs if pose not in idle))
    return found


def main() -> None:
    control, test = (attacks(Path(name)) for name in sys.argv[1:3])
    for number, (a, b) in enumerate(zip(control, test, strict=True), 1):
        verdict = "same" if a == b else "DIFFERENT"
        print(f"jab {number}: {len(a)} and {len(b)} poses, {verdict}")
    if control != test:
        raise SystemExit("jab poses differ from the control")


if __name__ == "__main__":
    main()

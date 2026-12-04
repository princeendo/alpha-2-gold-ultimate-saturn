"""EXP-0019 measure_jab.py with a wider standing-idle window.

usage: jab_measure.py MOVIE [--idle START END]

measure_jab.py collects the idle poses from 3.6-4.95 s, 81 refreshes.
Zangief's stock idle runs A B A C D C A E F G H G over about 80
refreshes, so a checkpoint with a different idle phase can leave one pose
outside that window (EXP-0027, 1 MiB). P1 stands idle from the state load
until the first jab near 8.1 s, so this version takes the idle poses from
2.5-7.5 s by default. Frame reading, jab bracketing, holds, timer steps,
and the Rose block count are the EXP-0019 code.
"""

import argparse
from importlib import import_module
from pathlib import Path

jab = import_module("research.experiments.EXP-0019.measure_jab")


def measure(movie: Path, idle_window: tuple[float, float], pose_width: int) -> None:
    poses, timers, blocks = jab.read_frames(movie, pose_width)
    lo, hi = (round(seconds * jab.REFRESH) for seconds in idle_window)
    idle = set(poses[lo:hi])
    print(f"{movie.parent.name}: {len(poses)} refreshes, {len(idle)} idle poses")
    if len(idle) != 8:
        raise ValueError("expected a complete uncontaminated standing idle cycle")
    for number, seconds in enumerate(jab.JABS, 1):
        expected = round(seconds * jab.REFRESH)
        begin, end = expected - 42, expected + 42
        runs = list(jab.count_runs(poses[begin:end]))
        attack = [(at, length, pose) for at, length, pose in runs if pose not in idle]
        if (
            not attack
            or attack[0][0] == 0
            or attack[-1][0] + attack[-1][1] == end - begin
        ):
            raise ValueError(f"could not bracket jab {number} by standing idle")
        offsets = [at for at, _, _ in attack]
        holds = [length for _, length, _ in attack]
        if any(
            a + n != b for a, n, b in zip(offsets, holds, offsets[1:], strict=False)
        ):
            raise ValueError(f"jab {number} contains an intervening idle pose")
        print(
            f"  jab {number}: {len({pose for _, _, pose in attack})} poses, "
            f"{sum(holds)} refreshes at frame {begin + offsets[0]}, holds {holds}"
        )
    steps = list(
        jab.count_runs(timers[round(2.35 * jab.REFRESH) : round(13.10 * jab.REFRESH)])
    )
    full_steps = [length for _, length, _ in steps[1:-1] if length >= 45]
    print(f"  full timer steps: {full_steps}")
    print(f"  block detection: {sum(blocks)} frames")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("movie", type=Path)
    parser.add_argument("--idle", type=float, nargs=2, default=(2.5, 7.5))
    parser.add_argument("--pose-width", type=int, default=205)
    args = parser.parse_args()
    measure(args.movie, tuple(args.idle), args.pose_width)


if __name__ == "__main__":
    main()

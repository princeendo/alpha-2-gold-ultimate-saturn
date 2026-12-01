"""Extend the stock Versus roster replay through a mixed battle and exit."""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roster_keys", type=Path)
    parser.add_argument("rose_side", type=int, choices=(1, 2))
    parser.add_argument("--stop-in-fight", action="store_true")
    args = parser.parse_args()
    events = [
        tuple(map(int, line.split()))
        for line in args.roster_keys.read_text().splitlines()
    ]
    back, down, forward, punch, lariat = {
        1: (4, 22, 7, 24, 15),
        2: (79, 81, 80, 19, 95),
    }[args.rose_side]
    taps = [(24900, 4, 630), (24900, 79, 630)]
    for start in (26300, 30000):
        taps.extend(
            [
                (start, back, 100),
                (start + 50, down, 150),
                (start + 150, forward, 145),
                (start + 220, punch, 85),
                (start + 310, lariat, 120),
                (start + 600, 66, 80),
            ]
        )
    if not args.stop_in_fight:
        taps.extend(
            [
                (33100, 40, 125),
                (33500, 90, 110),
                (33900, 22, 110),
                (34250, 22, 110),
                (34600, 66, 90),
                (35000, 13, 125),
                (36200, 66, 90),
                (39600, 66, 90),
                (46700, 66, 90),
                (51500, 66, 90),
            ]
        )
    for start, key, duration in taps:
        events.extend(((start, key, 1), (start + duration, key, 0)))
    for elapsed, key, pressed in sorted(events):
        print(elapsed, key, pressed)


if __name__ == "__main__":
    main()

"""Continue a title-return replay into a second Versus matchup."""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    args = parser.parse_args()
    first = [
        tuple(map(int, row.split())) for row in args.first.read_text().splitlines()
    ]
    second = [
        tuple(map(int, row.split())) for row in args.second.read_text().splitlines()
    ]
    title_inputs = (
        (52500, 40, 120),
        (53900, 22, 120),
        (54600, 13, 120),
        (55900, 43, 120),
        (61900, 43, 120),
        (63800, 66, 120),
    )
    title = [
        event
        for start, key, duration in title_inputs
        for event in ((start, key, 1), (start + duration, key, 0))
    ]
    # Drop the second replay's F7. Its roster inputs follow the live return.
    combined = (
        first
        + title
        + [(time + 62000, key, pressed) for time, key, pressed in second if key != 64]
    )
    for time, key, pressed in sorted(combined):
        print(time, key, pressed)


if __name__ == "__main__":
    main()

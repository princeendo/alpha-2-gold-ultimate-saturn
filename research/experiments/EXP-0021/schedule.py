"""Generate the timed Gen Music menu and match replays."""

import argparse


def actions(mode: str, time_limit: int):
    # Start the title slot, enter Options, and let the overlay finish loading.
    yield from (
        (1500, 64, 120),
        (2500, 40, 120),
        (3800, 26, 120),
        (4200, 26, 120),
        (5300, 13, 120),
        (9400, 66, 120),
    )
    final_direction = 4 if mode == "saturn" else 7
    if time_limit == 99:
        yield from (
            (10100, 26, 120),
            (10800, 26, 120),
            (11400, 66, 120),
            (12200, 7, 120),
            (12800, 66, 120),
            (13600, 4, 120),
            (14200, 66, 120),
            (15000, final_direction, 120),
            (15600, 66, 120),
            (16400, 40, 120),
        )
    else:
        # Stock Time Limit goes left from 99 to 75, 50, and 25.
        yield from (
            (10000, 22, 120),
            (10500, 4, 120),
            (11000, 4, 120),
            (11500, 4, 120),
            (12000, 66, 120),
            (12500, 26, 120),
            (13000, 26, 120),
            (13500, 26, 120),
            (14200, final_direction, 120),
            (14800, 66, 120),
            (15800, 40, 120),
        )

    # From Option in Mode Select, wrap past Backup and Arcade to Versus.
    yield from (
        (19700, 66, 120),
        (20100, 22, 115),
        (20600, 22, 115),
        (21100, 22, 115),
        (21800, 13, 125),
        (25900, 66, 95),
        (26700, 82, 120),
        (27300, 13, 125),
        (28000, 14, 125),
        (28500, 13, 125),
        (29200, 14, 125),
        (30200, 40, 125),
        (45200, 66, 110),
        (50000, 66, 110),
        (56000, 40, 130),
        (57900, 66, 105),
        (59350, 40, 130),
        (60700, 66, 105),
        (69700, 66, 105),
    )
    for start in (47500, 51500, 66500):
        yield from ((start, 22, 142), (start + 73, 7, 190), (start + 180, 24, 94))

    if time_limit == 99:
        yield from (
            (96200, 66, 105),
            (110000, 66, 105),
            (121000, 66, 105),
            (130000, 66, 105),
            (134000, 40, 125),
            (134400, 90, 110),
            (134800, 22, 110),
            (135150, 22, 110),
            (135500, 66, 90),
            (135850, 13, 125),
            (140000, 66, 100),
            (145000, 66, 100),
        )
    else:
        for elapsed in (73100, 76700, 80500, 85000, 89000):
            yield elapsed, 66, 120
        yield from (
            (91000, 40, 120),
            (91500, 90, 120),
            (91950, 22, 120),
            (92400, 22, 120),
            (92900, 66, 120),
            (93400, 13, 120),
            (101000, 66, 120),
            (114000, 66, 120),
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("saturn", "arcade"))
    parser.add_argument("time_limit", type=int, choices=(25, 99))
    args = parser.parse_args()
    events = sorted(
        event
        for start, key, duration in actions(args.mode, args.time_limit)
        for event in ((start, key, 1), (start + duration, key, 0))
    )
    for event in events:
        print(*event)


if __name__ == "__main__":
    main()

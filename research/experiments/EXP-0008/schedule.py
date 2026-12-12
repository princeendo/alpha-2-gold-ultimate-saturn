"""Generate stock Versus replay inputs for the Rose Soul Spark comparison."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay", choices=("roster", "spark", "control"))
    parser.add_argument("pair", choices=("mirror", "p1-mixed", "p2-mixed"))
    parser.add_argument("--side", type=int, choices=(1, 2), default=1)
    parser.add_argument(
        "--extra-up",
        type=int,
        default=0,
        help="extra Up presses per pad (1 on images with the CAMMY Versus row)",
    )
    args = parser.parse_args()
    taps: list[tuple[int, int, int]] = [(2000, 64, 120)]
    if args.replay == "roster":
        p1, p2 = {"mirror": (9, 9), "p1-mixed": (9, 2), "p2-mixed": (2, 9)}[args.pair]
        taps[0] = (2200, 64, 140)
        taps.append((3200, 43, 120))
        for count, key in ((p1 + args.extra_up, 26), (p2 + args.extra_up, 82)):
            taps.extend((3750 + i * 270, key, 95) for i in range(count))
        taps.extend(
            [
                (6650, 13, 120),
                (6950, 14, 120),
                (7350, 13, 120),
                (7650, 14, 120),
                (8600, 40, 120),
                (19500, 43, 120),
                (23700, 66, 120),
                (24100, 62, 120),
            ]
        )
    else:
        back, down, forward, punch, opponent_up = {
            1: (4, 22, 7, 24, 82),
            2: (79, 81, 80, 19, 26),
        }[args.side]
        taps.extend([(3300, 4, 670), (3300, 79, 670), (4530, 66, 70)])
        for start in (4600, 8100):
            taps.extend(
                [
                    (start, back, 100),
                    (start + 50, down, 150),
                    (start + 150, forward, 145),
                    (start + 1090, opponent_up, 100),
                    (start + 700, 66, 65),
                    (start + 1200, 66, 65),
                    (start + 1750, 66, 65),
                ]
            )
            if args.replay == "spark":
                taps.append((start + 220, punch, 85))
    events = sorted(
        event
        for start, key, duration in taps
        for event in ((start, key, 1), (start + duration, key, 0))
    )
    for time, key, pressed in events:
        print(time, key, pressed)


if __name__ == "__main__":
    main()

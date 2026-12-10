"""Compare two ``perf_leg.py`` runs frame by frame (CAM-017).

usage: perf_compare.py A-DIR B-DIR [LABEL]

Prints, per run, the relative frames at which the round timer stepped, the
peak and the frame of the drawn VDP1 command count, and then how many frames
differ between A and B in timer, life, the drawn commands and all VDP1 VRAM,
with the first differing frame of each.
"""

import sys
from itertools import pairwise
from pathlib import Path

COLUMNS = ("timer", "life1", "life2", "walked", "cmd_sha", "vram_sha")


def load(run: Path, label: str) -> list[dict[str, str]]:
    lines = (run / f"{label}-perf.tsv").read_text().splitlines()
    head = lines[0].split("\t")
    return [dict(zip(head, line.split("\t"), strict=True)) for line in lines[1:]]


def steps(rows: list[dict[str, str]]) -> list[int]:
    """Relative frames at which the timer value changed."""
    return [int(b["rel"]) for a, b in pairwise(rows) if a["timer"] != b["timer"]]


def peak(rows: list[dict[str, str]]) -> tuple[int, int]:
    top = max(rows, key=lambda r: int(r["walked"]))
    return int(top["walked"]), int(top["rel"])


def differ(
    a: list[dict[str, str]], b: list[dict[str, str]], column: str
) -> tuple[int, int | None]:
    bad = [int(x["rel"]) for x, y in zip(a, b, strict=False) if x[column] != y[column]]
    return len(bad), (bad[0] if bad else None)


def main() -> None:
    a_dir, b_dir = Path(sys.argv[1]), Path(sys.argv[2])
    label = sys.argv[3] if len(sys.argv) > 3 else "F"
    a, b = load(a_dir, label), load(b_dir, label)
    for name, rows in ((a_dir.name, a), (b_dir.name, b)):
        s = steps(rows)
        gaps = sorted({y - x for x, y in pairwise(s)})
        print(
            f"{name}: frames {len(rows)} timer {rows[0]['timer']}->{rows[-1]['timer']} "
            f"steps {len(s)} gaps {gaps} peak drawn {peak(rows)}"
        )
    print(f"timer step frames equal: {steps(a) == steps(b)}")
    for column in COLUMNS:
        n, first = differ(a, b, column)
        print(f"{column}: {n} of {min(len(a), len(b))} frames differ, first {first}")


if __name__ == "__main__":
    main()

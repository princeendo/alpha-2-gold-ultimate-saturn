"""Align two GOLD_SCSP_KEYON traces that differ by inserted key-ons.

usage: align_traces.py CONTROL-LOG TEST-LOG

EXP-0027 compare_traces.py compares key-ons in order and stops at the first
difference. The release image needs one more Up press per pad to reach the
same fighters (the CAMMY Versus row), so its traces carry extra cursor
key-ons before the fight. This aligns the two sequences on slot, start,
length, sample SHA-256 and registers (time ignored) with difflib, prints
every non-equal block, and reports the largest sample-time difference over
the matched key-ons after the last non-equal block.
"""

import sys
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0027"))
from compare_traces import keyons


def main() -> None:
    control, test = (keyons(Path(name)) for name in sys.argv[1:3])
    print(f"{len(control)} and {len(test)} key-ons")
    match = SequenceMatcher(
        None, [k[1:] for k in control], [k[1:] for k in test], autojunk=False
    )
    last = 0
    for tag, i1, i2, j1, j2 in match.get_opcodes():
        if tag == "equal":
            continue
        last = max(last, i2)
        print(f"{tag} control[{i1}:{i2}] test[{j1}:{j2}]")
        for k in control[i1:i2]:
            print("  control", k[0], k[1], k[2], k[4][:12], k[5][40:46])
        for k in test[j1:j2]:
            print("  test   ", k[0], k[1], k[2], k[4][:12], k[5][40:46])
    tail = [
        (a, b)
        for tag, i1, i2, j1, j2 in match.get_opcodes()
        if tag == "equal" and i1 >= last
        for a, b in zip(control[i1:i2], test[j1:j2], strict=True)
    ]
    drift = max((abs(int(a[0]) - int(b[0])) for a, b in tail), default=0)
    print(
        f"{len(tail)} matched key-ons after control index {last}, "
        f"times differ by at most {drift} samples"
    )


if __name__ == "__main__":
    main()

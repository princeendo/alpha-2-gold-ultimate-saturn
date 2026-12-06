"""Compare the fights of two capture_route.sh logs (matched stock-fighter control).

usage: compare_cues.py LOG-A LOG-B

Prints each fight's stage word, requested cue, return address check and
stream names for both logs. Exits 1 unless the two runs drew the same
course and every fight has the same stage, cue and stream names.
"""

import re
import sys
from importlib import import_module
from pathlib import Path

verify = import_module("research.experiments.EXP-0032.verify_capture")


def summary(path: Path) -> tuple[str, list[tuple]]:
    text = path.read_text()
    course = re.search(r"^  read 0604F476 (.*)$", text, re.M)
    fights = [
        (f["stage"], f["cue"], tuple(f["names"])) for f in verify.parse_fights(text)
    ]
    return (course[1] if course else "?"), fights


def main() -> None:
    a, b = (summary(Path(p)) for p in sys.argv[1:3])
    for label, (course, fights) in zip("AB", (a, b), strict=True):
        line = " ".join(f"{s:02X}->{c:02X}:{n[0][:4]}" for s, c, n in fights)
        print(f"{label} course {course}: {line}")
    same = a == b
    print("SAME" if same else "DIFFERENT")
    sys.exit(0 if same else 1)


if __name__ == "__main__":
    main()

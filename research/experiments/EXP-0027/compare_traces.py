"""Compare two GOLD_SCSP_KEYON traces event by event.

usage: compare_traces.py CONTROL-LOG TEST-LOG

Each key-on is compared by slot, sound-RAM start, length, sample SHA-256,
and the full 32-register snapshot, in order. SCSP sample times are reported
separately as the largest difference: paced keys land within one emulated
frame of their target, so times can differ by a few samples.
"""

import sys
from pathlib import Path


def keyons(log: Path) -> list[tuple[str, ...]]:
    found = []
    for line in log.read_text(errors="replace").splitlines():
        if line.startswith("GOLD_SCSP_KEYON "):
            fields = dict(item.split("=", 1) for item in line.split()[1:])
            found.append(
                tuple(
                    fields[key]
                    for key in ("sample", "slot", "start", "bytes", "sha256", "regs")
                )
            )
    return found


def main() -> None:
    control, test = (keyons(Path(name)) for name in sys.argv[1:3])
    print(f"{len(control)} and {len(test)} key-ons")
    drift = 0
    for index, (a, b) in enumerate(zip(control, test, strict=False)):
        drift = max(drift, abs(int(a[0]) - int(b[0])))
        if a[1:] != b[1:]:
            print(f"first difference at key-on {index}:\n  {a}\n  {b}")
            raise SystemExit(1)
    if len(control) != len(test):
        print("one trace is a prefix of the other")
        raise SystemExit(1)
    print(f"identical apart from time; largest time difference {drift} samples")


if __name__ == "__main__":
    main()

"""Compare each form's colours with its first display (CAM-025).

usage: compare.py RUN-DIR

Reads cycle_banks.py output. For every press after a form's first display,
it prints the CRAM shadow banks that differ from that display, the banks
those differences fall in among the banks the screen's VDP1 sprites draw
from (COLR & 0x7FF >> 4, colour-bank mode), and the drawn banks that appear
or disappear. Banks that the animated background also changes between
Cammy's own displays (``0x40``-``0x47``, ``0x7D``) still show up here.
"""

import re
import sys
from pathlib import Path


def drawn(run: Path, press: int) -> set[int]:
    banks = set()
    for line in (run / f"cmds-{press:02d}.txt").read_text().splitlines():
        colr = int(line.split()[3], 16)
        banks.add((colr & 0x7FF) >> 4)
    return banks


def main() -> None:
    run = Path(sys.argv[1])
    forms = {}
    for line in (run / "cycle.log").read_text().splitlines():
        m = re.match(r"press (\d+) id (\w+) mark (\w+)", line)
        forms[int(m[1])] = m[2] + m[3]
    first: dict[str, int] = {}
    hx = lambda banks: " ".join(f"{b:02x}" for b in sorted(banks))  # noqa: E731
    for press, form in sorted(forms.items()):
        if form not in first:
            first[form] = press
            print(f"press {press:2d} form {form} first; draws {hx(drawn(run, press))}")
            continue
        ref = first[form]
        a = (run / f"shadow-{ref:02d}.bin").read_bytes()
        b = (run / f"shadow-{press:02d}.bin").read_bytes()
        changed = {
            (j // 2 % 2048) // 16
            for j in range(0, len(a), 2)
            if a[j : j + 2] != b[j : j + 2]
        }
        now, then = drawn(run, press), drawn(run, ref)
        print(
            f"press {press:2d} form {form} vs {ref:2d}: changed {hx(changed)};"
            f" changed and drawn {hx(changed & now)};"
            f" drawn +{hx(now - then)} -{hx(then - now)}"
        )


if __name__ == "__main__":
    main()

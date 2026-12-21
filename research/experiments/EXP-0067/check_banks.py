"""Check the captured CRAM banks against the design (EXP-0067).

usage: check_banks.py LOG...    (portraits.py logs)

For every VS shot of a Cammy side and every exchange shot that draws her
portrait: with mark 0 the beret bank equals her second palette bank (so she
draws as before); with mark 1 its indices 9-15 are the reds, and the palette
bank's 9-15 the collar greens. Prints a count per log; exits 1 on a mismatch.
"""

import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
select = import_module("research.experiments.EXP-0056.select_cue")


def words(colours: tuple[int, ...]) -> str:
    return "".join(f"{colour:04x}" for colour in colours)


def main() -> None:
    bad = 0
    for path in sys.argv[1:]:
        checked = 0
        for part in Path(path).read_text().split("shot ")[1:]:
            lines = part.splitlines()
            name, _, ids, _, marks = lines[0].split()
            banks = {f[1]: f[2] for f in map(str.split, lines) if f[0] == "bank"}
            if name == "vs":
                sides = [(0, "6B", "6E"), (1, "70", "73")]
            elif name.startswith("demo") and "'7F'" in lines[1]:
                sides = [(0, "7F", "76")]
            else:
                continue
            for side, beret, collar in sides:
                if ids[2 * side : 2 * side + 2] != "1e":
                    continue
                red, green = banks[beret], banks[collar]
                if marks[2 * side : 2 * side + 2] == "01":
                    ok = red[36:] == words(select.BERET)
                    ok = ok and green[36:] == words(select.COLLAR)
                    ok = ok and red[:36] == green[:36]
                else:
                    ok = red == green
                checked += 1
                if not ok:
                    bad += 1
                    print("MISMATCH", path, name, side, red, green)
        print(checked, "portraits checked", path)
    raise SystemExit(bad > 0)


if __name__ == "__main__":
    main()

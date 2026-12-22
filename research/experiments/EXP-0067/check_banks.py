"""Check the captured CRAM banks against the design (EXP-0067).

usage: check_banks.py LOG...    (portraits.py logs)

The log's name (classic, p2cammy, rival, ...) says which marks it must show and
which portraits it must hold (``WANT``). For every VS shot of a Cammy side and
every exchange shot that draws her portrait, the beret bank must be drawn. With
mark 0 it equals her second palette bank (so she draws as before); with mark 1
its indices 9-15 are the reds, the palette bank's 9-15 the collar greens, and
indices 10-15 of her first palette bank the green sweater (not so with mark 0).
Prints a count per log; exits 1 on a mismatch, a wrong mark or a missing
portrait.
"""

import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
select = import_module("research.experiments.EXP-0056.select_cue")

# Log name: (marks of P1 and P2, VS portraits, whether an exchange is needed).
WANT = {
    "classic": ("0100", 1, False),
    "cammy": ("0000", 1, False),
    "p2classic": ("0101", 2, False),
    "p2cammy": ("0100", 2, False),
    "rival": ("0100", 0, True),
    "rivalcammy": ("0000", 0, True),
    "shin": ("0100", 0, True),
    "bison": ("0100", 1, True),
}


def words(colours: tuple[int, ...]) -> str:
    return "".join(f"{colour:04x}" for colour in colours)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("no logs given")
    bad = 0
    for path in sys.argv[1:]:
        want_marks, want_vs, want_demo = WANT[Path(path).stem]
        found = {"vs": 0, "demo": 0}
        for part in Path(path).read_text().split("shot ")[1:]:
            lines = part.splitlines()
            name, _, ids, _, marks = lines[0].split()
            banks = {f[1]: f[2] for f in map(str.split, lines) if f[0] == "bank"}
            if name == "vs":
                sides = [(0, "6B", "6D", "6E"), (1, "70", "72", "73")]
            elif name.startswith("demo") and "'76'" in lines[1]:
                sides = [(0, "7F", "75", "76")]
            else:
                continue
            if marks != want_marks:
                bad += 1
                print("WRONG MARKS", path, name, marks)
            for side, beret, suit, collar in sides:
                if ids[2 * side : 2 * side + 2] != "1e":
                    continue
                if f"'{beret}'" not in lines[1]:
                    bad += 1
                    print("NO BERET BANK", path, name, side)
                red, green = banks[beret], banks[collar]
                sweater = banks[suit][40:] == words(select.SWEATER)
                if marks[2 * side : 2 * side + 2] == "01":
                    ok = red[36:] == words(select.BERET)
                    ok = ok and green[36:] == words(select.COLLAR)
                    ok = ok and red[:36] == green[:36] and sweater
                else:
                    ok = red == green and not sweater
                found[name.rstrip("0123456789")] += 1
                if not ok:
                    bad += 1
                    print("MISMATCH", path, name, side, red, banks[suit], green)
        if found["vs"] != want_vs or (want_demo and not found["demo"]):
            bad += 1
            print("MISSING PORTRAITS", path, found)
        print(sum(found.values()), "portraits checked", path)
    raise SystemExit(bad > 0)


if __name__ == "__main__":
    main()

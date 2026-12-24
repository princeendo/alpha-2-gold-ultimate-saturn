"""Build 0.4.0 with a chosen fighter as Dramatic Battle's partner (DRA-007).

usage: python -m research.experiments.EXP-0098.build PARTNER OUT-DIR [course [talk]]

PARTNER is a fighter's number in hexadecimal (01 is Ken), ``copy``, or ``choose`` to
pick the partner on the select screen (DRA-010). OUT-DIR must not
exist. With ``course`` the mode plays P1's Arcade opponents (DRA-009), and with
``talk`` each says a line first (DRA-011).
"""

import sys
from functools import partial
from importlib import import_module

mode = import_module("research.experiments.EXP-0093.dramatic")
combined = import_module("research.experiments.EXP-0027.build_combined")


def main() -> None:
    choose = sys.argv[1] == "choose"
    partner = None if sys.argv[1] in ("copy", "choose") else int(sys.argv[1], 16)
    out, course, talk = sys.argv[2], "course" in sys.argv[3:], "talk" in sys.argv[3:]
    mode.build = partial(
        mode.build, partner=partner, course=course, choose=choose, talk=talk
    )
    evidence = "local/evidence"
    sys.argv[1:] = [
        "local/disc_images/saturn_gold_us",
        out,
        f"{evidence}/EXP-0003/track1-files.json",
        f"{evidence}/EXP-0005/final-isolated/run.wav",
        f"{evidence}/EXP-0025/portrait-stock/cammy-portrait.bin",
        *("--cammy-demo", "final", "--colours", "on", "--dramatic", "on"),
    ]
    combined.main()


if __name__ == "__main__":
    main()

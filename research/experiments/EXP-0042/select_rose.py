"""Select Rose for Arcade in a cold-booted launch.sh run (CAM-008 gate C).

usage: select_rose.py RUN-DIR

Runs EXP-0025 ``arcade_run.py select`` unchanged except for one Down press
fewer. From Ryu's cell, Right, Right, Down, Down is Rose's cell (``09``),
one row above M. Bison's: the EXP-0029 roster walk reads rows of five,
``00 05 04 07 01``, ``0F 11 0D 0E 10`` and ``03 08 09 06 0B``. It prints
``selected 09`` and saves ``roster.mc0`` and ``fight1-active.mc0`` as
``arcade_run.py`` does.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import arcade_run  # noqa: E402


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    stock_menu = arcade_run.menu
    downs = 0

    def menu(pad, names: str, rest: float) -> None:
        nonlocal downs
        if names == "down":
            downs += 1
            if downs == 3:  # The third Down would move to M. Bison's cell.
                return
        stock_menu(pad, names, rest)

    arcade_run.menu = menu
    arcade_run.select(Path(sys.argv[1]).resolve(), "rose", unlock=False)


if __name__ == "__main__":
    main()

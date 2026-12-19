"""Which EXP-0025 victory cells use palette 3 colour indices 9-15?

Usage: cell_map.py PORTRAIT.BIN. Prints one line per such cell (layout order,
position, the indices 9-15 it uses), then the cell lists winner_beret.py moves.
"""

import json
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
arcade = import_module("research.experiments.EXP-0025.build_arcade")
win = import_module("research.experiments.EXP-0065.winner_beret")


def high_indices(cell: bytes) -> list[int]:
    """The 4-bit colour indices 9-15 a 128-byte cell uses."""
    used = {n for byte in cell for n in (byte >> 4, byte & 15)}
    return sorted(n for n in used if n >= 9)


def main() -> None:
    layout = json.loads(
        Path(arcade.__file__).with_name("cammy_portrait_layout.json").read_text()
    )
    cells = arcade.portrait_cells(Path(sys.argv[1]).read_bytes(), layout)
    for i, (x, y, palette, cell) in enumerate(cells):
        if palette == 3 and (used := high_indices(cell)):
            print(f"cell {i:2d} x {x:3d} y {y:3d} indices {used}")
    print(f"beret cells {list(win.BERET_CELLS)} eye cells {list(win.EYE_CELLS)}")


if __name__ == "__main__":
    main()

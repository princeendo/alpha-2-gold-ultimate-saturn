"""Do the current EXP-0065 builder functions still give the built files?

Usage: rebuild_check.py STOCK-FILES CONTROL-FILES IMAGE-FILES PORTRAIT.BIN.
Rebuilds what winner_beret.py contributes (0.BIN from the control 0.BIN, the
packs from the stock files and the EXP-0025 portrait) and compares each
result with the built file:

  0.BIN         build(control 0.BIN)                       vs image 0.BIN
  CDMWUS1E.PAK  build_pack(stock, cells)                   vs control pack
  CDMWUS1E.PAK  patch_pack(build_pack(stock, winner_cells)) vs image pack

Prints each SHA-256 pair and exits 1 on any difference, or if a built file is
not the run's (its SHA-256 is pinned below). EXP-0065:
winner_beret.py's comments, docstring and listing changed after the run;
this shows build, winner_cells and patch_pack output did not. It does not
run build_combined.py or the other edited scripts.
"""

import hashlib
import json
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
arcade = import_module("research.experiments.EXP-0025.build_arcade")
win = import_module("research.experiments.EXP-0065.winner_beret")
PACK = "CDMWUS1E.PAK"
RUN = {  # the run's files, as build-image.log and build-control.log record them
    "0.BIN": "bffb19c5f0af18f2622a63cd2aaa7db045b2c0842c569fbf27150929e7bd3156",
    f"control {PACK}": (
        "f6b50b19d57fd4eb93cad26c605e8dbf0c72e00c8d59118f764fcdf17a55128c"
    ),
    f"image {PACK}": "c7c3a514a44113efd1772e4a6cdd60da22528ba4d86b683288e45304b8a0a1b6",
}


def main() -> None:
    stock, control, image, portrait = (Path(arg) for arg in sys.argv[1:5])
    program = (stock / "0.BIN").read_bytes()
    bison = (stock / arcade.BISON_PACK).read_bytes()
    layout = json.loads(
        Path(arcade.__file__).with_name("cammy_portrait_layout.json").read_text()
    )
    cells = arcade.portrait_cells(portrait.read_bytes(), layout)
    control_pack, _ = arcade.build_pack(bison, program, cells)
    image_pack, _ = arcade.build_pack(bison, program, win.winner_cells(cells))
    checks = (
        ("0.BIN", win.build((control / "0.BIN").read_bytes()), image / "0.BIN"),
        (f"control {PACK}", control_pack, control / PACK),
        (f"image {PACK}", win.patch_pack(image_pack, program), image / PACK),
    )
    bad = []
    for name, built, path in checks:
        want = path.read_bytes()
        file_sum = hashlib.sha256(want).hexdigest()
        print(f"{name}: built {hashlib.sha256(built).hexdigest()}")
        print(f"{name}: file  {file_sum}")
        if file_sum != RUN[name]:
            bad.append(f"{name} (not the run's file)")
        elif built != want:
            bad.append(name)
    if bad:
        raise SystemExit(f"differs: {', '.join(bad)}")
    print("identical")


if __name__ == "__main__":
    main()

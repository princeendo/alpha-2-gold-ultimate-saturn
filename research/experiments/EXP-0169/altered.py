"""Does anything worked out from the arcade set go into the recipe unmarked? (LIN-022)

usage: altered.py WHAT BUILD_OPTIONS...   the options of EXP-0027 build_combined

Builds with one thing of the set changed as it is read, in a way that keeps every size:

- ``pens``: the picture's pens, but not the clear one or the two of her hair
- ``colours``: every palette
- ``places``: every frame 8 pixels to the side
- ``sounds``: every other sample of each clip

``compare.py`` then finds which of our own bytes are not as in the real recipe.
"""

import sys
from importlib import import_module
from typing import Any

linn = import_module("research.experiments.EXP-0129.linn")
sounds = import_module("research.experiments.EXP-0133.sounds")
build = import_module("research.experiments.EXP-0027.build_combined")

PENS = [1, 2, 3, 4, 0, 5, 6, 8, 9, 10, 11, 12, 13, 14, 7, 15]


def wrap(module: Any, name: str, change: Any) -> None:
    real = getattr(module, name)
    setattr(module, name, lambda *args: change(real, *args))


def shifted(real: Any, *args: Any) -> Any:
    got = real(*args)
    return got and ([part._replace(x=part.x + 8) for part in got[0]], got[1])


def quieter(real: Any, pcm: bytes) -> bytes:
    return bytes(real(bytes(b ^ (i & 1) for i, b in enumerate(pcm))))


what = sys.argv.pop(1)
avsp = linn.avsp
if what == "pens":
    wrap(avsp, "tile", lambda real, *a: [[PENS[v] for v in row] for row in real(*a)])
elif what == "colours":
    wrap(
        avsp,
        "palettes",
        lambda real, *a: [
            [bytes((c[1], 255 - c[2], c[0])) for c in row] for row in real(*a)
        ],
    )
elif what == "places":
    wrap(avsp, "assembly", shifted)
    linn.a2.TAIL += 9  # where her hair hangs moves with her
elif what == "sounds":
    wrap(sounds, "half", quieter)
else:
    raise SystemExit(__doc__)
build.main()

"""LIN-009 lettering geometry. No game graphics are embedded."""

from pathlib import Path

SIZE = {"select": (26, 8), "hud": (26, 8), "vs": (54, 16)}


def letter_shapes(name: list[list[int]], first: int) -> list[list[int]]:
    """Drop-in for EXP-0135's small CHUN-LI shape extraction on either side."""
    if len(name) != 8 or first < 0 or any(len(row) < first + 44 for row in name):
        raise ValueError("Expected eight rows containing CHUN-LI")
    return [
        row[first + 34 : first + 44] + row[first + 22 : first + 30] * 2 for row in name
    ]


def check_integration() -> None:
    """Read-only check against a populated local checkout, outside normal tests."""
    import sys
    from importlib import import_module

    from PIL import Image

    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root))
    screens = import_module("research.experiments.EXP-0135.screens")
    disc = root / "build/EXP-0073/files"
    args = [(disc / f).read_bytes() for f in ("0.BIN", "STDEMO.PAK")]
    refs = root / "local/linn_ending/nameplates"

    def compare(key, rows):
        with Image.open(refs / f"{key}.png") as im:
            alpha = im.convert("RGBA").getchannel("A")
            if im.size != SIZE[key]:
                raise ValueError(key)
            expected = {
                (x, y)
                for y in range(im.height)
                for x in range(im.width)
                if alpha.getpixel((x, y))
            }
        actual = {(x, y) for y, row in enumerate(rows) for x, v in enumerate(row) if v}
        left = min(x for x, y in actual)
        return len(expected ^ {(x - left, y) for x, y in actual})

    tiles = screens.vs_name(*args)
    vs = [
        [v for t in tiles for v in screens.unpack(t[8 * y : 8 * y + 8])]
        for y in range(16)
    ]
    mismatch = compare("vs", vs)
    print("VS differing silhouette pixels", mismatch)

    def small():
        return [
            compare(key, [screens.unpack(t[24 * y : 24 * y + 24]) for y in range(8)])
            for t in screens.hud_names(*args)
            for key in ("select", "hud")
        ]

    live = small()
    print("Current select/HUD P1 then P2", live)
    original = screens.letter_shapes
    try:
        screens.letter_shapes = letter_shapes
        trial = small()
    finally:
        screens.letter_shapes = original
    print("Compact spacing in memory", trial)
    if mismatch or any(trial):
        raise SystemExit("Check portrait pack geometry before integration")
    if any(live):
        raise SystemExit("Current build still needs compact spacing")


if __name__ == "__main__":
    check_integration()

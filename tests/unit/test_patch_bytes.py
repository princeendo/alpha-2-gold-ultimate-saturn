"""The exact code each beret patch writes, and what cammy() does with its options.

The digests are of the bytes in the EXP-0069 image's 0.BIN (``4f4b0e64…27679101``),
except EXP-0051's dispatcher, which EXP-0059 replaces there. After an intended
change, compare the blocks with a build that ran before changing them.
"""

import hashlib
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
bh = import_module("research.experiments.EXP-0051.beret_hooks")
map_beret = import_module("research.experiments.EXP-0059.map_beret")
win = import_module("research.experiments.EXP-0065.winner_beret")
face = import_module("research.experiments.EXP-0067.portrait_beret")
fig = import_module("research.experiments.EXP-0068.figure_colours")
combined = import_module("research.experiments.EXP-0027.build_combined")


def test_the_patch_code() -> None:
    blocks = [
        *win.blocks(),
        *face.blocks(),
        (fig.BLOCK[0], fig.block()),
        *((at, new) for _, _, at, _, new in bh.hooks()),
        (bh.DISPATCH, map_beret.dispatcher()),
    ]
    assert [(at, len(c), hashlib.sha256(c).hexdigest()) for at, c in blocks] == [
        (
            0x0602A9F4,
            78,
            "55140187c844721464df8885a286a437d61d220b5de998805c81609fe40af60d",
        ),
        (
            0x0602AA78,
            76,
            "8caf23627e5d72f8aaa16ca6ee9af7c11644bb29a4720a2c0529ff3e9d3dfba2",
        ),
        (
            0x0602486A,
            78,
            "1b1cf5d66a63fb70fd267b9a020801fe48a8d7211846a8af0d19c58507711f5f",
        ),
        (
            0x0602ABC8,
            82,
            "d2e1cb1df07e77b2110abae1b2c34f4569ca8d062af697c243f2021fad6a3fbc",
        ),
        (
            0x0602AC74,
            4,
            "bcc05bbc4b8612933d86a035d00458fd4324b4d9c5403fa7b4babf3796c2d027",
        ),
        (
            0x06022648,
            134,
            "507c61b9bc62fbf7e37b810717a769d9d4c8865310ee3f68593e031af26ca599",
        ),
        (
            0x06011E6A,
            50,
            "a238a26eecd0fff8e33b13f5a0be5f123f1203b17cfb1e519a808ff7df1a81b0",
        ),
        (
            0x060498DC,
            64,
            "b7a5d541d13f9609b8b5df7c82ad802beb1c840b7efb8ef5a48051ab7f09f780",
        ),
        (
            0x060498DC,
            64,
            "06983cc8afcf849186ef0f8d441ba0cd7ad6b90036108963b3a55f732e1c29e7",
        ),
    ]


def test_the_winner_data() -> None:
    assert (win.BERET_CELLS, win.BERET_PALETTE) == ((0, 1, 3, 4, 5, 9, 10), 5)
    assert (win.EYE_CELLS, win.EYE_PALETTE) == ((12,), 6)
    assert (win.DATA, win.DATA_SIZE, win.BLOB_OFFSET) == (0x2EB800, 0x800, 0x6C0)
    assert (win.BERET_BLOCK, win.BLOB_SIZE) == (0xC0, 0x140)


@pytest.mark.parametrize("on", [None, "winner_beret", "portrait_beret", "shin"])
def test_cammy_applies_its_options(
    monkeypatch: pytest.MonkeyPatch, on: str | None
) -> None:
    """Every step is a stub that adds its name, so no disc is needed."""
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    pack_demo = import_module("research.experiments.EXP-0042.demo_pack")
    build_demo = import_module("research.experiments.EXP-0042.build_demo")
    consts = import_module("research.experiments.EXP-0042.constants")
    classic = import_module("research.experiments.EXP-0048.classic")
    files = dict.fromkeys(
        (combined.PROGRAM, arcade.CLDEMOW, arcade.BISON_PACK, arcade.SELECT, "PLAYER.Z",
         *arcade.OVERLAYS), b""
    )  # fmt: skip
    stock = dict.fromkeys(["final", "rival", "shin", "box", "birdie", "palette96"], b"")
    laid = []

    def cave(addresses: Any, shin: bool) -> tuple[bytes, int, bytes, int]:
        return b"", 1, b"shin" if shin else b"", 2

    def layout(cells: Any) -> bytes:
        laid.append(cells)
        return b""

    stubs: list[tuple[Any, str, Any]] = [
        (arcade, "check_frame_offset", lambda data: None),
        (arcade, "portrait_cells", lambda *a: b"cells"),
        (arcade, "build_pack", lambda pack, program, cells: (cells, [])),
        (arcade, "pack_transfers", lambda program: (None, None)),
        (arcade, "victory_cave", lambda xfer: (b"", None)),
        (arcade, "patch_select", lambda data: data),
        (arcade, "patch_quotes", lambda data, base, lines: data),
        (win, "winner_cells", lambda cells: cells + b" winner"),
        (win, "patch_pack", lambda pack, program: pack + b" patched"),
        (pack_demo, "crop", lambda cells: [(cells,)]),
        (pack_demo, "stock_inputs", lambda files: stock),
        (pack_demo, "own_layout", layout),
        (pack_demo, "layout_block", lambda *a: (b"", None)),
        (pack_demo, "build_demo_pack", lambda birdie, cells, *a: cells),
        (pack_demo, "human_block", lambda palettes: b""),
        (face, "demo_cells", lambda cropped, cells: [(cropped[0][0] + b" beret",)]),
        (face, "demo_colours", lambda pack, *a: pack + b" red"),
        (build_demo, "assemble_cave", cave),
        (build_demo, "patch_program", lambda p, a, shin: b"shin" if shin else b""),
        (classic, "classic_hooks", lambda: []),
        (classic, "apply", lambda files, hooks: files),
    ]
    for module, name, stub in stubs:
        monkeypatch.setattr(module, name, stub)
    options: dict[str, bool] = {on: True} if on else {}
    built = combined.cammy(
        files, Path(__file__), "earned", "theme", "final", classic=True, **options
    )
    demo = b"cells beret" if on == "portrait_beret" else b"cells"
    assert laid == [[(demo,)]]
    assert {name: data for name, data, _ in built.additions} == {
        arcade.CAMMY_PACK: b"cells winner patched"
        if on == "winner_beret"
        else b"cells",
        consts.CAMMY_PACK: demo + (b" red" if on == "portrait_beret" else b""),
    }
    assert built.files[combined.PROGRAM] == (b"shin" if on == "shin" else b"")
    assert ((2, 4) in built.blocks) == (on == "shin")

"""The exact code the beret patches write, the files the default build makes, and
what cammy() does with its options.

The digests are of the bytes in the EXP-0069 image's 0.BIN (``4f4b0e64…27679101``),
except EXP-0051's dispatcher, which EXP-0059 replaces there. After an intended
change, compare the blocks with a build that ran before changing them.
"""

import hashlib
import json
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
bh = import_module("research.experiments.EXP-0051.beret_hooks")
map_beret = import_module("research.experiments.EXP-0059.map_beret")
hud = import_module("research.experiments.EXP-0060.hud_beret")
classic = import_module("research.experiments.EXP-0048.classic")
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
        *hud.blocks(),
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
        (
            0x060106F2,
            154,
            "245a7d8a4d4b28ed1fc47dd54bc73c778b357cab0776d11d4b50c7e04324646d",
        ),
        (
            0x0601078E,
            18,
            "bb2d988b2cb0f63a73191acb92010f62ddaffbd93cd0b6bd975d9d00bcd1f146",
        ),
        (
            0x060107D4,
            44,
            "dd648c031031d7133d1ddd2e053b670fcf410f6710ccf830f1eed8a24e349f9c",
        ),
    ]


def test_the_classic_hooks() -> None:
    """Every EXP-0047 and EXP-0051 hook: file, address and new bytes."""
    hooks = [(name, at, new) for _, name, at, _, new in classic.classic_hooks()]
    assert hashlib.sha256(repr(hooks).encode()).hexdigest() == (
        "176407c222ad75a0680fb21aa20175df72074b1c117e92bd09f5e9abb48103ca"
    )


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


BUILT = {
    "0.BIN": "aa75d5a7963270a96e9088068c045089a89337f190e71b1414dbf031a3952543",
    "OPTION.Z": "a7c32650f042bd3da74131d76eed4e74a33cb47f7a9e62ce32331a2db4302251",
    "SELECT.Z": "913e7d52f563033ecd00d49e8c3146c7935ede434ea2fe7eedf2c5a60457b7c5",
    "SELECT.PAK": "58c86d725ae1633780b43b8acda32cbdabccba48df5c06f2875e1e89a82dc278",
    "SELECT_S.PAK": "9704e789867e57ee1128a6a00b20a00060c85616ec93d1bc1ae40b17973dfee4",
    "PL1E0.Z": "10d0b46fe2589a513364cba68e872fbbc9094d29fe6adcb91799d1d67c17f871",
    "PL1E1.Z": "5e5e2bcf3185d1f49c6159b9b1b37360bf03ad37846b115be4e59c9bf4d23b41",
    "ST01.Z": "d0e05dde233236ac80e804af920e91b9a60aa11353fa2601aa4a58a97974dac9",
    "ST04.Z": "c3bf12521ea962fffaf6bfe65c1710729e2145c3e1ab196f1c7e160e500890a1",
    "ST05.Z": "92e105dcbf21dee4bf10bc7ec74cca854f23acbb9f25fd56122dd7d823e4f7d9",
    "ST07.Z": "78aab4716df329e924460f905a9ea3405801bf90bd92b67579ebcd699a78e7c2",
    "ST0C.Z": "e6f863e03f4e943e221e6a02250f6eac09239e3c18c8db663664c1bfbd71edb5",
    "ST0D.Z": "6fb51b39780d44f1e9a8bd6c2656e5c4f2cfb026de0e96bc448bc9ce6b800b33",
    "ST0E.Z": "1fadce1aef2a4a8bf62f786d8416815844dcd18760c50c27ccc688326c0b7de2",
    "ST0F.Z": "6cb5ec2a730ab9d45370d86121e5e81f6fa86158b87c521c817acd6a4e580615",
    "ST10.Z": "563b20ba554750df705d4f1ad421bb4d492e07d96f265424b718d4fc29c54752",
    "ST12.Z": "cfffde1351c67e08d77a336a31347aa7508c385465588b9ada0e217c4b7146cc",
    "PLAYER.Z": "c0c4c598b3b5a5b23bd6166286635227673a5aeba7085cfc99cbe199cf8aecc1",
    "STDEMO.PAK": "9d8a25c556abca0d58af506df235abd657a0592a0449dceb29d8e54a05b39d91",
    "CONT.Z": "b010994685e4c43a500ea066d9608f09aee208e13088293e02dc21461099328f",
    "AR090.SET": "0fea39a19164912d0bf34a69899621ee6a976907d26a63544b21219cdc02a8d8",
    "AZ100.SET": "bf6455a42a804834a611cb722599033208b3673ce8d56740a3d6f78f675ace4d",
    "AZ200.SET": "2759a63285371e2d0b6551a82c7476b1fc42850953b3f62f25f56863010e0bd6",
    "BDMUS1E.PAK": "a1051e3d3833ce8d588a57eeae3d060d126d3e32ca952c318871fd31717020de",
    "CDMWUS1E.PAK": "c7c3a514a44113efd1772e4a6cdd60da22528ba4d86b683288e45304b8a0a1b6",
    "S3D0.MUS": "688463abea127f2f72d7d0c2fb72e1ee4027584157c9f1e2870537cad330c5f4",
    "S3D1.MUS": "86b70f41cde22c68b264383a9ee07d6da36221adc74913160647f62454b6d5e0",
    "PL1E_CHA.BIN": "3721bfbc311f26a9973b6600a3480545f99f1499cd1ff0bd6674c1d3e24d6230",
}


def test_the_default_build(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """main() on the real disc makes every changed file of the EXP-0069 image, with
    the later changes: S3D0 and S3D1 are EXP-0145's, with their sides turned.

    The ending art is off (it needs Pillow): its two files are left out and its
    pointers in 0.BIN differ from the image. After an intended change, run the new
    build before new digests."""
    local = Path(__file__).resolve().parents[2] / "local"
    evidence = local / "evidence"
    catalog = evidence / "EXP-0003/track1-files.json"
    wav = evidence / "EXP-0005/final-isolated/run.wav"
    portrait = evidence / "EXP-0025/portrait-stock/cammy-portrait.bin"
    disc = local / "disc_images/saturn_gold_us"
    if not all(p.exists() for p in (catalog, wav, portrait, disc)):
        pytest.skip("needs the source disc and captures under local/")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    catalogued = json.loads(catalog.read_text())["files"]
    names = {row["lsn"]: row["path"].split(";")[0] for row in catalogued}
    built: dict[str, bytes] = {}

    class Track:
        def __init__(self, handle: Any) -> None:
            pass

        def replace_file(self, lba: int, old: bytes, new: bytes) -> None:
            built[names[lba]] = new

    def build_noop(source: Path, output: Path) -> str:
        output.mkdir()
        (output / combined.build_noop.COMPONENTS[0].filename).touch()
        return "cue"

    def append_files(track: Any, additions: Any, grown: Any) -> dict[str, int]:
        built.update({name: data for name, data, _ in additions} | grown)
        return dict.fromkeys(built, 0)

    monkeypatch.setattr(arcade, "Track", Track)
    monkeypatch.setattr(combined.build_noop, "build_noop", build_noop)
    monkeypatch.setattr(combined, "append_files", append_files)
    argv = [str(p) for p in ("build", disc, tmp_path / "out", catalog, wav, portrait)]
    monkeypatch.setattr("sys.argv", [*argv, "--cammy-ending", "off"])
    combined.main()
    assert {n: hashlib.sha256(data).hexdigest() for n, data in built.items()} == BUILT

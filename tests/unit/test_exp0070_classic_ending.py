"""Checks for classic Cammy's ending panels (CAM-031, EXP-0070)."""

import argparse
import hashlib
import random
import struct
import sys
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from tests.unit.sh2_cpu import Cpu, poke

combined = import_module("research.experiments.EXP-0027.build_combined")
ending = import_module("research.experiments.EXP-0054.ending")

BASE = ending.PROGRAM_BASE
# Stock chunk sizes and destinations; the fourth is the sprite chunk.
STOCK = (
    (0x8C80, 0x25E20000),
    (0x14000, 0x25E08000),
    (0x1000, 0x06053C0C),
    (0x5000, 0x05C44000),
    (0x1820, 0x25E77000),
    (0xCC00, 0x25E40000 | 0x80000000),
)


def stock_files() -> tuple[bytes, bytes]:
    """A 0.BIN with the tables, literals and Bison's list, and his pack."""
    program = bytearray(0x48000)
    for table, size, literals in ending.TABLES:
        for i in range(ending.STOCK_ENTRIES):
            at = table - BASE + size * i
            program[at : at + size] = (0x100 + i).to_bytes(size, "big")
        for literal in literals:
            program[literal - BASE : literal - BASE + 4] = table.to_bytes(4, "big")
    entry = 0x06045B30
    for fighter in (ending.BISON, 0x18):  # both read his pack
        at = ending.TRANSFERS - BASE + 4 * fighter
        program[at : at + 4] = entry.to_bytes(4, "big")
    at = ending.NAMES - BASE
    bison = program[at + 4 * ending.BISON : at + 4 * ending.BISON + 4]
    program[at + 4 * 0x18 : at + 4 * 0x18 + 4] = bison
    for i, pair in enumerate(STOCK):
        struct.pack_into(">II", program, entry - BASE + 8 * i, *pair)
    chunks = [(d, bytes([i + 1]) * s) for i, (s, d) in enumerate(STOCK)]
    return bytes(program), ending.join_pack(chunks)[0]


def look(colour: int) -> list[Any]:
    tiles = ending.PANEL_COLS * ending.PANEL_ROWS
    return [([[colour] * 15], [0] * tiles, [[colour % 15 + 1] * 256] * tiles)] * 3


def load(pack: bytes, transfers: bytes) -> dict[int, int]:
    """Memory after the pack loader; it must read the whole pack."""
    memory: dict[int, int] = {}
    offset = 0
    for at in range(0, len(transfers), 8):
        size, destination = struct.unpack_from(">II", transfers, at)
        poke(memory, destination & 0x7FFFFFFF, pack[offset : offset + size])
        offset = (offset + size + 2047) // 2048 * 2048
        assert bool(destination >> 31) == (at + 8 == len(transfers))
    assert offset == len(pack)
    return memory


def test_each_list_leaves_only_its_own_panels() -> None:
    program, stock = stock_files()
    plain, classic = look(0x8001), look(0x8002)
    alone, cammy, _, none = ending.build_pack(program, stock, plain)
    assert none is None
    pack, *lists = ending.build_pack(program, stock, plain, classic)
    second, second_list, _, _ = ending.build_pack(program, stock, classic)
    assert load(pack, lists[0]) == load(alone, cammy)
    assert load(pack, lists[2]) == load(second, second_list)
    assert load(pack, lists[0]) != load(pack, lists[2])
    # Bison keeps everything outside the VRAM that only Cammy's cells use.
    spare = 0x25E20000 + 0x8C80
    mine = load(pack, lists[1])
    stock_memory = load(stock, struct.pack(">12I", *(w for p in STOCK for w in p)))
    kept = {a: v for a, v in mine.items() if not spare <= a < spare + 0x7E00}
    assert kept == stock_memory


def stock_ending() -> bytes:
    """An ENDING.Z with what patch_ending reads."""
    data = bytearray(0x1B000)
    at = ending.STEP0_PATCH - ending.ENDING_BASE
    data[at : at + len(ending.STEP0_STOCK)] = ending.STEP0_STOCK
    at = ending.STEP0_LITERAL - ending.ENDING_BASE
    data[at : at + 4] = (0x0601C13A).to_bytes(4, "big")
    words = (
        ending.MESSAGE_LIST,
        ending.TIMING_LIST,
        ending.STEPS,
        ending.SUBSTEPS,
        ending.SCENE3_SCROLL,
    )
    for i, word in enumerate(words):
        at = ending.ROUTINE - ending.ENDING_BASE + 0x200 + 4 * i
        data[at : at + 4] = word.to_bytes(4, "big")
    for table, count in ((ending.STEPS, 2), (ending.SUBSTEPS, 7)):
        for i in range(count):
            at = table - ending.ENDING_BASE + 4 * i
            data[at : at + 4] = ending.ROUTINE.to_bytes(4, "big")
    return bytes(data)


def test_the_loader_tables_get_classic_after_cammy() -> None:
    program, _ = stock_files()
    args = (stock_ending(), program, b"A" * 8, b"B" * 8)
    _, _, loader = ending.patch_ending(*args)
    assert loader == ending.LOADER
    built, tables, loader = ending.patch_ending(*args, b"C" * 8)
    assert loader % 4 == 0
    assert built[loader - ending.ENDING_BASE :] == ending.CLASSIC_STUB

    def entry(table: int, fighter: int) -> int:
        address = tables[table] + 4 * fighter
        return int(ending.u32(built, address, ending.ENDING_BASE))

    for table in (ending.NAMES, ending.LAYOUTS):
        bison = ending.u32(program, table + 4 * ending.BISON, BASE)
        assert entry(table, ending.CAMMY) == entry(table, ending.CLASSIC) == bison
    for fighter, want in ((ending.CAMMY, b"A" * 8), (ending.CLASSIC, b"C" * 8)):
        at = entry(ending.TRANSFERS, fighter) - ending.ENDING_BASE
        assert built[at : at + 8] == want
    patched = ending.patch_program(program, tables, loader)
    assert ending.u32(patched, ending.LOADER_LITERAL, BASE) == loader


def test_build_gives_each_fighter_her_or_his_own_pictures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Follow the literals and tables in build()'s three files, load the pack
    and read every pixel of the panels back as VDP2 does."""
    monkeypatch.setattr(ending, "TIMING", ending.BISON_TIMING)  # the digests' pace
    program, stock = stock_files()

    def tiles(colour: int, count: int) -> Any:
        """Random pixels; the first palette is short, as the quantizer may give."""
        size = ending.PANEL_COLS * ending.PANEL_ROWS
        rng = random.Random(colour)
        palettes = [[colour + 16 * n] * (14 if n == 0 else 15) for n in range(count)]
        choice = [rng.randrange(count) for _ in range(size)]
        return palettes, choice, [rng.choices(range(16), k=256) for _ in range(size)]

    monkeypatch.setattr(ending, "panel_tiles", tiles)
    files = {"0.BIN": program, ending.PACK: stock, "ENDING.Z": stock_ending()}
    # One colour a panel: Cammy's 0x8001-3, classic's 0x8004-6. The program already
    # carries another patch, which must stay.
    merged = b"other" + program[5:]
    looks = [[0x8001, 0x8002, 0x8003], [0x8004, 0x8005, 0x8006]]
    out = ending.build(files, merged, *looks, True)
    # Every byte, so that no later edit changes the files unnoticed. If a change is
    # meant, check it in the emulator and update these.
    assert {n: hashlib.sha256(d).hexdigest()[:16] for n, d in out.items()} == {
        ending.PACK: "3678309dbc1d39f9",
        "ENDING.Z": "4241f7d276a64619",
        "0.BIN": "5682f14e1d275266",
    }
    data, patched = out["ENDING.Z"], out["0.BIN"]
    assert patched[:5] == b"other"
    stub = ending.u32(patched, ending.LOADER_LITERAL, BASE) - ending.ENDING_BASE
    assert data[stub:] == ending.CLASSIC_STUB
    # EXP-0054's palettes, for the older images: also in regular Cammy's chunk.
    older = ending.build(files, merged, *looks, False)[ending.PACK]
    assert hashlib.sha256(older).hexdigest()[:16] == "72f5d8fd932439b2"
    literals = {table: at for table, _, at in ending.TABLES}
    table = ending.u32(patched, literals[ending.TRANSFERS][0], BASE)
    colours, count = 0x06053C0C, ending.PANEL_PALETTES
    mine = ending.FREE_BANKS[: 3 * count]
    for fighter, own in (
        (ending.CAMMY, looks[0]),
        (ending.CLASSIC, looks[1]),
        (ending.BISON, []),
        (0x18, []),
    ):
        at = ending.u32(data, table + 4 * fighter, ending.ENDING_BASE)
        at -= ending.ENDING_BASE
        end = at
        while data[end + 4] >> 7 == 0:
            end += 8
        memory = load(out[ending.PACK], data[at : end + 8])

        def read(address: int, size: int, memory: Any = memory) -> bytes:
            return bytes(memory[address + i] for i in range(size))

        assert colours + 0x1000 not in memory  # nothing past the palettes
        for bank in range(128):
            if not own or bank not in mine:
                assert read(colours + 32 * bank, 32) == b"\3" * 32  # stock
        if not own:
            continue
        # His sprites draw nothing, and the other look's chunks are gone.
        assert not any(read(0x05C44000, 0x5000))
        for scene, colour in enumerate(own):
            palettes, choice, pixels = tiles(colour, count)
            banks = mine[scene * count : (scene + 1) * count]
            for bank, words in zip(banks, palettes, strict=True):
                want = struct.pack(f">{len(words) + 1}H", 0x8000, *words)
                assert read(colours + 32 * bank, 32) == want.ljust(32, b"\0")
            left, top = ending.PANEL_ORIGINS[scene]
            for tile in range(len(choice)):
                row, col = divmod(tile, ending.PANEL_COLS)
                name = 0x25E00000 + ending.entry_address(
                    left + col * 16, top + row * 16
                )
                bank, cell = struct.unpack(">HH", read(name, 4))
                assert bank == banks[choice[tile]]
                raw = read(0x25E00000 + cell * 32, 128)
                # Four 8x8 cells of 4-bit pixels: top left, top right, bottom.
                seen = []
                for y in range(16):
                    for x in range(16):
                        byte = raw[(y // 8 * 2 + x // 8) * 32 + y % 8 * 4 + x % 8 // 2]
                        seen.append(byte & 15 if x % 2 else byte >> 4)
                assert seen == pixels[tile]


@pytest.mark.parametrize("slot", [0x0604F584, 0x0604F984])
@pytest.mark.parametrize("mark", [0, 1])
def test_the_stub_asks_for_classic_only_with_her_mark(slot: int, mark: int) -> None:
    start, state = 0x06081000, 0x0604F384
    for fighter in range(0x1F):
        memory: dict[int, int] = {}
        poke(memory, state + 0x78, slot.to_bytes(4, "big"))
        poke(memory, slot + 0x11F, bytes([mark]))
        poke(memory, (0x0604F584 ^ 0x0604F984 ^ slot) + 0x11F, bytes([1 - mark]))
        cpu = Cpu(ending.CLASSIC_STUB, start, memory)
        cpu.r[4], cpu.r[14] = fighter, state
        assert cpu.run(start, {ending.LOADER}, limit=20) == ending.LOADER
        classic = fighter == ending.CAMMY and mark
        assert cpu.r[4] == (ending.CLASSIC if classic else fighter)
        assert cpu.r[14] == state


@pytest.mark.parametrize("cue", ["on", "off"])
@pytest.mark.parametrize("own", ["on", "off"])
@pytest.mark.parametrize("given", [None, "on", "off"])
def test_the_option_follows_the_cue_and_the_ending(
    cue: str, own: str, given: str | None
) -> None:
    names = "map_beret hud_beret start_cue winner_beret portrait_beret"
    names += " figure_colours pose_berets cammy_shin ending_palettes confirm_beret"
    args = argparse.Namespace(
        cammy_demo="final",
        classic_cammy=None,
        select_cue=cue,
        cammy_ending=own,
        classic_ending=given,
        **dict.fromkeys(names.split()),
    )
    combined.fill_defaults(args)
    assert args.classic_ending == (given or ("on" if cue == own == "on" else "off"))


def test_a_build_without_options_has_all_of_cammys_changes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen = {}
    fill = combined.fill_defaults

    def stop(args: argparse.Namespace) -> None:
        fill(args)
        seen.update(vars(args))
        raise SystemExit

    monkeypatch.setattr(combined, "fill_defaults", stop)
    monkeypatch.setattr("sys.argv", ["build", "s", "o", "c", "w", "p"])
    with pytest.raises(SystemExit):
        combined.main()
    names = "cammy_ending select_cue map_beret hud_beret start_cue winner_beret"
    names += " portrait_beret figure_colours pose_berets classic_ending"
    names += " ending_palettes cammy_shin confirm_beret"
    assert {name: seen[name] for name in names.split()} == dict.fromkeys(
        names.split(), "on"
    )


@pytest.mark.parametrize("missing", ["--cammy-ending", "--classic-cammy"])
def test_main_refuses_the_panels_without_the_ending_or_classic(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], missing: str
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", missing, "off"]
    monkeypatch.setattr("sys.argv", [*argv, "--classic-ending", "on"])
    with pytest.raises(SystemExit):
        combined.main()
    want = "--classic-ending on needs classic Cammy and --cammy-ending on"
    assert want in capsys.readouterr().err


def test_recolour_changes_only_the_suit_and_beret_blues() -> None:
    np = pytest.importorskip("numpy")
    art = import_module("research.experiments.EXP-0070.classic_art")
    picture = np.zeros((100, 100, 3), np.uint8)
    picture[:] = (90, 90, 140)  # the machines
    picture[:30] = (41, 192, 248)  # beret
    picture[70:] = (0, 90, 158)  # suit, in shade
    picture[70:, 90:] = (255, 173, 0)  # tie
    out = art.recolour(picture, 1)
    assert (out[:30] == (231, 24, 24)).all(2).mean() == 1
    assert (out[70:, :90] == (66, 107, 33)).all()
    assert (out[30:70] == picture[30:70]).all()
    assert (out[70:, 90:] == picture[70:, 90:]).all()


def test_recolour_leaves_other_hues_and_pale_blues_in_its_areas() -> None:
    np = pytest.importorskip("numpy")
    art = import_module("research.experiments.EXP-0070.classic_art")
    # Too green, too blue, too pale; then a blue that light washed out a little.
    row = [(0, 245, 248), (0, 41, 248), (150, 220, 248), (100, 200, 250)]
    out = art.recolour(np.array([[c] * 9 for c in row] * 9, np.uint8), 1)
    assert out[:3, 0].tolist() == [list(c) for c in row[:3]]
    # Three quarters of the red, one of the brightness.
    assert np.abs(out[3, 0].astype(int) - (236, 80, 80)).max() <= 1


@pytest.mark.parametrize(
    ("panel", "x", "y", "limit"),
    [
        (0, 0.44, 0.13, 0.4),
        (0, 0.3, 0.9, 0.12),
        (1, 0.45, 0.05, 0.5),
        (1, 0.3, 0.9, 0.5),
        (2, 0.2, 0.28, 0.6),
        (2, 0.12, 0.8, 0.6),  # Bison's cape beside her has 0.3 to 0.6
    ],
)
def test_recolour_leaves_blues_paler_than_each_areas_limit(
    panel: int, x: float, y: float, limit: float
) -> None:
    np = pytest.importorskip("numpy")
    art = import_module("research.experiments.EXP-0070.classic_art")
    for saturation in (limit - 0.04, limit + 0.04):
        blue = [220 * (1 - saturation), 220 * (1 - saturation / 2), 220]  # hue 210
        picture = np.full((100, 100, 3), blue, np.uint8)
        out = art.recolour(picture, panel)[int(y * 100), int(x * 100)]
        assert (out == picture[0, 0]).all() == (saturation < limit)


@pytest.mark.parametrize(
    ("panel", "digest"),
    [(0, "1895dd10dc4dc47b"), (1, "57e50e1053941d80"), (2, "d94c17ddd19dbe93")],
)
def test_recolour_keeps_every_shade_limit_and_box(panel: int, digest: str) -> None:
    """A checksum over blues of every hue, saturation and brightness in every
    place. If a change is meant, look at the panels and update it."""
    np = pytest.importorskip("numpy")
    art = import_module("research.experiments.EXP-0070.classic_art")
    n = np.arange(500 * 500).reshape(500, 500)
    top = n * 7919 % 256
    low = top * (n * 104729 % 101) // 100
    middle = low + (top - low) * (n * 1299709 % 97) // 96
    picture = np.stack([low, middle, top], 2)
    picture[::4] = picture[::4][..., [1, 2, 0]]  # yellow-greens, which must stay
    out = art.recolour(picture.astype(np.uint8), panel)
    assert hashlib.sha256(out.tobytes()).hexdigest()[:16] == digest


def test_each_panel_gets_its_own_areas(monkeypatch: pytest.MonkeyPatch) -> None:
    np = pytest.importorskip("numpy")
    art = import_module("research.experiments.EXP-0070.classic_art")
    blues = [np.full((100, 100, 3), (41, 192, 248 - n), np.uint8) for n in range(3)]
    image = SimpleNamespace(
        open=lambda path: SimpleNamespace(convert=lambda mode: blues[int(path)]),
        fromarray=lambda pixels: pixels,
    )
    monkeypatch.setitem(sys.modules, "PIL", SimpleNamespace(Image=image))
    for panel, out in enumerate(art.panels(["0", "1", "2"])):
        assert (out == art.recolour(blues[panel], panel)).all()


@pytest.mark.parametrize("panel", [0, 1, 2])
def test_recolour_keeps_to_each_panels_parts(panel: int) -> None:
    """On an all-blue picture, points of the real pictures (shares of width and
    height) turn red on the beret, green on the suit, and stay blue elsewhere."""
    np = pytest.importorskip("numpy")
    art = import_module("research.experiments.EXP-0070.classic_art")
    out = art.recolour(np.full((1000, 1000, 3), (41, 192, 248), np.uint8), panel)
    beret, suit, others = (
        ([(0.44, 0.13), (0.55, 0.1), (0.385, 0.25)],
         [(0.3, 0.9), (0.52, 0.66), (0.285, 0.13), (0.705, 0.13)],  # and hair ties
         [(0.44, 0.29), (0.56, 0.29), (0.5, 0.49), (0.08, 0.2), (0.95, 0.9)]),
        ([(0.45, 0.05), (0.54, 0.1), (0.38, 0.2)], [(0.3, 0.9), (0.5, 0.67)],
         [(0.44, 0.34), (0.56, 0.34)]),
        ([(0.2, 0.28), (0.26, 0.28)], [(0.12, 0.8), (0.24, 0.68)],
         [(0.2, 0.47), (0.8, 0.9), (0.7, 0.1), (0.12, 0.15)]),
    )[panel]  # fmt: skip

    def at(points: list[tuple[float, float]]) -> list[list[int]]:
        return [out[int(y * 1000), int(x * 1000)].tolist() for x, y in points]

    assert all(r > 2 * max(g, b) for r, g, b in at(beret))
    assert all(g > max(r, b) for r, g, b in at(suit))
    assert at(others) == [[41, 192, 248]] * len(others)


@pytest.mark.parametrize("value", ["on", "off"])
def test_main_gives_the_ending_the_classic_panels(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, value: str
) -> None:
    """And puts the three files that come back in the image."""
    classic = import_module("research.experiments.EXP-0048.classic")
    art = import_module("research.experiments.EXP-0070.classic_art")
    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    names = (combined.PROGRAM, ending.PACK, "ENDING.Z", *classic.GROWN)
    seen = []
    placed: dict[int | str, bytes] = {}

    def build(files: Any, program: bytes, paths: Any, own: Any, whole: bool) -> Any:
        assert not whole
        assert program == b"merged"
        seen.append((paths, own))
        return {
            combined.PROGRAM: b"program",
            "ENDING.Z": b"ending",
            ending.PACK: b"pack",
        }

    def image(source: Path, output: Path) -> Path:
        output.mkdir()
        (output / combined.build_noop.COMPONENTS[0].filename).touch()
        return output

    class Track:
        def __init__(self, handle: Any) -> None:
            pass

        def replace_file(self, lba: int, stock: bytes, data: bytes) -> None:
            placed[lba] = data

    def append(track: Any, additions: Any, grown: dict[str, bytes]) -> Any:
        placed.update(grown)
        return dict.fromkeys(grown, 0)

    monkeypatch.setattr(reader, "disc_files", lambda *a: dict.fromkeys(names, b""))
    monkeypatch.setattr(arcade, "STOCK_PROGRAM", hashlib.sha256(b"").hexdigest())
    monkeypatch.setattr(arcade, "Track", Track)
    monkeypatch.setattr(combined, "build_components", lambda *a: [])
    monkeypatch.setattr(combined, "merge", lambda *a: {combined.PROGRAM: b"merged"})
    monkeypatch.setattr(combined, "append_files", append)
    monkeypatch.setattr(combined.build_noop, "build_noop", image)
    monkeypatch.setattr(classic, "classic_files", lambda files, poses: {})
    monkeypatch.setattr(ending, "build", build)
    monkeypatch.setattr(art, "panels", lambda paths: ("classic", paths))
    catalog = tmp_path / "catalog.json"
    catalog.write_text(f'{{"files": [{{"path": "{combined.PROGRAM};1", "lsn": 7}}]}}')
    argv = ["build", "s", str(tmp_path / "out"), str(catalog), "w", "p"]
    argv += ["--select-cue", "off", "--classic-cammy", "on"]
    argv += ["--classic-ending", value, "--ending-palettes", "off"]
    monkeypatch.setattr("sys.argv", argv)
    combined.main()
    paths = combined.ENDING_PANELS
    assert seen == [(paths, ("classic", paths) if value == "on" else None)]
    assert placed == {7: b"program", "ENDING.Z": b"ending", ending.PACK: b"pack"}

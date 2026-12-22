"""Builder checks for the CAM-027 --winner-beret option (EXP-0065)."""

import argparse
import sys
from importlib import import_module
from pathlib import Path

import pytest

build_combined = import_module("research.experiments.EXP-0027.build_combined")
NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"


def test_cammy_refuses_the_winner_beret_without_classic() -> None:
    with pytest.raises(ValueError, match="needs classic"):
        build_combined.cammy(
            {}, Path("unused"), "default", demo="final", winner_beret=True
        )


def test_main_refuses_winner_beret_on_without_classic(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", "--classic-cammy", "off"]
    monkeypatch.setattr("sys.argv", [*argv, "--winner-beret", "on"])
    with pytest.raises(SystemExit) as raised:
        build_combined.main()
    assert raised.value.code == 2
    assert "--winner-beret on needs classic Cammy" in capsys.readouterr().err


def test_main_names_select_cue_when_the_winner_beret_was_not_given(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", "--classic-cammy", "off"]
    monkeypatch.setattr("sys.argv", [*argv, "--select-cue", "on"])
    with pytest.raises(SystemExit):
        build_combined.main()
    assert "--select-cue on needs classic Cammy" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("demo", "classic", "given", "want"),
    [
        ("final", None, None, "on"),
        ("final", "on", None, "on"),
        ("final", "off", None, "off"),
        ("skip", None, None, "off"),
        ("final", None, "off", "off"),
    ],
)
def test_winner_beret_follows_the_select_cue_by_default(
    demo: str, classic: str | None, given: str | None, want: str
) -> None:
    names = (
        "cammy_ending",
        "select_cue",
        "map_beret",
        "hud_beret",
        "start_cue",
        "cammy_shin",
        "portrait_beret",
        "figure_colours",
        "pose_berets",
    )
    args = argparse.Namespace(
        cammy_demo=demo,
        classic_cammy=classic,
        winner_beret=given,
        **dict.fromkeys(names),
    )
    build_combined.fill_defaults(args)
    assert args.winner_beret == want


def test_winner_beret_is_off_when_the_select_cue_is_off() -> None:
    names = (
        "cammy_ending",
        "map_beret",
        "hud_beret",
        "start_cue",
        "winner_beret",
        "cammy_shin",
        "portrait_beret",
        "figure_colours",
        "pose_berets",
    )
    args = argparse.Namespace(
        cammy_demo="final", classic_cammy="on", select_cue="off", **dict.fromkeys(names)
    )
    build_combined.fill_defaults(args)
    assert args.winner_beret == "off"


@pytest.mark.parametrize("on", [True, False])
def test_build_components_passes_the_option_to_cammy(
    monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    seen = []
    for name in ("rose", "animation", "music"):
        monkeypatch.setattr(build_combined, name, lambda *a, **k: None)
    monkeypatch.setattr(build_combined, "cammy", lambda *a, **k: seen.append(a[6]))
    build_combined.build_components(
        {}, Path("w"), Path("p"), "combined", winner_beret=on
    )
    assert seen == [on]


@pytest.mark.parametrize("on", [True, False])
def test_the_option_reaches_the_winner_pack(
    monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    """cammy() builds the pack from winner_cells' cells and patches it."""
    if not NWD.exists():
        pytest.skip("needs the NWD assembler")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    winner = import_module("research.experiments.EXP-0065.winner_beret")
    files = dict.fromkeys((arcade.CLDEMOW, arcade.BISON_PACK), b"")
    files[build_combined.PROGRAM] = b"program"
    portrait = Path(arcade.__file__)  # any file: portrait_cells is a stub
    monkeypatch.setattr(arcade, "check_frame_offset", lambda data: None)
    monkeypatch.setattr(arcade, "portrait_cells", lambda *a: "cells")
    monkeypatch.setattr(arcade, "build_pack", lambda pack, program, c: (c, []))
    monkeypatch.setattr(winner, "winner_cells", lambda c: c + " moved")
    monkeypatch.setattr(winner, "patch_pack", lambda pack, program: pack + " patched")
    seen = []

    def stop(program: bytes) -> None:
        frame = sys._getframe(1)
        seen.append(frame.f_locals["pack"])
        raise LookupError

    monkeypatch.setattr(arcade, "pack_transfers", stop)
    with pytest.raises(LookupError):
        build_combined.cammy(
            files, portrait, "default", demo="final", classic=True, winner_beret=on
        )
    assert seen == ["cells moved patched" if on else "cells"]


changes = import_module("research.experiments.EXP-0065.changes")


def test_changes_finds_each_differing_run() -> None:
    old, new = bytes([0, 1, 2, 3, 4, 5]), bytes([9, 1, 7, 7, 4, 8])
    assert changes.runs(old, new) == [(0, 1), (2, 4), (5, 6)]
    assert changes.runs(old, old) == []


def test_entry_scan_finds_branches_and_words_and_skips_pool_data() -> None:
    scan = import_module("research.experiments.EXP-0065.entry_scan")
    data = bytearray(0x30000)

    def put(address: int, value: bytes) -> None:
        data[address - scan.BASE : address - scan.BASE + len(value)] = value

    # bra at 0x0602A000 -> 0x0602A9F4: disp = (0x9F4 - 0x004) / 2 = 0x4F8.
    put(0x0602A000, (0xA000 | 0x4F8).to_bytes(2, "big"))
    put(0x0602A100, (0x0602AA80).to_bytes(4, "big"))  # a pointer into block B
    # A mov.l literal that happens to decode as bra -> block A is pool data.
    put(0x0602A200, (0xD000).to_bytes(2, "big"))  # mov.l @(0,PC): 0x0602A204
    put(0x0602A204, (0xA000 | 0x3F8).to_bytes(2, "big"))  # -> 0x0602A9F8
    found = scan.hits(bytes(data))
    assert (0x0602A000, "branch", 0x0602A9F4) in found
    assert (0x0602A100, "word", 0x0602AA80) in found
    assert (0x0602A204, "pool", 0x0602A9F8) in found


def test_entry_scan_refuses_a_file_without_the_loader_entries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scan = import_module("research.experiments.EXP-0065.entry_scan")
    empty = tmp_path / "0.BIN"
    empty.write_bytes(b"")
    monkeypatch.setattr("sys.argv", ["entry_scan.py", str(empty)])
    with pytest.raises(SystemExit, match="missing entries"):
        scan.main()


def test_sectors_counts_differing_bytes_per_sector() -> None:
    import io

    sectors = import_module("research.experiments.EXP-0065.sectors")
    size = sectors.SECTOR
    a = bytearray(size * 3)
    b = bytearray(a)
    b[5] = b[16] = b[17] = 1
    b[2 * size + 2100] = 9
    assert sectors.differing(io.BytesIO(a), io.BytesIO(b)) == {0: (2, 3), 2: (0, 1)}
    with pytest.raises(ValueError):
        sectors.differing(io.BytesIO(a), io.BytesIO(b + b"x"))

"""Checks for the palettes beside Cammy's ending panels (CAM-034, EXP-0071)."""

import argparse
import hashlib
import struct
from importlib import import_module
from typing import Any

import pytest

from tests.unit.test_exp0070_classic_ending import STOCK, combined, ending


def short_panels() -> list[Any]:
    """Panels whose first palette has 14 colours, as the quantizer may give."""
    tiles = ending.PANEL_COLS * ending.PANEL_ROWS
    palettes = [[0x8001] * 14] + [[0x8002] * 15] * (ending.PANEL_PALETTES - 1)
    return [(palettes, [0] * tiles, [[1] * 256] * tiles)] * 3


def test_other_palettes_stay_in_place() -> None:
    stock = [
        (d, struct.pack(f">{s // 2}H", *(i % 0xFFFF for i in range(s // 2))))
        for s, d in STOCK
    ]
    colours = ending.panel_chunks(stock, short_panels(), True)[2][1]
    before = stock[2][1]
    assert len(colours) == len(before)
    mine = ending.FREE_BANKS[: 3 * ending.PANEL_PALETTES]
    for bank in range(128):
        at = bank * 32
        if bank not in mine:
            assert colours[at : at + 32] == before[at : at + 32]
    first = mine[0] * 32
    want = struct.pack(">15H", 0x8000, *[0x8001] * 14) + b"\0\0"
    assert colours[first : first + 32] == want
    # The older images are rebuilt with the shift: three short palettes.
    assert len(ending.panel_chunks(stock, short_panels(), False)[2][1]) == (
        len(before) + 6
    )


@pytest.mark.parametrize("own", ["on", "off"])
@pytest.mark.parametrize("given", [None, "on", "off"])
def test_the_option_follows_the_ending(own: str, given: str | None) -> None:
    names = "map_beret hud_beret start_cue winner_beret portrait_beret select_cue"
    names += " figure_colours pose_berets cammy_shin classic_ending confirm_beret"
    args = argparse.Namespace(
        cammy_demo="final",
        classic_cammy=None,
        cammy_ending=own,
        ending_palettes=given,
        **dict.fromkeys(names.split()),
    )
    combined.fill_defaults(args)
    assert args.ending_palettes == (given or own)


def test_main_refuses_it_without_the_ending(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", "--cammy-ending", "off"]
    monkeypatch.setattr("sys.argv", [*argv, "--ending-palettes", "on"])
    with pytest.raises(SystemExit):
        combined.main()
    want = "--ending-palettes on needs --cammy-ending on"
    assert want in capsys.readouterr().err


@pytest.mark.parametrize("value", ["on", "off"])
def test_build_passes_it_to_the_pack(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """main() to ending.build() to build_pack()."""
    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    arcade = import_module("research.experiments.EXP-0025.build_arcade")
    names = (combined.PROGRAM, ending.PACK, "ENDING.Z")
    seen = []

    def build_pack(*args: Any) -> Any:
        seen.append(args[4])
        return b"", b"", b"", None

    monkeypatch.setattr(reader, "disc_files", lambda *a: dict.fromkeys(names, b""))
    monkeypatch.setattr(arcade, "STOCK_PROGRAM", hashlib.sha256(b"").hexdigest())
    monkeypatch.setattr(combined, "build_components", lambda *a: [])
    monkeypatch.setattr(combined, "merge", lambda *a: {combined.PROGRAM: b""})
    monkeypatch.setattr(ending, "panel_tiles", lambda *a: None)
    monkeypatch.setattr(ending, "build_pack", build_pack)
    monkeypatch.setattr(ending, "patch_ending", lambda *a: (b"", {}, 0))
    monkeypatch.setattr(ending, "patch_program", lambda *a: b"")
    argv = ["build", "s", "o", "missing", "w", "p", "--classic-cammy", "off"]
    monkeypatch.setattr("sys.argv", [*argv, "--ending-palettes", value])
    # Past the options, main opens the catalogue, which does not exist.
    with pytest.raises(FileNotFoundError):
        combined.main()
    assert seen == [value == "on"]

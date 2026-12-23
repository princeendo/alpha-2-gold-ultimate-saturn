"""Builder checks for the --portrait-beret option (EXP-0067)."""

import argparse
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest

combined = import_module("research.experiments.EXP-0027.build_combined")


def test_cammy_refuses_the_portrait_beret_without_classic() -> None:
    with pytest.raises(ValueError, match="VS and exchange beret needs classic"):
        combined.cammy({}, Path("x"), "default", demo="final", portrait_beret=True)


def test_main_refuses_the_portrait_beret_without_classic(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", "--classic-cammy", "off"]
    monkeypatch.setattr("sys.argv", [*argv, "--portrait-beret", "on"])
    with pytest.raises(SystemExit):
        combined.main()
    assert "--portrait-beret on needs classic Cammy" in capsys.readouterr().err


@pytest.mark.parametrize("cue", ["on", "off"])
@pytest.mark.parametrize("given", [None, "on", "off"])
def test_portrait_beret_follows_the_select_cue(cue: str, given: str | None) -> None:
    names = "cammy_ending map_beret hud_beret start_cue winner_beret cammy_shin"
    names += " figure_colours pose_berets classic_ending ending_palettes"
    names += " confirm_beret"
    args = argparse.Namespace(
        cammy_demo="final",
        classic_cammy=None,
        select_cue=cue,
        portrait_beret=given,
        **dict.fromkeys(names.split()),
    )
    combined.fill_defaults(args)
    assert args.portrait_beret == (given or cue)


@pytest.mark.parametrize("on", [True, False])
def test_build_components_passes_the_option_to_cammy(
    monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    seen = []
    for name in ("rose", "animation", "music"):
        monkeypatch.setattr(combined, name, lambda *a, **k: None)
    monkeypatch.setattr(combined, "cammy", lambda *a, **k: seen.append(a[8]))
    combined.build_components({}, Path("w"), Path("p"), "combined", portrait_beret=on)
    assert seen == [on]


def test_main_names_the_option_that_was_given(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", "--classic-cammy", "off"]
    argv += ["--select-cue", "on", "--winner-beret", "off"]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit):
        combined.main()
    assert "error: --select-cue on needs classic Cammy" in capsys.readouterr().err


@pytest.mark.parametrize("on", [True, False])
def test_the_option_reaches_the_exchange_pack(
    monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    """cammy() lays out demo_cells' cells and ships demo_colours' pack."""
    catalog = Path("local/evidence/EXP-0003/track1-files.json")
    source = Path(
        "local/disc_images/saturn_gold_us/"
        "Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
    )
    portrait = Path("local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin")
    if not (catalog.exists() and source.exists() and portrait.exists()):
        pytest.skip("needs the pinned source disc and portrait under local/")
    if not (
        Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
    ).exists():
        pytest.skip("needs the NWD assembler")
    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    demo = import_module("research.experiments.EXP-0042.demo_pack")
    face = import_module("research.experiments.EXP-0067.portrait_beret")
    files = reader.disc_files(catalog, combined.WANTED)
    laid, own_layout = [], demo.own_layout

    def spy(cells: Any) -> Any:
        laid.append({palette for _, _, palette, _ in cells})
        return own_layout(cells)

    monkeypatch.setattr(demo, "own_layout", spy)
    built = combined.cammy(
        files, portrait, "default", demo="final", classic=True, portrait_beret=on
    ).additions
    consts = import_module("research.experiments.EXP-0042.constants")
    (pack,) = (data for name, data, _ in built if name == consts.CAMMY_PACK)
    blob = face.win.classic_blob(files[combined.PROGRAM])
    assert [face.DEMO_PALETTE in palettes for palettes in laid] == [on]
    assert (blob in pack) == on

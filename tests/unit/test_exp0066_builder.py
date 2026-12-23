"""Builder checks for the CAM-010 --cammy-shin option (EXP-0066)."""

import argparse
from importlib import import_module
from pathlib import Path

import pytest

build_combined = import_module("research.experiments.EXP-0027.build_combined")


def test_cammy_refuses_the_shin_check_without_the_final_demo() -> None:
    with pytest.raises(ValueError, match="needs --cammy-demo final"):
        build_combined.cammy({}, Path("unused"), "default", demo="skip", shin=True)


def test_main_refuses_cammy_shin_on_without_the_final_demo(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", "--cammy-demo", "skip"]
    monkeypatch.setattr("sys.argv", [*argv, "--cammy-shin", "on"])
    with pytest.raises(SystemExit) as raised:
        build_combined.main()
    assert raised.value.code == 2
    assert "--cammy-shin on needs --cammy-demo final" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("demo", "given", "want"),
    [("final", None, "on"), ("skip", None, "off"), ("final", "off", "off")],
)
def test_cammy_shin_follows_the_final_demo_by_default(
    demo: str, given: str | None, want: str
) -> None:
    names = ("cammy_ending", "select_cue", "map_beret", "hud_beret", "start_cue")
    args = argparse.Namespace(
        cammy_demo=demo,
        classic_cammy="off",
        cammy_shin=given,
        winner_beret=None,
        portrait_beret=None,
        figure_colours=None,
        pose_berets=None,
        confirm_beret=None,
        classic_ending=None,
        ending_palettes=None,
        **dict.fromkeys(names),
    )
    build_combined.fill_defaults(args)
    assert args.cammy_shin == want


def test_the_option_reaches_the_built_guard() -> None:
    """cammy() with shin on and off differs only in the guard's 4 bytes."""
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
    files = reader.disc_files(catalog, build_combined.WANTED)
    program = {
        shin: build_combined.cammy(
            files, portrait, "default", demo="final", shin=shin
        ).files[build_combined.PROGRAM]
        for shin in (True, False)
    }
    at = 0x0600BCD0 - 0x06008000
    assert program[True][at : at + 4] == bytes.fromhex("00090009")
    assert program[False][at : at + 4] == bytes.fromhex("881E8903")
    assert program[True][:at] == program[False][:at]
    assert program[True][at + 4 :] == program[False][at + 4 :]


@pytest.mark.parametrize("shin", [True, False])
def test_build_components_passes_the_option_to_cammy(
    monkeypatch: pytest.MonkeyPatch, shin: bool
) -> None:
    seen = []
    for name in ("rose", "animation", "music"):
        monkeypatch.setattr(build_combined, name, lambda *a, **k: None)
    monkeypatch.setattr(build_combined, "cammy", lambda *a, **k: seen.append(a[7]))
    build_combined.build_components(
        {}, Path("w"), Path("p"), "combined", cammy_shin=shin
    )
    assert seen == [shin]


@pytest.mark.parametrize(("given", "want"), [(None, True), ("off", False)])
def test_main_passes_the_option_to_build_components(
    monkeypatch: pytest.MonkeyPatch, given: str | None, want: bool
) -> None:
    catalog = Path("local/evidence/EXP-0003/track1-files.json")
    track = Path(
        "local/disc_images/saturn_gold_us/"
        "Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
    )
    if not (catalog.exists() and track.exists()):
        pytest.skip("needs the pinned catalog and source disc under local/")
    seen = []

    def stop(*args: object) -> None:
        seen.append(args[12])
        raise SystemExit(0)

    monkeypatch.setattr(build_combined, "build_components", stop)
    argv = ["build", "local/disc_images/saturn_gold_us", "o", str(catalog), "w", "p"]
    if given:
        argv += ["--cammy-shin", given]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit):
        build_combined.main()
    assert seen == [want]


def test_main_accepts_the_skipped_demo(monkeypatch: pytest.MonkeyPatch) -> None:
    """``--cammy-demo skip`` turns the option off, so main goes on to the disc."""
    reader = import_module("research.experiments.EXP-0009.analyze_residency")

    def disc_files(*args: object) -> None:
        raise LookupError

    monkeypatch.setattr(reader, "disc_files", disc_files)
    argv = ["build", "s", "o", "c", "w", "p", "--cammy-demo", "skip"]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(LookupError):
        build_combined.main()

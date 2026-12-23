"""Builder checks for the --figure-colours option (EXP-0068)."""

import argparse
from importlib import import_module

import pytest

combined = import_module("research.experiments.EXP-0027.build_combined")


@pytest.mark.parametrize(
    "given, named",
    [
        (["--figure-colours", "on"], "--figure-colours"),
        (["--select-cue", "on"], "--select-cue"),
    ],
)
def test_main_refuses_the_figure_without_classic(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    given: list[str],
    named: str,
) -> None:
    argv = ["build", "s", "o", "c", "w", "p", "--classic-cammy", "off"]
    argv += ["--winner-beret", "off", "--portrait-beret", "off", *given]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit):
        combined.main()
    assert f"error: {named} on needs classic Cammy" in capsys.readouterr().err


@pytest.mark.parametrize("cue", ["on", "off"])
@pytest.mark.parametrize("given", [None, "on", "off"])
def test_figure_colours_follow_the_select_cue(cue: str, given: str | None) -> None:
    names = "cammy_ending map_beret hud_beret start_cue winner_beret portrait_beret"
    names += " pose_berets classic_ending ending_palettes confirm_beret"
    args = argparse.Namespace(
        cammy_demo="final",
        classic_cammy=None,
        select_cue=cue,
        cammy_shin=None,
        figure_colours=given,
        **dict.fromkeys(names.split()),
    )
    combined.fill_defaults(args)
    assert args.figure_colours == (given or cue)

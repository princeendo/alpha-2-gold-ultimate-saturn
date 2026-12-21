"""Builder checks for the --portrait-beret option (EXP-0067)."""

import argparse
from importlib import import_module
from pathlib import Path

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
    args = argparse.Namespace(
        cammy_demo="final",
        classic_cammy=None,
        select_cue=cue,
        portrait_beret=given,
        **dict.fromkeys(names.split()),
    )
    combined.fill_defaults(args)
    assert args.portrait_beret == (given or cue)

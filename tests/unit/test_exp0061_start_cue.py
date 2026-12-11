"""Synthetic checks for the CAM-024 Start-press sound (EXP-0061)."""

from importlib import import_module
from pathlib import Path

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
cue = import_module("research.experiments.EXP-0061.start_cue")
SITE = 0x0608B310  # where the change step sits in the real grown SELECT.Z


def grown() -> bytes:
    data = bytearray(cue.GROWN_SIZE)
    at = SITE - cue.BASE
    data[at : at + 6] = cue.CHANGE_STEP
    return bytes(data)


def test_build_hooks_the_step_and_appends_the_cue() -> None:
    select = grown()
    built = cue.build(select)
    at = SITE - cue.BASE
    assert built[at : at + 6] == bytes.fromhex("B188 22C0 0009")  # bsr 0x0608B624
    assert built[:at] == select[:at]
    assert built[at + 6 : len(select)] == select[at + 6 :]
    assert built[len(select) :] == cue.cue(0x0608B624)
    assert cue.BASE + len(built) <= cue.FREE_END


def test_cue_sets_the_copy_flag_first_and_calls_the_stock_request() -> None:
    code = cue.cue(0x0608B624)
    assert code[:6] == bytes.fromhex("6103 E0FF 80E3")  # old key saved, +3 = FF
    assert code[-8:] == bytes.fromhex("06053974 06019160")


def test_build_refuses_other_files() -> None:
    with pytest.raises(ValueError):
        cue.build(bytes(cue.GROWN_SIZE))  # no change step
    with pytest.raises(ValueError):
        cue.build(grown() + b"\0\0")  # not the grown size
    twice = bytearray(grown())
    twice[cue.EXT - cue.BASE : cue.EXT - cue.BASE + 6] = cue.CHANGE_STEP
    with pytest.raises(ValueError):
        cue.build(bytes(twice))

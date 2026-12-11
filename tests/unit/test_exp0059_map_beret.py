"""Synthetic checks for the CAM-019 map-beret dispatcher (EXP-0059)."""

from importlib import import_module
from pathlib import Path

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
beret = import_module("research.experiments.EXP-0059.map_beret")
bh = beret.bh


def test_dispatcher_fits_the_cave_and_keeps_the_literals() -> None:
    beret.check()
    assert len(beret.dispatcher()) == 64


def test_build_replaces_only_b2() -> None:
    at = bh.DISPATCH - beret.PROGRAM_BASE
    program = bytes(at) + bh.dispatcher() + b"\xaa" * 16
    built = beret.build(program)
    assert built[:at] == bytes(at)
    assert built[at : at + 64] == beret.dispatcher()
    assert built[at + 64 :] == b"\xaa" * 16


def test_build_refuses_other_bytes() -> None:
    at = bh.DISPATCH - beret.PROGRAM_BASE
    with pytest.raises(ValueError):
        beret.build(bytes(at + 64))

"""Synthetic checks for the CAM-020 HUD-beret rewrite (EXP-0060)."""

from importlib import import_module
from pathlib import Path

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
hud = import_module("research.experiments.EXP-0060.hud_beret")


def test_blocks_fit_and_table_matches_stock_calls() -> None:
    hud.check()


def test_build_refuses_other_bytes() -> None:
    with pytest.raises(ValueError):
        hud.build(bytes(0x50000))


def test_build_writes_only_the_three_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    program = bytes(range(256)) * 0x500
    stock = b"".join(b for _, b in hud.stock_blocks(program))
    monkeypatch.setattr(hud, "STOCK_SHA256", hud.hashlib.sha256(stock).hexdigest())
    built = hud.build(program)
    changed = {i for i in range(len(program)) if built[i] != program[i]}
    allowed = set()
    for lo, new in hud.blocks():
        at = lo - hud.PROGRAM_BASE
        allowed |= set(range(at, at + len(new)))
        assert built[at : at + len(new)] == new
    assert changed <= allowed

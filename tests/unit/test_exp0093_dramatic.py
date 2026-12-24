"""Dramatic Battle's patches, on synthetic data (EXP-0093)."""

import struct
from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
mode = import_module("research.experiments.EXP-0093.dramatic")


def test_resident_code_fits_and_its_tables_are_whole() -> None:
    code, at = mode.resident()

    def longs(label: str, count: int) -> tuple[int, ...]:
        return struct.unpack_from(f">{count}I", code, at[label] - mode.CAVE)

    rows, starts = longs("rows", 8), longs("starts", 8)
    assert rows[mode.ROW] == at["row"] and starts[mode.ROW - 1] == at["drama"]
    assert starts[mode.ROW - 2] == at["akuma"]
    assert len(set(rows)) == 8
    # The row that is allowed has the size of the refusal it replaces.
    assert at["open"] - at["row"] == at["rows"] - at["open"] == 12


def test_every_hook_can_be_taken_out_again() -> None:
    ram, hooks = mode.area()
    assert set(hooks) == set(mode.STOCK)
    assert all(hooks[address] != mode.STOCK[address] for address in hooks)
    first = mode.base.FREE[0]
    inside = [v for v in hooks.values() if first <= v < first + len(ram)]
    assert len(inside) == len(hooks)


def test_unexpected_files_are_refused() -> None:
    code, at = mode.resident()
    with pytest.raises(ValueError, match="unexpected bytes"):
        mode.patch_program(bytes(0x50000), code, at)
    with pytest.raises(ValueError, match="unexpected bytes"):
        mode.patch_select(bytes(0x10000), at["select_name"])


@pytest.mark.parametrize("flag", [0, 1])
@pytest.mark.parametrize(
    ("hook", "stock"),
    [("opponent", 0x0600BCBC), ("fighters", 0x0600DE04), ("stage", 0x0600DC98)],
)
def test_other_modes_load_as_before(flag: int, hook: str, stock: int) -> None:
    code, at = mode.resident()
    cpu = Cpu(code, mode.CAVE, {mode.G + mode.FLAG: flag})
    cpu.r = list(range(100, 116))
    before = cpu.r.copy()
    assert cpu.run(at[hook]) == stock
    assert not cpu.stores and cpu.r[4:] == before[4:]
    if hook == "opponent":  # the guard there calls the caller's r3
        assert cpu.r[3] == before[3]

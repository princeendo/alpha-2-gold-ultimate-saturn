"""The public disc's empty files of Linn's (LIN-021, EXP-0168)."""

from importlib import import_module

import pytest

from tests.unit.sh2_cpu import Cpu

empty = import_module("research.experiments.EXP-0168.empty")
BACK = 0x06000000


def test_empty_files_hold_only_their_start() -> None:
    files = empty.files("test")
    assert {name: len(data) for name, data in files.items()} == empty.SIZES
    for name in ("LINN.Z", "LINS.Z"):
        data = files[name]
        assert int.from_bytes(data[4:8], "big") == empty.number(name, "test")
        assert data[0x14:0x18] == bytes(4)  # not filled, and no theme
        assert not any(data[0x40:])
    assert not any(files["S3F0.MUS"]) and not any(files["S3F1.MUS"])


def test_numbers_differ_by_file_and_release() -> None:
    names = [("LINN.Z", "a"), ("LINS.Z", "a"), ("LINN.Z", "b"), ("LINS.Z", "b")]
    assert len({empty.number(*name) for name in names}) == 4
    assert all(empty.number(*name) for name in names)


@pytest.mark.parametrize(
    "name, at, entry",
    [("LINN.Z", 0x22600000, 0)]
    + [("LINS.Z", 0x22700000, entry) for entry in (0, 8, 0xC, 0x10)],
)
def test_an_empty_entry_returns_and_writes_nothing(
    name: str, at: int, entry: int
) -> None:
    cpu = Cpu(empty.files("test")[name][:0x40], at, {})
    cpu.pr = BACK
    assert cpu.run(at + entry) == BACK
    assert cpu.stores == {}


def test_a_full_file_must_have_the_empty_ones_size() -> None:
    empty.check({"LINN.Z": bytes(empty.SIZES["LINN.Z"])})
    with pytest.raises(ValueError, match=r"LINN\.Z"):
        empty.check({"LINN.Z": bytes(4)})

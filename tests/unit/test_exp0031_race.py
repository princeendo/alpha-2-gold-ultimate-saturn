"""Synthetic checks for the EXP-0031 stage-overlay race fix."""

from importlib import import_module

import pytest

race = import_module("research.experiments.EXP-0031.build_race")
combined = import_module("research.experiments.EXP-0027.build_combined")


def words(*values: int) -> bytes:
    return b"".join(v.to_bytes(2, "big") for v in values)


# A synthetic window in the stock shape: the fixed instructions, filler
# arithmetic (add #1,r2 = 0x7201) for the rest, and one internal forward
# bf from word 24 to word 50.
def window() -> list[int]:
    w = [0x7201] * race.WORDS
    w[0:3] = race.INCREMENT
    w[3:7] = race.INDEX2
    w[7:10] = race.BUMP
    w[10:14] = race.INDEX4
    w[14] = race.TABLE_LOADS[0]
    w[15:19] = race.INDEX2
    w[24] = 0x8B00 | (50 - 24 - 2)  # bf to word 50
    w[59:63] = race.STORE
    return w


def overlay(w: list[int]) -> bytes:
    data = bytearray(b"\x00\x09" * 0x900)  # nop filler
    offset = race.WINDOWS["ST07.Z"]
    data[offset - 2 : offset] = words(race.SKIP)
    data[offset : offset + 2 * race.WORDS] = words(*w)
    return bytes(data)


def test_masked_window_keeps_length_and_order() -> None:
    w = window()
    new = race.patch_window(words(*w))
    n = [int.from_bytes(new[i : i + 2], "big") for i in range(0, len(new), 2)]
    assert len(n) == race.WORDS
    assert n[0:4] == list(race.MASK)
    assert n[4:14] == w[0:10]
    assert n[14:17] == [race.SHLL, w[14], race.SHLR]
    assert n[17:61] == w[19:63]
    assert n[61:63] == [race.RESTORE, race.NOP]
    # The kept block moves as one, so the internal branch keeps its target.
    assert n[24 - 2] == w[24]
    assert n[50 - 2] == w[50]


def test_overlay_changes_only_its_window() -> None:
    stock = overlay(window())
    patched = race.patch_overlay("ST07.Z", stock)
    offset = race.WINDOWS["ST07.Z"]
    assert len(patched) == len(stock)
    assert patched[:offset] == stock[:offset]
    end = offset + 2 * race.WORDS
    assert patched[end:] == stock[end:]


@pytest.mark.parametrize(
    ("index", "value", "message"),
    [
        (1, 0x7302, "unexpected race window"),  # count += 2
        (12, 0x7002, "unexpected race window"),  # a different index
        (14, 0x051F, "unexpected race window"),  # another table load
        (30, 0xD001, "PC-relative"),  # mov.l @(disp,pc) in the kept block
        (30, 0x8B7F, "leaves the kept block"),  # bf past the window
    ],
)
def test_unexpected_windows_are_refused(index: int, value: int, message: str) -> None:
    w = window()
    w[index] = value
    with pytest.raises(ValueError, match=message):
        race.patch_window(words(*w))


def test_missing_skip_branch_and_double_patch_are_refused() -> None:
    stock = overlay(window())
    with pytest.raises(ValueError, match="race window"):
        race.patch_overlay("ST07.Z", race.patch_overlay("ST07.Z", stock))
    data = bytearray(stock)
    offset = race.WINDOWS["ST07.Z"]
    data[offset - 2 : offset] = words(0x0009)
    with pytest.raises(ValueError, match="skip branch"):
        race.patch_overlay("ST07.Z", bytes(data))


def test_builder_lists_the_same_stages() -> None:
    assert combined.STAGE_FILES == race.STAGES
    assert set(race.STAGES) <= combined.WANTED

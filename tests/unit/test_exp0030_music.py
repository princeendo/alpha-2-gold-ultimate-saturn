"""Synthetic checks for the CAM-004 Arcade stage-music edit."""

from importlib import import_module

import pytest

music = import_module("research.experiments.EXP-0030.build_music")
combined = import_module("research.experiments.EXP-0027.build_combined")

BASE = music.PROGRAM_BASE


def program_fixture() -> bytes:
    data = bytearray(b"\xff" * (0x0601F900 - BASE))
    for address, value in (
        music.STOCK_CONTEXT,
        (music.BRANCH, music.STOCK_BRANCH),
        music.STOCK_TAIL,
    ):
        data[address - BASE : address - BASE + len(value)] = value
    return bytes(data)


def changed(before: bytes, after: bytes) -> set[int]:
    pairs = enumerate(zip(before, after, strict=True))
    return {BASE + i for i, (a, b) in pairs if a != b}


def test_edit_changes_only_the_hook_and_the_routine() -> None:
    stock = program_fixture()
    patched = music.patch_program(stock)
    hook = set(range(music.BRANCH, music.BRANCH + len(music.HOOK)))
    cave = set(range(music.CAVE, music.CAVE + len(music.CODE)))
    assert changed(stock, patched) <= hook | cave
    tail, tail_bytes = music.STOCK_TAIL
    assert patched[tail - BASE : tail - BASE + len(tail_bytes)] == tail_bytes
    assert music.CAVE + len(music.CODE) <= music.CAVE_END


def test_hook_literal_points_at_the_routine_and_branches_rejoin_stock() -> None:
    patched = music.patch_program(program_fixture())
    literal = int.from_bytes(patched[0x0601F8D8 - BASE : 0x0601F8DC - BASE], "big")
    assert literal == music.CAVE

    def at(address: int, length: int) -> bytes:
        return bytes(patched[address - BASE : address - BASE + length])

    # mov.l @(0x0601F8D8),r0 is D002: (0x0601F8CC & ~3) + 4 + 4 * 2.
    assert at(music.BRANCH, 2) == bytes.fromhex("D002")
    # bf to 0x0601F8E6 (stage word): 0x0601F8D2 + 4 + 2 * 8.
    # bra to 0x0601F8EA (index 20): 0x0601F8D4 + 4 + 2 * 9; slot mov #20,r11.
    assert at(0x0601F8D2, 6) == bytes.fromhex("8B08A009EB14")


def test_edit_refuses_unexpected_original_bytes() -> None:
    with pytest.raises(ValueError, match="stage music branch"):
        music.patch_program(music.patch_program(program_fixture()))
    taken = bytearray(program_fixture())
    taken[music.CAVE - BASE] = 0
    with pytest.raises(ValueError, match="music cave"):
        music.patch_program(bytes(taken))


def test_routine_is_outside_every_other_combined_block() -> None:
    probe, wrapper = combined.LAYOUTS["combined"]
    others = [
        (0x0600B990, 52),
        (0x0600B9C4, 56),
        (0x0600BA00, 416),
        (probe, 56),
        (wrapper, 116),
        (0x0600BD00, 308),
        (0x0600BF10, 44),
        (0x0600BF40, 164),
        (0x0600BFE4, 28),
    ]
    end = music.CAVE + len(music.CODE)
    for start, length in others:
        assert end <= start or start + length <= music.CAVE


def test_builder_offers_both_music_rules_and_defaults_to_stage() -> None:
    assert combined.CAMMY_MUSIC == ("stage", "theme")

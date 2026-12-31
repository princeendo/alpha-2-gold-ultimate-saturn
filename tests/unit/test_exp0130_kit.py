"""Synthetic checks of the move kit (EXP-0130)."""

import struct
from importlib import import_module
from types import SimpleNamespace
from typing import Any

import pytest

kits = import_module("research.experiments.EXP-0130.kit")
overlay = import_module("research.experiments.EXP-0128.linn_overlay")
a2 = import_module("research.experiments.EXP-0127.option_a2")


def kit() -> Any:
    base = overlay.BASES
    size = 0xF000
    one, two = (struct.pack(">I", b) + bytes(size - 4) for b in base)
    pictures = {(1, ""): 0x10, (1, "h"): 0x20}
    frames = SimpleNamespace(
        at={k: kits.FRAME_BASE + v for k, v in pictures.items()},
        entry=lambda key: pictures[key],
    )
    return kits.Kit(overlay.Overlay(one, two), frames)


def test_an_animation_is_found_by_its_number_and_split() -> None:
    k = kit()
    number = k.animation([(3, 7, (1, ""), 5), (9, 0, (1, "h"), 6)], loop=1)
    at = k.record(number, 0)
    assert struct.unpack_from(">HHhhHH", k.o.data, at) == (3, 7, 0x10, 0, 0, 5)
    assert struct.unpack_from(">HHhhHH", k.o.data, at + 12) == (
        *(9, 0x8000, 0x20, -1, 0, 6),
    )
    k.split(number, 0, [(1, "h"), (2, "")])
    steps = [
        struct.unpack_from(">HHh", k.o.data, k.record(number, n)) for n in range(3)
    ]
    assert steps == [(1, 7, 0x20), (2, 7, 0x10), (9, 0x8000, 0x20)]


def test_an_attack_keeps_what_is_not_asked_for() -> None:
    stock = bytes(range(0xA0, 0xC0))
    out = kits.attack(stock, (-40, 50, 20, 10), damage=9, serial=3)
    assert struct.unpack_from(">4h", out) == (-40, 50, 20, 10)
    changed = {i for i in range(8, 32) if out[i] != stock[i]}
    assert changed == {8, 18, 26}
    assert (out[8], out[18], out[26]) == (0x80 | 9, 0x80 | 3, 0x80 | 9)


def test_each_hit_of_a_move_may_follow_the_ones_before() -> None:
    hits = [kits.attack(bytes(32), (0, 0, 1, 1), serial=n + 1) for n in range(3)]
    assert [h[24] for h in hits] == [0, 1, 2]
    special = kits.attack(bytes(32), (0, 0, 1, 1), special=True)
    assert special[8] == special[26] == 0x80 and special[20:24] == b"\1\2\0\x83"
    plain = kits.attack(special, (0, 0, 1, 1), damage=2, special=False)
    assert plain[8] == plain[26] == 2 and plain[20] == 0  # no life for a block


def test_a_warning_is_in_the_box_before_the_hit() -> None:
    k = kit()
    at = kits.BOXES + 16 * k.box(0, 0x64C0, head=4)
    assert k.o.data[at : at + 16] == b"\4" + bytes(5) + b"\x64\xc0" + bytes(8)


def test_motions_and_shots_are_in_pixels() -> None:
    k = kit()
    assert k.motion(3) == kits.MOTION and k.motion(2, -0.5, 7, -0.25) == kits.MOTION + 1
    assert struct.unpack(">4i", k.motions[1]) == (0x20000, -0x8000, 0x70000, -0x4000)
    row = kits.Shot(60, 88, 63, 14).row()
    assert len(row) == 16
    assert struct.unpack(">iihhBBBx", row) == (
        14 << 16,
        0,
        88,
        63,
        kits.KEEP_PICTURE,
        60,
        0,
    )


def test_half_a_turn_keeps_the_middle() -> None:
    x, y, rows = a2.edit(-8, -4, [[2] * 16 for _ in range(8)], "d")
    size = len(rows)
    assert x + size / 2 == pytest.approx(0, abs=1)
    assert y + size / 2 == pytest.approx(0, abs=1)
    middle = size // 2
    assert rows[middle - 4][middle - 4] == 2 and rows[middle - 4][middle + 4] == 0


def test_a_sounds_mark_is_not_a_shots_nor_a_motions() -> None:
    assert kits.say(kits.FIRST_SOUND) - 1 == kits.SOUND
    assert kits.say(0x76) < kits.MOTION
    for sound in (kits.FIRST_SOUND - 1, 0x77):
        with pytest.raises(ValueError):
            kits.say(sound)


def test_her_shots_have_kinds_of_their_own() -> None:
    k = kit()
    data = k.o.data
    address = k.o.address
    for at, value in (
        (kits.TABLE + 0x54, address(kits.SHOT_ANIMATIONS)),
        (0xE834, address(0x2EFC)),
        (0xE840, address(0x3038)),
        (0x14C, 0x0600C210),
        (0x154, 0x0600C254),
    ):
        struct.pack_into(">I", data, at, value)
    for i in range(54):
        struct.pack_into(">I", data, kits.SHOT_ANIMATIONS + 4 * i, address(0))
    data[0x16D6:0x16D8], data[0x205A:0x205C] = b"\xe0\x04", b"\xe0\x15"
    fire = kits.Armoury(k).fire() - address(0)
    assert struct.unpack_from(">I", data, 0x14C)[0] == 0x0600C200 + 4 * 0x24
    assert struct.unpack_from(">I", data, 0x154)[0] == 0x0600C200 + 4 * 0x35
    assert (data[0x16D7], data[0x205B]) == (0x24, 0x35)
    # The game's tables of what a shot does have 32 rows (EXP-0146).
    assert all(new & 0x1F == old for old, new, *_ in kits.OWN_KINDS)
    assert b"\xe1\x24" in data[fire:] and b"\xe1\x04" not in data[fire : fire + 0x60]

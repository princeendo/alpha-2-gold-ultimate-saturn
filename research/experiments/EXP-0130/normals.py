"""Linn's normals: boxes that fit her blade and legs, slash trails, and forward with HP,
the Quick-Draw Shot (LIN-004, EXP-0130). The frames of the 18 stay Chun-Li's."""

from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
kits = import_module("research.experiments.EXP-0130.kit")
sounds = import_module("research.experiments.EXP-0133.sounds")
Shot, KATANA, PISTOL = kits.Shot, sounds.KATANA, sounds.PISTOL

# The hit of each attack: number, then the middle and half of each side.
# Forward is negative; y is up from the feet.
HITS = {
    0x01: (-42, 73, 16, 9),  # LP
    0x02: (-64, 40, 28, 12),  # MP, katana
    0x03: (-62, 56, 24, 12),  # HP, katana
    0x04: (-40, 70, 14, 16),  # LK, knee
    0x05: (-52, 80, 22, 12),  # MK
    0x06: (-54, 84, 22, 14),  # HK
    0x07: (-52, 40, 20, 9),  # crouch LP
    0x08: (-60, 50, 24, 12),  # crouch MP
    0x09: (-64, 34, 26, 11),  # crouch HP, katana
    0x0A: (-66, 9, 30, 9),  # crouch LK
    0x0B: (-66, 11, 30, 11),  # crouch MK
    0x0C: (-52, 14, 22, 13),  # crouch HK
    0x0D: (-52, 13, 24, 13),
    0x0E: (-32, 50, 16, 16),  # jump LP
    0x15: (-32, 50, 16, 16),
    0x0F: (-32, 38, 16, 28),  # jump MP and HP, katana down
    0x10: (-32, 38, 16, 28),
    0x16: (-32, 38, 16, 28),
    0x17: (-32, 38, 16, 28),
    0x11: (-44, 28, 20, 12),  # jump LK
    0x18: (-44, 28, 20, 12),
    0x19: (-44, 28, 20, 12),
    0x1A: (-44, 28, 20, 12),
    0x12: (-28, 26, 16, 10),  # jump MK, then
    0x13: (-50, 48, 22, 11),
    0x14: (-50, 48, 22, 11),  # jump HK
    0x1B: (-50, 48, 22, 11),
}
# Where the limb that hits can be hit: 6 pixels short of the end of the hit
LIMBS = {
    ("head", 5): (-38, 73, 14, 8),
    ("head", 8): (-46, 54, 20, 8),
    ("body", 5): (-34, 68, 14, 14),
    ("body", 6): (-48, 80, 20, 10),
    ("head", 11): (-50, 84, 20, 12),
    ("head", 12): (-48, 40, 18, 8),
    ("head", 13): (-56, 50, 22, 10),
    ("head", 14): (-48, 34, 22, 8),
    ("legs", 9): (-56, 9, 34, 9),
    ("legs", 11): (-56, 11, 34, 11),
    ("body", 11): (-44, 14, 24, 12),
    ("body", 12): (-44, 13, 26, 12),
}
FALL = ("+07FF68/r,v@-64,-56", "+07FF76/r,v@-36,-60")  # the slash in the air
AIM, DRAW, HOLD = (0x170B5E, ""), (0x170C12, ""), (0x170CDA, "")
STAND = (0x16F0F4, "")
QUICK = 11  # the number of its special


def pictures(*names: str) -> list[Any]:
    out = []
    for name in names:
        frame, _, ops = name.partition("/")
        out.append((int(frame, 16), ops))
    return out


BOLT = pictures("087274", "087282")


FLASH_SHOT = 3  # its number, the last of ``trails``


def trails(guns: Any) -> dict[str, int]:
    """The shots that are only pictures: slashes by height, and the muzzle's flash"""
    level = pictures("07FF68", "07FF76", "07FF8E", "07FFA6")
    flash = pictures("09D28C", "09D29A", "09D2A8", "09D2B6")
    slash = guns.animation([(2, p, 0) for p in level])
    blast = guns.animation([(2, p, 0) for p in flash])
    return {
        "mid": guns.add(Shot(slash, 8, 40, still=True, sound=KATANA)),
        "high": guns.add(Shot(slash, 4, 56, still=True, sound=KATANA)),
        "low": guns.add(Shot(slash, 8, 34, still=True, sound=KATANA)),
        "flash": guns.add(Shot(blast, 62, 63, still=True)),
    }


def quick_draw(kit: Any, guns: Any, flash: int) -> int:
    """Forward with HP: a weak bolt that, as a punch, costs nothing when blocked."""
    box = guns.box(guns.hits[3], (16, 0, 23, 14), damage=2, special=False)
    bolt = guns.animation([(1, p, box) for p in BOLT], 1)
    shot = guns.add(Shot(bolt, 88, 63, 6, sound=PISTOL))
    return int(
        kit.animation(
            [
                (2, 0, HOLD, 197),
                (3, 0, DRAW, 197),
                (2, flash + 1, AIM, 197),
                (3, shot + 1, (0x170B82, ""), 195),
                (6, 0, (0x170BA6, ""), 196),
                (4, 0, DRAW, 197),
                (4, 0, HOLD, 197),
                (kits.FOREVER, 0, STAND, 198),
            ]
        )
    )


def apply(kit: Any, guns: Any) -> None:
    o, frames = kit.o, kit.frames
    for number, box in HITS.items():
        kit.fit(number, *box)
    for (kind, number), box in LIMBS.items():
        kit.rect(kind, number, *box)
    frames.show(kit.record(0x0B, 1), (0x16FC0C, ""))  # the slide is out as it hits

    # Nothing of hers runs while she is in the air, so that slash is in the pictures.
    for animation, count in ((0x0D, 12), (0x0E, 8), (0x13, 12), (0x14, 8)):
        kit.split(animation, 2, [(2, FALL[0]), (3, FALL[1]), (count - 5, "")])

    trail = trails(guns)
    assert trail["flash"] == FLASH_SHOT
    for animation, step, name in (
        (0x01, 1, "mid"),
        (0x02, 2, "high"),
        (0x08, 2, "low"),
    ):
        at = kit.record(animation, step) + 2
        o.write(at, bytes([o.data[at], kits.TRAIL + trail[name]]))

    kit.quick = QUICK
    kit.specials[QUICK] = kits.Special((quick_draw(kit, guns, trail["flash"]),) * 3)

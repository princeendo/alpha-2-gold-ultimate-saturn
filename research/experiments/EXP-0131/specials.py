"""Linn's five specials and three supers (LIN-005, EXP-0131).

The first strength is LP or LK, or level 1. Boxes are the middle and half of each side;
forward is negative, up is positive from the feet.
"""

from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
kits = import_module("research.experiments.EXP-0130.kit")
normals = import_module("research.experiments.EXP-0130.normals")
sounds = import_module("research.experiments.EXP-0133.sounds")
PISTOL_SHOT, KATANA = sounds.PISTOL, sounds.KATANA
Command, Shot, Special = kits.Command, kits.Shot, kits.Special
pictures = normals.pictures

# The computer starts 0 to 6 by itself; 7 to 10 stay stock, and 11 is forward with HP.
PISTOL, ANTI_AIR, SENKUU, CYCLONE = 0, 1, 2, 3
RUSH, HYPER, BARRAGE, KNEE = 4, 5, 6, 12
# Motions: rows of the game's own table. A super must be asked before a special.
COMMANDS = (
    Command(24, BARRAGE, super=True, own_shot=False),
    Command(25, HYPER, super=True),
    Command(24, RUSH, kick=True, super=True),
    Command(4, ANTI_AIR, own_shot=False),
    Command(0, PISTOL, own_shot=False),
    Command(2, SENKUU),
    Command(3, CYCLONE, kick=True),
    Command(1, KNEE, kick=True),
)
STAND_BOX, CROUCH_BOX = 1, 2
SPECIAL, SUPER = 0x64C0, 0x64D8  # see ``Kit.box``
AIM, FLASH, KICK = pictures("170B5E", "170B82", "170BA6")
UP, UP_FLASH, UP_KICK, KNEEL = pictures("170DD6", "170E02", "170DD6", "170D5A")
# The spin of the sword: the blade is behind her, then in front in the last two.
SPIN = pictures("16F730", "16F748", "16F766")
SLASH = pictures(
    "16F77E/+07FF68@-6,-52", "16F79C/+07FF76@-10,-50", "16F7BA/+07FF8E@-6,-50"
)
END = (kits.FOREVER, 0, normals.STAND, STAND_BOX)
Steps = list[tuple[int, int, Any, int]]


def frozen(picture: Any) -> Steps:
    """The start of a super: the game freezes at the mark of the second step."""
    return [(4, 0, picture, STAND_BOX), (56, 1, picture, STAND_BOX)]


def bolt(guns: Any, stock: bytes, dy: int = 63, dx: int = 88, **change: Any) -> int:
    """The mark that fires a bolt of ``change["speed"]`` and ``damage``."""
    speed, climb = change.pop("speed"), change.pop("climb", 0)
    art = [(f, "d" if climb else ops) for f, ops in normals.BOLT]
    box = guns.box(stock, (10, -10, 24, 24) if climb else (16, 0, 23, 12), **change)
    number = guns.animation([(1, p, box) for p in art], 1)
    return int(guns.add(Shot(number, dx, dy, speed, climb, sound=PISTOL_SHOT))) + 1


def pistol(kit: Any, guns: Any, flash: int) -> Special:
    out = []
    for shots, speed, damage in ((1, 9, 9), (2, 8, 7), (3, 8, 6)):
        steps: Steps = [(3, 0, normals.HOLD, 197), (3, 0, normals.DRAW, 197)]
        for n in range(shots):
            mark = bolt(guns, guns.hits[3], speed=speed, damage=damage, serial=n + 1)
            steps += [(2, flash, AIM, 197), (3, mark, FLASH, 195), (5, 0, KICK, 196)]
        steps += [(8, 0, KICK, 196), (5, 0, normals.DRAW, 197)]
        out.append(kit.animation([*steps, (4, 0, normals.HOLD, 197), END]))
    return Special(out, meter=2)


def anti_air(kit: Any, guns: Any) -> Special:
    blast = [(2, (f, "d"), 0) for f, _ in pictures("09D28C", "09D29A", "09D2A8")]
    flash = guns.add(Shot(guns.animation(blast), 40, 84, still=True)) + 1
    out = []
    for shots, damage in ((1, 11), (2, 8), (3, 7)):
        steps: Steps = [(3, 0, KNEEL, CROUCH_BOX)]
        for n in range(shots):
            mark = bolt(
                guns,
                guns.hits[5],
                96,
                52,
                speed=7,
                climb=7,
                damage=damage,
                serial=n + 1,
            )
            steps += [
                (1, flash, UP, CROUCH_BOX),
                (3, mark, UP_FLASH, CROUCH_BOX),
                (4, 0, UP_KICK, CROUCH_BOX),
            ]
        steps += [(10, 0, UP, CROUCH_BOX), (6, 0, KNEEL, CROUCH_BOX)]
        out.append(kit.animation([*steps, END]))
    return Special(out, meter=2)


def slashes(kit: Any, hit: int, alert: int = SPECIAL) -> Steps:
    """One turn of the sword; ``hit`` is out while the blade is in front."""
    box, before = kit.box(STAND_BOX, alert, hit=hit), kit.box(STAND_BOX, alert)
    ring = kits.say(KATANA)
    return [
        (2, n and ring, p, before) for n, p in zip((0, 0, 1), SPIN, strict=True)
    ] + [
        (3, 0, SLASH[0], box),
        (3, 0, SLASH[1], box),
        (2, 0, SLASH[2], before),
    ]


BLADE = (-48, 52, 40, 16)


def senkuu_zan(kit: Any) -> Special:
    out = []
    for turns, speed, damage in ((1, 5, 12), (2, 5, 8), (3, 5.5, 7)):
        go, stop = kit.motion(speed), kit.motion(speed, -0.75)
        steps: Steps = [(4, 0, (0x16F6F4, ""), kit.box(STAND_BOX, SPECIAL))]
        for n in range(turns):
            hit = kit.hit(3, BLADE, damage=damage, serial=n + 1, special=True)
            steps += slashes(kit, hit)
        steps[1] = (2, go, *steps[1][2:])
        steps += [(10, stop, (0x16F7EA, ""), STAND_BOX)]
        steps += [(6, 0, (0x16F6D6, ""), STAND_BOX)]
        out.append(kit.animation([*steps, END]))
    return Special(out, meter=2, sound=sounds.SPIN)


def ground_cyclone(kit: Any) -> Special:
    """Only her legs can be hit, so what is high goes over her."""
    low = kit.box(CROUCH_BOX, SPECIAL, head=0, body=0)
    out = []
    for turns, damage in ((1, 9), (2, 11), (3, 13)):
        sweep = kit.box(
            CROUCH_BOX,
            SPECIAL,
            head=0,
            body=0,
            hit=kit.hit(0x0C, (-50, 12, 30, 12), damage=damage, special=True),
        )
        go, stop = kit.motion(4.5), kit.motion(3, -0.5)
        steps: Steps = [(3, 0, (0x1701C4, ""), low)]
        for _ in range(turns):
            steps += [
                (3, 0, (0x1701DC, ""), low),
                (4, 0, (0x16FC0C, ""), sweep),
                (2, 0, (0x170194, ""), low),
                (3, 0, (0x1701AC, ""), low),
                (3, 0, (0x1701C4, ""), low),
            ]
        steps[1] = (3, go, *steps[1][2:])
        steps += [(9, stop, (0x1701DC, ""), CROUCH_BOX)]
        steps += [(6, 0, (0x16F816, ""), CROUCH_BOX)]
        out.append(kit.animation([*steps, END]))
    return Special(out, meter=2, sound=sounds.CYCLONE)


def flying_knee(kit: Any) -> Special:
    landing = kit.animation(
        [
            (5, 0, (0x16F808, ""), CROUCH_BOX),
            (4, 0, (0x16F816, ""), CROUCH_BOX),
            END,
        ]
    )
    out = []
    for like, vx, vy in ((0x2E, 3.5, 6.5), (0x2F, 4.5, 7), (0x30, 5.5, 7.5)):
        jump = kit.motion(vx, 0, vy, -0.5)
        knee = kit.box(STAND_BOX, SPECIAL, hit=kit.hit(like, (-30, 40, 18, 18)))
        out.append(
            kit.animation(
                [
                    (4, 0, (0x16F808, ""), CROUCH_BOX),
                    (6, jump, (0x16FBE0, ""), kit.box(STAND_BOX, SPECIAL)),
                    (90, 0, (0x16FBEE, ""), knee),
                    END,
                ]
            )
        )
    return Special(out, landing=landing, meter=2, sound=sounds.LEAP)


# Stock attacks of a super by level: a hit in the middle, and the last, which throws.
MIDDLE, LAST = (0x3E, 0x44, 0x4B), (0x41, 0x47, 0x4E)


def record(kit: Any, number: int) -> bytes:
    return bytes(kit.o.data[kits.HITS + 32 * number :][:32])


def barrage(kit: Any, guns: Any, flash: int) -> Special:
    out = []
    for level, shots in enumerate((6, 10, 15)):
        steps = [*frozen(normals.HOLD), (4, 0, normals.DRAW, 197)]
        for n in range(shots):
            stock = record(kit, (LAST if n == shots - 1 else MIDDLE)[level])
            mark = bolt(
                guns, stock, 63 + (0, 6, -6)[n % 3], speed=13, damage=3, serial=n + 1
            )
            steps += [(3, mark, FLASH, 195), (2, flash if n % 2 else 0, KICK, 196)]
        steps += [(14, 0, KICK, 196), (6, 0, normals.DRAW, 197)]
        out.append(kit.animation([*steps, (5, 0, normals.HOLD, 197), END]))
    return Special(out, super=True)


def hyper_senkuu_zan(kit: Any, guns: Any) -> Special:
    """Turns of the sword on the run, then waves that rise off the blade."""
    out = []
    for level, (turns, waves) in enumerate(((3, 1), (4, 2), (5, 3))):
        go, stop = kit.motion(6), kit.motion(5, -1)
        steps = [*frozen((0x16F6F4, "")), (2, 0, (0x16F712, ""), STAND_BOX)]
        for n in range(turns):
            hit = kit.hit(MIDDLE[level], BLADE, damage=4, serial=n + 1)
            steps += slashes(kit, hit, SUPER)
        steps[3] = (2, go, *steps[3][2:])
        steps += [(3, stop, (0x16F712, ""), STAND_BOX)]
        for n in range(waves):
            last = n == waves - 1
            box = guns.box(
                record(kit, (LAST if last else MIDDLE)[level]),
                (0, 0, 22, 46),
                damage=6,
                serial=turns + n + 1,
            )
            wave = guns.animation([(60, (0x07FF8E, "r"), box)], 0)
            mark = guns.add(Shot(wave, 40, 60, 5, 2, sound=KATANA)) + 1
            steps += [(6, mark, SLASH[0], STAND_BOX), (4, 0, SLASH[1], STAND_BOX)]
        steps += [(16, 0, (0x16F7EA, ""), STAND_BOX)]
        out.append(kit.animation([*steps, END]))
    return Special(out, super=True)


def cyber_rush(kit: Any, guns: Any) -> Special:
    """A dash, blows in turn, and the pistol against the other's chest."""
    burst = pictures("08724A", "0934F0", "0934FE", "09344C", "09345A", "093472")
    blast = guns.add(
        Shot(
            guns.animation([(3, p, 0) for p in burst]),
            78,
            62,
            still=True,
            sound=PISTOL_SHOT,
        )
    )
    blows = pictures("16FBE0", "17013A", "16F77E/+07FF68@-6,-52", "17016A")
    out = []
    for level, count in enumerate((4, 6, 8)):
        dash, push, stop = kit.motion(11), kit.motion(8), kit.motion(0)
        steps = [*frozen((0x16F6B0, "")), (2, 0, (0x16FC0C, ""), STAND_BOX)]
        near = kit.box(STAND_BOX, SUPER)
        steps += [(10, dash, (0x16FC0C, ""), near)]
        for n in range(count):
            hit = kit.hit(MIDDLE[level], (-52, 58, 44, 24), damage=4, serial=n + 1)
            picture = blows[n % len(blows)]
            steps += [
                (3, 0 if n else push, picture, kit.box(STAND_BOX, SUPER, hit=hit)),
                (3, 0, picture, near),
            ]
        end = kit.hit(LAST[level], (-70, 58, 50, 26), damage=8, serial=count + 1)
        steps += [
            (5, stop, AIM, near),
            (4, blast + 1, FLASH, kit.box(STAND_BOX, SUPER, hit=end)),
            (20, 0, KICK, 196),
            (6, 0, normals.DRAW, 197),
        ]
        out.append(kit.animation([*steps, END]))
    return Special(out, super=True)


def apply(kit: Any, guns: Any) -> None:
    flash = normals.FLASH_SHOT + 1
    kit.specials |= {
        PISTOL: pistol(kit, guns, flash),
        ANTI_AIR: anti_air(kit, guns),
        SENKUU: senkuu_zan(kit),
        CYCLONE: ground_cyclone(kit),
        KNEE: flying_knee(kit),
        BARRAGE: barrage(kit, guns, flash),
        HYPER: hyper_senkuu_zan(kit, guns),
        RUSH: cyber_rush(kit, guns),
    }
    kit.commands += COMMANDS

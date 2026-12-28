"""Plays the partner for fighters without CPU scripts (DRA-017).

It chooses short scripts of pad input, as a person would, so it needs nothing of a
fighter's own code. A step is a command and how many frames to hold it. The command's
high half is the directions, FORWARD being towards the opponent.
"""

FORWARD, BACK, DOWN, UP = 0x80, 0x40, 0x20, 0x10
LP, HP, LK, HK = 1, 2, 4, 8  # X, Z, A and C on a pad
BUTTONS = {LP: 0x40, HP: 0x10, LK: 0x400, HK: 0x200}

DF, DB, UF = DOWN | FORWARD, DOWN | BACK, UP | FORWARD
REST = (0, 20)
Steps = tuple[tuple[int, int], ...]


def motion(*ways: int, button: int, rest: int = 20) -> Steps:
    first = tuple((way, 3) for way in ways[:-1])
    return (*first, (ways[-1] | button, 4), (0, rest))


QCF, DP = (DOWN, DF, FORWARD), (FORWARD, DOWN, DF)
QCB, HCB = (DOWN, DB, BACK), (FORWARD, DF, DOWN, DB, BACK)
CIRCLE = (FORWARD, DF, DOWN, DB, BACK, UP)

SCRIPTS: dict[str, Steps] = {
    "walk": ((FORWARD, 16),),
    "retreat": ((BACK, 14),),
    "wait": ((0, 10),),
    "guard low": ((DB, 26),),
    "guard high": ((BACK, 26),),
    "jump in": ((UF, 4), (0, 18), (HK, 4), (0, 12), (DOWN | HK, 4), (0, 16)),
    "jab": ((LP, 3), (0, 4), (LP, 3), (0, 8)),
    "low kicks": (*((DOWN | LK, 3), (DOWN, 4)) * 2, (DOWN | HK, 4), REST),
    "sweep": ((DOWN | HK, 4), (DOWN, 18)),
    "kick": ((HK, 4), REST),
    "uppercut": ((DOWN | HP, 4), (DOWN, 18)),
    "throw": ((FORWARD | HP, 4), (0, 14)),
    "qcf p": motion(*QCF, button=HP),
    "qcf k": motion(*QCF, button=HK),
    "qcb p": motion(*QCB, button=HP),
    "qcb k": motion(*QCB, button=HK),
    "hcb p": motion(*HCB, button=HP),
    "dp p": motion(*DP, button=HP),
    "dp k": motion(*DP, button=HK),
    "circle p": motion(*CIRCLE, button=HP),
    "charge p": ((DB, 60), (FORWARD | HP, 4), REST),
    "charge k": ((DB, 60), (FORWARD | HK, 4), REST),
    "charge up k": ((DB, 60), (UP | HK, 4), REST),
    "fast kicks": (*((LK, 2), (0, 2)) * 6, REST),
    # Forward is held first: with the punch in the same frame it is a fireball.
    "super p": motion(*QCF, *QCF, FORWARD, button=HP, rest=40),
    "super k": motion(*QCF, *QCF, button=HK, rest=40),
}
NAMES = list(SCRIPTS)

# Against a jump, from afar, at mid range, close, and with a level of meter. Those
# without supers have another special there.
EVIL_RYU = 0x17
SPECIALS = {
    0x13: ("uppercut", "walk", "sweep", "low kicks", "sweep"),  # Gen's other style
    0x15: ("uppercut", "jump in", "sweep", "circle p", "sweep"),  # classic Zangief
    0x16: ("uppercut", "qcf p", "hcb p", "hcb p", "qcf p"),  # classic Dhalsim
    EVIL_RYU: ("dp p", "qcf p", "qcb k", "dp p", "super k"),
    0x18: ("uppercut", "charge p", "charge k", "charge up k", "charge p"),  # Bison
    0x19: ("dp p", "qcf p", "dp k", "dp p", "qcf p"),  # classic Sagat
    0x1A: ("dp p", "qcf p", "qcb k", "dp p", "qcf p"),  # classic Ken
    0x1B: ("dp p", "qcf p", "qcb k", "dp p", "qcf p"),  # classic Ryu
    0x1C: ("kick", "charge p", "fast kicks", "fast kicks", "charge p"),  # Chun-Li
    0x1D: ("dp p", "qcf p", "qcb k", "dp p", "super p"),  # the other Sakura
    0x1E: ("dp k", "qcf k", "qcf k", "qcb p", "super k"),  # Cammy
}
FIRST = min(SPECIALS)
JUMP, FAR, MID, NEAR, SUPER = range(5)

# What to do close, at mid range and from afar: one of 16 at random. A number is one of
# the fighter's own SPECIALS.
_CLOSE = (NEAR,) * 3 + ("throw",) * 3 + ("low kicks",) * 3 + ("jab",) * 2
_CLOSE += ("guard low",) * 2 + ("uppercut", "sweep", "retreat")
_MID = (MID,) * 3 + (SUPER,) * 2 + ("walk",) * 3 + ("jump in",) * 2 + ("sweep",) * 2
_MID += ("kick", "guard low", "wait", FAR)
_AFAR = (FAR,) * 4 + ("walk",) * 6 + ("jump in",) * 3 + ("retreat", "wait", "guard low")
CHOICES: tuple[tuple[int | str, ...], ...] = (_CLOSE, _MID, _AFAR)
CLOSE, MIDDLE = 0x40, 0x78  # up to how many pixels apart
OWN = 0x40  # + JUMP to SUPER, in the table of choices


def scripts() -> tuple[bytes, list[int]]:
    """Every script, ended by a step of no frames, and where each begins."""
    data, starts = bytearray(), []
    for steps in SCRIPTS.values():
        starts.append(len(data))
        for step in steps:
            data += bytes(step)
        data += bytes(2)
    return bytes(data), starts


def choices() -> bytes:
    """CHOICES as numbers of scripts, or OWN + one of the fighter's."""
    return bytes(
        OWN + c if isinstance(c, int) else NAMES.index(c)
        for row in CHOICES
        for c in row
    )


def specials() -> bytes:
    """Eight bytes for each fighter from FIRST on: SPECIALS as numbers of scripts."""
    rows = (SPECIALS.get(n, SPECIALS[FIRST]) for n in range(FIRST, max(SPECIALS) + 1))
    return b"".join(bytes((*map(NAMES.index, row), 0, 0, 0)) for row in rows)

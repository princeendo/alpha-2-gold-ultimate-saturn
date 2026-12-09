"""Cammy's course rows without her rival (CAM-013, EXP-0045).

No stock fighter's 16 course rows hold its rival (EXP-0044). Cammy's stock
rows hold Dhalsim, her rival since CAM-009, in 10 of 16; ``course_patch``
puts Rose (her stock rival, in none of her rows) in each of those places.
Addresses are bus addresses; ``program`` is 0.BIN loaded at ``PROGRAM``.
It has no assembler import, so the tests need no Night Warriors Deluxe repo.
"""

from importlib import import_module

c = import_module("research.experiments.EXP-0042.constants")


def course_rows(program: bytes, fighter: int) -> list[bytes]:
    """The fighter's 16 course rows of 8 opponent IDs."""
    base = c.COURSES + 0x80 * fighter - c.PROGRAM
    return [
        bytes(program[base + c.COURSE_ROW * k : base + c.COURSE_ROW * (k + 1)])
        for k in range(c.COURSE_ROWS)
    ]


def course_patch(program: bytes) -> list[tuple[int, int, int]]:
    """(address, old, new) for each Dhalsim byte in Cammy's rows.

    Raises ValueError unless the Dhalsim bytes are exactly the ten stock
    sites ``COURSE_SITES``, or if a row that holds one already holds Rose.
    """
    patch = []
    for k, row in enumerate(course_rows(program, c.CAMMY)):
        if c.DHALSIM not in row:
            continue
        if c.COURSE_SUBSTITUTE in row:
            raise ValueError(f"course row {k * c.COURSE_ROW:#04x} already holds Rose")
        for position, fighter in enumerate(row):
            if fighter == c.DHALSIM:
                address = c.CAMMY_COURSES + c.COURSE_ROW * k + position
                patch.append((address, c.DHALSIM, c.COURSE_SUBSTITUTE))
    found = tuple(address for address, _, _ in patch)
    if found != c.COURSE_SITES:
        raise ValueError(
            f"Dhalsim course bytes {[hex(a) for a in found]} are not the stock sites"
        )
    return patch

"""Both Cammys' chosen colour on the select screen and first map (CAM-021).

usage: select_colours.py           print each colour's portrait shades

EXP-0056's ``fill`` ends in EXP-0085's ``filled`` (upload flag). ``build``
points that call at ``repaint``, appended to ``SELECT.Z``: once the slot has
confirmed (its bit in ``0x0604F39F``, which the stock state-2 handlers test)
it writes the chosen colour's row over her sprite, portrait and beret banks,
then goes on to ``filled``. Before that, and for the colours the screen
already has, nothing changes. ``resolve`` is ``fight_colours``'s.

A row is 32 words: suit and glove (8-D of the sprite), beret and glove (8-D of
its beret cells), sweater, collar and beret of the large portrait. The
portrait shades are the suit's (Regular, whose beret matches it) or the
beret's five, spread evenly over the six or seven the portrait has; the
rule gives EXP-0056's sweater greens and beret reds exactly.
"""

import struct
from importlib import import_module

fc = import_module("research.experiments.EXP-0086.fight_colours")
cue, Assembler = fc.cue, fc.Assembler
pose = import_module("research.experiments.EXP-0085.confirm_beret")

CONFIRMED = 0x0604F39F
LIMIT = 0x0608F2C0  # EXP-0056: unused on this screen up to here
# (P1, P2, words) in row order.
TARGETS = (
    (cue.bank(cue.SPRITE_BASE, 8), cue.bank(cue.SPRITE_BASE + 1, 8), 6),
    (cue.bank(cue.SPRITE_BERET, 8), cue.bank(cue.SPRITE_BERET + 1, 8), 6),
    (cue.bank(0x62, 10), cue.bank(0x65, 10), 6),
    (cue.bank(0x63, 9), cue.bank(0x66, 9), 7),
    (cue.bank(0x7C, 9), cue.bank(0x7A, 9), 7),
)
ROW = sum(count for _p1, _p2, count in TARGETS)


def spread(ramp: tuple[int, ...], count: int) -> tuple[int, ...]:
    """COUNT shades, dark first, evenly along RAMP (bright first)."""
    shades = [[word >> s & 31 for s in (0, 5, 10)] for word in reversed(ramp)]
    out = []
    for i in range(count):
        at = i * (len(shades) - 1) / (count - 1)
        lo = min(int(at), len(shades) - 2)
        mix = [
            round(a + (b - a) * (at - lo))
            for a, b in zip(shades[lo], shades[lo + 1], strict=True)
        ]
        out.append(0x8000 | mix[2] << 10 | mix[1] << 5 | mix[0])
    return tuple(out)


def portrait(classic: bool, choice: int) -> tuple[tuple[int, ...], ...]:
    """Sweater, collar and beret shades of a new colour."""
    suit = (fc.CLASSIC if classic else fc.REGULAR)[choice][:5]
    beret = fc.berets(choice) if classic else suit
    return spread(suit, 6), spread(suit, 7), spread(beret, 7)


def row(classic: bool, choice: int) -> tuple[int, ...]:
    colour = (fc.CLASSIC if classic else fc.REGULAR)[choice]
    beret = fc.berets(choice) if classic else colour[:5]
    words = (*colour, *beret, colour[5])
    for part in portrait(classic, choice):
        words += part
    return words


def repaint(origin: int, filled: int) -> bytes:
    a = Assembler(origin)
    a.push_pr()
    for n in (14, 8, 9):
        cue.push(a, n)
    a.mov_l_label("slot", 14)
    a.mov_l_load(14, 14)
    a.mov_w_label("w_side", 0)
    a.op(0x08EC)  # mov.b @(r0,r14),r8     side
    a.extu_b(8, 8)
    a.mov_l_label("confirmed", 1)
    a.mov_b_load(1, 0)
    a.tst(8, 8)
    a.branch("bt", "bit")
    a.op(0x4001)  # shlr r0
    a.label("bit")
    a.op(0xC801)  # tst #1,r0
    a.branch("bt", "done")
    cue.bsr(a, "resolve")
    a.nop()
    a.mov(0, 9)
    a.mov_w_label("w_mark", 0)
    a.op(0x01EC)  # mov.b @(r0,r14),r1
    a.tst(1, 1)
    a.branch("bt", "regular")
    a.tst(9, 9)
    a.branch("bt", "done")  # classic's green is there already
    a.branch("bra", "found")
    a.add_imm(6, 9)
    a.label("regular")
    a.mov(9, 0)
    a.op(0xC8FE)  # tst #0xFE,r0
    a.branch("bt", "done")  # the stock pair
    a.label("found")
    a.mov(9, 0)
    for _ in range(3):
        a.op(0x4008)  # shll2 r0       row * 64
    a.mov_l_label("rows", 2)
    a.add(0, 2)
    a.shll(8)  # side * 2
    a.mov_l_label("targets", 5)
    a.mov_l_label("shadow", 6)
    a.mov_w_label("w_gap", 4)
    a.mov_imm(len(TARGETS), 7)
    a.label("target")
    a.mov(8, 0)
    a.mov_w_index(5, 3)
    a.op(0x8552)  # mov.w @(4,r5),r0       words
    a.mov(0, 1)
    a.add(6, 3)
    a.add_imm(6, 5)
    a.label("word")
    cue.movw_post(a, 2, 0)
    a.mov_w_store(0, 3)
    a.add(4, 3)
    a.mov_w_store(0, 3)
    cue.sub(a, 4, 3)
    a.dt(1)
    a.branch("bf/s", "word")
    a.add_imm(2, 3)
    a.dt(7)
    a.branch("bf", "target")
    a.label("done")
    for n in (9, 8, 14):
        cue.pop(a, n)
    a.mov_l_label("filled", 3)
    a.pop_pr()
    cue.jmp(a, 3)
    a.nop()
    for name, value in (
        ("w_side", fc.SIDE),
        ("w_mark", fc.MARK),
        ("w_gap", cue.SHADOW_GAP),
    ):
        a.label(name)
        a.word(value)
    fc.resolve(a)
    a.align4()
    for name, value in (
        ("slot", cue.SLOT),
        ("confirmed", CONFIRMED),
        ("rows", "row_data"),
        ("targets", "target_data"),
        ("shadow", cue.SHADOW),
        ("filled", filled),
    ):
        a.label(name)
        a.long(value)
    a.label("target_data")
    a.data(b"".join(struct.pack(">3H", *target) for target in TARGETS))
    a.align4()
    a.label("row_data")
    for classic, table in ((False, fc.REGULAR), (True, fc.CLASSIC)):
        for choice in range(6):
            used = choice in table and not (classic and choice == 0)
            words = row(classic, choice) if used else (0,) * ROW
            a.data(struct.pack(f">{ROW}H", *words))
    return a.assemble()


def build(select: bytes) -> bytes:
    """SELECT.Z of a ``--confirm-beret on`` build with ``repaint`` added."""
    data = bytearray(select) + bytes(-len(select) % 4)
    _code, labels = cue.extension(0, data)
    at = labels["fill_up"] - cue.BASE
    call, *nops = struct.unpack_from(">3H", data, at)
    disp = (call & 0xFFF) - (0x1000 if call & 0x800 else 0)
    filled = cue.BASE + at + 4 + 2 * disp
    want = pose.wait_code(filled - pose.wait_code(cue.BASE)[2])
    code = want[0][want[2] : want[2] + 12]
    if (
        call >> 12 != 0xB
        or nops != [9, 9]
        or data[filled - cue.BASE :][: len(code)] != code
    ):
        raise ValueError("EXP-0085's filled call not found")
    origin = cue.BASE + len(data)
    data += repaint(origin, filled)
    if cue.BASE + len(data) > LIMIT:
        raise ValueError("SELECT.Z grows past the checked room")
    disp = (origin - (cue.BASE + at + 4)) // 2
    if not 0 <= disp < 0x800:
        raise ValueError("repaint is out of reach")
    struct.pack_into(">H", data, at, 0xB000 | disp)
    return bytes(data)


def main() -> None:
    print("EXP-0056 sweater", " ".join(f"{w:04X}" for w in cue.SWEATER))
    print("by this rule    ", " ".join(f"{w:04X}" for w in spread(cue.SUIT, 6)))
    print("EXP-0056 beret  ", " ".join(f"{w:04X}" for w in cue.BERET))
    print("by this rule    ", " ".join(f"{w:04X}" for w in spread(cue.R2, 7)))
    for classic, table in ((False, fc.REGULAR), (True, fc.CLASSIC)):
        for choice in table:
            if classic and choice == 0:
                continue
            print("classic" if classic else "regular", choice)
            for part in portrait(classic, choice):
                print("  ", " ".join(f"{word:04X}" for word in part))


if __name__ == "__main__":
    main()

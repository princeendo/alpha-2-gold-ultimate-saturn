"""Let EXP-0090's third fighter touch the opponent (DRA-004).

usage: contact.py FILES STATE.mc0 OUT-DIR

Writes one state per case. Each adds one thing to the case before it:

- ``apart``: EXP-0090's ``late``, with the third on pad 2 and no contact;
- ``attack``: the third's hits land on the opponent;
- ``struck``: the opponent's hits and projectiles land on the third, and the
  third's KO ends the round;
- ``contact``: pushing, facing, throw range, and the opponent's choice of target.

The rules are the arcade's for two against one: only fighters on opposite sides
are checked against each other (0x00F030), the loner turns to the nearer partner
(0x020DBC), and the KO of either partner loses the round.
"""

import gzip
import struct
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "EXP-0089"))
import probe as base  # noqa: E402

spec = spec_from_file_location("drawing", HERE.parent / "EXP-0090/probe.py")
assert spec and spec.loader
drawing = module_from_spec(spec)
spec.loader.exec_module(drawing)

# EXP-0090 borrowed sprite memory at 0x25000, which turned out to hold effects.
# The third now gets the tiles where P1's cache ends and P2's begins.
CACHE_P1, CACHE_P2, CACHE_TILES = 0x0605E2F4, 0x0605E47C, 80
OBJECTS = range(0x0604FD84, 0x06052A44, 0x90)  # each: its owner's slot at + 0x3C
LENT = 16  # tiles from each; P1's are at 0x58000 on, P2's at 0x6C000 on
drawing.VRAM = 0x6C000 - LENT * 0x400
drawing.TILES = 2 * LENT
# Its colour row 4F is some stages' own: the poster left of Rose's. This one is
# P2's beret when both fighters are Classic Cammy, and otherwise unused.
drawing.BANK = 0x5F

CASES = ("apart", "attack", "struck", "contact")
P1, P2, THIRD = base.P1, base.P1 + base.SLOT, base.THIRD
G = 0x0604F384
HITS, HITS_END, FRAME, END = 0x060A08B0, 0x060A0A50, 0x060A0F30, 0x060A1240
INPUT = 0x060A00B0  # stands in for P1 as the source of the third's raw input
SHADOW = 0x060A00E0  # what the opponent remembers of the third's attack
TIMER = 0x060A00E4  # frames until the opponent looks for the nearer partner
DUMMY = 0x060A00E8  # a byte of 1, read as "cannot be hit"
RETARGET = 30
# A shock or burn repaints the fighter's row of the game's colour table. For the
# third, a copy of P1, that is P1's row: put it back, and repaint hers instead. Most
# do so each frame, but Bison's teleport once, so hers stays until the game undoes it,
# with a copy of P1's usual colours that it keeps at STORED (EXP-0137).
P1_ROW = drawing.PALETTE + (0x60 + drawing.P1_BANK) * 32
ROW = drawing.PALETTE + drawing.BANK * 32
KEPT, PLAIN = 0x060A00F0, 0x060A0110  # P1's row before; the third's usual one
STORED = 0x0609F2A2
PAD2 = 0x06053934
PUSH_LITERAL, PUSH = 0x0601F568, 0x06084984
HITS_LITERAL, ALL_HITS = 0x0601F580, 0x06084894
CLEAR, PAIR = 0x0608506A, 0x06084B82
SHOTS_BODY = 0x06086752  # in 0x0608671C, once its two targets are in r4 and r2
PUSH_BODY = 0x060849B0  # in PUSH, once its two fighters are set
SPECIAL, SPECIALS = 0x060785C4, (0x060972A8, 0x060972AC)  # and its table entries
FACE, RANGE = 0x06075F40, 0x0607602E
# The end of the loop that fills the tile caches: a call, then a constant.
FILLED, FILLED_CODE = 0x0601BD74, bytes.fromhex("D310 430B 0009")
LEND_LITERAL, LEND_LONG = 0x0601BDB8, 0x06052E5C
LEND = END - 0x80
LINK, LIFE, THROW, SIDE = 0x40, 0x5C, 0x73, 0x66
BOXES = 0x88  # slot: pointer to this pose's box numbers; byte 3 is the attack
# What a defender remembers of side 0's attack: the last one that hit, and how
# often. Both partners are side 0, so each needs its own.
MEMORY = (0x25C, 0x280)


class Code(base.Assembler):  # type: ignore[misc, valid-type]
    def __init__(self, origin: int) -> None:
        super().__init__(origin)
        self.pool: dict[int | str, str] = {}

    def const(self, value: int | str, n: int) -> None:
        """rN = a number, or the address of a label."""
        self.mov_l_label(self.pool.setdefault(value, f"k{value}"), n)

    def call(self, target: int | str) -> None:
        self.const(target, 3)
        self.jsr(3)
        self.nop()

    def get(self, size: str, field: int, m: int, n: int) -> None:
        """rN = the slot rM's field; uses r0."""
        self.const(field, 0)
        self.op({"b": 0x000C, "w": 0x000D, "l": 0x000E}[size] | n << 8 | m << 4)

    def put(self, size: str, m: int, field: int, n: int) -> None:
        self.const(field, 0)
        self.op({"b": 0x0004, "w": 0x0005, "l": 0x0006}[size] | n << 8 | m << 4)

    def push(self, *registers: int) -> None:
        for n in registers:
            self.op(0x2F06 | n << 4)  # mov.l rN,@-r15

    def pull(self, *registers: int) -> None:
        for n in registers:
            self.op(0x60F6 | n << 8)  # mov.l @r15+,rN

    def finish(self) -> bytes:
        self.align4()
        for value, label in self.pool.items():
            self.label(label)
            self.long(value)
        return self.assemble()


def swap(a: Code) -> None:
    """A routine: exchange the opponent's MEMORY with SHADOW."""
    a.label("swap")
    a.const(P2, 4)
    a.const(SHADOW, 5)
    for i, field in enumerate(MEMORY):
        a.get("b", field, 4, 1)
        a.op(0x8450 | i)  # mov.b @(i,r5),r0
        a.mov(0, 2)
        a.mov(1, 0)
        a.op(0x8050 | i)  # mov.b r0,@(i,r5)
        a.put("b", 2, field, 4)
    a.rts()
    a.nop()


def restart(a: Code, size: int) -> None:
    """Make the third a copy of P1, whose code and links are then its own."""
    a.push(11, 12, 13)
    a.const(P1, 4)
    a.mov(9, 5)
    a.const(base.SLOT // 4, 6)
    a.const(base.P1_CODE, 7)
    a.const(base.CART - base.P1_CODE, 11)
    a.const(THIRD - P1, 12)
    a.const(P1, 13)
    a.label("copy")
    a.mov_l_load(4, 0, post=True)
    for start, length, move in ((7, size, 11), (13, base.SLOT, 12)):
        a.mov(0, 1)
        a.op(0x3108 | start << 4)  # sub rS,r1
        a.const(length, 2)
        a.cmp_hs(2, 1)
        a.branch("bt", f"plain{start}")
        a.add(move, 0)
        a.label(f"plain{start}")
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "copy")
    a.add_imm(4, 5)
    a.pull(13, 12, 11)
    a.mov_imm(1, 0)
    a.op(0x8092)  # mov.b r0,@(2,r9): on pad 2
    a.op(0x5194)  # mov.l @(16,r9),r1
    a.const(drawing.OFFSET << 16, 2)
    a.add(2, 1)
    a.op(0x1914)  # mov.l r1,@(16,r9)
    a.mov_imm(0, 0)
    a.const(SHADOW, 1)
    a.mov_l_store(0, 1)  # and TIMER, the halfword 4 on, soon runs out


def lending() -> bytes:
    """Run after the game rebuilds the tile caches; ends as the code it replaces."""
    a = Code(LEND)
    a.push_pr()
    a.call(0x0601C072)
    a.const(CACHE_TILES - LENT, 0)
    a.const(CACHE_P1 + 0x134, 1)
    a.op(0x2101)  # mov.w r0,@r1
    a.const(CACHE_P2 + 0x134, 1)
    a.op(0x2101)
    a.add_imm(2, 1)
    a.mov(0, 2)
    a.mov_imm(LENT, 0)
    a.label("tile")
    a.op(0x2100)  # mov.b r0,@r1
    a.add_imm(1, 0)
    a.dt(2)
    a.branch("bf/s", "tile")
    a.add_imm(1, 1)
    a.pop_pr()
    a.const(LEND_LONG, 7)
    a.rts()
    a.nop()
    return a.finish()


def frame(
    contact: bool,
    following: int,
    size: int,
    restarter: int | None = None,
    separate: bool = False,
) -> tuple[bytes, dict[str, int]]:
    """The update hook ("update") and the third's own update ("one").

    ``restarter`` replaces restart() with a routine elsewhere (EXP-0093)."""
    a = Code(FRAME)
    entry = {"update": a.pc}
    a.push_pr()
    a.push(8, 9, 10)
    a.const(P2, 8)
    a.const(THIRD, 9)
    a.const(PAD2, 1)
    a.op(0x6211)  # mov.w @r1,r2
    a.const(INPUT, 10)
    a.op(0x2A21)  # mov.w r2,@r10
    a.put("w", 2, 0x20, 10)
    a.get("w", 0x128, 9, 2)
    a.put("w", 2, 0x02, 10)  # the stub's copy of this one changes nothing
    a.const(P1, 1)
    a.op(0x8414)  # mov.b @(4,r1),r0: 0 while its round setup is due
    a.push(0)
    a.call(following)
    a.pull(0)
    a.tst(0, 0)
    a.branch("bf", "going")
    a.call(restarter or "restart")
    a.label("going")
    # A hit counts again once the attack's box has gone.
    a.mov_imm(0, 2)
    for attacker, remembered in ((9, None), (8, 0x25D)):
        label = f"box{attacker}"
        a.get("l", BOXES, attacker, 1)
        a.op(0x8413)  # mov.b @(3,r1),r0
        a.tst(0, 0)
        a.branch("bf", label)
        if remembered is None:
            a.const(SHADOW, 1)
            a.op(0x2120)  # mov.b r2,@r1
        else:
            a.put("b", 2, remembered, 9)
        a.label(label)
    a.get("b", 0x15F, 8, 1)  # set in both real slots by a KO
    a.put("b", 1, 0x15F, 9)
    if contact:
        a.mov(9, 4)
        a.const(RANGE, 3)
        a.jsr(3)
        a.mov(8, 5)
        # The winner poses only once the fighter it is aimed at lies still.
        a.const(P1, 6)
        a.get("w", LIFE, 6, 1)
        a.op(0x4111)  # cmp/pz r1
        if separate:  # at a partner still standing, then at the last to fall
            a.branch("bt", "p1_stands")
            a.get("w", LIFE, 9, 1)
            a.op(0x4111)
            a.branch("bt", "third")
            a.branch("bra", "aimed")
            a.nop()
            a.label("p1_stands")
        else:
            a.branch("bf", "chosen")
        a.get("w", LIFE, 9, 1)
        a.op(0x4111)
        a.branch("bf", "chosen" if separate else "third")
        a.get("b", THROW, 8, 1)
        a.tst(1, 1)
        a.branch("bf", "aimed")  # a throw has set the link
        a.const(TIMER, 1)
        a.op(0x6011)  # mov.w @r1,r0
        a.tst(0, 0)
        a.branch("bt", "look")
        a.add_imm(-1, 0)
        a.branch("bra", "aimed")
        a.op(0x2101)  # mov.w r0,@r1
        a.label("look")
        a.mov_imm(RETARGET, 0)
        a.op(0x2101)
        a.op(0x8588)  # mov.w @(16,r8),r0
        a.mov(0, 7)
        a.const(P1, 1)
        a.mov(1, 6)
        for n, m, label in ((4, 1, "far1"), (5, 9, "far3")):
            a.op(0x8508 | m << 4)  # mov.w @(16,rM),r0
            a.mov(0, n)
            a.op(0x3078 | n << 8)  # sub r7,rN
            a.op(0x4011 | n << 8)  # cmp/pz rN
            a.branch("bt", label)
            a.op(0x600B | n << 8 | n << 4)  # neg rN,rN
            a.label(label)
        a.op(0x3547)  # cmp/gt r4,r5
        a.branch("bt", "chosen")
        a.label("third")
        a.mov(9, 6)
        a.label("chosen")
        a.put("l", 6, LINK, 8)
        a.label("aimed")
        a.get("l", LINK, 8, 5)
        a.const(RANGE, 3)
        a.jsr(3)
        a.mov(8, 4)
    a.pull(10, 9, 8)
    a.pop_pr()
    a.rts()
    a.nop()
    if not restarter:
        a.label("restart")
        restart(a, size)
        a.rts()
        a.nop()
    # A special move picks its code by player number, not side, so the third's
    # number (1, for pad 2's buttons) would run the opponent's.
    entry["special"] = a.pc
    a.push_pr()
    a.push(4)
    a.mov_imm(0, 0)
    a.const(THIRD, 1)
    a.cmp_eq(1, 4)
    a.branch("bf", "own")
    a.op(0x8042)  # mov.b r0,@(2,r4)
    a.label("own")
    a.call(SPECIAL)
    a.pull(4)
    a.const(THIRD, 1)
    a.cmp_eq(1, 4)
    a.branch("bf", "done")
    a.mov_imm(1, 0)
    a.op(0x8042)
    a.label("done")
    a.pop_pr()
    a.rts()
    a.nop()
    entry["one"] = a.pc
    a.push_pr()
    if contact:
        a.push(4)
        a.call(FACE)
        a.pull(4)
    a.push(4)
    a.call("swap")
    a.pull(4)
    a.push(4)
    a.const(P1_ROW, 4)
    a.mov_imm(0, 0)
    a.op(0x2401)  # mov.w r0,@r4: the first colour is never seen, and now shows a write
    a.const(KEPT, 5)
    a.call("row")
    a.pull(4)
    a.call(base.ONE)
    a.const(KEPT, 5)
    a.call("same")
    a.branch("bt", "as_it_was")
    a.const(STORED, 5)
    a.call("same")
    a.const(P1_ROW, 4)
    a.branch("bf", "paint")
    a.const(PLAIN, 4)
    a.label("paint")
    a.const(ROW, 5)
    a.call("row")
    a.const(KEPT, 4)
    a.const(P1_ROW, 5)
    a.call("row")
    a.label("as_it_was")
    a.pop_pr()
    swap(a)  # runs on into it, which returns to one's caller
    a.label("same")  # T = P1's row is the 16 colours at r5
    a.const(P1_ROW, 4)
    a.mov_imm(16, 7)
    a.label("compare")
    a.op(0x6045)  # mov.w @r4+,r0
    a.op(0x6155)  # mov.w @r5+,r1
    a.cmp_eq(0, 1)
    a.branch("bf", "compared")
    a.dt(7)
    a.branch("bf", "compare")
    a.label("compared")
    a.rts()
    a.nop()
    a.label("row")  # copy 16 colours from r4 to r5
    a.mov_imm(8, 7)
    a.label("more")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_store(0, 5)
    a.dt(7)
    a.branch("bf/s", "more")
    a.add_imm(4, 5)
    a.rts()
    a.nop()
    return a.finish(), entry


def hits(struck: bool, thirds: int | None = None) -> bytes:
    """The hit checks' hook: the stock ones, then the pairs with the third.

    The byte at ``thirds``, if given, is 1 during the third's pairs."""
    a = Code(HITS)
    a.push_pr()
    a.push(14, 13, 12, 11, 10, 9, 8)
    a.call(ALL_HITS)
    a.const(P1, 8)
    a.const(P2, 9)
    a.const(THIRD, 10)
    a.const(G, 11)
    a.get("b", 0xA0, 11, 1)
    for n in (8, 9):
        a.get("b", 0x15D, n, 2)
        a.or_(2, 1)
    a.tst(1, 1)
    a.branch("bf", "far")
    if thirds is not None:
        a.const(thirds, 1)
        a.mov_imm(1, 0)
        a.mov_b_store(0, 1)
    a.call("swap")
    a.call(CLEAR)
    a.mov(9, 5)
    a.const(PAIR, 3)
    a.jsr(3)
    a.mov(10, 4)
    a.call("swap")
    if struck:
        a.call(CLEAR)
        a.mov(10, 5)
        a.const(PAIR, 3)
        a.jsr(3)
        a.mov(9, 4)
        a.call("shots")
    if thirds is not None:
        a.const(thirds, 1)
        a.mov_imm(0, 0)
        a.mov_b_store(0, 1)
    a.get("b", 0x4C, 11, 4)
    for n, flag in ((9, 1), *(((10, 2),) if struck else ())):
        a.get("w", LIFE, n, 1)
        a.op(0x4111)  # cmp/pz r1
        a.branch("bt", f"up{n}")
        a.mov_imm(flag, 1)
        a.or_(1, 4)
        a.label(f"up{n}")
    a.put("b", 4, 0x4C, 11)
    a.label("far")
    a.pull(8, 9, 10, 11, 12, 13, 14)
    a.pop_pr()
    a.rts()
    a.nop()
    swap(a)
    if struck:
        # 0x0608671C with the third in P1's place and nobody in P2's.
        a.label("shots")
        a.const(0x060534B2, 3)
        a.mov_b_load(3, 1)
        a.extu_b(1, 1)
        a.tst(1, 1)
        a.branch("bt", "none")
        a.push(14, 13, 12, 11, 10, 9, 8)
        a.push_pr()
        a.add_imm(-20, 15)
        a.add_imm(-1, 1)
        a.mov(1, 0)
        a.op(0x81F4)  # mov.w r0,@(8,r15)
        a.mov_imm(0, 12)
        a.const(THIRD, 4)
        a.const(DUMMY - 0x25B - THIRD, 2)
        a.const(0x06053974, 1)
        a.const(SHOTS_BODY, 5)
        a.const(0x060534A0, 3)
        a.op(0x452B)  # jmp @r5
        a.mov_imm(0, 0)
        a.label("none")
        a.rts()
        a.nop()
    return a.finish()


def pushing(origin: int, separate: bool = False) -> bytes:
    """The pushing hook: the stock pair, then the third and the opponent.

    With ``separate`` life, a partner who is out does not block the way."""
    a = Code(origin)
    if separate:
        a.const(P1 + LIFE, 1)
        a.op(0x6011)  # mov.w @r1,r0
        a.op(0x4011)  # cmp/pz r0
        a.branch("bf", "p1_out")
    a.push_pr()
    a.call(PUSH)
    a.pop_pr()
    if separate:
        a.label("p1_out")
        a.const(THIRD + LIFE, 1)
        a.op(0x6011)
        a.op(0x4011)
        a.branch("bt", "third_stands")
        a.rts()
        a.nop()
        a.label("third_stands")
    a.push(14, 13, 12, 11, 10, 9, 8)
    a.push_pr()
    a.mov_imm(0, 11)
    a.const(THIRD, 4)
    a.put("b", 11, 0x298, 4)
    a.const(P2, 5)
    a.const(0x0605397C, 13)
    a.mov_l_store(4, 13)
    a.const(0x06053974, 14)
    a.mov_l_store(5, 14)
    a.op(0x3548)  # sub r4,r5
    a.const(PUSH_BODY, 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    return a.finish()


def patch(state: base.State, at: int, old: int, new: int) -> None:
    assert base.longs(state.read(at, 4)) == [old], hex(at)
    state.write(at, base.pack([new]))


def stub_long(state: base.State, old: int, new: int) -> None:
    """Replace a constant of EXP-0089's update stub."""
    at = base.STUB + 0x200
    values = base.longs(state.read(at, 0x200))
    assert values.count(old) == 1, hex(old)
    state.write(at + 4 * values.index(old), base.pack([new]))


def even(code: bytes) -> bytes:
    return code + bytes(-len(code) % 4)


def lend(state: base.State) -> None:
    """Restart P1's and P2's tile caches without the third's tiles."""
    for slot, cache, tiles in (
        (P1, CACHE_P1, range(CACHE_TILES - LENT)),
        (P2, CACHE_P2, range(LENT, CACHE_TILES)),
    ):
        old = state.read(cache, 0x188)
        free = struct.unpack_from(">H", old, 0x134)[0]
        assert free <= CACHE_TILES and max(old[0x136 : 0x136 + free]) < CACHE_TILES
        new = bytes(0x134) + struct.pack(">H", len(tiles)) + bytes(tiles)
        state.write(cache, new.ljust(0x188, b"\0"))
        # Some fighters also draw objects of their own from their cache.
        owned = (at for at in OBJECTS if base.longs(state.read(at + 0x3C, 4)) == [slot])
        for at in (slot, *owned):
            flags = state.read(at + drawing.NEW, 2)
            state.write(at + drawing.NEW, bytes([1, flags[1]]))
    code = even(lending())
    assert len(code) <= END - LEND
    state.write(LEND, code)
    assert state.read(FILLED, 6) == bytes.fromhex("B17D 0009 D70F")
    state.write(FILLED, FILLED_CODE)
    patch(state, LEND_LITERAL, LEND_LONG, LEND)


def build(files: Path, source: Path, case: str) -> base.State:
    state = drawing.build(files, source, "late")
    lend(state)
    fighter = state.read(P1 + 0xA2, 2)[0]
    size = (files / f"PL{fighter:02X}0.Z").stat().st_size & ~3
    step = CASES.index(case)
    # Pad 2, as a second human would read it: player number 1 at slot + 2.
    state.write(THIRD + 2, bytes([1, state.read(THIRD + 2, 2)[1]]))
    stub_long(state, P1, INPUT - 0x126)
    state.write(DUMMY, b"\1\0")
    state.write(PLAIN, state.read(ROW, 32))
    (following,) = base.longs(state.read(base.UPDATE_LITERAL, 4))
    code, entry = frame(step >= 3, following, size)
    assert FRAME + len(code) <= LEND, len(code)
    state.write(FRAME, even(code))
    patch(state, base.UPDATE_LITERAL, following, entry["update"])
    stub_long(state, base.ONE, entry["one"])
    for at in SPECIALS:
        patch(state, at, SPECIAL, entry["special"])
    if step >= 1:
        code = even(hits(step >= 2))
        state.write(HITS, code)
        patch(state, HITS_LITERAL, ALL_HITS, HITS)
        after = HITS + len(code)
        if step >= 3:
            code = even(pushing(after))
            state.write(after, code)
            patch(state, PUSH_LITERAL, PUSH, after)
        # EXP-0092 builds on the last case only, and puts its code at HITS_END.
        end = HITS_END if step >= 3 else base.STUB
        assert after + len(code) <= end, hex(after + len(code))
    return state


def main() -> None:
    files, source, out = map(Path, sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        state = build(files, source, case)
        name = f"{source.parent.name}-{source.stem}-{case}.mc0"
        (out / name).write_bytes(gzip.compress(bytes(state.data), 1, mtime=0))


if __name__ == "__main__":
    main()

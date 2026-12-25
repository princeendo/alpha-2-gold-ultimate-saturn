"""Add drawing of the third fighter to EXP-0089's cartridge state (DRA-003).

usage: probe.py FILES STATE.mc0 OUT-DIR

Writes one state per case. ``undrawn`` is EXP-0089's ``cart``. In the others the
game's own cache, unpack, command and upload routines also run for the third
slot, with a tile cache of its own:

- ``main`` unpacks new poses on the main CPU;
- ``second`` gives that to the second CPU, idle by then, and uploads at the end
  of the main loop, before the drawing list is handed over;
- ``late`` does the same but uploads at the start of the next loop, and so shows
  the third as it was one frame ago. The third also gets a colour bank of its own.

The third stands right of P1. Except in ``late`` she shares P1's colours. Her
linked objects (shadow, trails) are not drawn.
"""

import gzip
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0089"))
import probe as base

CASES = ("undrawn", "main", "second", "late")
CACHE, JOBS, STUB, FINISH = 0x060A0130, 0x060A02C0, 0x060A03C0, 0x060A0640
VRAM, TILES = 0x25000, 64  # sprite memory for the third; 1 KiB a tile
HOOK, NEXT = 0x060107AC, 0x06011664  # called once a frame, after both fighters
X, NEW = 0x10, 0x76  # slot: x as 16.16; "pose changed" flag
PENDING = 0x060A0720
SHOWN, SHOWN_LONGS = 0x060A0730, 0x60  # last frame's copy of the slot, for `late`
COLOURS, P1_BANK = 0x0D, 0x10  # slot: colour bank less 0x60
# EXP-0050 never saw this bank on screen. It is below 0x60, so the slot's sprite
# word at +0x1C, which the game adds to the bank, takes 0x20 or more off again.
BANK = 0x4F
PALETTE = 0x06053C0C  # the game's copy of colour memory
PINK = bytes.fromhex("D5DF B91B A899 A053 900E ED1F")  # EXP-0086's, colours 8 to D
COMMANDS = 0x06056034  # drawing commands queued so far
MAIN_BUFFER, SECOND_BUFFER = 0x5000, 0x2000  # offsets in work RAM, both stock
OFFSET = 0x40
DRAW_LOG = base.SCRATCH + 10


def cache() -> bytes:
    """An empty tile cache: head, 32 poses, tile links, then the free tiles."""
    head = bytes(0xB4) + bytes(32 * 4)
    return head + struct.pack(">H", TILES) + bytes(range(TILES))


def enter(a: base.Assembler) -> None:  # type: ignore[valid-type]
    a.push_pr()
    a.op(0x2FE6)  # mov.l r14,@-r15
    a.op(0x2FD6)  # mov.l r13,@-r15
    base.stamp(a, 13)
    a.mov_l_label("third", 14)


def leave(a: base.Assembler) -> None:  # type: ignore[valid-type]
    """Add the time since enter() to the log, then go on to the stock routine."""
    base.stamp(a, 2)
    a.mov_l_label("log", 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.add(2, 0)
    a.op(0x30D8)  # sub r13,r0
    a.op(0x2101)  # mov.w r0,@r1
    a.op(0x6DF6)  # mov.l @r15+,r13
    a.op(0x6EF6)  # mov.l @r15+,r14
    a.pop_pr()
    a.mov_l_label("next", 3)
    a.op(0x432B)  # jmp @r3
    a.nop()


def upload(a: base.Assembler, buffer: int) -> None:  # type: ignore[valid-type]
    """Copy the slot's pose to sprite memory, if new."""
    a.mov(14, 4)
    a.mov_l_label("cache", 5)
    a.mov_imm(buffer >> 8 & 0x7F, 6)
    a.shll8(6)
    a.mov_l_label("ram", 0)
    a.add(0, 6)
    a.mov_l_label("bus", 7)
    a.mov_l_label("upload", 3)
    a.jsr(3)
    a.nop()


def age(a: base.Assembler) -> None:  # type: ignore[valid-type]
    """Mark poses not drawn this frame as free to replace."""
    a.mov_l_label("cache", 4)
    a.mov_l_label("age", 3)
    a.jsr(3)
    a.nop()


def pool(a: base.Assembler, following: int) -> bytes:  # type: ignore[valid-type]
    a.align4()
    for label, value in (
        ("frc", 0xFFFFFE12),
        ("third", base.THIRD),
        ("open", 0x0600F650),  # start a priority-7 command run
        ("close", 0x0600F696),
        ("poses", 0x0600C070),  # P1's pose and tile index tables, and artwork
        ("index", 0x0600C06C),
        ("art", 0x06053710),
        ("vram", VRAM),
        ("bus", 0x05C00000 + VRAM),
        ("cache", CACHE),
        ("jobs", JOBS),
        ("lookup", 0x06011050),
        ("count", 0x0606355C),
        ("unpack", 0x06013B4A),  # to MAIN_BUFFER
        ("unpack_second", 0x06013C4C),  # to SECOND_BUFFER
        ("args", 0x060539A4),
        ("job", 0x0605399C),
        ("job_through", 0x2605399C),
        ("wake", 0x21000000),
        ("pending", PENDING),
        ("shown", SHOWN),
        ("commands", COMMANDS),
        ("ram", 0x06000000),
        ("upload", 0x060134F4),
        ("age", 0x0601357A),
        ("log", DRAW_LOG),
        ("next", following),
    ):
        a.label(label)
        a.long(value)
    return a.assemble()


def lookup(a: base.Assembler) -> None:  # type: ignore[valid-type]
    """Queue the slot's drawing commands; r0 is nonzero if its pose needs unpacking."""
    a.op(0x53E6)  # mov.l @(24,r14),r3
    a.op(0x8532)  # mov.w @(4,r3),r0
    a.mov_l_label("poses", 3)
    a.mov_l_load(3, 6)
    a.add(0, 6)
    a.mov_l_label("vram", 3)
    a.op(0x2F36)  # mov.l r3,@-r15
    a.mov(14, 4)
    a.mov_l_label("cache", 5)
    a.mov_l_label("jobs", 7)
    a.mov_l_label("lookup", 3)
    a.jsr(3)
    a.nop()
    a.add_imm(4, 15)
    a.extu_b(0, 0)
    a.tst(0, 0)


def unpack(a: base.Assembler, second: bool) -> None:  # type: ignore[valid-type]
    a.mov_l_label("count", 1)
    a.op(0x6711)  # mov.w @r1,r7
    a.op(0x677D)  # extu.w r7,r7
    a.mov_l_label("jobs", 6)
    a.mov_l_label("index", 3)
    a.mov_l_load(3, 5)
    a.mov_l_label("art", 3)
    a.mov_l_load(3, 4)
    if second:  # as 0x06010E78 hands P1's or P2's artwork over
        a.mov_l_label("args", 1)
        a.op(0x1160)  # mov.l r6,@(0,r1)
        a.op(0x1141)  # mov.l r4,@(4,r1)
        a.op(0x1152)  # mov.l r5,@(8,r1)
        a.mov(7, 0)
        a.op(0x8116)  # mov.w r0,@(12,r1)
        a.mov_l_label("job", 1)
        a.mov_l_label("unpack_second", 3)
        a.mov_l_store(3, 1)
        a.mov_l_label("wake", 1)
        a.mov_imm(-1, 0)
        a.op(0x2101)  # mov.w r0,@r1
    else:
        a.mov_l_label("unpack", 3)
        a.jsr(3)
        a.nop()


def visible(a: base.Assembler, skip: str = "skip") -> None:  # type: ignore[valid-type]
    """Go to ``skip`` unless the slot passes 0x06010DD4's checks for drawing."""
    for op in (0x84E0, 0x84E1):  # mov.b @(0 or 1,r14),r0
        a.op(op)
        a.tst(0, 0)
        a.branch("bt", skip)
    a.op(0x53E6)  # mov.l @(24,r14),r3
    a.tst(3, 3)
    a.branch("bt", skip)
    a.op(0x8532)  # mov.w @(4,r3),r0
    a.op(0x4011)  # cmp/pz r0
    a.branch("bf", skip)


def draw(second: bool) -> bytes:
    a = base.Assembler(STUB)
    enter(a)
    a.mov_l_label("log", 1)
    a.mov(13, 0)
    a.op(0x8111)  # mov.w r0,@(2,r1): when drawing the third began
    visible(a)
    a.mov_l_label("open", 3)
    a.jsr(3)
    a.mov_imm(7, 4)
    lookup(a)
    a.branch("bt", "cached")
    unpack(a, second)
    a.label("cached")
    a.mov_l_label("close", 3)
    a.jsr(3)
    a.nop()
    if second:
        a.mov_l_label("pending", 1)
        a.mov_imm(1, 0)
        a.mov_l_store(0, 1)
    else:
        upload(a, MAIN_BUFFER)
        age(a)
    a.label("skip")
    leave(a)
    return pool(a, NEXT)


def draw_late() -> bytes:
    a = base.Assembler(STUB)
    enter(a)
    a.mov_l_label("shown", 14)
    visible(a)
    a.mov_l_label("open", 3)
    a.jsr(3)
    a.mov_imm(7, 4)
    lookup(a)  # always cached: finish() uploaded it
    a.mov_l_label("close", 3)
    a.jsr(3)
    a.nop()
    a.label("skip")
    # Take this frame's slot for the next one, and unpack its pose if new.
    a.mov_l_label("third", 4)
    a.mov(14, 5)
    a.mov_imm(SHOWN_LONGS, 6)
    a.label("more")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "more")
    a.add_imm(4, 5)
    a.op(0x84E0 | COLOURS)  # mov.b @(COLOURS,r14),r0
    a.op(0x8800 | P1_BANK)  # cmp/eq; other values are flashes shared by all
    a.branch("bf", "flash")
    a.mov_imm(BANK % 32, 0)
    a.op(0x80E0 | COLOURS)  # mov.b r0,@(COLOURS,r14)
    a.op(0x85EE)  # mov.w @(28,r14),r0
    a.mov_imm(BANK // 32 * 2 - 6, 1)
    a.shll8(1)
    a.add(1, 0)
    a.op(0x81EE)  # mov.w r0,@(28,r14)
    a.label("flash")
    a.mov_imm(NEW, 0)
    a.op(0x01EC)  # mov.b @(r0,r14),r1
    a.tst(1, 1)
    a.branch("bt", "same")
    visible(a, "same")  # some moves vanish for a pose, which has no artwork
    a.mov_l_label("commands", 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.op(0x2F06)  # mov.l r0,@-r15
    lookup(a)
    a.op(0x0029)  # movt r0
    a.mov_l_label("commands", 1)
    a.op(0x62F6)  # mov.l @r15+,r2
    a.op(0x2121)  # mov.w r2,@r1: drop this lookup's commands
    a.tst(0, 0)
    a.branch("bf", "cached")
    unpack(a, second=True)
    a.mov_l_label("pending", 1)
    a.mov_imm(1, 0)
    a.mov_l_store(0, 1)
    a.label("cached")
    a.mov_imm(NEW + 1, 0)
    a.op(0x01EC)  # the pose's place in the cache, back to the live slot
    a.mov_l_label("third", 3)
    a.op(0x0314)  # mov.b r1,@(r0,r3)
    a.mov_imm(NEW, 0)
    a.mov_imm(0, 1)
    a.op(0x0314)
    a.label("same")
    age(a)
    leave(a)
    return pool(a, NEXT)


def finish(following: int, late: bool) -> bytes:
    a = base.Assembler(FINISH)
    enter(a)
    a.mov_l_label("pending", 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "skip")
    a.mov_imm(0, 0)
    a.mov_l_store(0, 1)
    a.mov_l_label("job_through", 1)
    a.label("wait")
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "wait")
    if late:
        a.mov_l_label("shown", 14)
    upload(a, SECOND_BUFFER)
    if not late:
        age(a)
    a.label("skip")
    leave(a)
    return pool(a, following)


def build(files: Path, source: Path, case: str) -> base.State:
    state = base.build(files, source, "cart")
    (x,) = struct.unpack(">i", state.read(base.THIRD + X, 4))
    state.write(base.THIRD + X, struct.pack(">i", x + (OFFSET << 16)))
    if case != "undrawn":
        code = draw_late() if case == "late" else draw(case == "second")
        assert STUB + len(code) <= FINISH
        state.write(CACHE, cache())
        state.write(STUB, code)
        flags = state.read(base.THIRD + NEW, 2)
        state.write(base.THIRD + NEW, bytes([1, flags[1]]))
        assert base.longs(state.read(HOOK, 4)) == [NEXT]
        state.write(HOOK, base.pack([STUB]))
        if case == "second":
            (bottom,) = base.longs(state.read(base.BOTTOM_LITERAL, 4))
            last = finish(bottom, late=False)  # EXP-0089's own hook goes on from there
            assert FINISH + len(last) <= PENDING
            state.write(FINISH, last)
            state.write(base.BOTTOM_LITERAL, base.pack([FINISH]))
        if case == "late":
            last = finish(base.AFTER_A[1], late=True)
            assert FINISH + len(last) <= PENDING
            state.write(FINISH, last)
            hooks = base.longs(state.read(base.STUB, 0x200))
            assert hooks.count(base.AFTER_A[1]) == 1
            at = base.STUB + 4 * hooks.index(base.AFTER_A[1])
            state.write(at, base.pack([FINISH]))
            colours = bytearray(state.read(PALETTE + (0x60 + P1_BANK) * 32, 32))
            colours[16:28] = PINK
            at = BANK * 32
            state.write(PALETTE + at, bytes(colours))
            colours[0::2], colours[1::2] = colours[1::2], colours[0::2]
            (cram,) = state.find(b"CRAM", 0x1000)
            state.data[cram + at : cram + at + 32] = colours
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

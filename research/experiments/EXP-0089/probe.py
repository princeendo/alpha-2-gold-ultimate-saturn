"""Save states that run a third, undrawn fighter update each frame (DRA-002).

usage: probe.py FILES STATE.mc0 OUT-DIR

FILES holds the disc files the state's image was built from. Writes one state
per case: ``stock`` (timing only), ``ram`` (a third slot run by P1's own code in
work RAM), ``cart`` (by a relocated copy in the 4 MiB cartridge) and ``fast``
(``cart`` with the RAM-cartridge bus timing). The third slot starts as a copy of
P1, faces P2 and gets P1's input. The state must be a fight with an idle cart.
"""

import gzip
import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
Assembler = import_module("asm").Assembler

CASES = ("stock", "ram", "cart", "fast")
P1, SLOT = 0x0604F584, 0x400
P1_CODE, P2_CODE = 0x060A2C00, 0x060BFC00
TABLE, TABLE_LONGS = 0x0600C000, 44  # P1's function table
STUB, THIRD, OWN, OTHER = 0x060A0C50, 0x0609FB10, 0x0609FF10, 0x0609FFC0
LOG, LOG_ROWS = 0x002F8000, 0x200  # 8 halfwords a row
COUNT, SCRATCH = 0x060A0070, 0x060A0080
# The stock drawing-command list, 0x06056038 up, takes 32 KiB in some screens, so
# only this is free: leftovers of the logo movie (EXP-0092). Later stages use it too.
FREE = (0x0609FB10, 0x060A1240)
CART = 0x02480000  # cached; 512 KiB into the cartridge
SETUP_4M = 0x23301FF0  # ASR0 for a RAM cartridge; the game leaves 1FF01FF0
UPDATE, ONE = 0x06075D38, 0x0607609E
UPDATE_LITERAL = 0x0601F558
# The main loop spins on two flags. Its loops stay untouched, since a state is
# usually saved inside one: hooks sit after each spin and at the loop's end.
AFTER_A, AFTER_B = (0x0600E720, 0x06010300), (0x0600E730, 0x06037118)
BOTTOM, BOTTOM_LITERAL, BOTTOM_FLAG = 0x0600E790, 0x0600E864, 0x060536EC
LOOP = 0x0600E646
SPIN_A, SPIN_B = 0x060A0090, 0x060A0094  # when each spin began; B 0 when done


class State:
    """Named variables of a Mednafen 1.32.1 save state, edited in place."""

    def __init__(self, path: Path) -> None:
        self.data = bytearray(gzip.decompress(path.read_bytes()))

    def find(self, name: bytes, size: int) -> list[int]:
        key = bytes([len(name)]) + name + struct.pack("<I", size)
        found, at = [], self.data.find(key)
        while at >= 0:
            found.append(at + len(key))
            at = self.data.find(key, at + 1)
        return found

    def _bank(self, address: int) -> tuple[int, int]:
        if address >> 20 == 0x060:
            (base,) = self.find(b"WorkRAMH", 0x100000)
            return base, address & 0xFFFFF
        assert CART <= address < 0x02600000
        (base,) = self.find(b"LO", 0x200000)
        return base, address & 0x1FFFFF

    def read(self, address: int, size: int) -> bytes:
        base, at = self._bank(address)
        assert at % 2 == size % 2 == 0
        raw = self.data[base + at : base + at + size]
        raw[0::2], raw[1::2] = raw[1::2], raw[0::2]  # little-endian halfwords
        return bytes(raw)

    def write(self, address: int, blob: bytes) -> None:
        base, at = self._bank(address)
        assert at % 2 == len(blob) % 2 == 0
        raw = bytearray(blob)
        raw[0::2], raw[1::2] = raw[1::2], raw[0::2]
        self.data[base + at : base + at + len(blob)] = raw


def longs(blob: bytes) -> list[int]:
    return [v for (v,) in struct.iter_unpack(">I", blob)]


def pack(values: list[int]) -> bytes:
    return struct.pack(f">{len(values)}I", *values)


def fixups(first: bytes, second: bytes) -> list[int]:
    """Offsets of the longs that differ between a fighter's P1 and P2 files."""
    size = len(first) & ~3
    pairs = zip(longs(first[:size]), longs(second[:size]), strict=True)
    found = []
    for i, (a, b) in enumerate(pairs):
        if a != b:
            assert b - a == P2_CODE - P1_CODE
            found.append(i * 4)
    return found


def stamp(a: Assembler, n: int) -> None:  # type: ignore[valid-type]
    """rN = the free-running timer (clock / 8); uses r0 and r1."""
    a.mov_l_label("frc", 1)
    a.op(0x8410)  # mov.b @(0,r1),r0; the high byte latches the low
    a.extu_b(0, n)
    a.shll8(n)
    a.op(0x8411)  # mov.b @(1,r1),r0
    a.extu_b(0, 0)
    a.add(0, n)


def stubs(third: bool) -> tuple[bytes, dict[str, int]]:
    a = Assembler(STUB)
    entry = {}
    # The loop's end: do what it did, note the time, start the next pass.
    entry["bottom"] = a.pc
    a.mov_l_label("flag", 3)
    a.op(0x23E1)  # mov.w r14,@r3
    stamp(a, 2)
    a.mov_l_label("spin_a", 1)
    a.mov_l_store(2, 1)
    a.mov_l_label("loop", 3)
    a.op(0x432B)  # jmp @r3
    a.nop()
    # After the first spin: time it, store the last pass as a row, go on.
    entry["a"] = a.pc
    a.push_pr()
    stamp(a, 3)
    a.mov_l_label("spin_a", 1)
    a.mov_l_load(1, 2)
    a.mov_l_label("scratch", 1)
    a.mov(3, 0)
    a.op(0x3028)  # sub r2,r0
    a.op(0x8110)  # mov.w r0,@(0,r1)
    a.mov(3, 0)
    a.op(0x8114)  # mov.w r0,@(8,r1)
    a.mov_l_label("count", 2)
    a.mov_l_load(2, 0)
    a.mov(0, 3)
    a.add_imm(1, 0)
    a.mov_l_store(0, 2)
    a.mov_l_label("mask", 0)
    a.op(0x2309)  # and r0,r3
    a.op(0x4308)  # shll2 r3
    a.op(0x4308)
    a.mov_l_label("log", 0)
    a.add(0, 3)
    for i in range(4):
        a.op(0x5010 | i)  # mov.l @(i*4,r1),r0
        a.op(0x1300 | i)  # mov.l r0,@(i*4,r3)
    a.mov_imm(0, 0)
    for i in range(4):
        a.op(0x1100 | i)  # mov.l r0,@(i*4,r1)
    a.mov_l_label("next_a", 3)
    a.jsr(3)
    a.nop()
    stamp(a, 2)
    a.add_imm(1, 2)  # never 0
    a.mov_l_label("spin_b", 1)
    a.mov_l_store(2, 1)
    a.pop_pr()
    a.rts()
    a.nop()
    # After the second spin, on the first call only. r4 and r5 are arguments.
    entry["b"] = a.pc
    a.mov_l_label("spin_b", 3)
    a.mov_l_load(3, 2)
    a.tst(2, 2)
    a.branch("bt", "on")
    a.mov_imm(0, 0)
    a.mov_l_store(0, 3)
    stamp(a, 3)
    a.mov(3, 0)
    a.op(0x3028)  # sub r2,r0
    a.mov_l_label("scratch", 1)
    a.op(0x8111)  # mov.w r0,@(2,r1)
    a.label("on")
    a.mov_l_label("next_b", 3)
    a.op(0x432B)  # jmp @r3
    a.nop()
    a.align4()
    for label, value in (
        ("flag", BOTTOM_FLAG),
        ("loop", LOOP),
        ("spin_a", SPIN_A),
        ("spin_b", SPIN_B),
        ("count", COUNT),
        ("mask", LOG_ROWS - 1),
        ("log", LOG),
        ("next_a", AFTER_A[1]),
        ("next_b", AFTER_B[1]),
    ):
        a.label(label)
        a.long(value)
    a.label("frc")
    a.long(0xFFFFFE12)
    a.label("scratch")
    a.long(SCRATCH)

    first = a.assemble()
    b = Assembler(STUB + 0x200)
    assert len(first) <= 0x200
    entry["update"] = b.pc
    b.push_pr()
    for n in range(8, 13):
        b.op(0x2F06 | n << 4)  # mov.l rN,@-r15
    stamp(b, 8)
    b.mov_l_label("stock", 3)
    b.jsr(3)
    b.nop()
    stamp(b, 9)
    b.mov_l_label("scratch", 1)
    b.mov(9, 0)
    b.op(0x3088)  # sub r8,r0
    b.op(0x8112)  # mov.w r0,@(4,r1)
    if third:
        b.mov_l_label("third", 10)
        b.mov_l_label("p1", 11)
        # As UPDATE does: keep last frame's input, then take P1's new input.
        for old, new in ((0x12A, 0x128), (0x14A, 0x148)):
            b.mov_w_label(f"w{new:x}", 0)
            b.op(0x01AD)  # mov.w @(r0,r10),r1
            b.mov_w_label(f"w{old:x}", 0)
            b.op(0x0A15)  # mov.w r1,@(r0,r10)
        for field in (0x126, 0x128, 0x146):
            b.mov_w_label(f"w{field:x}", 0)
            b.op(0x01BD)  # mov.w @(r0,r11),r1
            b.op(0x0A15)
        b.mov_l_label("other", 4)
        b.mov_l_label("copier", 3)
        b.jsr(3)
        b.nop()
        b.mov_l_label("one", 3)
        b.jsr(3)
        b.mov(10, 4)
        b.mov_l_label("own", 4)
        b.mov_l_label("copier", 3)
        b.jsr(3)
        b.nop()
        stamp(b, 8)
        b.mov_l_label("scratch", 1)
        b.mov(8, 0)
        b.op(0x3098)  # sub r9,r0
        b.op(0x8113)  # mov.w r0,@(6,r1)
    for n in range(12, 7, -1):
        b.op(0x60F6 | n << 8)  # mov.l @r15+,rN
    b.pop_pr()
    b.rts()
    b.nop()
    if third:
        b.label("copy")  # r4 -> P1's function table
        b.mov_l_label("table", 5)
        b.mov_imm(TABLE_LONGS, 6)
        b.label("more")
        b.mov_l_load(4, 0, post=True)
        b.mov_l_store(0, 5)
        b.dt(6)
        b.branch("bf/s", "more")
        b.add_imm(4, 5)
        b.rts()
        b.nop()
        for field in (0x126, 0x128, 0x12A, 0x146, 0x148, 0x14A):
            b.label(f"w{field:x}")
            b.word(field)
    b.align4()
    pool = {
        "frc": 0xFFFFFE12,
        "scratch": SCRATCH,
        "stock": UPDATE,
        "third": THIRD,
        "p1": P1,
        "one": ONE,
        "table": TABLE,
        "other": OTHER,
        "own": OWN,
    }
    if third:
        pool["copier"] = b.labels["copy"]
    for label, value in pool.items():
        b.label(label)
        b.long(value)
    second = b.assemble()
    return first.ljust(0x200, b"\0") + second, entry


def build(files: Path, source: Path, case: str) -> State:
    state = State(source)
    state.write(FREE[0], bytes(FREE[1] - FREE[0]))
    slot = state.read(P1, SLOT)
    fighter = slot[0xA2]
    assert slot[0xA1] == 0 and slot[0xC5] == 0, "P1 must be a human on side 0"
    code, entry = stubs(case != "stock")
    assert len(code) <= 0x2E0
    state.write(STUB, code)

    first, second = (
        (files / f"PL{fighter:02X}{side}.Z").read_bytes() for side in (0, 1)
    )
    size = len(first) & ~3
    live = longs(state.read(P1_CODE, size))
    changed = sum(a != b for a, b in zip(live, longs(first[:size]), strict=True))
    table = state.read(TABLE, TABLE_LONGS * 4)
    state.write(OWN, table)
    move = CART - P1_CODE if case in ("cart", "fast") else 0

    def moved(value: int) -> int:
        if P1_CODE <= value < P1_CODE + size:
            return value + move
        return value + THIRD - P1 if P1 <= value < P1 + SLOT else value

    if move:
        for at in fixups(first, second):
            assert P1_CODE <= live[at // 4] < P1_CODE + size + 4, hex(at)
            live[at // 4] += move
        assert not any(state.read(CART, size)), "cartridge in use"
        state.write(CART, pack(live))
    state.write(OTHER, pack([moved(v) for v in longs(table)]))
    state.write(THIRD, pack([moved(v) for v in longs(slot)]))

    assert longs(state.read(UPDATE_LITERAL, 4)) == [UPDATE]
    state.write(UPDATE_LITERAL, pack([entry["update"]]))
    for (literal, target), name in ((AFTER_A, "a"), (AFTER_B, "b")):
        assert longs(state.read(literal, 4)) == [target]
        state.write(literal, pack([entry[name]]))
    assert longs(state.read(BOTTOM_LITERAL, 4)) == [BOTTOM_FLAG]
    assert state.read(BOTTOM, 6) == bytes.fromhex("D334 AF58 23E1")
    state.write(BOTTOM_LITERAL, pack([entry["bottom"]]))
    state.write(BOTTOM + 2, bytes.fromhex("432B 0009"))  # jmp @r3
    for at in state.find(b"CCR", 1):
        state.data[at] |= 0x10  # Mednafen purges both caches on load
    (asr0,) = state.find(b"ASR0", 4)
    assert state.data[asr0 : asr0 + 4] == struct.pack("<I", 0x1FF01FF0)
    if case == "fast":
        state.data[asr0 : asr0 + 4] = struct.pack("<I", SETUP_4M)
    if case == "stock":
        print(source, f"P1 {fighter:02X}, {size} bytes, {changed} longs changed live")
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

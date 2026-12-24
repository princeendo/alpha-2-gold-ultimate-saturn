"""Give EXP-0091's three-fighter fight the arcade's match rules (DRA-005).

usage: rules.py FILES STATE.mc0 OUT-DIR

Writes one state per case. Each adds one thing to the case before it:

- ``pool``: the partners share one life bar and one super meter, both fall when
  it is empty, and the opponent's meter moves twice as fast (EXP-0091's
  ``contact`` is the case before this one);
- ``camera``: the camera keeps all three in view, not only P1 and the opponent;
- ``cpu``: the game plays the third fighter, so one human can play.

The rules are the arcade's: 0x026196 (life), 0x026990 (meter), 0x01CA76 (camera).
Time over needs no change: 0x006E60 compares P1's life with the opponent's, and
so does the Saturn's stock 0x06020FC8.
"""

import gzip
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "EXP-0091"))
import contact  # noqa: E402

CASES = ("pool", "camera", "cpu")
P1, P2, THIRD = contact.P1, contact.P2, contact.THIRD
RULES = contact.HITS_END
POOL = 0x060A00EA  # two halfwords: the shared life and meter as last left
LIFE, METER, METER_MAX, SMALL_MAX = contact.LIFE, 0xBE, 0x90, 0x30
SMALL = 0xD0  # slot: nonzero in the style with a one-level meter
LOSER, CPU = 0xD3, 0xC5
# What a knockout leaves in the fallen fighter, for the partner to share.
KNOCKED, FALLING = 0x04, 0x01010100
FALL_SAME = (0x61, 0x63, 0x72, 0x239)  # how it was hit, and from where
FALL_SET = ((0x60, 2), (0x153, 1), (0x23B, 1))
# The end of the release's own hook on the meter routine, 0x060807AC. There r14
# is the fighter and r5 the change.
METER_LITERAL, METER_NEXT = 0x0600BBBC, 0x060807B8
# The game picks its camera routine by a mode number, always 0 in a fight.
CAMERA = ((0x0604B588, 0x06024176, 0x06024190), (0x0604B59C, 0x06024256, 0x06024270))


def share_life(a: contact.Code) -> None:
    a.get("w", LIFE, 8, 2)
    a.get("w", LIFE, 9, 3)
    a.op(0x64A1)  # mov.w @r10,r4
    a.mov(2, 11)
    for n in (2, 3):
        a.op(0x3047 | n << 8)  # cmp/gt r4,rN: a new round has filled it
        a.branch("bt", "store")
    a.add(3, 11)
    a.op(0x3B48)  # sub r4,r11
    a.op(0x4B11)  # cmp/pz r11
    a.branch("bt", "store")
    a.mov_imm(-1, 11)
    a.op(0x4211)  # cmp/pz r2
    a.branch("bt", "p1up")
    a.op(0x4311)  # cmp/pz r3
    a.branch("bf", "store")
    a.mov(8, 4)
    a.branch("bra", "fall")
    a.mov(9, 5)
    a.label("p1up")
    a.op(0x4311)
    a.branch("bf", "p3down")
    a.branch("bra", "store")  # hit together: the next hit ends it
    a.mov_imm(0, 11)
    a.label("p3down")
    a.mov(9, 4)
    a.mov(8, 5)
    a.label("fall")  # r5 falls like r4
    a.const(FALLING, 1)
    a.put("l", 1, KNOCKED, 5)
    for field in FALL_SAME:
        a.get("b", field, 4, 1)
        a.put("b", 1, field, 5)
    for field, value in FALL_SET:
        a.mov_imm(value, 1)
        a.put("b", 1, field, 5)
    a.label("store")
    a.put("w", 11, LIFE, 8)
    a.put("w", 11, LIFE, 9)
    a.op(0x2AB1)  # mov.w r11,@r10


def share(a: contact.Code, cpu: bool, separate: int | None = None) -> None:
    """A routine: add up what the partners lost or gained, and give both the sum.

    ``separate`` is a routine that keeps the partners' own life instead."""
    a.label("share")
    a.push_pr()
    a.push(8, 9, 10, 11)
    a.const(P1, 8)
    a.const(THIRD, 9)
    a.const(POOL, 10)
    if separate is None:
        share_life(a)
    else:
        a.call(separate)
    a.get("w", METER, 8, 2)
    a.get("w", METER, 9, 3)
    a.op(0x85A1)  # mov.w @(2,r10),r0
    a.add(3, 2)
    a.op(0x3208)  # sub r0,r2
    a.op(0x4211)  # cmp/pz r2
    a.branch("bt", "some")
    a.mov_imm(0, 2)
    a.label("some")
    a.get("b", SMALL, 8, 1)
    a.const(METER_MAX, 3)
    a.tst(1, 1)
    a.branch("bt", "large")
    a.mov_imm(SMALL_MAX, 3)
    a.label("large")
    a.op(0x3237)  # cmp/gt r3,r2
    a.branch("bf", "fits")
    a.mov(3, 2)
    a.label("fits")
    a.put("w", 2, METER, 8)
    a.put("w", 2, METER, 9)
    a.mov(2, 0)
    a.op(0x81A1)  # mov.w r0,@(2,r10)
    a.get("b", LOSER, 8, 1)
    a.put("b", 1, LOSER, 9)
    if cpu:
        a.mov_imm(1, 1)
        a.put("b", 1, CPU, 9)
    a.pull(11, 10, 9, 8)
    a.pop_pr()
    a.rts()
    a.nop()


def camera(a: contact.Code, label: str, pair: int, separate: bool = False) -> None:
    """A routine: the range of P1 and the opponent, widened by the third's."""
    a.label(label)
    a.push_pr()
    for first in (P1, THIRD):
        a.const(first, 4)
        if separate:  # not one who is out
            a.get("w", LIFE, 4, 1)
            a.op(0x4111)  # cmp/pz r1
            a.branch("bt", f"{label}{first:x}")
            a.const(P1 + THIRD - first, 4)
            a.label(f"{label}{first:x}")
        a.const(P2, 5)
        a.call(pair)
        if first == P1:
            a.mov_l_load(0, 1)
            a.push(1)
    a.pull(1)
    a.mov(0, 4)
    a.op(0x6241)  # mov.w @r4,r2
    a.mov(1, 3)
    a.op(0x4329)  # shlr16 r3
    a.op(0x633F)  # exts.w r3,r3
    a.op(0x3237)  # cmp/gt r3,r2
    a.branch("bf", label + "low")
    a.op(0x2431)  # mov.w r3,@r4
    a.label(label + "low")
    a.op(0x8541)  # mov.w @(2,r4),r0
    a.op(0x611F)  # exts.w r1,r1
    a.op(0x3107)  # cmp/gt r0,r1
    a.branch("bf", label + "high")
    a.mov(1, 0)
    a.op(0x8141)  # mov.w r0,@(2,r4)
    a.label(label + "high")
    a.mov(4, 0)
    a.pop_pr()
    a.rts()
    a.nop()


def rules(
    step: int, update: int, hits: int, separate: int | None = None
) -> tuple[bytes, dict[str, int]]:
    a = contact.Code(RULES)
    entry = {}
    for name, following in (("update", update), ("hits", hits)):
        entry[name] = a.pc
        a.push_pr()
        a.call(following)
        a.call("share")
        a.pop_pr()
        a.rts()
        a.nop()
    entry["meter"] = a.pc
    a.const(P2, 1)
    a.const(METER_NEXT, 2)
    a.cmp_eq(1, 14)
    a.branch("bf", "same")
    a.add(5, 5)
    a.label("same")
    a.op(0x422B)  # jmp @r2
    a.nop()
    if step >= 1:
        for i, (_, _, pair) in enumerate(CAMERA):
            entry[f"camera{i}"] = a.pc
            camera(a, f"camera{i}", pair, separate is not None)
    share(a, step >= 2, separate)
    return a.finish(), entry


def build(files: Path, source: Path, case: str) -> contact.base.State:
    state = contact.build(files, source, "contact")
    step = CASES.index(case)
    update, hits = (
        contact.base.longs(state.read(at, 4))[0]
        for at in (contact.base.UPDATE_LITERAL, contact.HITS_LITERAL)
    )
    code, entry = rules(step, update, hits)
    assert RULES + len(code) <= contact.base.STUB, hex(RULES + len(code))
    state.write(RULES, contact.even(code))
    state.write(POOL, state.read(P1 + LIFE, 2) + state.read(P1 + METER, 2))
    contact.patch(state, contact.base.UPDATE_LITERAL, update, entry["update"])
    contact.patch(state, contact.HITS_LITERAL, hits, entry["hits"])
    contact.patch(state, METER_LITERAL, METER_NEXT, entry["meter"])
    if step >= 1:
        for i, (table, stock, _) in enumerate(CAMERA):
            contact.patch(state, table, stock, entry[f"camera{i}"])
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

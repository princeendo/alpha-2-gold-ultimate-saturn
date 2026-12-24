"""Dramatic Battle's patches, on synthetic data (EXP-0093)."""

import struct
from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu, poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
mode = import_module("research.experiments.EXP-0093.dramatic")


def test_resident_code_fits_and_its_tables_are_whole() -> None:
    code, at = mode.resident()

    def longs(label: str, count: int) -> tuple[int, ...]:
        return struct.unpack_from(f">{count}I", code, at[label] - mode.CAVE)

    rows, starts = longs("rows", 8), longs("starts", 8)
    assert rows[mode.ROW] == at["row"] and starts[mode.ROW - 1] == at["drama"]
    assert starts[mode.ROW - 2] == at["akuma"]
    assert len(set(rows)) == 8
    # The row that is allowed has the size of the refusal it replaces.
    assert at["open"] - at["row"] == at["rows"] - at["open"] == 12


def test_every_hook_can_be_taken_out_again() -> None:
    ram, hooks = mode.area()
    assert set(hooks) == set(mode.STOCK)
    assert all(hooks[address] != mode.STOCK[address] for address in hooks)
    first = mode.base.FREE[0]
    inside = [v for v in hooks.values() if first <= v < first + len(ram)]
    assert len(inside) == len(hooks)


def test_unexpected_files_are_refused() -> None:
    code, at = mode.resident()
    with pytest.raises(ValueError, match="unexpected bytes"):
        mode.patch_program(bytes(0x50000), code, at)
    with pytest.raises(ValueError, match="unexpected bytes"):
        mode.patch_select(bytes(0x10000), at["select_name"])


@pytest.mark.parametrize("flag", [0, 1])
@pytest.mark.parametrize(
    ("hook", "stock"),
    [("opponent", 0x0600BCBC), ("fighters", 0x0600DE04), ("stage", 0x0600DC98)],
)
def test_other_modes_load_as_before(flag: int, hook: str, stock: int) -> None:
    code, at = mode.resident()
    cpu = Cpu(code, mode.CAVE, {mode.G + mode.FLAG: flag})
    cpu.r = list(range(100, 116))
    before = cpu.r.copy()
    assert cpu.run(at[hook]) == stock
    assert not cpu.stores and cpu.r[4:] == before[4:]
    if hook == "opponent":  # the guard there calls the caller's r3
        assert cpu.r[3] == before[3]


KEN, OBJECT = 1, 0x0604FE00


def partner_memory(owner: int) -> dict[int, int]:
    memory: dict[int, int] = {}
    poke(memory, OBJECT + mode.OWNER, struct.pack(">I", owner))
    for _, kinds in mode.KINDS.values():
        poke(memory, kinds + 8, struct.pack(">I", 0x06070000))
    for table, first in ((mode.base.OWN, 0x1000), (mode.base.OTHER, 0x3000)):
        longs = range(first, first + mode.base.TABLE_LONGS)
        poke(memory, table, struct.pack(f">{mode.base.TABLE_LONGS}I", *longs))
    poke(memory, mode.ART, struct.pack(">I", mode.CELLS))
    poke(memory, mode.P1_ART_COPY, struct.pack(">I", 0x00200000))
    return memory


@pytest.mark.parametrize("kinds", mode.KINDS)
@pytest.mark.parametrize(
    ("owner", "seen"), [(mode.THIRD, 0x3000), (mode.P1, None), (mode.P2, None)]
)
def test_only_the_partners_objects_run_with_its_table(
    kinds: str, owner: int, seen: int | None
) -> None:
    code = mode.extra({}, bytes(64 * 31), KEN)
    cpu = Cpu(code, mode.EXTRA, partner_memory(owner))
    cpu.r[0], cpu.r[1] = 8, 0x06090000  # a list of two kinds
    cpu.pr = 0x06000000
    if kinds in mode.PARTNER_LISTS:
        count = mode.KINDS[kinds][0]
        at = mode.PARTNER_LISTS[kinds] - mode.EXTRA
        (one,) = set(struct.unpack_from(f">{count}I", code, at))
    else:
        cpu.run(mode.PARTNER_SLOTS[kinds], limit=100)
        one = cpu.stores[0x06090000]
        assert cpu.stores == {0x06090000: one, 0x06090004: one}

    cpu.stores = {}
    cpu.r[0], cpu.r[4], cpu.pr = 8, OBJECT, 0x06000000
    ran = []
    if seen is None:
        assert cpu.run(one) == 0x06070000
        assert cpu.r[4] == OBJECT and not cpu.stores
    else:
        cpu.stubs[0x06070000] = lambda c: ran.append(
            (c.r[4], c.stores[mode.base.TABLE])
        )
        end = cpu.run(one, limit=2000)
        assert ran == [(OBJECT, seen)]
        assert end == 0x06000000
        for i in range(mode.base.TABLE_LONGS):  # P1's own table is back
            assert cpu.stores[mode.base.TABLE + 4 * i] == 0x1000 + i


def test_the_partners_objects_are_drawn_from_its_artwork() -> None:
    code = mode.extra({}, bytes(64 * 31), KEN)
    table = mode.base.TABLE
    for owner in (mode.THIRD, mode.P1):
        cpu = Cpu(code, mode.EXTRA, partner_memory(owner))
        cpu.r[4], cpu.r[14] = 7, OBJECT
        assert cpu.run(mode.PARTNER_SLOTS["open"]) == 0x0600F650
        assert cpu.r[4] == 7
        theirs = {
            table + mode.POSES: 0x3000 + mode.POSES // 4,
            table + mode.INDEX: 0x3000 + mode.INDEX // 4,
            mode.P1_ART: mode.CELLS,
        }
        assert cpu.stores == (theirs if owner == mode.THIRD else {})
        cpu.stores = {}
        assert cpu.run(mode.PARTNER_SLOTS["close"]) == 0x0600F696
        p1s = {
            table + mode.POSES: 0x1000 + mode.POSES // 4,
            table + mode.INDEX: 0x1000 + mode.INDEX // 4,
            mode.P1_ART: 0x00200000,
        }
        assert cpu.stores == (p1s if owner == mode.THIRD else {})


class Machine(Cpu):
    """A Cpu that reads back what it has stored."""

    def store(self, address: int, value: int, size: int) -> None:
        super().store(address, value, size)
        data = (value & (1 << 8 * size) - 1).to_bytes(size, "big")
        at = address - self.base
        if 0 <= at < len(self.code):
            self.code = self.code[:at] + data + self.code[at + size :]
        else:
            poke(self.bytes_at, address, data)


def life_of(cpu: Cpu, slot: int) -> int:
    return cpu.read(slot + mode.LIFE, 2)


def lives(p1: int, third: int, **bytes_at: int) -> dict[int, int]:
    memory: dict[int, int] = {}
    for slot, life in ((mode.P1, p1), (mode.THIRD, third)):
        poke(memory, slot + mode.LIFE, struct.pack(">2h", life, life))
    for name, value in bytes_at.items():
        poke(memory, getattr(mode, name), bytes([value]))
    return memory


@pytest.mark.parametrize(
    ("p1", "third", "result", "time_over", "then"),
    [
        (-1, 5, 2, 0, 0),  # one is out: the other plays on
        (5, -1, 2, 0, 0),
        (-1, -1, 0, 0, 2),  # both are out: lost
        (-1, -1, 1, 0, 3),  # and the opponent too: drawn
        (-1, 0, 2, 0, 0),
        (-1, 5, 1, 0, 1),  # won by the one still standing
        (-1, 5, 3, 0, 1),  # so is knocking each other out
        (5, 5, 2, 0xFF, 2),  # lost on time
    ],
)
def test_a_round_is_lost_when_both_partners_are_out(
    p1: int, third: int, result: int, time_over: int, then: int
) -> None:
    code = mode.extra({}, bytes(64 * 31), KEN)
    memory = lives(p1, third, RESULT=result, TIME_OVER=time_over)
    cpu = Machine(code, mode.EXTRA, memory)
    cpu.r[8], cpu.r[9], cpu.pr = mode.P1, mode.THIRD, 0x06000000
    assert cpu.run(mode.PARTNER_SLOTS["life"]) == 0x06000000
    assert cpu.stores.get(mode.RESULT, result) == then


@pytest.mark.parametrize(
    ("p1", "third", "judged"), [(40, 30, 70), (-1, 30, 30), (40, -1, 40)]
)
def test_time_over_counts_both_partners(p1: int, third: int, judged: int) -> None:
    code = mode.extra({}, bytes(64 * 31), KEN)
    cpu = Machine(code, mode.EXTRA, lives(p1, third))
    seen = []
    cpu.stubs[0x06020FC8] = lambda c: seen.append(life_of(c, mode.P1))
    cpu.pr = 0x06000000
    assert cpu.run(mode.PARTNER_SLOTS["judge"]) == 0x06000000
    assert seen == [judged]
    assert life_of(cpu, mode.P1) == p1 & 0xFFFF


def test_the_bar_shows_whoever_was_hit_last() -> None:
    code = mode.extra({}, bytes(64 * 31), KEN)
    seen: list[int] = []
    memory = lives(144, 144)
    cpu = Machine(code, mode.EXTRA, memory)
    cpu.stubs[0x060257A6] = lambda c: seen.append(life_of(c, mode.P1))
    # The last step: one who is out gives the bar to the other.
    for p1, third in ((144, 144), (144, 100), (90, 100), (90, 100), (90, 80), (90, -1)):
        for slot, life in ((mode.P1, p1), (mode.THIRD, third)):
            cpu.store(slot + mode.LIFE, life & 0xFFFF, 2)
            cpu.store(slot + mode.LIFE + 2, life & 0xFFFF, 2)
        for _ in range(2):
            cpu.pr = 0x06000000
            cpu.run(mode.PARTNER_SLOTS["bar"], limit=400)
        assert life_of(cpu, mode.THIRD) == third & 0xFFFF
    assert seen[::2][:5] == [144, 100, 90, 90, 80]
    assert seen[-1] == 90


@pytest.mark.parametrize("p1, third, counted", [(90, 50, 90), (-1, 50, 50)])
def test_the_bonus_counts_whoever_still_stands(
    p1: int, third: int, counted: int
) -> None:
    code = mode.extra({}, bytes(64 * 31), KEN)
    seen: list[int] = []
    cpu = Machine(code, mode.EXTRA, lives(p1, third))
    cpu.stubs[mode.BONUS] = lambda c: seen.append(life_of(c, mode.P1))
    cpu.pr = 0x06000000
    cpu.run(mode.PARTNER_SLOTS["bonus"])
    assert seen == [counted]
    assert life_of(cpu, mode.P1) == p1 & 0xFFFF
    assert life_of(cpu, mode.THIRD) == third & 0xFFFF


def test_the_course_keeps_its_opponent_and_goes_on() -> None:
    code, at = mode.resident(course=True)
    rose, stage = 0x09, 0x07
    memory = {
        mode.G + mode.FLAG: mode.DRAMATIC,
        mode.P2 + mode.FIGHTER: rose,
        mode.STAGES + rose: stage,
        mode.G + mode.CONTINUES: 1,
    }
    cpu = Cpu(code, mode.CAVE, memory)
    cpu.r[4], cpu.pr = mode.G, 0x06000000
    assert cpu.run(at["opponent"]) == mode.LAST_STAGE  # changes the stage if last
    assert cpu.r[4:6] == [mode.G, mode.P1] and cpu.pr == 0x06000000
    assert cpu.stores == {
        mode.G + mode.ONE_FIGHT: 0,
        mode.G + mode.LAST: 7,
        mode.G + mode.MAY_CONTINUE: 1,
        mode.G + mode.DEMO: 0,
        mode.G + mode.STAGE: stage,
    }


@pytest.mark.parametrize(
    ("flag", "slot", "stock"),
    [(2, mode.P2, False), (2, mode.P1, True), (0, mode.P2, True), (1, mode.P2, True)],
)
def test_pad_2_is_no_challenger_in_the_mode(flag: int, slot: int, stock: bool) -> None:
    code, at = mode.resident(course=True)
    cpu = Cpu(code, mode.CAVE, {mode.G + mode.FLAG: flag})
    cpu.r[4], cpu.r[5], cpu.pr = mode.G, slot, 0x06000000
    assert cpu.run(at["join"]) == (mode.JOIN if stock else 0x06000000)
    assert cpu.r[4:6] == [mode.G, slot] and not cpu.stores

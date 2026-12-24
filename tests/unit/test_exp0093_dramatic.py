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
        mode.patch_select(bytes(0x10000), at)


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


def partner_memory(owner: int, maker: int = 0) -> dict[int, int]:
    memory: dict[int, int] = {}
    poke(memory, OBJECT + mode.MAKER, struct.pack(">I", maker))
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
    ("owner", "maker", "seen"),
    [
        (mode.THIRD, 0, 0x3000),
        (mode.P1, mode.THIRD, None),  # not an owner there, but for the next test
        (mode.P1, 0, None),
        (mode.P2, mode.P2, None),
    ],
)
def test_only_the_partners_objects_run_with_its_table(
    kinds: str, owner: int, maker: int, seen: int | None
) -> None:
    code = mode.extra({}, bytes(64 * 31), KEN)
    cpu = Cpu(code, mode.EXTRA, partner_memory(owner, maker))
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


@pytest.mark.parametrize(("maker", "theirs"), [(mode.THIRD, True), (mode.P1, False)])
def test_an_afterimage_of_guys_is_the_partners_from_the_start(
    maker: int, theirs: bool
) -> None:
    code = mode.extra({}, bytes(64 * 31), KEN)
    kind = 4 * mode.AFTERIMAGE
    memory = partner_memory(0, maker)
    poke(memory, mode.KINDS["objects"][1] + kind, struct.pack(">I", 0x06070000))
    cpu = Cpu(code, mode.EXTRA, memory)
    cpu.r[0], cpu.r[1], cpu.pr = 8, 0x06090000, 0x06000000
    cpu.run(mode.PARTNER_SLOTS["objects"], limit=100)
    one = cpu.stores[0x06090000]
    cpu.stores = {}
    cpu.r[0], cpu.r[4], cpu.pr = kind, OBJECT, 0x06000000
    if theirs:
        cpu.stubs[0x06070000] = lambda c: None
    cpu.run(one, limit=2000)
    assert bool(cpu.stores) == theirs  # the table changed hands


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


def test_p1_picks_a_fighter_and_then_a_partner() -> None:
    code, at = mode.resident(course=True, choose=True)
    cursor, pick = 0x06051134, at["pick"]
    fields = (mode.VARIANT, mode.CLASSIC, mode.FIGHTER, mode.COLOUR)
    memory = {mode.G + mode.FLAG: mode.DRAMATIC, mode.G + 6: 0}
    memory |= {mode.PAD_NEW: 0x84, mode.PAD_NEW + 1: 0x10}  # a direction and a button

    def press(*values: int) -> dict[int, int]:
        nonlocal code
        for field, value in zip(fields, values, strict=True):
            memory[mode.P1 + field] = value
        cpu = Cpu(code, mode.CAVE, memory)
        cpu.r[4], cpu.r[15], cpu.pr = cursor, 0x06001000, 0x06000000

        def colour_of(cpu: Cpu) -> None:
            cpu.r[0] = 1

        cpu.stubs = {to: lambda cpu: None for to in (mode.WRITE, mode.SOUND)}
        cpu.stubs |= {mode.COLOUR_OF: colour_of, mode.ROSTER: lambda cpu: None}
        assert cpu.run(at["roster"], limit=300) == 0x06000000
        assert cpu.stores[mode.PAD_NEW] == 0x0410  # the cursor stays
        after = bytearray(code)
        for address, value in cpu.stores.items():
            if pick <= address < pick + 8:
                size = 1 + (address in (pick, pick + 4))
                start = address - mode.CAVE
                after[start : start + size] = value.to_bytes(size)
        code = bytes(after)
        return cpu.stores

    first = press(3, 1, 0x1E, 0)  # classic Cammy, to play
    assert not any(mode.P1 + field in first for field in fields)
    second = press(0, 0, 0x09, 0)  # and Rose
    assert second[mode.P1 + mode.VARIANT] == 0x0301
    assert second[mode.P1 + mode.FIGHTER] == 0x1E
    assert second[mode.P1 + mode.COLOUR] == 1
    assert code[pick - mode.CAVE :][:8] == bytes((3, 1, 0x1E, 1, 0, 0, 9, 0))


@pytest.mark.parametrize(
    ("flag", "over", "button"), [(1, 0, 4), (0, 0, 4), (2, 255, 4), (2, 0, 0x80)]
)
def test_other_modes_and_moves_go_to_the_stock_roster(
    flag: int, over: int, button: int
) -> None:
    code, at = mode.resident(course=True, choose=True)
    memory = {mode.G + mode.FLAG: flag, mode.G + 6: over}
    memory |= {mode.PAD_NEW: button, mode.PAD_NEW + 1: 0}
    cpu = Cpu(code, mode.CAVE, memory)
    cpu.r[4], cpu.pr = 0x06051134, 0x06000000
    assert cpu.run(at["roster"]) == mode.ROSTER and not cpu.stores
    assert cpu.r[4] == 0x06051134 and cpu.pr == 0x06000000


@pytest.mark.parametrize(("slot", "resets"), [(mode.P1, True), (mode.P2, False)])
def test_only_p1s_cursor_starts_the_picks_again(slot: int, resets: bool) -> None:
    code, at = mode.resident(course=True, choose=True)
    cursor = 0x06051134
    memory = {cursor + 64 + i: b for i, b in enumerate(slot.to_bytes(4))}
    cpu = Cpu(code, mode.CAVE, memory)
    cpu.r[4], cpu.pr = cursor, 0x06000000
    assert cpu.run(at["cursor"]) == mode.CURSOR and cpu.r[4] == cursor
    assert cpu.stores == ({at["pick"] + 7: 0} if resets else {})


def test_the_talk_is_turned_on_before_every_fight_of_the_course() -> None:
    code, at = mode.resident(course=True, choose=True, talk=True)
    assert mode.CAVE + len(code) <= mode.CAVE_END
    memory = {mode.G + mode.FLAG: mode.DRAMATIC, mode.P2 + mode.FIGHTER: 9}
    memory |= {mode.G + mode.CONTINUES: 1, mode.STAGES + 9: 9}
    cpu = Cpu(code, mode.CAVE, memory)
    cpu.r[4], cpu.pr = mode.G, 0x06000000
    assert cpu.run(at["opponent"]) == mode.LAST_STAGE
    assert cpu.stores[mode.G + mode.DEMO] == 1
    assert cpu.stores[mode.G + mode.SCENE] == 1  # one of the last fights' scenes
    assert cpu.stores[mode.G + mode.ONE_FIGHT] == 0


def talk_cpu(memory: dict[int, int]) -> Cpu:
    return Cpu(mode.extra({}, bytes(64 * 31), KEN, talk=True), mode.EXTRA, memory)


def test_the_opponent_is_the_human_only_while_the_talk_is_made() -> None:
    who = mode.G + mode.HUMAN
    seen: list[tuple[int, int]] = []
    for i, stock in enumerate(mode.TALK_STEPS):
        cpu = talk_cpu({mode.P2 + mode.FIGHTER: 0x11})
        cpu.r[4], cpu.pr = mode.G, 0x06000000
        if stock == mode.TALK_WAIT:  # P1's buttons skip the talk
            assert cpu.run(mode.TALK + 4 * i) == stock
            assert cpu.stores == {who: 1} and cpu.r[4] == mode.G
            continue
        cpu.stubs[stock] = lambda c: seen.append((c.stores[who], c.r[4]))
        cpu.run(mode.TALK + 4 * i, limit=200)
        assert seen.pop() == (2, mode.G)
        # What loads after the talk goes by the human too.
        assert cpu.stores[who] == (1 if stock == mode.TALK_LOAD else 2)


@pytest.mark.parametrize("fighter", range(18))
def test_each_opponent_has_a_line_that_fits(fighter: int) -> None:
    cpu = talk_cpu({mode.P2 + mode.FIGHTER: fighter})
    cpu.r[4], cpu.pr = mode.G, 0x06000000
    cpu.stubs[mode.TALK_SETUP] = lambda c: None
    cpu.run(mode.TALK + 4, limit=200)
    assert cpu.read(cpu.stores[mode.SPEAKERS], 2) == 0x00FF  # one message, theirs
    record = cpu.read(cpu.stores[mode.RECORDS], 4)
    assert record % 4 == 0 and cpu.read(record, 1) == 3
    for i, line in enumerate(mode.LINES[fighter]):
        at = cpu.read(record + 8 + 4 * i, 4)
        got = bytes(cpu.read(at + n, 1) for n in range(len(line) + 1))
        assert got == line.encode() + b"\0" and "#" not in line and len(line) <= 30

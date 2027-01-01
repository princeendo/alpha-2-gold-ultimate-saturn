"""Dramatic Battle's patches, on synthetic data (EXP-0093)."""

import ast
import struct
from collections import Counter
from functools import partial
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.unit.sh2_cpu import Cpu, poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
mode = import_module("research.experiments.EXP-0093.dramatic")
ai = mode.ai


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
    ram, hooks, _ = mode.area()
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
    poke(memory, mode.drawing.PALETTE + 32 * mode.P1_BANK, bytes(160))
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
    code = mode.extra({}, bytes(480 * 31), KEN)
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
    code = mode.extra({}, bytes(480 * 31), KEN)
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
    code = mode.extra({}, bytes(480 * 31), KEN)
    table = mode.base.TABLE
    for owner in (mode.THIRD, mode.P1):
        memory = partner_memory(owner)
        poke(memory, mode.NEXT_COMMAND, bytes(2))  # it draws nothing
        cpu = Cpu(code, mode.EXTRA, memory)
        cpu.r[4], cpu.r[14] = 7, OBJECT
        assert cpu.run(mode.PARTNER_SLOTS["open"]) == 0x0600F650
        assert cpu.r[4] == 7
        theirs = {
            table + mode.POSES: 0x3000 + mode.POSES // 4,
            table + mode.INDEX: 0x3000 + mode.INDEX // 4,
            mode.P1_ART: mode.CELLS,
        }
        if owner == mode.THIRD:  # besides, where its commands begin
            (noted,) = cpu.stores.keys() - theirs.keys()
            assert cpu.stores.pop(noted) == 0
        assert cpu.stores == (theirs if owner == mode.THIRD else {})
        cpu.stores = {}
        assert cpu.run(mode.PARTNER_SLOTS["close"]) == 0x0600F696
        p1s = {
            table + mode.POSES: 0x1000 + mode.POSES // 4,
            table + mode.INDEX: 0x1000 + mode.INDEX // 4,
            mode.P1_ART: 0x00200000,
        }
        assert cpu.stores == (p1s if owner == mode.THIRD else {})


@pytest.mark.parametrize("cached", [True, False])
def test_the_partners_shade_is_drawn_in_its_present_pose(cached: bool) -> None:
    memory = partner_memory(mode.THIRD)
    pose, tiles = 0x06004000, 0x06005000
    poke(memory, mode.drawing.SHOWN + 24, struct.pack(">I", pose))
    poke(memory, mode.HUD_SHOWN, bytes(2))
    poke(memory, pose + 4, struct.pack(">H", 0x20))
    poke(memory, tiles + 0x20, struct.pack(">H", 9))
    poke(memory, mode.base.OTHER + mode.POSES, struct.pack(">I", tiles))
    memory[mode.drawing.CACHE + 34 + 3] = 0
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)
    cpu.pr = 0x06000000
    cpu.run(mode.PARTNER_SLOTS["name"], limit=200)

    def find(c: Cpu) -> None:
        assert (c.r[4], c.r[5], c.r[6]) == (mode.drawing.CACHE, 31, tiles + 0x20)
        c.r[0] = 3 if cached else 0xFFFFFFFF

    drawn = []
    cpu.stubs = {0x060137EA: find}
    cpu.stubs[0x060135C0] = lambda c: c.store(c.r[4] + 34 + 3, 1, 1)
    cpu.stubs[0x0601193C] = lambda c: drawn.append((c.r[4], c.r[7]))
    cpu.r[4], cpu.r[14], cpu.pr = OBJECT, 14, 0x06000000
    assert cpu.run(mode.PARTNER_SLOTS["shade"], limit=300) == 0x06000000
    assert cpu.r[14] == 14
    assert drawn == ([(tiles + 0x22, OBJECT)] if cached else [])
    assert cpu.read(OBJECT + 24, 4) == pose
    assert cpu.read(mode.drawing.CACHE + 34 + 3, 1) == 0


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
    poke(memory, mode.P2 + mode.LIFE, bytes(4))
    poke(memory, mode.P1 + mode.WINS, bytes(5))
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
    code = mode.extra({}, bytes(480 * 31), KEN)
    memory = lives(p1, third, RESULT=result, TIME_OVER=time_over)
    cpu = Machine(code, mode.EXTRA, memory)
    cpu.r[8], cpu.r[9], cpu.pr = mode.P1, mode.THIRD, 0x06000000
    assert cpu.run(mode.PARTNER_SLOTS["life"]) == 0x06000000
    assert cpu.stores.get(mode.RESULT, result) == then


def supers_cpu(p1: int, p2: int, third: int, under_way: int = 1) -> Cpu:
    memory: dict[int, int] = {mode.P1 + 4: under_way}
    poke(memory, 0x06053934, bytes(2))
    poke(memory, mode.RAW, bytes(2))
    memory[mode.P2 + mode.THROW] = 0
    for slot, flash in ((mode.P1, p1), (mode.P2, p2), (mode.THIRD, third)):
        memory[slot + mode.FLASH] = flash
    memory[mode.THIRD + mode.rules.CPU] = 0
    return Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)


def frame(cpu: Cpu) -> tuple[bool, bool]:
    """One frame's updates: whether P1 and the opponent moved, and the third."""
    moved = []
    for name, stock in (("both", mode.base.UPDATE), ("one", mode.base.ONE)):
        cpu.pr, cpu.r[4] = 0x06000000, mode.THIRD
        end = cpu.run(mode.PARTNER_SLOTS[name], stops=(stock,))
        moved.append(end == stock)
        if end == stock and name == "one":
            assert cpu.run(cpu.pr) == 0x06000000
    return moved[0], moved[1]


@pytest.mark.parametrize(
    ("p1", "p2", "third", "moved"),
    [
        (0, 0, 0, (True, True)),
        (0xFF, 0, 0, (True, False)),  # only the one whose super starts moves
        (0, 0xFF, 0, (True, False)),
        (0, 0, 0xFF, (False, True)),
        (0xFF, 0, 0xFF, (True, True)),
    ],
)
def test_only_whoever_starts_a_super_moves(
    p1: int, p2: int, third: int, moved: tuple[bool, bool]
) -> None:
    assert frame(supers_cpu(p1, p2, third)) == moved


def test_p1s_slot_shows_the_partners_flash_only_while_it_lasts() -> None:
    cpu = supers_cpu(0, 0, 0xFF)
    for _ in range(2):  # the lent flash does not count as P1's own
        assert frame(cpu) == (False, True)
        assert cpu.read(mode.P1 + mode.FLASH, 1) & 0xFF == 0xFF
    cpu.store(mode.THIRD + mode.FLASH, 0, 1)
    assert frame(cpu) == (True, True)
    assert cpu.read(mode.P1 + mode.FLASH, 1) == 0


def test_a_flash_does_not_hold_up_a_rounds_setup() -> None:
    assert frame(supers_cpu(0, 0, 0xFF, under_way=0)) == (True, True)


def test_the_partners_trail_has_places_of_its_own() -> None:
    code = mode.extra({}, bytes(480 * 31), KEN)
    memory = partner_memory(mode.THIRD)
    poke(memory, mode.NEWEST, struct.pack(">H", 31))
    cpu = Machine(code, mode.EXTRA, memory)
    cpu.stubs[0x06022B3C] = lambda c: None
    cpu.pr = 0x06000000
    end = cpu.run(mode.PARTNER_SLOTS["history"], stops=(mode.KEEP_PLACE,))
    assert (end, cpu.r[4]) == (mode.KEEP_PLACE, mode.THIRD)
    first = cpu.r[5] - 31 * 8
    seen = []
    cpu = Machine(code, mode.EXTRA, memory)
    cpu.stubs[0x06070000] = lambda c: seen.append(c.read(mode.HISTORY, 4))
    cpu.r[0], cpu.r[4], cpu.pr = 8, OBJECT, 0x06000000
    at = mode.PARTNER_LISTS["shots"] - mode.EXTRA
    cpu.run(struct.unpack_from(">I", code, at)[0], limit=2000)
    assert seen == [first]
    assert cpu.read(mode.HISTORY, 4) == mode.P1_HISTORY


@pytest.mark.parametrize(
    ("p1", "wins", "marks", "finish", "time_over", "then"),
    [
        (-1, 1, (0, 0), 2, 0, (2, 0)),  # the partner won with P1 out
        (-1, 2, (1, 0), 0x86, 0, (1, 6)),
        (-1, 1, (0, 0), 0, 0xFF, (4, 0)),  # on time
        (-1, 1, (1, 0), 2, 0, (1, 0)),  # this round is not won yet
        (-1, 0, (0, 0), 2, 0, (0, 0)),
        (5, 1, (0, 0), 2, 0, (0, 0)),  # P1's own pose does it
    ],
)
def test_a_partners_win_is_marked_when_p1_is_out(
    p1: int,
    wins: int,
    marks: tuple[int, int],
    finish: int,
    time_over: int,
    then: tuple[int, int],
) -> None:
    memory = lives(p1, 5, RESULT=1, TIME_OVER=time_over)
    poke(memory, mode.P1 + mode.WINS, bytes((wins, 0, *marks)))
    memory[mode.P2 + mode.FINISH_TYPE] = finish
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)
    cpu.r[8], cpu.r[9], cpu.pr = mode.P1, mode.THIRD, 0x06000000
    cpu.run(mode.PARTNER_SLOTS["life"], limit=200)
    assert tuple(cpu.read(mode.P1 + mode.WINS + 2 + i, 1) for i in (0, 1)) == then


@pytest.mark.parametrize("routine", ["finish", "throw_finish"])
@pytest.mark.parametrize(
    ("p1", "third", "p2", "shown"),
    [(-1, 5, 5, False), (5, -1, 5, False), (-1, -1, 5, True), (5, 5, -1, True)],
)
def test_the_finish_shows_only_when_the_round_ends(
    routine: str, p1: int, third: int, p2: int, shown: bool
) -> None:
    memory = lives(p1, third)
    poke(memory, mode.P2 + mode.LIFE, struct.pack(">h", p2))
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)
    cpu.pr = 0x06000000
    slot = mode.PARTNER_SLOTS[routine]
    cpu.r[14], cpu.r[15] = 0x0604F984, 0x06001000
    if routine == "throw_finish":
        assert cpu.run(slot) == (0x06028B86 if shown else 0x06000000)
        return
    # The routine itself jumps to ours, so that every fighter's own file is covered.
    jump = struct.pack(">3I", *(new for _, new in mode.FINISH_JUMP.values()))
    first = Cpu(jump, 0x06028AE8)
    assert first.run(0x06028AE8) == slot
    assert cpu.run(slot) == (mode.FINISH_ON if shown else 0x06000000)
    if shown:  # with what the first 12 bytes did
        assert (cpu.r[0], cpu.r[14], cpu.r[15]) == (0xA8, mode.G, 0x06001000 - 16)
        assert cpu.stack[0x06001000 - 4] == 0x0604F984


@pytest.mark.parametrize(("p1", "third"), [(5, 5), (-1, 5), (5, -1)])
def test_a_partner_who_is_out_does_not_block_the_way(p1: int, third: int) -> None:
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, lives(p1, third))
    stock_pair = []
    cpu.stubs[mode.contact.PUSH] = lambda c: stock_pair.append(1)
    cpu.r[15], cpu.pr = 0x06001000, 0x06000000
    end = cpu.run(mode.PARTNER_SLOTS["push"])
    assert bool(stock_pair) == (p1 >= 0)
    assert end == (mode.contact.PUSH_BODY if third >= 0 else 0x06000000)


@pytest.mark.parametrize(
    ("p1", "third", "judged"), [(40, 30, 70), (-1, 30, 30), (40, -1, 40)]
)
def test_time_over_counts_both_partners(p1: int, third: int, judged: int) -> None:
    code = mode.extra({}, bytes(480 * 31), KEN)
    cpu = Machine(code, mode.EXTRA, lives(p1, third))
    seen = []
    cpu.stubs[0x06020FC8] = lambda c: seen.append(life_of(c, mode.P1))
    cpu.pr = 0x06000000
    assert cpu.run(mode.PARTNER_SLOTS["judge"]) == 0x06000000
    assert seen == [judged]
    assert life_of(cpu, mode.P1) == p1 & 0xFFFF


def test_the_bar_shows_whoever_was_hit_last() -> None:
    code = mode.extra({}, bytes(480 * 31), KEN)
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
    code = mode.extra({}, bytes(480 * 31), KEN)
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


PORTRAIT = 0x06050000  # the second speaker's


def talk_cpu(fighter: int) -> Cpu:
    memory = {mode.P2 + mode.FIGHTER: fighter, mode.FREE_OBJECTS: 5}
    poke(memory, mode.OBJECT_POOL + 4 * 5, struct.pack(">I", PORTRAIT))
    poke(memory, PORTRAIT + 2, bytes([mode.PORTRAIT, 1]))
    return Cpu(mode.extra({}, bytes(480 * 31), KEN, talk=True), mode.EXTRA, memory)


def note_object(freed: list[int], cpu: Cpu) -> None:
    freed.append(cpu.r[4])


def test_no_constant_is_named_twice() -> None:
    # A second HUMAN gave the opponents' lines P1's face (EXP-0140).
    tree = ast.parse(Path(str(mode.__file__)).read_text())
    names = [
        name.id
        for line in tree.body
        if isinstance(line, ast.Assign)
        for target in line.targets
        for name in ast.walk(target)
        if isinstance(name, ast.Name) and isinstance(name.ctx, ast.Store)
    ]
    assert [name for name, count in Counter(names).items() if count > 1] == []


def test_the_opponent_is_the_human_only_while_the_talk_is_made() -> None:
    who = 0x0604F39F  # the game's own address, read at 0x0600E2C0
    seen: list[tuple[int, int]] = []
    for i, stock in enumerate(mode.TALK_STEPS):
        cpu = talk_cpu(0x11)
        freed: list[int] = []
        cpu.stubs[mode.FREE_OBJECT] = partial(note_object, freed)
        cpu.r[4], cpu.pr = mode.G, 0x06000000
        if stock == mode.TALK_WAIT:  # P1's buttons skip the talk
            assert cpu.run(mode.TALK + 4 * i) == stock
            assert cpu.stores == {who: 1} and cpu.r[4] == mode.G
            continue
        cpu.stubs[stock] = lambda c: seen.append((c.stores[who], c.r[4]))
        cpu.run(mode.TALK + 4 * i, limit=200)
        assert seen.pop() == (2, mode.G)
        # Only the box with a line in it is left.
        assert freed == ([PORTRAIT] if stock == mode.TALK_SETUP else [])
        # What loads after the talk goes by the human too.
        assert cpu.stores[who] == (1 if stock == mode.TALK_LOAD else 2)


@pytest.mark.parametrize("fighter", range(18))
def test_each_opponent_has_a_line_that_fits(fighter: int) -> None:
    cpu = talk_cpu(fighter)
    cpu.stubs[mode.FREE_OBJECT] = lambda c: None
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


class Live(Cpu):
    """A Cpu whose stores change memory."""

    def store(self, address: int, value: int, size: int) -> None:
        super().store(address, value, size)
        data = (value & (1 << 8 * size) - 1).to_bytes(size, "big")
        offset = address - self.base
        if 0 <= offset < len(self.code):
            self.code = self.code[:offset] + data + self.code[offset + size :]
        else:
            poke(self.bytes_at, address, data)

    def bytes(self, address: int, size: int) -> bytes:
        return bytes(self.bytes_at[address + i] for i in range(size))


CURSOR_1, CURSOR_2 = 0x06051134, 0x060511B4


SELECT_HOOKS_AT = 0x0608C000


def select_cpu(flag: int = mode.DRAMATIC) -> Live:
    """The select screen, with P1 at Cammy and classic, and P2 at Rose."""
    _, res_at = mode.resident(course=True, choose=True)
    code, _ = mode.select_hooks(
        SELECT_HOOKS_AT, res_at["pick"], res_at["select_name"], False
    )
    memory = {mode.G + mode.FLAG: flag, mode.G + mode.PLAYING: 1}
    memory |= {mode.G + mode.HUMAN: 0}
    for cursor, slot in ((CURSOR_1, mode.P1), (CURSOR_2, mode.P2)):
        poke(memory, cursor + 60, bytes(4))
        poke(memory, cursor + 64, slot.to_bytes(4))
    poke(memory, mode.PAD, bytes(range(24)))
    poke(memory, mode.P1 + mode.VARIANT, bytes((3, 1)))
    poke(memory, mode.P2 + mode.VARIANT, bytes((2, 1)))
    memory |= {mode.P1 + mode.FIGHTER: 0x1E, mode.P2 + mode.FIGHTER: 9}
    memory |= {mode.P2 + mode.COLOUR: 0}
    cpu = Live(code, SELECT_HOOKS_AT, memory)
    cpu.stubs[mode.WRITE] = lambda c: None
    return cpu


def step(cpu: Live, label: str, cursor: int, picks: int = 0) -> int:
    """Run a cursor's routine, in which the stock roster picks for ``picks``."""

    def stock(c: Cpu) -> None:
        assert c.r[4] == cursor
        human = mode.G + mode.HUMAN
        c.store(human, c.read(human, 1) | picks, 1)

    _, res_at = mode.resident(course=True, choose=True)
    _, at = mode.select_hooks(
        SELECT_HOOKS_AT, res_at["pick"], res_at["select_name"], False
    )
    cpu.stubs[mode.ROSTER] = stock
    cpu.r[4], cpu.r[15], cpu.pr = cursor, 0x06001000, 0x06000000
    ends = (mode.PICKED, mode.BLINK, mode.VERSUS, mode.VERSUS + 0x30)
    return cpu.run(at[label], limit=300, stops=ends)


def test_p1_picks_a_fighter_and_then_a_partner_with_the_second_cursor() -> None:
    cpu = select_cpu()
    pick = mode.resident(course=True, choose=True)[1]["pick"]

    def who() -> tuple[int, int]:
        return cpu.read(mode.G + mode.PLAYING, 1), cpu.read(mode.G + mode.HUMAN, 1)

    step(cpu, "roster", CURSOR_1)
    assert who() == (1, 0)
    step(cpu, "roster", CURSOR_1, picks=1)
    assert who() == (3, 1)  # the second cursor appears
    assert step(cpu, "picked", CURSOR_1) == mode.BLINK  # and the first one waits
    step(cpu, "roster", CURSOR_2)
    # Moved by pad 1. The first long says what is plugged in, and stays pad 2's own.
    assert cpu.bytes(mode.PAD + 12, 12) == bytes((12, 13, 14, 15, *range(4, 12)))
    assert who() == (3, 1)
    step(cpu, "roster", CURSOR_2, picks=2)
    assert who() == (1, 3)  # the partner's figure must see this once, to leave later
    assert bytes(cpu.read(pick + i, 1) for i in range(3)) == bytes((2, 1, 9))
    assert cpu.bytes(mode.P2 + mode.VARIANT, 2) == bytes(2)
    assert cpu.bytes(mode.P1 + mode.VARIANT, 2) == bytes((3, 1))
    assert step(cpu, "picked", CURSOR_1) == mode.PICKED  # on to style and speed
    assert step(cpu, "picked", CURSOR_2) == 0x06000000
    assert cpu.read(CURSOR_2 + 4, 1) == 2  # the game frees it
    assert who() == (1, 1)  # one player again


def test_the_select_screen_of_other_modes_is_stock() -> None:
    _, res_at = mode.resident(course=True, choose=True)
    _, at = mode.select_hooks(
        SELECT_HOOKS_AT, res_at["pick"], res_at["select_name"], False
    )
    for flag in (0, 1):
        for cursor in (CURSOR_1, CURSOR_2):
            cpu = select_cpu(flag)
            assert step(cpu, "picked", cursor) == mode.PICKED
            cpu.pr = 0x06000000
            del cpu.stubs[mode.ROSTER]
            assert cpu.run(at["roster"], stops=(mode.ROSTER,)) == mode.ROSTER
            assert cpu.r[4] == cursor and cpu.pr == 0x06000000 and not cpu.stores
        assert step(select_cpu(flag), "versus", CURSOR_1) == mode.VERSUS
    assert step(select_cpu(), "versus", CURSOR_1) == mode.VERSUS + 0x30


CLIPS = [bytes([n]) * size for n, size in ((1, 600), (2, 3000), (3, 700))]
SONG_KEYS = [[60], [61, 62, 61]]


def voice_cpu(
    channels: tuple[int, ...] = (1,),
    songs: list[list[int]] = SONG_KEYS,
    clips: list[bytes] = CLIPS,
) -> Live:
    """Ken's sound file. Sound 60 is the first of ``channels``, each playing
    one of the last songs; the sound after them has none."""
    at, layers = 14 + 32 * len(clips), b""
    for i, clip in enumerate(clips):
        size = len(clip) - 2
        layers += struct.pack(">2BI2H", 60 + i, 60 + i, 0x20100000 | at, size, size)
        layers += bytes(22)
        at += len(clip)
    tones = struct.pack(">5H", 10, 10, 10, 10, 10) + bytes([2, 0, len(clips) - 1, 0])
    tones += layers + b"".join(clips)
    head, places, events = 2 + 4 * len(songs), b"", b""
    for keys in songs:
        places += struct.pack(">I", head + len(events))
        song = struct.pack(">4H", 480, 0, 8, 0)
        for key in keys:
            song += bytes([0xB0, 32, 1, 0, 0xC0, 0, 0, 0xB0, 7, 127, 0])
            song += bytes([0, key, 127, 9, 0])
        song += b"\x83"
        events += song + bytes(len(song) % 2)
    music = struct.pack(">H", len(songs)) + places + events
    first = len(songs) - len(channels)  # the last songs are the ones with a sound
    rows = b"".join(
        bytes([0, channel, 1, first + i, 0x10, 0x72, 0, 0])
        for i, channel in enumerate(channels)
    )
    rows += b"\0\xff" + bytes(6)
    size = len(tones) + len(music)
    memory: dict[int, int] = {}
    poke(memory, mode.VOICES, tones + music + bytes(-size % 2048) + rows)
    poke(memory, mode.SOUND_SIZES + 4 * (KEN + 1), struct.pack(">I", 0x06048768))
    poke(memory, 0x06048768, struct.pack(">2I", len(tones), len(music)))
    poke(memory, 0xFFFFFE92, bytes(2))  # the cache control register
    poke(memory, mode.P1 + mode.LIFE, bytes((0, 144)))
    calls = range(mode.ROUND_CALLS, mode.ROUND_CALLS_END)
    poke(memory, mode.SOUND_MAP - 16, bytes([2]))  # side 2's bank
    poke(memory, mode.SOUND_RAM + mode.ROUND_CALLS, bytes(n * 7 & 255 for n in calls))
    poke(memory, mode.OBJECTS, bytes(mode.OBJECT * mode.OBJECT_COUNT))
    hooks = {0x06019160: (1, 2)}
    return Live(mode.extra(hooks, bytes(480 * 31), KEN), mode.EXTRA, memory)


def say(
    cpu: Live, slot: int, sound: int, entry: str = "voice_a", limit: int = 60000
) -> int:
    cpu.r = list(range(16))
    cpu.r[4], cpu.r[6], cpu.r[15] = slot, sound, 0x06010000
    at = mode.PARTNER_SLOTS[entry]
    assert cpu.run(at, limit=limit) == mode.SAY[entry]
    assert cpu.r[4] == slot and cpu.r[8:15] == list(range(8, 15))
    assert cpu.r[15] == 0x06010000 - 16  # what the stock routine has pushed by then
    assert cpu.bytes(cpu.r[15] + 4, 4) == struct.pack(">I", cpu.r[6])
    return cpu.r[6]


@pytest.mark.parametrize("again", (False, True))
def test_the_partners_voice_bank_ends_a_mirror_matchs_shorter_map(again: bool) -> None:
    """P1 and the opponent alike share one bank: the map ends two entries early."""
    cpu = voice_cpu()
    at = mode.SOUND_MAP - 16
    poke(cpu.bytes_at, at, bytes([3 if again else 0xFF]))
    say(cpu, mode.THIRD, 0x60)
    entries = struct.unpack(">5I", cpu.bytes(at, 20))
    assert [n >> 24 for n in entries[::2]] == [3, 0x13, 0xFF]


@pytest.mark.parametrize("entry", mode.SAY)
def test_the_partners_voice_is_from_their_own_file(entry: str) -> None:
    cpu = voice_cpu()
    sound = say(cpu, mode.THIRD, 0x60, entry)
    row = cpu.bytes(mode.SOUND_ROWS + 8 * sound, 8)
    assert row == bytes([0, 6, 3, 1, 0x10, 0x72, 0, 0])
    entries = struct.unpack(">5I", cpu.bytes(mode.SOUND_MAP, 20))
    assert [n >> 24 for n in entries[::2]] == [3, 0x13, 0xFF]
    tones, songs = (mode.SOUND_RAM + (n & 0xFFFFF) for n in entries[:3:2])
    # Every one of the song's notes uses the third bank.
    song = songs + struct.unpack(">I", cpu.bytes(songs + 6, 4))[0] + 8
    assert [cpu.bytes(song + 16 * i, 3)[2] for i in range(3)] == [3, 3, 3]
    # The rest of a long clip follows, a piece a frame, well ahead of its playing.
    cpu.stubs[mode.base.ONE] = lambda cpu: None
    poke(cpu.bytes_at, 0x06053934, bytes(2))
    poke(cpu.bytes_at, mode.RAW, bytes(2))
    for i in (1, 2):
        at = tones + 14 + 32 * i
        place = struct.unpack(">I", cpu.bytes(at + 2, 4))[0]
        assert place >> 20 == 0x201
        clip = tones + (place & 0xFFFFF)
        assert cpu.bytes(clip, 512) == CLIPS[i][:512]
    second = tones + (struct.unpack(">I", cpu.bytes(tones + 48, 4))[0] & 0xFFFFF)
    for _ in range(2):
        cpu.pr = 0x06020000
        cpu.r[4] = mode.THIRD
        poke(cpu.bytes_at, mode.THIRD + mode.FLASH, bytes(1))
        poke(cpu.bytes_at, mode.THIRD + mode.rules.CPU, bytes(1))
        poke(cpu.bytes_at, mode.P2 + mode.THROW, bytes(1))
        cpu.run(mode.PARTNER_SLOTS["one"], limit=20000)
    assert cpu.bytes(second, 3000) == CLIPS[1]


@pytest.mark.parametrize(
    ("life", "stock", "channel"),
    [(144, 0, 2), (0, 0, 2), (144, 1, 6), (0, 1, 6), (-1, 0, 0), (-1, 1, 1)],
)
def test_a_knockouts_sound_does_not_silence_the_partner(
    life: int, stock: int, channel: int
) -> None:
    # It rings out on channel 2 for seconds, and P1 needs their own no longer.
    cpu = voice_cpu(channels=(stock,))
    poke(cpu.bytes_at, mode.P1 + mode.LIFE, struct.pack(">h", life))
    sound = say(cpu, mode.THIRD, 0x60)
    assert cpu.read(mode.SOUND_ROWS + 8 * sound, 2) == channel


def clip_of(cpu: Live, i: int) -> bytes:
    """What sound memory has where the bank says the clip is."""
    tones = mode.SOUND_RAM + mode.TONES
    place = struct.unpack(">I", cpu.bytes(tones + 14 + 32 * i + 2, 4))[0]
    return cpu.bytes(tones + (place & 0xFFFFF), len(CLIPS[i]))


def test_a_line_said_over_a_cry_leaves_it_whole() -> None:
    # Cammy's "Come on" is said five frames after her cloak's cry (EXP-0137).
    cpu = voice_cpu(channels=(0, 1), songs=[[61], [62]])
    cry, line = (say(cpu, mode.THIRD, sound) for sound in (0x60, 0x61))
    rows = [cpu.read(mode.SOUND_ROWS + 8 * n, 2) for n in (cry, line)]
    assert rows == [2, 6]
    assert clip_of(cpu, 1) == CLIPS[1]


@pytest.mark.parametrize("big", [0, 1])
def test_a_line_too_long_to_share_the_room_cuts_the_last(big: int) -> None:
    sizes = [3000, 3000]
    sizes[big] = mode.SHARED_CLIP + 2
    clips = [bytes([n + 1]) * size for n, size in enumerate(sizes)]
    cpu = voice_cpu(channels=(0, 1), songs=[[60], [61]], clips=clips)
    rows = [say(cpu, mode.THIRD, sound, limit=300000) for sound in (0x60, 0x61)]
    assert [cpu.read(mode.SOUND_ROWS + 8 * n, 2) for n in rows] == [2, 2]
    # With P1 out since, the knockout's sound may have that channel.
    poke(cpu.bytes_at, mode.P1 + mode.LIFE, b"\xff\xff")
    sound = say(cpu, mode.THIRD, 0x61, limit=300000)
    assert cpu.read(mode.SOUND_ROWS + 8 * sound, 2) == 1


def test_no_one_else_and_no_other_sound_is_changed() -> None:
    cpu = voice_cpu()
    before = cpu.bytes_at.copy()
    for slot, sound in ((mode.P1, 0x60), (mode.P2, 0x60), (mode.THIRD, 0x2F)):
        assert say(cpu, slot, sound) == sound
    assert {a for a in cpu.stores if a >> 20 != 0x060} == set()
    assert all(cpu.bytes_at[at] == byte for at, byte in before.items())


def test_a_sound_the_partner_does_not_have_is_silent() -> None:
    cpu = voice_cpu()
    assert say(cpu, mode.THIRD, 0x61) == mode.OWN_ROW + 6
    assert mode.SOUND_MAP not in cpu.stores


def test_the_round_calls_are_there_whenever_one_is_asked_for() -> None:
    cpu = voice_cpu()
    at, size = mode.SOUND_RAM + mode.ROUND_CALLS, 0x75DC
    assert size == mode.ROUND_CALLS_END - mode.ROUND_CALLS
    stock = cpu.bytes(at, size)
    for sound in (mode.ROUND_1, mode.FIGHT - 1):
        keep_calls(cpu)
        say(cpu, mode.THIRD, 0x60)  # after the setup: behind the opponent's line
        assert cpu.bytes(at, size) != stock
        keep_calls(cpu)  # a setup with the partner's bank there keeps the first copy
        assert say(cpu, 0, sound, limit=200000) == sound
        assert cpu.bytes(at, size) == stock
        # Nor does the partner speak over it.
        assert say(cpu, mode.THIRD, 0x60) == mode.OWN_ROW + 6
        assert cpu.bytes(at, size) == stock
        assert say(cpu, 0, mode.FIGHT) == mode.FIGHT
        assert say(cpu, mode.THIRD, 0x60) != mode.OWN_ROW + 6
    cpu.r[15], cpu.pr = 0x06010000, 0x06020000
    cpu.run(mode.SLOTS["uninstall"], limit=200000)
    assert cpu.bytes(at, size) == stock


def keep_calls(cpu: Live) -> None:
    """The start of ``restart``, a round's setup."""
    cpu.r[9], cpu.r[15], cpu.pr = mode.THIRD, 0x06010000, 0x06020000
    # It goes on to the function tables, which this memory does not have.
    with pytest.raises(AssertionError, match=f"unmapped {mode.base.TABLE:08X}"):
        cpu.run(mode.SLOTS["restart"], limit=200000)


@pytest.mark.parametrize(
    ("major", "step", "minor", "over"),
    [
        (1, 2, 0, 0),
        (1, 2, 1, 0),
        (1, 2, 2, 0),
        (1, 2, 3, 1),
        (1, 2, 4, 1),
        (4, 0, 2, 1),
    ],
)
def test_the_mode_ends_before_the_win_quote(
    major: int, step: int, minor: int, over: int
) -> None:
    code, at = mode.small(0)
    memory: dict[int, int] = {}
    poke(memory, mode.MAJOR, struct.pack(">3H", major, step, minor))
    cpu = Cpu(code, mode.base.STUB, memory)
    cpu.r[15], cpu.pr = 0x06010000, 0x06020000
    ended: list[int] = []
    cpu.stubs[mode.SLOTS["uninstall"]] = lambda cpu: ended.append(1)
    cpu.run(at["leave"])
    assert len(ended) == over


def test_nothing_of_the_partners_outlives_the_mode() -> None:
    # Bison, whom a winning Cammy salutes, would be drawn from P1's artwork: a count
    # of sprites below zero, and a list that VDP1 never finishes (EXP-0137).
    memory: dict[int, int] = {}
    poke(memory, mode.OBJECTS, bytes(mode.OBJECT * mode.OBJECT_COUNT))
    last = mode.OBJECT_COUNT - 1
    owners = {0: mode.THIRD, 1: mode.P1, 5: mode.P2, last: mode.THIRD}
    for i, owner in owners.items():
        at = mode.OBJECTS + mode.OBJECT * i
        poke(memory, at, b"\1")
        poke(memory, at + mode.OWNER, struct.pack(">I", owner))
    # One that is free already still has its last owner.
    at = mode.OBJECTS + mode.OBJECT * 2 + mode.OWNER
    poke(memory, at, struct.pack(">I", mode.THIRD))
    poke(memory, 0xFFFFFE92, bytes(2))
    hooks = {0x06019160: (1, 2)}
    cpu = Live(mode.extra(hooks, bytes(480 * 31), KEN), mode.EXTRA, memory)
    freed: list[int] = []
    cpu.stubs[mode.FREE_OBJECT] = lambda cpu: freed.append(cpu.r[4])
    cpu.r[8:16], cpu.pr = [*range(8, 15), 0x06010000], 0x06020000
    cpu.run(mode.SLOTS["uninstall"], limit=200000)
    assert freed == [mode.OBJECTS, mode.OBJECTS + mode.OBJECT * last]
    assert cpu.r[8:16] == [*range(8, 15), 0x06010000]


def test_the_jumps_to_the_partners_voice() -> None:
    for name, start in (("voice_a", 0x06019160), ("voice_b", 0x06019112)):
        first = start & ~3
        longs = [mode.SPEECH[at][1] for at in range(first, first + 12, 4)]
        code = struct.pack(">3I", *longs)[start & 3 :]
        cpu = Cpu(code, start)
        assert cpu.run(start) == mode.PARTNER_SLOTS[name]


@pytest.mark.parametrize(
    ("slot", "p1", "third", "marked"),
    [
        ("P1", -1, 5, 0),  # out, but the partner still has to pose
        ("THIRD", 5, -1, 0),
        ("P1", -1, -1, 1),  # both are out
        ("THIRD", -1, -1, 1),
        ("P1", 5, -1, 1),  # whoever stands has posed
        ("THIRD", -1, 5, 1),
        ("P2", -1, 5, 2),  # the opponent, as in the stock game
    ],
)
def test_a_partner_who_is_out_does_not_end_the_winners_pose(
    slot: str, p1: int, third: int, marked: int
) -> None:
    longs = [new for _, new in mode.POSED_JUMP.values()]
    jump = Cpu(struct.pack(">3I", *longs), 0x0607A8A8)
    assert jump.run(0x0607A8A8) == mode.PARTNER_SLOTS["posed"]
    memory = lives(p1, third)
    poke(memory, mode.P2 + mode.LIFE, struct.pack(">h", -1))
    for side, who in ((0, mode.P1), (0, mode.THIRD), (1, mode.P2)):
        poke(memory, who + mode.SIDE_OF, bytes([side]))
    poke(memory, mode.POSES_DONE, b"\0")
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)
    cpu.r[4], cpu.pr = getattr(mode, slot), 0x06000000
    assert cpu.run(mode.PARTNER_SLOTS["posed"]) == 0x06000000
    assert cpu.read(mode.POSES_DONE, 1) == marked


@pytest.mark.parametrize("name", ["threw_second", "threw_first"])
@pytest.mark.parametrize(
    ("p2", "third", "again"),
    [(1, 0, True), (1, 0xFF, False), (0, 0, False)],  # FF is on whoever is thrown
)
def test_a_throw_of_the_partner_moves_no_one_twice(
    name: str, p2: int, third: int, again: bool
) -> None:
    start, on = mode.THREW[name]
    longs = [mode.THROW_JUMPS[at][1] for at in range(start, start + 12, 4)]
    jump = Cpu(struct.pack(">3I", *longs), start)
    assert jump.run(start) == mode.PARTNER_SLOTS[name]
    memory = {mode.P2 + mode.THROW: p2, mode.THIRD + mode.THROW: third}
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)
    cpu.r[15] = 0x06001000 - 8
    cpu.store(0x06001000 - 4, 0x06000000, 4)  # the caller's, under a slot's address
    cpu.stack[0x06001000 - 4] = 0x06000000
    end = cpu.run(mode.PARTNER_SLOTS[name], stops=(mode.UPDATE_AGAIN, on))
    assert end == (mode.UPDATE_AGAIN if again else on)
    assert cpu.r[15] == 0x06001000 - (0 if again else 8)
    if again:
        assert cpu.pr == 0x06000000


@pytest.mark.parametrize(
    ("thrown", "by", "let_go", "p1_turn", "partners_turn"),
    [
        (0xFF, "P1", False, ["P1", "P2"], ["THIRD"]),  # as in the stock game
        (0xFF, "THIRD", False, ["P1"], ["THIRD", "P2"]),
        (0xFF, "THIRD", True, ["P1"], ["THIRD", "P2"]),  # let go in that very frame
        (0, "THIRD", False, ["P1", "P2"], ["THIRD"]),
    ],
)
def test_an_opponent_held_by_the_partner_moves_after_them(
    thrown: int, by: str, let_go: bool, p1_turn: list[str], partners_turn: list[str]
) -> None:
    jump = Cpu(b"".join(struct.pack(">I", v) for _, v in mode.HELD_JUMP.values()), 0)
    assert jump.run(2) == mode.PARTNER_SLOTS["held_p2"]
    cpu = supers_cpu(0, 0, 0)
    cpu.store(mode.P2 + mode.THROW, thrown, 1)
    cpu.store(mode.P2 + mode.contact.LINK, getattr(mode, by), 4)
    names = {getattr(mode, n): n for n in ("P1", "P2", "THIRD")}
    assert cpu.run(mode.PARTNER_SLOTS["both"], stops=(mode.base.UPDATE,))
    for slot, turn in (("held_p2", p1_turn), ("one", partners_turn)):
        moved, start = [], mode.PARTNER_SLOTS[slot]
        cpu.r[4], cpu.pr = mode.THIRD, 0x06000000
        while (at := cpu.run(start, stops=(mode.base.ONE,))) == mode.base.ONE:
            moved.append(names[cpu.r[4]])
            if let_go and moved == ["THIRD"]:
                cpu.store(mode.P2 + mode.THROW, 0, 1)
            if cpu.pr == 0x06000000:  # its last call is a jump
                break
            start = cpu.pr
        assert at in (mode.base.ONE, 0x06000000)
        assert moved == turn


def test_the_pause_menu_leaves_the_partners_colours_alone() -> None:
    text, table = mode.MENU_TEXT_ROW, (mode.MENU_TEXT_ROW - 0x10) * 32
    assert text not in (mode.PARTNER_BANK, 0x1F)  # 1F: the row under the cursor
    news = [new for _, new in mode.MENU_ROW.values()]
    assert sum(new >> 16 == table for new in news) == 3
    assert sum(new >> 16 == text for new in news) == 15
    assert sum(new & 0xFFFF == 0xEA00 | text for new in news) == 1


@pytest.mark.parametrize(
    ("fighter", "joined", "cpu_plays", "raw"),
    [
        (0x1A, 0, 0, 0x8000),  # classic Ken has no scripts: our own AI
        (0x1A, 1, 0, 0),  # until pad 2 is used
        (KEN, 0, 1, 0),
        (KEN, 1, 0, 0),
    ],
)
def test_who_plays_the_partner(
    fighter: int, joined: int, cpu_plays: int, raw: int
) -> None:
    code, labels = mode.small(0x06000100, think=True)
    memory: dict[int, int] = {}
    poke(memory, 0x06053934, bytes(2))
    memory[mode.JOINED] = joined
    memory[mode.THIRD + mode.FIGHTER] = fighter
    cpu = Machine(code, mode.base.STUB, memory)

    def think(c: Cpu) -> None:
        c.r[2] = 0x8000

    cpu.stubs[mode.PARTNER_SLOTS["think"]] = think
    assert cpu.run(labels["who"], stops=(0x06000100,)) == 0x06000100
    assert cpu.read(mode.RAW, 2) & 0xFFFF == raw
    assert cpu.read(mode.THIRD + 2, 1) == 1  # the game reads that pad's buttons
    assert cpu.read(mode.THIRD + mode.rules.CPU, 1) == cpu_plays


def test_the_colours_are_copied_before_the_partners_artwork() -> None:
    """Only the vertical blank hides a copy to colour memory (EXP-0119)."""
    code, at = mode.small(0, think=True)
    memory: dict[int, int] = {}
    poke(memory, mode.MAJOR, struct.pack(">3H", 1, 2, 2))
    cpu = Machine(code, mode.base.STUB, memory)
    cpu.r[15], cpu.pr = 0x06010000, 0x06020000
    queued: list[int] = []
    cpu.stubs[mode.base.AFTER_A[1]] = lambda c: queued.append(1)
    assert cpu.run(at["leave"]) == mode.drawing.FINISH
    assert queued == [1]
    assert (cpu.r[15], cpu.pr) == (0x06010000, 0x06020000)
    artwork = mode.drawing.finish(mode.RETURN, late=True)
    assert mode.base.pack([mode.base.AFTER_A[1]]) not in artwork


@pytest.mark.parametrize(
    ("slot", "thirds", "p1", "partner", "to", "gain"),
    [
        (mode.P1, 0, 0x01, 0x10, mode.P1, 6),
        (mode.P1, 0, 0x1A, 0x10, mode.P1, 0),  # classic Ken has no supers
        (mode.P1, 1, 0x1A, 0x10, mode.THIRD, 6),  # M. Bison's hit, given to side 1
        (mode.P1, 1, 0x01, 0x1A, mode.THIRD, 0),
        (mode.THIRD, 0, 0x01, 0x1A, mode.THIRD, 0),
        (mode.P2, 1, 0x1A, 0x1A, mode.P2, 6),
    ],
)
def test_only_a_fighter_with_supers_fills_the_meter(
    slot: int, thirds: int, p1: int, partner: int, to: int, gain: int
) -> None:
    memory = {mode.P1 + mode.FIGHTER: p1, mode.THIRD + mode.FIGHTER: partner}
    memory |= {mode.NO_SUPERS + n: int(n == 0x1A) for n in (0x01, 0x10, 0x1A)}
    memory[mode.PARTNERS_HIT] = thirds
    memory |= {slot + mode.CLASSIC: 0 for slot in (mode.P1, mode.THIRD)}
    code = mode.extra({}, bytes(480 * 31), KEN)
    cpu = Machine(code, mode.EXTRA, memory)
    cpu.r[14], cpu.r[5] = slot, 6
    assert cpu.run(mode.PARTNER_SLOTS["credit"]) == 0x0600BBA0
    assert (cpu.r[14], cpu.r[5]) == (to, gain)


@pytest.mark.parametrize("slot", [mode.P1, mode.THIRD])
@pytest.mark.parametrize(("classic", "gain"), [(0, 6), (1, 0), (2, 6)])
def test_classic_cammy_does_not_fill_the_meter(
    slot: int, classic: int, gain: int
) -> None:
    # She has Cammy's number, and a mark of her own (1); Linn (2) keeps supers.
    memory = {slot + mode.FIGHTER: mode.CAMMY, slot + mode.CLASSIC: classic}
    memory |= {mode.NO_SUPERS + mode.CAMMY: 0, mode.PARTNERS_HIT: 0}
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)
    cpu.r[14], cpu.r[5] = slot, 6
    assert cpu.run(mode.PARTNER_SLOTS["credit"]) == 0x0600BBA0
    assert cpu.r[5] == gain


@pytest.mark.parametrize(
    ("slot", "expected"),
    [
        (mode.THIRD, 0x06000000),  # partner Cammy skips P1's six-colour paint
        (mode.P1, mode.SUIT_CAVE),
        (mode.P2, mode.SUIT_CAVE),
    ],
)
def test_partners_cammy_skips_p1_suit_cave(slot: int, expected: int) -> None:
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, {})
    cpu.pr = 0x06000000
    cpu.r[1], cpu.r[2], cpu.r[5], cpu.r[14] = 0x0607CFB4, 0, 0x0609F2B2, slot
    assert cpu.run(mode.PARTNER_SLOTS["suit"]) == expected
    assert (cpu.r[1], cpu.r[2], cpu.r[5], cpu.r[14]) == (
        0x0607CFB4,
        0,
        0x0609F2B2,
        slot,
    )


@pytest.mark.parametrize(
    ("cell", "base", "classic", "colour", "to"),
    [
        (5920, mode.drawing.VRAM >> 3, 1, 0x45F0, None),  # not a part of the beret
        (5921, mode.drawing.VRAM >> 3, 1, 0x4510, None),
        (5921, mode.drawing.VRAM >> 3, 0, 0x45F0, None),  # Cammy's own colours
        (5921, 0xB000, 1, 0x45F0, mode.BERET),  # P1: the stock routine
    ],
)
def test_the_partners_beret_is_red(
    cell: int, base: int, classic: int, colour: int, to: int | None
) -> None:
    memory = {mode.THIRD + mode.CLASSIC: classic}
    poke(memory, 0x06002006, b"\x45\xf0")
    poke(memory, 0x06010010, struct.pack(">L", base))
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    cpu.r[8], cpu.r[12] = cell, 0x06002020
    assert cpu.run(mode.PARTNER_SLOTS["beret"]) == (to or 0x06000000)
    assert cpu.read(0x06002006, 2) == colour


FAR_LEFT, GROUND_Y = 0x200, 0xD0


def thinker(fighter: int, x: int, meter: int = 0, supers: int = 0) -> Machine:
    memory: dict[int, int] = {}
    for slot, at in ((mode.THIRD, FAR_LEFT), (mode.P2, x)):
        poke(memory, slot, bytes(0x160))
        poke(memory, slot + 0x10, struct.pack(">h", at))
        poke(memory, slot + 0x14, struct.pack(">h", GROUND_Y))
        poke(memory, slot + mode.GROUND, struct.pack(">h", GROUND_Y))
        poke(memory, slot + mode.LIFE, struct.pack(">h", 144))
    memory[mode.THIRD + mode.FIGHTER] = fighter
    memory[mode.THIRD + mode.SUPERS] = supers
    poke(memory, mode.THIRD + mode.rules.METER, struct.pack(">h", meter))
    return Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)


def thought(cpu: Machine) -> int:
    cpu.pr = 0x06000000
    cpu.r[15] = 0x06010000
    saved = cpu.r[8:15] = [0x111 * n for n in range(7)]
    assert cpu.run(mode.PARTNER_SLOTS["think"], limit=400) == 0x06000000
    assert cpu.r[8:15] == saved
    return cpu.r[2]


def held(command: int, forward: int) -> int:
    """A command of partner_ai.py as pad buttons."""
    pad = (command & 0x30) << 8
    pad |= forward if command & ai.FORWARD else 0
    pad |= 0xC000 ^ forward if command & ai.BACK else 0
    pressed = sum(bit for button, bit in ai.BUTTONS.items() if command & button)
    return pad | int(pressed)


def script(name: str, forward: int) -> list[int]:
    return [held(c, forward) for c, n in ai.SCRIPTS[name] for _ in range(n)]


@pytest.mark.parametrize("fighter", ai.SPECIALS)
@pytest.mark.parametrize(
    ("distance", "band"), [(0x30, 0), (0x60, 1), (0xC0, 2), (-0x30, 0), (-0xC0, 2)]
)
def test_the_partners_ai_plays_whole_scripts(
    fighter: int, distance: int, band: int
) -> None:
    cpu = thinker(fighter, FAR_LEFT + distance)
    forward = 0x8000 if distance > 0 else 0x4000
    own = ai.SPECIALS[fighter]
    names = {own[c] if isinstance(c, int) else c for c in ai.CHOICES[band]}
    if band == 1:  # no meter
        names = {own[c] if isinstance(c, int) else c for c in ai.CHOICES[1] if c != 4}
    presses = [thought(cpu) for _ in range(500)]
    at, seen = 0, set()
    while at < len(presses) - 120:
        fits = [
            n
            for n in names
            if presses[at : at + len(script(n, forward)) + 1]
            == [*script(n, forward), 0]
        ]
        assert fits, (at, [hex(p) for p in presses[at : at + 20]])
        name = max(fits, key=lambda n: len(script(n, forward)))
        seen.add(name)
        at += len(script(name, forward)) + 1
    assert len(seen) > 2


@pytest.mark.parametrize(
    ("meter", "supers", "ever"), [(47, 0, False), (48, 0, True), (144, 2, False)]
)
def test_the_partners_ai_spends_meter_only_if_it_can(
    meter: int, supers: int, ever: bool
) -> None:
    cpu = thinker(0x1E, FAR_LEFT + 0x60, meter, supers)
    start = ai.scripts()[1][ai.NAMES.index("super k")]
    at = cpu.code.index(ai.scripts()[0]) + mode.EXTRA + start + 2
    mind = cpu.code.index(struct.pack(">3I", 0, 1, 0)) + mode.EXTRA
    began = False
    for _ in range(900):
        thought(cpu)
        began |= cpu.read(mind, 4) == at
    assert began == ever


@pytest.mark.parametrize(("distance", "ever"), [(0x30, True), (0xC0, False)])
def test_the_partners_ai_tries_supers_close_too(distance: int, ever: bool) -> None:
    cpu = thinker(0x1E, FAR_LEFT + distance, 144)
    start = ai.scripts()[1][ai.NAMES.index("super k")]
    at = cpu.code.index(ai.scripts()[0]) + mode.EXTRA + start + 2
    mind = cpu.code.index(struct.pack(">3I", 0, 1, 0)) + mode.EXTRA
    began = 0
    for _ in range(3000):
        thought(cpu)
        began += cpu.read(mind, 4) == at
    assert (began > 0) == ever


@pytest.mark.parametrize(
    ("fighter", "least", "most"), [(0x1E, 0.35, 0.5), (ai.EVIL_RYU, 0.1, 0.25)]
)
def test_how_often_the_partners_ai_picks_a_super(
    fighter: int, least: float, most: float
) -> None:
    cpu = thinker(fighter, FAR_LEFT + 0x30, 144)
    data, starts = ai.scripts()
    at = [cpu.code.index(data) + mode.EXTRA + start + 2 for start in starts]
    mind = cpu.code.index(struct.pack(">3I", 0, 1, 0)) + mode.EXTRA
    began: Counter[int] = Counter()
    last = 0
    for _ in range(6000):
        thought(cpu)
        now = cpu.read(mind, 4)
        began[now] += now != last  # a first step can be held for some frames
        last = now
    supers = sum(began[at[ai.NAMES.index(name)]] for name in ("super k", "super p"))
    assert least < supers / sum(began[start] for start in at) < most


def test_the_partners_ai_guards_and_stops() -> None:
    guards = 0
    for wait in range(1, 41):
        cpu = thinker(0x1A, FAR_LEFT + 0x40)
        for _ in range(wait):
            thought(cpu)
        cpu.store(mode.P2 + mode.STRIKES, 1, 1)
        guards += thought(cpu) == 0x6000  # down and away
    assert 20 <= guards <= 39  # most of the time
    cpu.store(mode.P2 + mode.LIFE, 0xFFFF, 2)
    assert [thought(cpu) for _ in range(5)] == [0] * 5


def count_a_line(code: bytes, blank_at: int) -> tuple[int, int]:
    """The line counter at the last line, with the vertical blank after ``blank_at``
    instructions: how many lines are counted then, and the state of the drawing."""

    class Interrupted(Live):
        steps = 0

        def blank(self) -> None:
            poke(self.bytes_at, mode.SCREEN_LINES, bytes(2))
            poke(self.bytes_at, mode.DRAWING, bytes(2))
            self.steps = -1000

        def word(self, address: int, fmt: str = ">H") -> int:
            if self.steps >= blank_at and not self.sr:
                self.blank()
            self.steps += 1
            return super().word(address, fmt)

    literals = struct.pack(">H3I", 0xEF, mode.DRAWING, mode.SCREEN_LINES, 0x25D0000C)
    memory: dict[int, int] = {}
    poke(memory, mode.SCREEN_LINES, struct.pack(">H", 261))
    poke(memory, mode.DRAWING, struct.pack(">H", 1))
    gap = bytes(0x0600F49E - mode.LINE_COUNTER - len(code))
    cpu = Interrupted(code + gap + literals, mode.LINE_COUNTER, memory)
    cpu.pr = 0x06000000
    assert cpu.run(mode.LINE_COUNTER) == 0x06000000
    if cpu.steps >= 0:  # held back until the routine is done
        cpu.blank()
    return cpu.read(mode.SCREEN_LINES, 2), cpu.read(mode.DRAWING, 2)


def test_the_line_count_always_starts_again() -> None:
    stock, ours = mode.COUNT_LINES
    assert len(stock) == len(ours)
    assert (262, 0) in [count_a_line(stock, n) for n in range(16)]
    assert all(count_a_line(ours, n) in ((0, 0), (1, 0)) for n in range(16))


@pytest.mark.parametrize(
    ("lines", "drawing", "then"), [(240, 0, 3), (239, 0, 0), (240, 1, 1)]
)
def test_drawing_is_still_cut_off_when_it_is_late(
    lines: int, drawing: int, then: int
) -> None:
    code = mode.COUNT_LINES[1] + bytes(0x0600F49E - mode.LINE_COUNTER - 42)
    code += struct.pack(">H3I", 0xEF, mode.DRAWING, mode.SCREEN_LINES, 0x25D0000C)
    memory: dict[int, int] = {}
    poke(memory, mode.SCREEN_LINES, struct.pack(">H", lines))
    poke(memory, mode.DRAWING, struct.pack(">H", drawing))
    cpu = Live(code, mode.LINE_COUNTER, memory)
    cpu.pr = 0x06000000
    assert cpu.run(mode.LINE_COUNTER) == 0x06000000
    assert cpu.read(mode.DRAWING, 2) == then
    assert cpu.read(mode.SCREEN_LINES, 2) == lines + 1
    assert (0x25D0000C in cpu.stores) == (then == 3)


@pytest.mark.parametrize(("state", "to"), [(0, 0x06000000), (2, 0x06023D42)])
def test_the_line_scroll_waits_for_its_frame(state: int, to: int) -> None:
    code = mode.extra({}, bytes(480 * 31), KEN)
    memory: dict[int, int] = {}
    poke(memory, mode.FRAME_STATE, struct.pack(">H", state))
    cpu = Machine(code, mode.EXTRA, memory)
    cpu.pr = 0x06000000
    assert cpu.run(mode.PARTNER_SLOTS["lines"]) == to
    assert cpu.pr == 0x06000000


def test_the_partners_pad_is_put_back() -> None:
    code = mode.extra({}, bytes(480 * 31), KEN)
    memory: dict[int, int] = {}
    poke(memory, 0x06053934, b"\x12\x34")
    poke(memory, mode.RAW, b"\x80\x40")
    memory[mode.THIRD + mode.FLASH] = memory[mode.P2 + mode.THROW] = 0
    memory[mode.THIRD + mode.rules.CPU] = 0
    cpu = Machine(code, mode.EXTRA, memory)
    cpu.pr, cpu.r[4], cpu.r[15] = 0x06000000, mode.THIRD, 0x06010000
    during = []
    cpu.stubs[mode.base.ONE] = lambda c: during.append(c.read(0x06053934, 2))
    cpu.run(mode.PARTNER_SLOTS["one"], limit=2000)
    assert during == [0x8040]
    assert cpu.read(0x06053934, 2) == 0x1234


@pytest.mark.parametrize("cpu_plays", [True, False])
def test_the_partners_cpu_is_as_able_as_the_opponents(cpu_plays: bool) -> None:
    # The game sets these for its own two fighters only (EXP-0138).
    memory: dict[int, int] = {}
    for slot in (mode.THIRD, mode.P2):
        poke(memory, slot, bytes(0x400))
    poke(memory, 0x06053934, bytes(2))
    poke(memory, mode.RAW, bytes(2))
    memory[mode.THIRD + mode.rules.CPU] = cpu_plays
    memory[mode.THIRD + mode.ABILITY] = 0x10
    fields = {mode.ABILITY: 0x1F, mode.SCRIPT_BANK: 0x40, mode.REACTIONS: 4}
    memory |= {mode.P2 + n: value for n, value in fields.items()}
    cpu = Machine(mode.extra({}, bytes(480 * 31), KEN), mode.EXTRA, memory)
    cpu.pr, cpu.r[4], cpu.r[15] = 0x06000000, mode.THIRD, 0x06010000
    bands, seen = [], []
    cpu.stubs[mode.SCRIPT_BAND] = lambda c: bands.append(tuple(c.r[4:6]))

    def one(c: Cpu) -> None:
        seen.append((c.r[4], *(c.read(mode.THIRD + n, 1) for n in fields)))

    cpu.stubs[mode.base.ONE] = one
    cpu.run(mode.PARTNER_SLOTS["one"], limit=2000)
    assert seen == [(mode.THIRD, *((0x1F, 0x40, 4) if cpu_plays else (0x10, 0, 0)))]
    assert bands == [(mode.G, mode.THIRD)] * cpu_plays
    assert cpu.read(mode.THIRD + mode.ABILITY, 1) == 0x10  # it also adds damage


@pytest.mark.parametrize(
    ("p1", "p1_classic", "partner", "partner_classic", "shown"),
    [
        (0x1A, 0, 0x0C, 0, True),  # classic Ken with Dan
        (0x1E, 1, 0x0C, 0, True),  # classic Cammy with Dan
        (0x1E, 1, 0x04, 2, True),  # classic Cammy with Linn (mark 2 has supers)
        (0x04, 2, 0x1E, 1, False),  # Linn with classic Cammy (stock meter shown)
        (0x1A, 0, 0x1B, 0, False),  # two classics
        (0x1A, 0, 0x1E, 1, False),
        (0x00, 0, 0x1A, 0, False),  # the game itself shows it
        (0x00, 0, 0x0C, 0, False),
    ],
)
def test_the_shared_meter_is_shown_for_the_partner(
    p1: int, p1_classic: int, partner: int, partner_classic: int, shown: bool
) -> None:
    pick = 0x06090000
    memory = {
        mode.P1 + mode.FIGHTER: p1,
        mode.P1 + mode.CLASSIC: p1_classic,
        pick: partner,
        pick - 1: partner_classic,
        0xFFFFFE92: 0,
    }
    for n in (0x1A, 0x1B, 0x0C, 0x1E, 0, 0x04):
        memory[mode.NO_SUPERS + n] = n in (0x1A, 0x1B)
    stock = {at: (old, old) for at, (old, _) in mode.SHOW_METER.items()}
    cpu = Machine(mode.extra(stock, bytes(480 * 31), pick), mode.EXTRA, memory)
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    cpu.run(mode.SLOTS["install"], limit=200)
    for at, (old, new) in mode.SHOW_METER.items():
        assert cpu.read(at, 4) == (new if shown else old)


COMMAND = 0x06056038  # VDP1 commands, 32 bytes each; the colour is at + 6


def effects_cpu(colours: list[int], first: int = 3) -> Live:
    memory = partner_memory(mode.THIRD)
    sets = b"".join(bytes([n % 251]) * 32 for n in range(15 * 31))
    poke(memory, mode.NEXT_COMMAND, struct.pack(">H", first))
    poke(memory, mode.COLOURS, sets)
    for i, colour in enumerate(colours):
        poke(memory, COMMAND + 32 * (first + i) + 6, struct.pack(">H", colour))
    return Live(mode.extra({}, sets, KEN), mode.EXTRA, memory)


def draw(cpu: Live, first: int, count: int) -> list[int]:
    """An object of the partner's puts ``count`` commands on the list."""
    cpu.r[14], cpu.r[15] = OBJECT, 0x06010000
    saved = cpu.r[8:14] = [0x111 * n for n in range(6)]
    cpu.store(mode.NEXT_COMMAND, first, 2)
    assert cpu.run(mode.PARTNER_SLOTS["open"], limit=200) == 0x0600F650
    cpu.store(mode.NEXT_COMMAND, first + count, 2)
    assert cpu.run(mode.PARTNER_SLOTS["close"], limit=2000) == 0x0600F696
    assert cpu.r[8:14] == saved
    return [cpu.read(COMMAND + 32 * (first + i) + 6, 2) for i in range(count)]


def test_the_partners_effects_have_their_own_colours() -> None:
    # The body's row, a fireball's twice, the hit spark all share, another effect's.
    cpu = effects_cpu([0x3700, 0x3720, 0x3720, 0x3750, 0x3711, 0x36B0])
    new = draw(cpu, 3, 6)
    first, second = mode.EFFECT_BANKS
    fireball, other = 0x3000 | first << 4, 0x3001 | second << 4
    assert new == [
        0x3000 | mode.PARTNER_BANK << 4,
        fireball,
        fireball,
        0x3750,
        other,
        0x36B0,
    ]
    palette = mode.drawing.PALETTE
    assert cpu.bytes(palette + 32 * first, 32) == bytes([2]) * 32  # their third row
    assert cpu.bytes(palette + 32 * second, 32) == bytes([1]) * 32
    # A third kind in the same frame finds no row and keeps P1's.
    cpu.store(COMMAND + 32 * 20 + 6, 0x3740, 2)
    assert draw(cpu, 20, 1) == [0x3740]
    assert cpu.bytes(palette + 32 * first, 32) == bytes([2]) * 32


def test_the_bison_cammy_salutes_keeps_his_colours() -> None:
    # The game puts them in P1's effect rows for the pose (EXP-0137).
    cpu = effects_cpu([0x3700, 0x3710, 0x3740])
    poke(cpu.bytes_at, mode.drawing.PALETTE + 32 * 0x71, mode.SALUTED[:16])
    assert draw(cpu, 3, 3) == [0x3000 | mode.PARTNER_BANK << 4, 0x3710, 0x3740]


@pytest.mark.parametrize("p1_word0", [0x9333, 0x8000, 0x0000])
def test_a_repaint_of_the_partner_lasts_until_it_is_undone(p1_word0: int) -> None:
    # Bison's teleport paints him once at its start and once at its end (EXP-0137).
    # p1_word0=0x0000 reproduces Linn's palette row 0 (DRA-037).
    contact = mode.contact
    usual, flash = (struct.pack(">16H", *[n] * 16) for n in (0x9111, 0x9222))
    p1 = struct.pack(">16H", p1_word0, *[0x9333] * 15)
    code, entry = contact.frame(False, 0x06000000, mode.AREA, 0x06000000, True)
    memory: dict[int, int] = {}
    for at, row in (
        (contact.P1_ROW, p1),
        (contact.STORED, p1),
        (contact.ROW, usual),
        (contact.PLAIN, usual),
    ):
        poke(memory, at, row)
    poke(memory, contact.KEPT, bytes(32))
    for field in contact.MEMORY:
        poke(memory, mode.P2 + field, b"\0")
    poke(memory, contact.SHADOW, bytes(2))
    cpu = Live(code, contact.FRAME, memory)
    writes = {1: flash, 4: p1, 6: flash, 7: p1}
    seen = []
    for t in range(9):

        def one(cpu: Cpu, t: int = t) -> None:
            if t in writes:
                poke(cpu.bytes_at, contact.P1_ROW, writes[t])

        cpu.stubs[mode.base.ONE] = one
        cpu.r[4], cpu.r[15], cpu.pr = mode.THIRD, 0x06010000, 0x06020000
        cpu.run(entry["one"], limit=2000)
        seen.append(cpu.bytes(contact.ROW, 32))
        assert cpu.bytes(contact.P1_ROW + 2, 30) == p1[2:]  # but the unseen colour
    assert seen == [usual, *[flash] * 3, usual, usual, flash, usual, usual]


def test_the_parts_of_the_partners_pose_have_their_own_colours() -> None:
    # Cammy's cloak is worn in the second row after her body's (EXP-0119).
    cpu = effects_cpu([0x3700, 0x3720])
    cpu.r[4], cpu.r[15], cpu.pr = 7, 0x06010000, 0x06000000
    cpu.store(mode.NEXT_COMMAND, 3, 2)
    assert cpu.run(mode.PARTNER_SLOTS["body_open"], limit=200) == 0x0600F650
    assert cpu.r[4] == 7
    cpu.store(mode.NEXT_COMMAND, 5, 2)
    assert cpu.run(mode.PARTNER_SLOTS["body_close"], limit=2000) == 0x0600F696
    assert [cpu.read(COMMAND + 32 * n + 6, 2) for n in (3, 4)] == [
        0x3000 | mode.PARTNER_BANK << 4,
        0x3000 | mode.EFFECT_BANKS[0] << 4,
    ]


@pytest.mark.parametrize(("classic", "number"), [(0, 0), (1, 1)])
def test_classic_cammys_cloak_goes_with_her_green_suit(
    classic: int, number: int
) -> None:
    sets = b"".join(struct.pack(">H", n) * 16 for n in range(15 * 31))
    memory = {mode.P1 + mode.FIGHTER: KEN, mode.THIRD + mode.CLASSIC: classic}
    memory[mode.P2 + mode.FIGHTER] = KEN
    poke(memory, mode.contact.P1_ROW, bytes(160))
    poke(memory, mode.COLOURS, sets)
    row = mode.drawing.PALETTE + 32 * mode.PARTNER_BANK
    with patch.object(mode.contact, "ROW", row):
        code = mode.extra({}, sets, mode.CAMMY)
        a = Live(code, mode.EXTRA, memory)
        a.pr, a.r[15] = 0x06000000, 0x06010000
        a.run(paint_at(code, mode.CAMMY), limit=2000)
    a.store(mode.NEXT_COMMAND, 0, 2)
    a.store(COMMAND + 6, 0x3720, 2)
    a.run(mode.PARTNER_SLOTS["body_open"], limit=200)
    a.store(mode.NEXT_COMMAND, 1, 2)
    a.run(mode.PARTNER_SLOTS["body_close"], limit=2000)
    cloak = 15 * mode.CAMMY + 5 * number + 2
    at = mode.drawing.PALETTE + 32 * mode.EFFECT_BANKS[0]
    assert a.bytes(at, 32) == struct.pack(">H", cloak) * 16


OTHER_FIGHTER = 0x02


def copy_row(cpu: Cpu) -> None:
    """The game's 0x06028548: 32 bytes from r4 to r5, which both go on to the next."""
    assert isinstance(cpu, Live)
    poke(cpu.bytes_at, cpu.r[5], cpu.bytes(cpu.r[4], 32))
    cpu.r[4] += 32
    cpu.r[5] += 32


@pytest.mark.parametrize(
    ("p1", "p1_set", "p2", "p2_set", "partner_set", "new_p2_set"),
    [
        (OTHER_FIGHTER, 0, KEN, 0, 0, 1),  # the partner keeps theirs
        (OTHER_FIGHTER, 0, KEN, 1, 0, 1),
        (KEN, 0, KEN, 1, 1, 2),  # three of the same all differ
        (KEN, 1, OTHER_FIGHTER, 0, 0, 0),
        (KEN, 0, OTHER_FIGHTER, 0, 1, 0),
    ],
)
def test_the_partners_colours_are_fixed_and_the_opponents_give_way(
    p1: int, p1_set: int, p2: int, p2_set: int, partner_set: int, new_p2_set: int
) -> None:
    sets = b"".join(struct.pack(">H", n) * 16 for n in range(15 * 31))
    size, palette = mode.COLOUR_SET, mode.drawing.PALETTE

    def rows(fighter: int, number: int) -> bytes:
        return sets[(3 * fighter + number) * size :][:size]

    memory = {mode.P1 + mode.FIGHTER: p1, mode.P2 + mode.FIGHTER: p2}
    memory[mode.P2 + mode.COLOUR] = p2_set
    poke(memory, mode.COLOURS, sets)
    poke(memory, mode.contact.P1_ROW, rows(p1, p1_set))
    poke(memory, mode.P2_ROW, rows(p2, p2_set))
    poke(memory, 0x0609F302, rows(p2, p2_set)[:96])
    row = palette + 32 * mode.PARTNER_BANK
    with patch.object(mode.contact, "ROW", row):
        code = mode.extra({}, sets, KEN)
        a = Live(code, mode.EXTRA, memory)
        a.pr, a.r[15] = 0x06000000, 0x06010000
        a.stubs[0x06028548] = copy_row
        a.run(paint_at(code), limit=2000)
    assert a.bytes(row, 32) == rows(KEN, partner_set)[:32]
    assert a.bytes(mode.P2_ROW, size) == rows(p2, new_p2_set)
    # What the game puts back after a burn has to change with them (EXP-0141).
    assert a.bytes(0x0609F302, 96) == rows(p2, new_p2_set)[:96]
    assert a.read(mode.P2 + mode.COLOUR, 1) == new_p2_set


def paint_at(code: bytes, fighter: int = KEN) -> int:
    """The routine that a round's restart calls to paint the partner: sts.l pr,@-r15;
    mov #fighter,r0; mov r0,r2; shll8 r0."""
    start = bytes((0x4F, 0x22, 0xE0, fighter, 0x62, 0x03, 0x40, 0x18))
    assert code.count(start) == 1
    return int(mode.EXTRA) + code.index(start)


@pytest.mark.parametrize(
    ("falls", "crier"),
    [
        (((-1, 5), (-1, -1)), mode.THIRD),  # P1, then the partner
        (((5, -1), (-1, -1)), mode.P1),
        (((-1, -1),), mode.P1),  # both at once
        (((-1, 5), (5, 5), (5, -1), (-1, -1)), mode.P1),  # an earlier round's is over
    ],
)
def test_whoever_falls_last_gives_the_losing_cry(
    falls: tuple[tuple[int, int], ...], crier: int
) -> None:
    cpu = voice_cpu()
    for at in range(mode.VOICES, mode.VOICES + 0x4000):  # Ken's file has no such cry
        cpu.bytes_at.setdefault(at, 0xFF)
    for p1, third in falls:
        for at, byte in lives(p1, third, RESULT=2, TIME_OVER=0).items():
            cpu.bytes_at[at] = byte
        cpu.r[8], cpu.r[9], cpu.pr, cpu.r[15] = (
            mode.P1,
            mode.THIRD,
            0x06000000,
            0x06010000,
        )
        assert cpu.run(mode.PARTNER_SLOTS["life"], limit=200) == 0x06000000
    for slot, sound, says in ((mode.P1, 0x63, crier), (mode.P2, 0x63, mode.P2)):
        cpu.r[4], cpu.r[6], cpu.r[15] = slot, sound, 0x06010000
        cpu.run(mode.PARTNER_SLOTS["voice_a"], limit=60000)
        assert cpu.r[4] == says
    cpu.r[4], cpu.r[6], cpu.r[15] = mode.P1, 0x61, 0x06010000
    cpu.run(mode.PARTNER_SLOTS["voice_a"], limit=60000)
    assert cpu.r[4] == mode.P1  # nothing else changes hands


def test_a_punch_super_holds_forward_before_the_punch() -> None:
    """With both in one frame the game sees a fireball (EXP-0142)."""
    before, punch = ai.SCRIPTS["super p"][-3:-1]
    assert before[0] == ai.FORWARD
    assert punch[0] == ai.FORWARD | ai.HP


@pytest.mark.parametrize(
    ("flag", "substep", "owner", "playing", "wipe", "jumps", "new_step"),
    [
        (0, 1, mode.P2, 1, 0xB1, True, 0),  # non-Dramatic
        (2, 0, mode.P2, 1, 0xB1, True, 0),  # nameplate not yet initialized
        (2, 1, mode.P1, 1, 0xB1, True, 0),  # P1 nameplate stays stock
        (2, 1, mode.P2, 3, 0xB1, True, 0),  # partner still being picked
        (2, 1, mode.P2, 1, 0xB0, False, 0),  # locked in, wipe not done
        (2, 1, mode.P2, 1, 0xB1, False, 1),  # locked in, wipe advances step
    ],
)
def test_nameplate_guard_freezes_p2_name_after_partner_pick(
    flag: int,
    substep: int,
    owner: int,
    playing: int,
    wipe: int,
    jumps: bool,
    new_step: int,
) -> None:
    addr = 0x0608C000
    obj = 0x06050000
    code = mode.nameplate_guard(addr)
    memory: dict[int, int] = {
        mode.G + mode.FLAG: flag,
        mode.G + mode.PLAYING: playing,
        obj + 4: 0,
        obj + 5: substep,
    }
    poke(memory, obj + 64, struct.pack(">I", owner))
    poke(memory, mode.WIPE_STATE + 20, struct.pack(">H", wipe))
    cpu = Live(code, addr, memory)
    cpu.r[4], cpu.pr, cpu.r[15] = obj, 0x06000000, 0x06010000
    target = cpu.run(addr, limit=200)
    assert target == (mode.NAMEPLATE if jumps else 0x06000000)
    assert cpu.read(obj + 4, 1) == new_step


def indirect_paint_at(code: bytes) -> int:
    """Locate paint() when partner is read indirectly from pick[2]."""
    tail = bytes((0x60, 0x00, 0x62, 0x03, 0x40, 0x18))
    at = code.index(tail)
    assert code[at - 4 : at - 2] == bytes((0x4F, 0x22))
    return int(mode.EXTRA) + at - 4


@pytest.mark.parametrize(
    (
        "classic",
        "choice",
        "p1_fighter",
        "p1_classic",
        "p1_suit0",
        "want_suit",
        "want_cloak_set",
        "want_beret",
    ),
    [
        (0, 0, KEN, 0, 0, "alpha0", 0, None),  # X = stock blue, red cloak (set 0)
        (0, 1, KEN, 0, 0, "alpha1", 1, None),  # A = stock teal, blue cloak (set 1)
        (0, 4, KEN, 0, 0, 4, 0, None),  # Z = pink, red cloak (set 0)
        (0, 0, mode.CAMMY, 0, "alpha0", "alpha1", 1, None),  # P1 wears X -> flips to A
        (1, 0, KEN, 0, 0, 0, 1, 0),  # Classic X = green suit + red beret
        (1, 1, KEN, 0, 0, 1, 1, 1),  # Classic A = white suit + pink beret
        (1, 0, mode.CAMMY, 0, 0, 1, 1, 1),  # Classic X colliding with P1 -> flips to A
        (1, 0, mode.CAMMY, 1, 0, 1, 1, None),  # P1 Classic too -> BERET_ROW untouched
    ],
)
def test_chosen_partner_cammy_uses_picked_colour(
    classic: int,
    choice: int,
    p1_fighter: int,
    p1_classic: int,
    p1_suit0: int | str,
    want_suit: int | str,
    want_cloak_set: int,
    want_beret: int | None,
) -> None:
    fc = mode.fight_colours
    sets = bytearray(b"".join(struct.pack(">H", n) * 16 for n in range(15 * 31)))
    alpha0 = struct.pack(">6H", 0xFB0C, 0xE28C, 0xCA08, 0xB184, 0xA100, 0x815E)
    alpha1 = struct.pack(">6H", 0xBBD2, 0x9B0E, 0x9A8A, 0x9206, 0x8942, 0x80DE)
    sets[mode.HERS + 16 : mode.HERS + 28] = alpha0
    sets[mode.HERS + mode.COLOUR_SET + 16 : mode.HERS + mode.COLOUR_SET + 28] = alpha1
    pick_addr = 0x0600B558
    partner = pick_addr + 2
    sent_beret = struct.pack(">5H", 0x8111, 0x8222, 0x8333, 0x8444, 0x8555)

    def suit_bytes(spec: int | str, is_classic: int) -> bytes:
        if spec == "alpha0":
            return alpha0
        if spec == "alpha1":
            return alpha1
        assert isinstance(spec, int)
        table = fc.CLASSIC if is_classic else fc.REGULAR
        return struct.pack(">6H", *table[spec])

    p1_row = bytearray(160)
    if p1_suit0 != 0:
        p1_row[16:28] = suit_bytes(p1_suit0, p1_classic)
    elif p1_fighter == mode.CAMMY and classic == 1:
        p1_row[16:28] = struct.pack(">6H", *fc.CLASSIC[0])

    memory: dict[int, int] = {
        mode.P1 + mode.FIGHTER: p1_fighter,
        mode.P1 + mode.CLASSIC: p1_classic,
        mode.P2 + mode.FIGHTER: KEN,
        mode.THIRD + mode.CLASSIC: classic,
        pick_addr: choice,
        pick_addr + 1: classic,
        partner: mode.CAMMY,
    }
    poke(memory, mode.contact.P1_ROW, bytes(p1_row))
    poke(memory, mode.COLOURS, bytes(sets))
    for beret_row in (mode.BERET_ROW, mode.BERET_ROW + 0x1000):
        poke(memory, beret_row, sent_beret)

    row = mode.drawing.PALETTE + 32 * mode.PARTNER_BANK
    with patch.object(mode.contact, "ROW", row):
        code = mode.extra({}, bytes(sets), partner)
        cpu = Live(code, mode.EXTRA, memory)
        cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
        cpu.run(indirect_paint_at(code), limit=2000)

    assert cpu.bytes(row + 16, 12) == suit_bytes(want_suit, classic)
    if want_beret is not None:
        expected_beret = struct.pack(">5H", *fc.berets(want_beret))
        for beret_row in (mode.BERET_ROW, mode.BERET_ROW + 0x1000):
            assert cpu.bytes(beret_row, 10) == expected_beret
    elif classic == 1:
        for beret_row in (mode.BERET_ROW, mode.BERET_ROW + 0x1000):
            assert cpu.bytes(beret_row, 10) == sent_beret
    cpu.store(mode.NEXT_COMMAND, 0, 2)
    cpu.store(COMMAND + 6, 0x3720, 2)
    cpu.run(mode.PARTNER_SLOTS["body_open"], limit=200)
    cpu.store(mode.NEXT_COMMAND, 1, 2)
    cpu.run(mode.PARTNER_SLOTS["body_close"], limit=2000)
    cloak_at = mode.drawing.PALETTE + 32 * mode.EFFECT_BANKS[0]
    cloak_off = mode.HERS + want_cloak_set * mode.COLOUR_SET + 64
    assert cpu.bytes(cloak_at, 32) == bytes(sets[cloak_off : cloak_off + 32])

"""Unit tests for Go Solo combat fixes and voice streaming (DRA-034, EXP-0159)."""

from __future__ import annotations

import struct
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.unit.sh2_cpu import poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)

mode = import_module("research.experiments.EXP-0093.dramatic")
solo = import_module("research.experiments.EXP-0158.solo")
Live = import_module("tests.unit.test_exp0093_dramatic").Live
t158 = import_module("tests.unit.test_exp0158_go_solo_proto")

CHUN_LI = 0x04
RYU = 0x00


def build_voices_code(
    second_cpu: int = CHUN_LI, linn: bool = False
) -> tuple[bytes, dict[str, int]]:
    a = mode.Code(mode.EXTRA)
    solo.voices_solo(a, second_cpu, linn=linn)
    a.flush()
    a.label("p2_fell_first")
    a.data(bytes(4))
    code = a.finish()
    return code, dict(a.labels)


def make_fake_voice_bank(channel: int, song_bytes: bytes, clip_size: int) -> bytes:
    """Build a minimal synthetic PLxxx.SET buffer for testing voices_solo."""
    tone_size = 0x200
    song_off = tone_size
    rows_off = 0x800
    buf = bytearray(rows_off + 0x200)
    # Tone 0 header offset at byte 8 (relative to tones start).
    struct.pack_into(">H", buf, 8, 0x40)
    # Tone 0: 1 layer (count - 1 == 0), layer starts at 0x44.
    buf[0x40 + 2] = 0
    layer = 0x44
    buf[layer] = 60  # low key
    buf[layer + 1] = 72  # high key
    struct.pack_into(">H", buf, layer + 8, clip_size)
    # Song 0 table entry: word at +4 = offset to song header (0x10).
    struct.pack_into(">H", buf, song_off + 4, 0x10)
    # Song header: word at +4 = offset to song events (0x10 -> song_off + 0x20).
    struct.pack_into(">H", buf, song_off + 0x10 + 4, 0x10)
    buf[song_off + 0x20 : song_off + 0x20 + len(song_bytes)] = song_bytes
    # Voice row 0 (id 0x60 = FIRST_VOICE): ch, bank=0, song=0, pv=0x1072
    struct.pack_into(">HBBH", buf, rows_off, channel, 0, 0, 0x1072)
    return bytes(buf)


def test_p2_bar_start_matches_stock_and_leaves_d8_untouched() -> None:
    assert solo.P2_BAR_START == mode.SCREEN + 0xD9 * 4 == 0x060FD564
    cart, _ = t158.make_extra_and_labels(CHUN_LI)
    bar_pc = t158.find_slot_target(cart, mode.PARTNER_SLOTS["bar"])
    mem: dict[int, int] = {mode.REDRAW: 0}
    sentinel = 0x11223344
    poke(mem, mode.SCREEN + 0xD8 * 4, struct.pack(">I", sentinel))
    for i in range(18):
        poke(mem, solo.P2_BAR_START + i * 4, struct.pack(">I", 0xDEADBEEF))
    # Lower THIRD's life while P2 stays full to force a bar swap to THIRD.
    poke(mem, mode.P2 + mode.LIFE, struct.pack(">hh", 144, 144))
    poke(mem, mode.THIRD + mode.LIFE, struct.pack(">hh", 144, 144))
    # First call seeds baseline; second call drops THIRD 144 -> 72.
    cpu = Live(cart, mode.EXTRA, mem)
    cpu.stubs[0x060257A6] = lambda _c: None
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(bar_pc, limit=400) == 0x06000000
    poke(cpu.bytes_at, mode.THIRD + mode.LIFE, struct.pack(">hh", 72, 72))
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(bar_pc, limit=800) == 0x06000000
    # Cell 0xD8 must stay untouched; all 18 cells 0xD9..0xEA must be filled/empty tiles.
    assert cpu.read(mode.SCREEN + 0xD8 * 4, 4) == sentinel
    # 72 / 8 = 9 full cells, 9 empty cells.
    cells = [cpu.read(solo.P2_BAR_START + i * 4, 4) for i in range(18)]
    assert cells == [solo.P2_FULL_CELL] * 9 + [solo.P2_EMPTY_CELL] * 9
    assert cpu.read(mode.REDRAW, 1) == 1


@pytest.mark.parametrize(
    ("p1_hp", "p2_hp", "third_hp", "time_over", "res_in", "res_want", "clear_fin"),
    [
        (100, 80, 60, 0, 0, 0, True),
        (100, -1, 60, 0, 1, 0, True),
        (100, 60, -1, 0, 1, 0, True),
        (100, -1, -1, 0, 0, 1, False),
        (-1, 80, 80, 0, 0, 2, False),  # P1 KO with CPUs alive -> FINISH_TYPE preserved
        (-1, -1, -1, 0, 0, 3, False),  # Simultaneous KO -> Double KO (3)
        (-1, -1, -1, 0, 1, 3, False),
        (40, 20, 10, 0xFF, 1, 1, False),  # Timeout win preserved
        (10, 20, 10, 0xFF, 2, 2, False),  # Timeout loss preserved
        (30, 20, 10, 0xFF, 3, 3, False),  # Timeout draw preserved
    ],
)
def test_own_life_solo_timeout_and_double_ko(
    p1_hp: int,
    p2_hp: int,
    third_hp: int,
    time_over: int,
    res_in: int,
    res_want: int,
    clear_fin: bool,
) -> None:
    cart, _ = t158.make_extra_and_labels(CHUN_LI)
    life_pc = t158.find_slot_target(cart, mode.PARTNER_SLOTS["life"])
    mem: dict[int, int] = {
        mode.RESULT: res_in,
        mode.TIME_OVER: time_over,
        mode.P1 + mode.FINISH_TYPE: 7,
        mode.P2 + mode.FINISH_TYPE: 7,
        mode.THIRD + mode.FINISH_TYPE: 7,
        mode.P2 + mode.WINS: 0,
    }
    poke(mem, mode.P1 + mode.LIFE, struct.pack(">h", p1_hp))
    poke(mem, mode.P2 + mode.LIFE, struct.pack(">h", p2_hp))
    poke(mem, mode.THIRD + mode.LIFE, struct.pack(">h", third_hp))
    cpu = Live(cart, mode.EXTRA, mem)
    cpu.r[8], cpu.r[9] = mode.P2, mode.THIRD
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(life_pc, limit=400) == 0x06000000
    assert cpu.read(mode.RESULT, 1) == res_want
    expected_fin = 0 if clear_fin else 7
    for slot in (mode.P1, mode.P2, mode.THIRD):
        assert cpu.read(slot + mode.FINISH_TYPE, 1) == expected_fin


def test_own_life_solo_marks_side1_win_icon_when_p2_fell_first() -> None:
    cart, _ = t158.make_extra_and_labels(CHUN_LI)
    life_pc = t158.find_slot_target(cart, mode.PARTNER_SLOTS["life"])
    mem: dict[int, int] = {
        mode.RESULT: 2,
        mode.TIME_OVER: 0,
        mode.P1 + mode.FINISH_TYPE: 0x83,  # high bit masked off -> 0x03
        mode.P2 + mode.WINS: 1,
        mode.P2 + mode.WINS + 2: 0,
    }
    poke(mem, mode.P1 + mode.LIFE, struct.pack(">h", -1))
    poke(mem, mode.P2 + mode.LIFE, struct.pack(">h", -1))
    poke(mem, mode.THIRD + mode.LIFE, struct.pack(">h", 40))
    cpu = Live(cart, mode.EXTRA, mem)
    cpu.r[8], cpu.r[9] = mode.P2, mode.THIRD
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(life_pc, limit=400) == 0x06000000
    assert cpu.read(mode.P2 + mode.WINS + 2, 1) == 0x03


@pytest.mark.parametrize(
    ("p1_hp", "p2_hp", "third_hp", "expected_sum"),
    [
        (100, 50, 30, 80),
        (50, 40, 30, 70),
        (70, 40, 30, 70),
        (60, -1, 45, 45),
        (60, 45, -1, 45),
    ],
)
def test_judge_solo_sums_living_cpus(
    p1_hp: int, p2_hp: int, third_hp: int, expected_sum: int
) -> None:
    cart, _ = t158.make_extra_and_labels(CHUN_LI)
    judge_pc = t158.find_slot_target(cart, mode.PARTNER_SLOTS["judge"])
    mem: dict[int, int] = {}
    poke(mem, mode.P1 + mode.LIFE, struct.pack(">h", p1_hp))
    poke(mem, mode.P2 + mode.LIFE, struct.pack(">h", p2_hp))
    poke(mem, mode.THIRD + mode.LIFE, struct.pack(">h", third_hp))
    seen: list[int] = []

    def stock_judge(c: object) -> None:
        from typing import Any

        cc: Any = c
        val = struct.unpack(">h", cc.bytes(mode.P2 + mode.LIFE, 2))[0]
        seen.append(val)

    cpu = Live(cart, mode.EXTRA, mem)
    cpu.stubs[0x06020FC8] = stock_judge
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(judge_pc, limit=300) == 0x06000000
    assert seen == [expected_sum]
    # Original P2 life restored afterward.
    assert struct.unpack(">h", cpu.bytes(mode.P2 + mode.LIFE, 2))[0] == p2_hp


def patch_code(code: bytes, addr: int, data: bytes) -> bytes:
    buf = bytearray(code)
    off = addr - mode.EXTRA
    buf[off : off + len(data)] = data
    return bytes(buf)


@pytest.mark.parametrize(
    ("row_ch", "p2_hp", "want_ch"),
    [
        (0, 100, 2),
        (1, 100, 6),
        (0, -1, 3),
        (1, -1, 4),
    ],
)
def test_voices_solo_channel_mapping(row_ch: int, p2_hp: int, want_ch: int) -> None:
    code, labels = build_voices_code(CHUN_LI)
    # 0x00..0x7F = note (5 bytes), 0x83 = end of song.
    song = bytes([0x00, 64, 0, 0, 0, 0x83])
    bank = make_fake_voice_bank(row_ch, song, clip_size=0x100)
    sizes_ptr = 0x06049000
    mem: dict[int, int] = {}
    poke(mem, mode.VOICES, bank)
    poke(mem, mode.SOUND_RAM + mode.TONES, bytes(0x200))
    poke(mem, mode.SOUND_RAM + mode.SONGS, bytes(0x100))
    poke(mem, mode.SOUND_RAM + mode.CLIPS, bytes(0x200))
    poke(mem, mode.SOUND_MAP, bytes(20))
    poke(mem, mode.SOUND_ROWS + mode.OWN_ROW * 8, bytes(32))
    poke(
        mem,
        mode.SOUND_SIZES + (CHUN_LI + 1) * 4,
        struct.pack(">I", sizes_ptr),
    )
    poke(mem, sizes_ptr, struct.pack(">II", 0x200, 0x100))
    poke(mem, mode.P2 + mode.LIFE, struct.pack(">h", p2_hp))
    # hushed == 0 means voice is allowed (1 = hushed between round call and Fight).
    code = patch_code(code, labels["hushed"], struct.pack(">I", 0))
    # clips[0] == 1 means voice bank is already loaded in sound RAM.
    code = patch_code(code, labels["clips"], struct.pack(">I", 1))
    cpu = Live(code, mode.EXTRA, mem)
    cpu.r[0] = 0
    cpu.r[6] = mode.FIRST_VOICE
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(labels["speak"], limit=20000) == 0x06000000
    assert cpu.read(labels["channel"], 4) == want_ch


def test_voices_solo_refuses_cutting_back_to_channel_2_when_p2_ko() -> None:
    code, labels = build_voices_code(CHUN_LI)
    # Clip size larger than SHARED_CLIP (0x2290) triggers too_long path.
    song = bytes([0x00, 64, 0, 0, 0, 0x83])
    bank = make_fake_voice_bank(0, song, clip_size=0x2600)
    sizes_ptr = 0x06049000
    mem: dict[int, int] = {}
    poke(mem, mode.VOICES, bank)
    poke(mem, mode.SOUND_RAM + mode.TONES, bytes(0x200))
    poke(mem, mode.SOUND_RAM + mode.SONGS, bytes(0x100))
    poke(mem, mode.SOUND_RAM + mode.CLIPS, bytes(0x2800))
    poke(mem, mode.SOUND_MAP, bytes(20))
    poke(mem, mode.SOUND_ROWS + mode.OWN_ROW * 8, bytes(32))
    poke(
        mem,
        mode.SOUND_SIZES + (CHUN_LI + 1) * 4,
        struct.pack(">I", sizes_ptr),
    )
    poke(mem, sizes_ptr, struct.pack(">II", 0x200, 0x100))
    poke(mem, mode.P2 + mode.LIFE, struct.pack(">h", -1))
    code = patch_code(code, labels["hushed"], struct.pack(">I", 0))
    code = patch_code(code, labels["clips"], struct.pack(">I", 1))
    # Previous channel was 2 (e.g. from when P2 was alive).
    code = patch_code(code, labels["channel"], struct.pack(">III", 2, 2, 0))
    cpu = Live(code, mode.EXTRA, mem)
    cpu.r[0] = 0
    cpu.r[6] = mode.FIRST_VOICE
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(labels["speak"], limit=25000) == 0x06000000
    assert cpu.read(labels["channel"], 4) == 3


@pytest.mark.parametrize(("fell_first", "want_slot"), [(0, mode.P2), (1, mode.THIRD)])
def test_voices_solo_losing_cry_redirects_when_p2_fell_first(
    fell_first: int, want_slot: int
) -> None:
    code, labels = build_voices_code(CHUN_LI)
    code = patch_code(code, labels["p2_fell_first"], bytes([fell_first]))
    cpu = Live(code, mode.EXTRA, {})
    cpu.stubs[labels["speak"]] = lambda _c: None
    cpu.r[4], cpu.r[5], cpu.r[6] = mode.P2, 1, mode.LOSING_CRY
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    stop = labels["partners"] if want_slot == mode.THIRD else mode.SAY["voice_a"]
    assert cpu.run(labels["voice_a"], stops=(stop,), limit=400) == stop
    assert cpu.r[4] == want_slot


def test_voices_solo_keep_and_restore_round_calls() -> None:
    code, labels = build_voices_code(CHUN_LI)
    size = mode.ROUND_CALLS_END - mode.ROUND_CALLS
    original = bytes((i * 37) & 0xFF for i in range(size))
    mem: dict[int, int] = {}
    poke(mem, mode.SOUND_RAM + mode.ROUND_CALLS, original)
    # clips[0] == 0 before voice bank loads -> keep_calls backs up round calls.
    code_keep = patch_code(code, labels["clips"], struct.pack(">I", 0))
    cpu = Live(code_keep, mode.EXTRA, mem)
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(labels["keep_calls"], limit=500000) == 0x06000000
    assert cpu.bytes(mode.ANNOUNCER, size) == original
    # Overwrite sound RAM round calls, mark clips[0] == 1 (bank loaded), restore.
    poke(cpu.bytes_at, mode.SOUND_RAM + mode.ROUND_CALLS, b"\xaa" * size)
    cpu.code = patch_code(code, labels["clips"], struct.pack(">I", 1))
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(labels["calls_back"], limit=500000) == 0x06000000
    assert cpu.bytes(mode.SOUND_RAM + mode.ROUND_CALLS, size) == original
    assert cpu.read(labels["clips"], 4) == 0


def test_paint_solo_mirror_three_ryus_picks_third_set() -> None:
    sets = bytearray(b"".join(struct.pack(">H", n) * 16 for n in range(15 * 31)))
    base_off = RYU * mode.COLOUR_SETS * mode.COLOUR_SET
    rows = [
        sets[base_off + i * mode.COLOUR_SET : base_off + i * mode.COLOUR_SET + 32]
        for i in range(3)
    ]
    partner_row = mode.drawing.PALETTE + mode.PARTNER_BANK * 32
    with patch.object(mode.contact, "ROW", partner_row):
        a = mode.Code(mode.EXTRA)
        solo.paint_solo(a, RYU)
        a.flush()
        a.label("effect0")
        a.data(bytes(8))
        a.label("effect1")
        a.data(bytes(8))
        a.label("partner_set")
        a.long(0)
        pcode = a.finish()
    mem: dict[int, int] = {0x06053C06: 0}
    poke(mem, mode.contact.P1_ROW, bytes(rows[0]))
    poke(mem, solo.P2_ROW, bytes(rows[1]))
    poke(mem, mode.COLOURS, bytes(sets))
    cpu = Live(pcode, mode.EXTRA, mem)
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    assert cpu.run(mode.EXTRA, limit=1500) == 0x06000000
    assert cpu.bytes(partner_row, 32) == bytes(rows[2])


def test_extra_solo_size_budget_with_voices() -> None:
    cart, _ = t158.make_extra_and_labels(CHUN_LI)
    budget = mode.CELLS - mode.EXTRA
    assert len(cart) <= budget

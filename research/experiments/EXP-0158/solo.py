"""Go Solo Dramatic Battle payload (DRA-034, EXP-0158): Side-1 dual of DRAMA.Z.

One human (``P1`` on the left) faces two CPU fighters (``P2`` + ``THIRD`` on the right).
``THIRD`` is cloned from ``P2`` so hardcoded ``P1`` left-side assumptions in ``0.BIN``
and ``PLAYER.Z`` stay intact while the two CPUs share Side-1 team rules, meter, and
KO-both-to-win logic.
"""

from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "EXP-0093"))
mode = import_module("research.experiments.EXP-0093.dramatic")

contact = mode.contact
drawing = mode.drawing
base = mode.base
rules = mode.rules
ai = mode.ai
Code = mode.Code
jump = mode.jump
set_byte = mode.set_byte

P1, P2, THIRD, G = mode.P1, mode.P2, mode.THIRD, mode.G
AREA, EXTRA, CELLS = mode.AREA, mode.EXTRA, mode.CELLS
SLOTS = mode.PARTNER_SLOTS
PARTNER_LISTS = mode.PARTNER_LISTS
COLOURS, COLOUR_SET, COLOUR_SETS = mode.COLOURS, mode.COLOUR_SET, mode.COLOUR_SETS
PARTNER_BANK, EFFECT_BANKS = mode.PARTNER_BANK, mode.EFFECT_BANKS
SALUTED, FIGHTER_ROWS = mode.SALUTED, mode.FIGHTER_ROWS
PROGRAM_BASE, FIGHTER, CLASSIC = mode.PROGRAM_BASE, mode.FIGHTER, mode.CLASSIC
OWNER, OBJECTS, OBJECT, OBJECT_COUNT = (
    mode.OWNER,
    mode.OBJECTS,
    mode.OBJECT,
    mode.OBJECT_COUNT,
)
AFTERIMAGE, MAKER = mode.AFTERIMAGE, mode.MAKER
POSES, INDEX = mode.POSES, mode.INDEX
NEXT_COMMAND, COMMANDS = mode.NEXT_COMMAND, mode.COMMANDS
LIFE, RESULT, TIME_OVER = mode.LIFE, mode.RESULT, mode.TIME_OVER
FINISH, FINISH_TYPE, WINS, BY_TIME = (
    mode.FINISH,
    mode.FINISH_TYPE,
    mode.WINS,
    mode.BY_TIME,
)
FINISH_ON, THROW, SIDE_OF, POSES_DONE = (
    mode.FINISH_ON,
    mode.THROW,
    mode.SIDE_OF,
    mode.POSES_DONE,
)
UPDATE_AGAIN, THREW = mode.UPDATE_AGAIN, mode.THREW
BONUS, REDRAW, SCREEN = mode.BONUS, mode.REDRAW, mode.SCREEN
HUD_SHOWN, NAME_ROWS, NAME_IMAGES = mode.HUD_SHOWN, mode.NAME_ROWS, mode.NAME_IMAGES
NAME_BUFFER, NAME_VRAM, UNPACK_NAME = (
    mode.NAME_BUFFER,
    mode.NAME_VRAM,
    mode.UNPACK_NAME,
)
SPRITE, HISTORY, NEWEST, KEEP_PLACE = (
    mode.SPRITE,
    mode.HISTORY,
    mode.NEWEST,
    mode.KEEP_PLACE,
)
NAMES_P1, NAMES_P2, NAMES_CELLS = mode.NAMES_P1, mode.NAMES_P2, mode.NAMES_CELLS
LOADER, LOAD_FIGHTERS, FORGET, P2_FILES = (
    mode.LOADER,
    mode.LOAD_FIGHTERS,
    mode.FORGET,
    mode.P2_FILES,
)
SOUND_FILES, SOUND_SIZES, SOUND_ROWS = (
    mode.SOUND_FILES,
    mode.SOUND_SIZES,
    mode.SOUND_ROWS,
)
OWN_ROW, SOUND_RAM = mode.OWN_ROW, mode.SOUND_RAM
VOICES, ANNOUNCER = mode.VOICES, mode.ANNOUNCER
ROUND_CALLS, ROUND_CALLS_END = mode.ROUND_CALLS, mode.ROUND_CALLS_END
TONES, SONGS, CLIPS, CHUNK = mode.TONES, mode.SONGS, mode.CLIPS, mode.CHUNK
VOICE_BANK, FIRST_VOICE, PARTNER_CHANNELS = (
    mode.VOICE_BANK,
    mode.FIRST_VOICE,
    mode.PARTNER_CHANNELS,
)
SHARED_CLIP, LOSING_CRY, ROUND_1, FIGHT = (
    mode.SHARED_CLIP,
    mode.LOSING_CRY,
    mode.ROUND_1,
    mode.FIGHT,
)
SAY, SPEECH, SHOW_METER, NO_SUPERS = (
    mode.SAY,
    mode.SPEECH,
    mode.SHOW_METER,
    mode.NO_SUPERS,
)
ABILITY, SCRIPT_BANK, REACTIONS = mode.ABILITY, mode.SCRIPT_BANK, mode.REACTIONS
CHOSEN_LEVEL, SHIN_AKUMA = (
    0x6E,
    0x14,
)  # G's, for 0x0601CBBA; its exception
SCRIPT_BAND, NO_SCRIPTS = mode.SCRIPT_BAND, mode.NO_SCRIPTS
FLASH, SUPERS, STRIKES, GROUND = mode.FLASH, mode.SUPERS, mode.STRIKES, mode.GROUND
SPECIAL_MOVE, LEVEL, CAMMY = mode.SPECIAL_MOVE, mode.LEVEL, mode.CAMMY
RETURN, SETUP = mode.RETURN, mode.SETUP
P2_ROW, P2_USUAL, COPY_ROW = mode.P2_ROW, mode.P2_USUAL, mode.COPY_ROW
STOCK_P1_ROW = contact.P1_ROW
ART, RAW, PARTNERS_HIT = mode.ART, mode.RAW, mode.PARTNERS_HIT
KINDS, MENU_ROW, LINES_JUMPS = mode.KINDS, mode.MENU_ROW, mode.PARTNER_HOOKS
COPY = mode.COPY

# Side-1 duals of P1's constants.
P2_TABLE = 0x0600C100
P2_ART, P2_ART_COPY = 0x06053718, 0x0605371C
P2_HISTORY_PTR, P2_HISTORY = 0x0604CEDC, 0x06063A64
P2_BANK = 0x6B  # 0x06053C0C + 0x6B * 32 = 0x0605496C (P2_ROW)
P2_SETUP_CODE = 0x0607646C  # base.P2_CODE = 0x060BFC00
P2_OUT = {0x06084944: (0x013CE201, 0x013CE200)}
P1_MEMORY = (0x25D, 0x281)  # Side-1 attack memory stored on P1
P2_BAR_START = SCREEN + 0xD9 * 4  # 0x060FD564: 18 right-bar cells (0xD9..0xEA) going +4
P2_FULL_CELL, P2_EMPTY_CELL = 0x407E39B2, 0x407E399F
THIRD_NAME_X, THIRD_NAME_Y = 264, 36
SOLO_SLOTS = mode.SLOTS | SLOTS
HELD_JUMP_SOLO = {
    0x06076088: (0x00094F22, 0x0009D001),
    0x0607608C: (0xD41BB006, 0x402B0009),
    0x06076090: (0x0009D419, SLOTS["held_p2"]),
}
SOLO_HOOKS = dict(mode.PARTNER_HOOKS)


def swap_solo(a: Code) -> None:
    """Exchange P1's Side-1 MEMORY fields with SHADOW."""
    a.label("swap")
    a.const(P1, 4)
    a.const(contact.SHADOW, 5)
    for i, field in enumerate(P1_MEMORY):
        a.get("b", field, 4, 1)
        a.op(0x8450 | i)  # mov.b @(i,r5),r0
        a.mov(0, 2)
        a.mov(1, 0)
        a.op(0x8050 | i)  # mov.b r0,@(i,r5)
        a.put("b", 2, field, 4)
    a.rts()
    a.nop()


def hits_solo(thirds: int) -> bytes:
    """Stock hit checks plus P1 <-> THIRD pairs and THIRD projectiles."""
    a = Code(contact.HITS)
    a.push_pr()
    a.push(14, 13, 12, 11, 10, 9, 8)
    a.call(contact.ALL_HITS)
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
    a.const(thirds, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    # THIRD attacks P1 (swap P1's Side-1 memory with SHADOW).
    a.call("swap")
    a.call(contact.CLEAR)
    a.mov(8, 5)
    a.const(contact.PAIR, 3)
    a.jsr(3)
    a.mov(10, 4)
    a.call("swap")
    # P1 attacks THIRD.
    a.call(contact.CLEAR)
    a.mov(10, 5)
    a.const(contact.PAIR, 3)
    a.jsr(3)
    a.mov(8, 4)
    a.call("shots")
    a.const(thirds, 1)
    a.mov_imm(0, 0)
    a.mov_b_store(0, 1)
    # Human P1 KO always loses immediately (RESULT |= 2).
    a.get("b", 0x4C, 11, 4)
    a.get("w", LIFE, 8, 1)
    a.op(0x4111)  # cmp/pz r1
    a.branch("bt", "p1_up")
    a.mov_imm(2, 1)
    a.or_(1, 4)
    a.label("p1_up")
    a.put("b", 4, 0x4C, 11)
    a.label("far")
    a.pull(8, 9, 10, 11, 12, 13, 14)
    a.pop_pr()
    a.rts()
    a.nop()
    swap_solo(a)
    # 0x0608671C with nobody in P1's place (DUMMY) and THIRD in P2's place.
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
    a.const(contact.DUMMY - 0x25B, 4)
    a.const(THIRD - (contact.DUMMY - 0x25B), 2)
    a.const(0x06053974, 1)
    a.const(contact.SHOTS_BODY, 5)
    a.const(0x060534A0, 3)
    a.op(0x452B)  # jmp @r5
    a.mov_imm(0, 0)
    a.label("none")
    a.rts()
    a.nop()
    return a.finish()


def pushing_solo(origin: int) -> bytes:
    """Stock P1<->P2 push (if P2 stands), then P1<->THIRD (if THIRD stands)."""
    a = Code(origin)
    a.const(P2 + LIFE, 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.op(0x4011)  # cmp/pz r0
    a.branch("bf", "p2_out")
    a.push_pr()
    a.call(contact.PUSH)
    a.pop_pr()
    a.label("p2_out")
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
    a.const(P1, 4)
    a.put("b", 11, 0x298, 4)
    a.const(THIRD, 5)
    a.const(0x0605397C, 13)
    a.mov_l_store(4, 13)
    a.const(0x06053974, 14)
    a.mov_l_store(5, 14)
    a.op(0x3548)  # sub r4,r5
    a.const(contact.PUSH_BODY, 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    return a.finish()


def frame_solo(following: int, restarter: int) -> tuple[bytes, dict[str, int]]:
    """Update hook and THIRD's own update for Go Solo."""
    a = Code(contact.FRAME)
    entry = {"update": a.pc}
    a.push_pr()
    a.push(8, 9, 10)
    a.const(P1, 8)
    a.const(THIRD, 9)
    a.const(RAW, 1)
    a.op(0x6211)  # mov.w @r1,r2
    a.const(contact.INPUT, 10)
    a.op(0x2A21)  # mov.w r2,@r10
    a.put("w", 2, 0x20, 10)
    a.get("w", 0x128, 9, 2)
    a.put("w", 2, 0x02, 10)
    a.const(P2, 1)
    a.op(0x8414)  # mov.b @(4,r1),r0: 0 while P2's round setup is due
    a.push(0)
    a.call(following)
    a.pull(0)
    a.tst(0, 0)
    a.branch("bf", "going")
    a.call(restarter)
    a.label("going")
    # Clear attack hit-memory once each attack box ends.
    a.mov_imm(0, 2)
    for attacker, remembered in ((9, None), (8, 0x25C)):
        label = f"box{attacker}"
        a.get("l", contact.BOXES, attacker, 1)
        a.op(0x8413)  # mov.b @(3,r1),r0
        a.tst(0, 0)
        a.branch("bf", label)
        if remembered is None:
            a.const(contact.SHADOW, 1)
            a.op(0x2120)
        else:
            a.put("b", 2, remembered, 9)
        a.label(label)
    a.get("b", 0x15F, 8, 1)
    a.put("b", 1, 0x15F, 9)
    # THIRD always targets P1.
    a.mov(9, 4)
    a.const(contact.RANGE, 3)
    a.jsr(3)
    a.mov(8, 5)
    # Retarget P1's LINK to nearer standing CPU (P2 vs THIRD).
    a.const(P2, 6)
    a.get("w", LIFE, 6, 1)
    a.op(0x4111)  # cmp/pz r1
    a.branch("bt", "p2_stands")
    a.get("w", LIFE, 9, 1)
    a.op(0x4111)
    a.branch("bt", "third")
    a.branch("bra", "aimed")
    a.nop()
    a.label("p2_stands")
    a.get("w", LIFE, 9, 1)
    a.op(0x4111)
    a.branch("bf", "chosen")
    a.get("b", THROW, 8, 1)
    a.tst(1, 1)
    a.branch("bf", "aimed")
    a.const(contact.TIMER, 1)
    a.op(0x6011)
    a.tst(0, 0)
    a.branch("bt", "look")
    a.add_imm(-1, 0)
    a.branch("bra", "aimed")
    a.op(0x2101)
    a.label("look")
    a.mov_imm(contact.RETARGET, 0)
    a.op(0x2101)
    a.op(0x8588)  # mov.w @(16,r8),r0 (P1 x)
    a.mov(0, 7)
    a.const(P2, 1)
    a.mov(1, 6)
    for n, m, label in ((4, 1, "far2"), (5, 9, "far3")):
        a.op(0x8508 | m << 4)
        a.mov(0, n)
        a.op(0x3078 | n << 8)
        a.op(0x4011 | n << 8)
        a.branch("bt", label)
        a.op(0x600B | n << 8 | n << 4)
        a.label(label)
    a.op(0x3547)  # cmp/gt r4,r5
    a.branch("bt", "chosen")
    a.label("third")
    a.mov(9, 6)
    a.label("chosen")
    a.put("l", 6, contact.LINK, 8)
    a.label("aimed")
    a.get("l", contact.LINK, 8, 5)
    a.const(contact.RANGE, 3)
    a.jsr(3)
    a.mov(8, 4)
    a.pull(10, 9, 8)
    a.pop_pr()
    a.rts()
    a.nop()

    # THIRD's own update: protect P2_ROW against shock/burn repaints.
    entry["one"] = a.pc
    a.push_pr()
    a.push(4)
    a.call(contact.FACE)
    a.pull(4)
    a.push(4)
    a.call("swap")
    a.pull(4)
    a.push(4)
    a.const(P2_ROW, 4)
    a.mov_imm(1, 0)
    a.op(0x2401)  # sentinel 0x0001 differs from both 0x0000 and 0x8000
    a.const(contact.KEPT, 5)
    a.call("row")
    a.pull(4)
    a.call(base.ONE)
    a.const(contact.KEPT, 5)
    a.call("same")
    a.branch("bt", "as_it_was")
    a.const(P2_USUAL, 5)
    a.call("same")
    a.const(P2_ROW, 4)
    a.branch("bf", "paint")
    a.const(contact.PLAIN, 4)
    a.label("paint")
    a.const(contact.ROW, 5)
    a.call("row")
    a.const(contact.KEPT, 4)
    a.const(P2_ROW, 5)
    a.call("row")
    a.label("as_it_was")
    a.pop_pr()
    swap_solo(a)
    a.label("same")
    a.const(P2_ROW, 4)
    a.mov_imm(16, 7)
    a.label("compare")
    a.op(0x6045)
    a.op(0x6155)
    a.cmp_eq(0, 1)
    a.branch("bf", "compared")
    a.dt(7)
    a.branch("bf", "compare")
    a.label("compared")
    a.rts()
    a.nop()
    a.label("row")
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


def camera_solo(a: Code, label: str, pair: int) -> None:
    """Range of (P1, P2) widened by (P1, THIRD), skipping any KO'd CPU."""
    a.label(label)
    a.push_pr()
    for second in (P2, THIRD):
        a.const(second, 5)
        a.get("w", LIFE, 5, 1)
        a.op(0x4111)  # cmp/pz r1
        a.branch("bt", f"{label}{second:x}")
        a.const(P2 + THIRD - second, 5)
        a.label(f"{label}{second:x}")
        a.const(P1, 4)
        a.call(pair)
        if second == P2:
            a.mov_l_load(0, 1)
            a.push(1)
    a.pull(1)
    a.mov(0, 4)
    a.op(0x6241)
    a.mov(1, 3)
    a.op(0x4329)
    a.op(0x633F)
    a.op(0x3237)
    a.branch("bf", label + "low")
    a.op(0x2431)
    a.label(label + "low")
    a.op(0x8541)
    a.op(0x611F)
    a.op(0x3107)
    a.branch("bf", label + "high")
    a.mov(1, 0)
    a.op(0x8141)
    a.label(label + "high")
    a.mov(4, 0)
    a.pop_pr()
    a.rts()
    a.nop()


def rules_solo(update: int, hits: int, separate: int) -> tuple[bytes, dict[str, int]]:
    """P2 and THIRD share a meter and play at half the level (DRA-042)."""
    a = Code(rules.RULES)
    entry: dict[str, int] = {}
    for name, following in (("update", update), ("hits", hits)):
        entry[name] = a.pc
        a.push_pr()
        a.call("level")
        a.call(following)
        a.call("share")
        a.pop_pr()
        a.rts()
        a.nop()
    # As Zero 3 does for one against two (its 0x20540). THIRD copies P2's (supers_solo).
    a.label("level")
    a.const(G + CHOSEN_LEVEL, 1)
    a.mov_w_load(1, 2)
    a.const(P2 + FIGHTER, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | SHIN_AKUMA)
    a.branch("bf", "half")
    a.mov_imm(0x1F, 2)  # the game's own, whatever was chosen
    a.label("half")
    a.op(0x4201)  # shlr r2
    a.const(P2 + ABILITY, 1)
    a.mov_b_store(2, 1)
    a.rts()
    a.nop()
    for i, (_, _, pair) in enumerate(rules.CAMERA):
        entry[f"camera{i}"] = a.pc
        camera_solo(a, f"camera{i}", pair)
    a.label("share")
    a.push_pr()
    a.push(8, 9, 10, 11)
    a.const(P2, 8)
    a.const(THIRD, 9)
    a.const(rules.POOL, 10)
    a.call(separate)
    a.get("w", rules.METER, 8, 2)
    a.get("w", rules.METER, 9, 3)
    a.op(0x85A1)  # mov.w @(2,r10),r0
    a.add(3, 2)
    a.op(0x3208)  # sub r0,r2
    a.op(0x4211)
    a.branch("bt", "some")
    a.mov_imm(0, 2)
    a.label("some")
    a.get("b", rules.SMALL, 8, 1)
    a.const(rules.METER_MAX, 3)
    a.tst(1, 1)
    a.branch("bt", "large")
    a.mov_imm(rules.SMALL_MAX, 3)
    a.label("large")
    a.op(0x3237)
    a.branch("bf", "fits")
    a.mov(3, 2)
    a.label("fits")
    a.put("w", 2, rules.METER, 8)
    a.put("w", 2, rules.METER, 9)
    a.mov(2, 0)
    a.op(0x81A1)
    a.get("b", rules.LOSER, 8, 1)
    a.put("b", 1, rules.LOSER, 9)
    a.mov_imm(1, 1)
    a.put("b", 1, rules.CPU, 8)  # keep P2 CPU-controlled
    a.pull(11, 10, 9, 8)
    a.pop_pr()
    a.rts()
    a.nop()
    return a.finish(), entry


def small_solo(update: int) -> tuple[bytes, dict[str, int]]:
    """Work RAM leave/active/who hooks: THIRD is always CPU-controlled (no Pad 2)."""
    a = Code(base.STUB)
    a.label("leave")
    a.const(mode.MAJOR, 1)
    a.mov_l_load(1, 0)
    a.const(1 << 16 | 2, 2)
    a.cmp_eq(2, 0)
    a.branch("bf", "over")
    a.op(0x8512)
    a.mov_imm(2, 2)
    a.op(0x3027)
    a.branch("bt", "over")
    a.push_pr()
    a.call(base.AFTER_A[1])
    a.pop_pr()
    jump(a, drawing.FINISH)
    a.label("over")
    a.push_pr()
    a.push(4, 5, 6, 7)
    a.call(SOLO_SLOTS["uninstall"])
    a.pull(7, 6, 5, 4)
    a.pop_pr()
    jump(a, base.AFTER_A[1])
    a.label("active")
    a.const(THIRD, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "third")
    jump(a, base.UPDATE)
    a.label("third")
    jump(a, base.STUB + 0x200)
    a.label("who")
    a.mov_imm(1, 6)  # Side 1 player index always 1
    a.mov_imm(0, 5)
    a.const(THIRD + FIGHTER, 1)
    a.mov_b_load(1, 0)
    a.op(0x8813)
    a.branch("bt", "ai_think")
    a.mov_imm(NO_SCRIPTS, 1)
    a.op(0x3013)
    a.branch("bt", "ai_think")
    a.branch("bra", "known")
    a.mov_imm(1, 5)
    a.label("ai_think")
    a.push_pr()
    a.call(SLOTS["think"])
    a.pop_pr()
    a.mov_imm(1, 6)
    a.mov_imm(0, 5)
    a.label("known")
    a.const(RAW, 1)
    a.op(0x2121)
    set_byte(a, THIRD + rules.CPU, 5)
    set_byte(a, THIRD + 2, 6)
    jump(a, update)
    code = a.finish()
    assert len(code) <= 0x200, len(code)
    return code, a.labels


def area_solo() -> tuple[bytes, dict[int, int], int]:
    """Build Work RAM region (base.FREE[0]..base.FREE[1]) for Go Solo."""
    ram = bytearray(base.FREE[1] - base.FREE[0])

    def put(at: int, blob: bytes, end: int) -> None:
        start = at - base.FREE[0]
        assert at + len(blob) <= end and not any(ram[start : start + len(blob)]), (
            hex(at),
            hex(at + len(blob)),
            hex(end),
        )
        ram[start : start + len(blob)] = blob

    put(contact.DUMMY, b"\1", contact.DUMMY + 1)
    put(drawing.CACHE, drawing.cache(), drawing.JOBS)
    late = drawing.draw_late()
    for old, new in (
        (base.TABLE + POSES, base.OTHER + POSES),
        (base.TABLE + INDEX, base.OTHER + INDEX),
        (mode.P1_ART, ART),
        (0x0600F650, SLOTS["body_open"]),
        (0x0600F696, SLOTS["body_close"]),
    ):
        assert late.count(base.pack([old])) == 1, hex(old)
        late = late.replace(base.pack([old]), base.pack([new]))
    assert late.count(mode.FIGHTERS_GROUP) == 1
    late = late.replace(mode.FIGHTERS_GROUP, mode.PARTNER_GROUP)
    p1_cmp = bytes((0x88, drawing.P1_BANK))
    p2_cmp = bytes((0x88, P2_BANK - 0x60))
    assert late.count(p1_cmp) == 1
    late = late.replace(p1_cmp, p2_cmp)
    put(ART, base.pack([CELLS]), ART + 4)
    put(drawing.STUB, late, drawing.FINISH)
    put(drawing.FINISH, drawing.finish(RETURN, late=True), drawing.PENDING)

    hits = contact.even(hits_solo(PARTNERS_HIT))
    put(contact.HITS, hits, contact.HITS_END)
    push = SLOTS["push"]

    labels = small_solo(0)[1]
    code, entry = frame_solo(labels["active"], SOLO_SLOTS["restart"])
    put(contact.FRAME, contact.even(code), contact.LEND)
    put(contact.LEND, contact.lending(), contact.END)
    code, rule = rules_solo(entry["update"], contact.HITS, SLOTS["life"])
    put(rules.RULES, contact.even(code), base.STUB)
    code, labels = small_solo(rule["update"])
    put(base.STUB, contact.even(code), base.STUB + 0x200)
    stub = base.stubs(True)[0][0x200:]
    for old, new in (
        (P1, contact.INPUT - 0x126),
        (base.TABLE, P2_TABLE),
        (base.ONE, SLOTS["one"]),
        (base.UPDATE, SLOTS["both"]),
    ):
        assert stub.count(base.pack([old])) == 1, hex(old)
        stub = stub.replace(base.pack([old]), base.pack([new]))
    put(base.STUB + 0x200, stub, contact.FRAME)

    hooks = {
        base.AFTER_A[0]: labels["leave"],
        base.UPDATE_LITERAL: labels["who"],
        contact.HITS_LITERAL: rule["hits"],
        contact.PUSH_LITERAL: push,
        rules.METER_LITERAL: rules.METER_NEXT,  # the game's own gain, as in Zero 3
        contact.LEND_LITERAL: contact.LEND,
        drawing.HOOK: SLOTS["name"],
    }
    hooks |= {at: contact.SPECIAL for at in contact.SPECIALS}
    hooks |= {at: rule[f"camera{i}"] for i, (at, _, _) in enumerate(rules.CAMERA)}
    return bytes(ram), hooks, entry["one"]


def prepare_solo(a: Code, second_cpu: int) -> None:
    """Load second_cpu's P2/P1 code, copy P2_CODE -> CART, relocate, load art/voice."""
    a.push_pr()
    a.push(8)
    for names, target in ((NAMES_P2, base.P2_CODE), (NAMES_P1, base.P1_CODE)):
        a.const(names, 4)
        a.call("partner_file")
        a.const(target, 5)
        a.call(LOADER)
    mode.purge(a)
    a.const(base.P2_CODE, 4)
    a.const(base.CART, 5)
    mode.longs(a, AREA // 4)
    mode.relocate(a)
    a.const(NAMES_CELLS, 4)
    a.call("partner_file")
    a.const(CELLS, 5)
    a.call(LOADER)
    mode.who(a, second_cpu, 4)
    a.add_imm(1, 4)
    a.op(0x4408)
    a.op(0x4408)
    a.const(SOUND_FILES, 0)
    a.add(0, 4)
    a.const(VOICES, 5)
    a.call(LOADER)
    for slot, first in ((P1, 0), (P2, P2_FILES)):
        a.const(slot + FIGHTER, 1)
        a.mov_b_load(1, 0)
        a.extu_b(0, 4)
        if slot == P1:
            a.op(0x8813)
            a.branch("bf", "own_files")
            a.mov_imm(0x11, 4)
            a.label("own_files")
        a.const(FORGET, 3)
        a.jsr(3)
        a.add_imm(first, 4)
    a.call(LOAD_FIGHTERS)
    a.pull(8)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("partner_file")
    mode.who(a, second_cpu, 0)
    a.op(0x8813)
    a.branch("bf", "partner_own")
    a.mov_imm(0x11, 0)
    a.label("partner_own")
    a.op(0x4008)
    a.rts()
    a.op(0x044E)


def restart_solo(a: Code, second_cpu: int) -> None:
    """Clone P2 -> THIRD using P2_TABLE and base.CART relocated from base.P2_CODE."""
    a.const(P2_TABLE, 4)
    a.const(base.OWN, 5)
    mode.longs(a, base.TABLE_LONGS)
    # Build THIRD's function table in OTHER (relocating P2_CODE -> CART).
    a.const(P2_TABLE, 4)
    a.const(base.OTHER, 5)
    a.const(base.TABLE_LONGS, 6)
    a.call("mine")
    # Copy P2 slot -> THIRD (relocating P2_CODE -> CART and P2 -> THIRD).
    a.push(11, 12, 13)
    a.const(P2, 4)
    a.mov(9, 5)
    a.const(base.SLOT // 4, 6)
    a.const(base.P2_CODE, 7)
    a.const(base.CART - base.P2_CODE, 11)
    a.const(THIRD - P2, 12)
    a.const(P2, 13)
    a.label("copy_p2")
    a.mov_l_load(4, 0, post=True)
    for start, length, move in ((7, AREA, 11), (13, base.SLOT, 12)):
        a.mov(0, 1)
        a.op(0x3108 | start << 4)
        a.const(length, 2)
        a.cmp_hs(2, 1)
        a.branch("bt", f"plain_p2_{start}")
        a.add(move, 0)
        a.label(f"plain_p2_{start}")
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "copy_p2")
    a.add_imm(4, 5)
    a.pull(13, 12, 11)
    # Run stock SETUP on THIRD with P2_SETUP_CODE pointed at CART.
    mode.who(a, second_cpu, 1)
    a.put("b", 1, FIGHTER, 9)
    a.mov_imm(0, 1)
    a.put("b", 1, CLASSIC, 9)
    a.mov_imm(0, 0)
    a.op(0x1901)  # state = 0
    a.const(P2_SETUP_CODE, 1)
    a.const(base.CART, 2)
    a.mov_l_store(2, 1)
    # Save P2_ROW (32B) and P2_USUAL (3x32B) so SETUP(THIRD) does not repaint P2.
    a.const(P2_ROW, 4)
    a.const("p2_saved", 5)
    mode.longs(a, 8)
    a.const(P2_USUAL, 4)
    for _ in range(3):
        a.call(COPY_ROW)
    a.const(SETUP, 3)
    a.jsr(3)
    a.mov(9, 4)
    a.const(P2_SETUP_CODE, 1)
    a.const(base.P2_CODE, 2)
    a.mov_l_store(2, 1)
    a.const("p2_saved", 4)
    a.const(P2_ROW, 5)
    mode.longs(a, 8)
    a.const(P2_USUAL, 5)
    for _ in range(3):
        a.call(COPY_ROW)
    a.const(0x06053C06, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    # Place THIRD right of P2, Side 1, CPU-controlled, targeting P1. SETUP gave it side
    # 1's own start. P2's place is no guide: Sakura runs in from the far left (DRA-039).
    a.op(0x5194)  # mov.l @(16,r9),r1
    a.const(drawing.OFFSET << 16, 0)
    a.add(0, 1)
    a.op(0x1914)
    a.mov_imm(1, 0)
    a.op(0x8092)  # slot+2 = 1 (Side 1)
    a.mov_imm(1, 1)  # not r0, which "put" uses for the field
    a.put("b", 1, rules.CPU, 9)
    a.const(P1, 1)
    a.put("l", 1, contact.LINK, 9)
    a.mov_imm(0, 0)
    a.const(contact.SHADOW, 1)
    a.mov_l_store(0, 1)
    for source, target in ((P2_TABLE, base.OTHER), (base.OWN, P2_TABLE)):
        a.const(source, 4)
        a.const(target, 5)
        mode.longs(a, base.TABLE_LONGS)


def objects_solo(a: Code) -> None:
    """Side-1 dual of dramatic.objects(): use P2_TABLE, P2_HISTORY, P2_ART."""
    for name, (_, table) in KINDS.items():
        if name not in PARTNER_LISTS:
            a.label(name)
            a.const(name + "_one", 2)
            a.op(0x4009)
            a.label(name + "_more")
            a.mov_l_store(2, 1)
            a.dt(0)
            a.branch("bf/s", name + "_more")
            a.add_imm(4, 1)
            a.rts()
            a.nop()
        a.label(name + "_one")
        a.const(table, 3)
        a.op(0x033E)
        a.op(0x514F)
        a.const(THIRD, 2)
        a.cmp_eq(1, 2)
        a.branch("bt", name + "_third")
        if name == "objects":
            a.op(0x8800 | 4 * AFTERIMAGE)
            a.branch("bf", name + "_others")
            a.mov(4, 1)
            a.add_imm(MAKER, 1)
            a.mov_l_load(1, 1)
            a.cmp_eq(1, 2)
            a.branch("bt", name + "_third")
            a.label(name + "_others")
        a.op(0x432B)
        a.nop()
        a.label(name + "_third")
        a.push_pr()
        a.push(3, 4)
        a.const(base.OTHER, 4)
        a.const(P2_TABLE, 5)
        mode.longs(a, base.TABLE_LONGS)
        a.pull(4, 3)
        a.const("places", 0)
        a.const(P2_HISTORY_PTR, 1)
        a.jsr(3)
        a.mov_l_store(0, 1)
        a.const(P2_HISTORY, 0)
        a.const(P2_HISTORY_PTR, 1)
        a.mov_l_store(0, 1)
        a.const(base.OWN, 4)
        a.const(P2_TABLE, 5)
        mode.longs(a, base.TABLE_LONGS)
        a.pop_pr()
        a.rts()
        a.nop()
    a.label("theirs")
    for name, table, art in (("theirs", base.OTHER, ART), ("p2s", None, P2_ART_COPY)):
        if table is None:
            a.label(name)
            table = base.OWN
        for field in (POSES, INDEX):
            a.const(table + field, 1)
            a.mov_l_load(1, 0)
            a.const(P2_TABLE + field, 2)
            a.mov_l_store(0, 2)
        a.const(art, 1)
        a.mov_l_load(1, 0)
        a.const(P2_ART, 2)
        a.rts()
        a.mov_l_store(0, 2)
    a.label("open")
    a.push_pr()
    a.op(0x51EF)
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.branch("bf", "not_theirs")
    a.call("theirs")
    a.call("note_commands")
    a.label("not_theirs")
    a.pop_pr()
    mode.jump(a, 0x0600F650)
    a.label("body_open")
    a.push_pr()
    a.call("note_commands")
    a.pop_pr()
    mode.jump(a, 0x0600F650)
    a.label("body_close")
    a.push_pr()
    a.call("recolour")
    a.pop_pr()
    mode.jump(a, 0x0600F696)
    a.label("close")
    a.push_pr()
    a.op(0x51EF)
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.branch("bf", "not_changed")
    a.call("recolour")
    a.call("p2s")
    a.label("not_changed")
    a.pop_pr()
    mode.jump(a, 0x0600F696)
    mode.shade(a)
    a.label("object")
    a.op(0x514F)
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.branch("bt", "object_third")
    mode.jump(a, 0x060115A8)
    a.label("object_third")
    a.push_pr()
    a.call("theirs")
    a.call("note_commands")
    a.call(0x060115A8)
    a.call("recolour")
    a.call("p2s")
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()


def recolour_solo(a: Code) -> None:
    """Side-1 dual of dramatic.recolour(): remap P2_BANK..P2_BANK+4 -> PARTNER_BANK."""
    a.label("note_commands")
    a.const(NEXT_COMMAND, 1)
    a.op(0x6111)
    a.const("first_command", 2)
    a.rts()
    a.mov_w_store(1, 2)

    a.label("recolour")
    a.push(4, 5, 6, 7, 8, 9)
    a.const("first_command", 1)
    a.op(0x6111)
    a.op(0x611D)
    a.const(NEXT_COMMAND, 9)
    a.op(0x6991)
    a.op(0x699D)
    a.op(0x3918)
    a.op(0x4108)
    a.op(0x4108)
    a.shll(1)
    a.const(COMMANDS + 6, 8)
    a.add(1, 8)
    a.label("next_command")
    a.op(0x4915)
    a.branch("bf", "all_recoloured")
    a.op(0x6081)
    a.op(0x4009)
    a.op(0x4009)
    a.op(0xC97F)
    a.add_imm(-P2_BANK, 0)
    a.mov_imm(FIGHTER_ROWS, 1)
    a.cmp_hs(1, 0)
    a.branch("bt", "recoloured")
    a.mov_imm(PARTNER_BANK, 7)
    a.tst(0, 0)
    a.branch("bt", "new_row")
    a.const(drawing.PALETTE + 32 * (P2_BANK + 1) + 4, 1)
    a.mov_l_load(1, 1)
    a.const(int.from_bytes(SALUTED[4:8], "big"), 4)
    a.cmp_eq(4, 1)
    a.branch("bt", "recoloured")
    a.mov(0, 5)
    a.const("frame", 1)
    a.mov_b_load(1, 6)
    for i in range(len(EFFECT_BANKS)):
        a.const(f"effect{i}", 4)
        a.mov_b_load(4, 0)
        a.cmp_eq(0, 5)
        a.branch("bt", "has_row")
    for i in range(len(EFFECT_BANKS)):
        a.const(f"effect{i}", 4)
        a.op(0x8441)
        a.cmp_eq(0, 6)
        a.branch("bf", "take_row")
    a.branch("bra", "recoloured")
    a.nop()
    a.label("take_row")
    a.mov_b_store(5, 4)
    a.push(4, 5, 6)
    a.mov(5, 0)
    a.op(0x5541)
    a.const("partner_set", 4)
    a.mov_l_load(4, 4)
    a.op(0x4008)
    a.op(0x4008)
    a.shll(0)
    a.add(0, 4)
    mode.longs(a, 8)
    a.const(0x06053C06, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    a.pull(6, 5, 4)
    a.label("has_row")
    a.mov(6, 0)
    a.op(0x8041)
    a.op(0x8442)
    a.mov(0, 7)
    a.label("new_row")
    a.op(0x6081)
    a.const(0xF80F, 1)
    a.op(0x2109)
    a.op(0x4708)
    a.op(0x4708)
    a.or_(7, 1)
    a.mov_w_store(1, 8)
    a.label("recoloured")
    a.add_imm(-1, 9)
    a.branch("bra", "next_command")
    a.add_imm(32, 8)
    a.label("all_recoloured")
    a.pull(9, 8, 7, 6, 5, 4)
    a.rts()
    a.nop()
    a.flush()
    a.label("first_command")
    a.data(bytes(2))
    a.label("frame")
    a.data(bytes(2))
    a.label("p2_fell_first")
    a.data(bytes(2))
    a.data(bytes(2))
    a.label("partner_set")
    a.long(COLOURS)
    for i, bank in enumerate(EFFECT_BANKS):
        a.label(f"effect{i}")
        a.data(bytes((0, 0xFF, bank, 0)))
        a.long(drawing.PALETTE + bank * 32)


def own_life_solo(a: Code, second_cpu: int) -> None:
    """Two-CPU life tracking: both must fall to win; P1 KO loses immediately."""
    a.label("life")  # r8 = P2, r9 = THIRD
    a.push_pr()
    a.get("w", LIFE, 9, 2)
    a.get("w", LIFE, 8, 1)
    a.mov_imm(0, 0)
    a.op(0x4111)  # cmp/pz r1 (P2 alive?)
    a.branch("bt", "p2_stands")
    a.mov_imm(1, 0)
    a.op(0x4211)  # cmp/pz r2 (THIRD alive?)
    a.branch("bf", "both_out")
    a.label("p2_stands")
    a.const("p2_fell_first", 3)
    a.mov_b_store(0, 3)
    a.label("both_out")
    # Side-1 dual of dramatic.py win-icon mark when P2 fell before THIRD beat P1.
    a.op(0x4111)  # cmp/pz r1 (P2 alive?)
    a.branch("bt", "marked")
    a.get("b", WINS, 8, 1)  # r8 is P2
    a.tst(1, 1)
    a.branch("bt", "marked")
    a.const(P2 + WINS + 1, 2)
    a.add(1, 2)
    a.mov_b_load(2, 0)
    a.tst(0, 0)
    a.branch("bf", "marked")
    a.const(P1 + FINISH_TYPE, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "mark")
    a.const(TIME_OVER, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "marked")
    a.mov_imm(BY_TIME, 0)
    a.label("mark")
    a.op(0xC97F)  # and #0x7F,r0
    a.mov_b_store(0, 2)
    a.label("marked")
    # Timeout: leave judge_solo's RESULT verdict untouched.
    a.const(TIME_OVER, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "life_done")
    a.const(RESULT, 2)
    a.mov_b_load(2, 3)
    # Human P1 KO sets RESULT |= 2 (still check CPUs for Double KO -> 3).
    a.const(P1 + LIFE, 1)
    a.op(0x6011)
    a.op(0x4011)  # cmp/pz r0
    a.branch("bt", "check_cpus")
    a.mov_imm(2, 0)
    a.or_(0, 3)
    a.label("check_cpus")
    a.get("w", LIFE, 8, 1)
    a.op(0x4111)
    a.branch("bt", "cpu_stands")
    a.get("w", LIFE, 9, 1)
    a.op(0x4111)
    a.branch("bt", "cpu_stands")
    # Both CPUs KO: set bit 0 (1 if P1 alive, 3 if P1 also KO).
    a.mov_imm(1, 0)
    a.or_(0, 3)
    a.branch("bra", "life_set")
    a.nop()
    a.label("cpu_stands")
    a.mov_imm(2, 0)
    a.op(0x2309)  # and r0,r3: clear bit 0 (not won yet)
    # Clear FINISH_TYPE only while the round continues (P1 alive).
    a.const(P1 + LIFE, 1)
    a.op(0x6011)
    a.op(0x4011)
    a.branch("bf", "life_set")
    a.mov_imm(0, 1)
    for slot in (P1, P2, THIRD):
        a.const(slot + FINISH_TYPE, 4)
        a.mov_b_store(1, 4)
    a.label("life_set")
    a.mov_b_store(3, 2)
    a.label("life_done")
    a.pop_pr()
    a.rts()
    a.nop()

    # Super finish: only when P1 falls or both CPUs fall.
    for name in ("finish", "throw_finish"):
        a.label(name)
        a.const(P1 + LIFE, 1)
        a.op(0x6011)
        a.op(0x4011)
        a.branch("bf", f"{name}_shown")
        for slot in (P2, THIRD):
            a.const(slot + LIFE, 1)
            a.op(0x6011)
            a.op(0x4011)
            a.branch("bt", f"{name}_skipped")
        a.label(f"{name}_shown")
        if name == "finish":
            a.push(14, 13, 12)
            a.push_pr()
            a.const(G, 14)
            a.const(FINISH_ON, 3)
            a.mov_imm(0x54, 0)
            a.op(0x432B)
            a.add(0, 0)
        else:
            mode.jump(a, 0x06028B86)
        a.label(f"{name}_skipped")
        a.rts()
        a.mov_imm(0, 0)

    a.label("judge")
    a.push_pr()
    a.push(8, 9)
    a.const(P2 + LIFE, 8)
    a.op(0x6981)
    a.mov_imm(0, 1)
    for i, address in enumerate((P2 + LIFE, THIRD + LIFE)):
        a.const(address, 2)
        a.op(0x6221)
        a.op(0x4211)
        a.branch("bf", f"judge{i}")
        a.add(2, 1)
        a.label(f"judge{i}")
    a.op(0x2811)
    a.call(0x06020FC8)
    a.op(0x2891)
    a.pull(9, 8)
    a.pop_pr()
    a.rts()
    a.nop()

    a.label("bar")
    a.push_pr()
    a.push(8, 9, 10, 11)
    a.const(P2, 8)
    a.const(THIRD, 9)
    a.const("shown", 10)
    a.mov_l_load(10, 11)
    a.op(0x52A1)  # P2 life last time
    a.op(0x53A2)  # THIRD life last time
    a.get("w", LIFE, 8, 4)
    a.get("w", LIFE, 9, 5)
    a.op(0x1A41)
    a.op(0x1A52)
    a.op(0x3353)
    a.branch("bf", "bar_new")
    a.op(0x3357)
    a.branch("bt/s", "bar_chosen")
    a.mov(9, 6)
    a.op(0x3243)
    a.branch("bf", "bar_new")
    a.op(0x3247)
    a.branch("bt/s", "bar_chosen")
    a.mov(8, 6)
    a.mov(11, 6)
    a.get("l", LIFE, 11, 1)
    a.mov_imm(-1, 0)
    a.cmp_eq(0, 1)
    a.branch("bf", "bar_chosen")
    a.mov(8, 6)
    a.cmp_eq(8, 11)
    a.branch("bf", "bar_other")
    a.mov(9, 6)
    a.label("bar_other")
    a.get("w", LIFE, 6, 1)
    a.op(0x4111)
    a.branch("bt", "bar_chosen")
    a.branch("bra", "bar_chosen")
    a.mov(11, 6)
    a.label("bar_new")
    a.mov(8, 6)
    a.label("bar_chosen")
    a.cmp_eq(6, 11)
    a.branch("bt", "bar_same")
    a.mov(6, 11)
    a.op(0x2AB2)
    # Fill 18 right-bar cells from P2_BAR_START (0x060FD560) going +4 left-to-right.
    a.get("w", LIFE + 2, 11, 1)
    a.const(P2_BAR_START, 2)
    a.const(P2_FULL_CELL, 3)
    a.const(P2_EMPTY_CELL, 4)
    a.mov_imm(0, 0)
    a.label("bar_more")
    a.op(0x3013)  # cmp/ge r1,r0
    a.branch("bt/s", "bar_cell")
    a.mov(4, 5)
    a.mov(3, 5)
    a.label("bar_cell")
    a.op(0x2252)
    a.add_imm(4, 2)
    a.add_imm(8, 0)
    a.const(18 * 8, 5)
    a.cmp_eq(5, 0)
    a.branch("bf", "bar_more")
    a.const(REDRAW, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    a.label("bar_same")
    a.cmp_eq(8, 11)
    a.branch("bt", "bar_p2s")
    a.call("bar_swap")
    a.call(0x060257A6)
    a.call("bar_swap")
    a.branch("bra", "bar_done")
    a.nop()
    a.label("bar_p2s")
    a.call(0x060257A6)
    a.label("bar_done")
    a.pull(11, 10, 9, 8)
    a.pop_pr()
    a.rts()
    a.nop()

    a.label("bonus")
    mode.jump(a, BONUS)
    a.label("bar_swap")
    a.get("l", LIFE, 8, 1)
    a.get("l", LIFE, 9, 2)
    a.put("l", 2, LIFE, 8)
    a.put("l", 1, LIFE, 9)
    a.rts()
    a.nop()
    a.flush()
    a.label("shown")
    a.data(base.pack([P2, 0, 0]))
    a.label("named")
    a.data(base.pack([0]))

    a.label("name")
    a.push_pr()
    a.push(4, 5, 6, 7)
    a.const(drawing.SHOWN + 24, 1)
    a.mov_l_load(1, 0)
    a.const("drawn", 1)
    a.mov_l_store(0, 1)
    a.const(HUD_SHOWN, 1)
    a.op(0x6011)
    a.tst(0, 0)
    a.branch("bt", "name_done")
    for hidden in (4, FINISH):
        a.const(G + hidden, 1)
        a.mov_b_load(1, 0)
        a.tst(0, 0)
        a.branch("bf", "name_done")
    a.const(0x0600F650, 3)
    a.jsr(3)
    a.mov_imm(6, 4)
    a.mov_imm(THIRD_NAME_Y, 0)
    a.push(0)
    a.const(THIRD_NAME_X, 0)
    a.push(0)
    a.mov_imm(0, 4)
    a.const(0x17B0, 5)
    a.const(0x8000 | NAME_VRAM >> 3, 6)
    a.const(0x0608, 7)
    a.call(SPRITE)
    a.add_imm(8, 15)
    a.call(0x0600F696)
    a.label("name_done")
    a.pull(7, 6, 5, 4)
    a.pop_pr()
    mode.jump(a, drawing.STUB)
    a.label("load_name")
    a.push_pr()
    a.const("named", 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "name_loaded")
    a.mov_l_store(1, 1)
    mode.who(a, second_cpu, 0)
    a.op(0x4008)
    a.const(NAME_ROWS, 1)
    a.op(0x011E)
    a.op(0x4108)
    a.shll(1)
    a.const(NAME_IMAGES + 4, 0)
    a.op(0x041E)
    a.const(NAME_BUFFER, 5)
    a.const(0x05C00000 + NAME_VRAM, 6)
    a.call(UNPACK_NAME)
    a.label("name_loaded")
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()


def supers_solo(a: Code, one: int) -> None:
    """Super combo flash coordination for P1 vs (P2, THIRD)."""
    a.label("both")
    a.const("held_up", 1)
    a.mov_imm(0, 0)
    a.mov_b_store(0, 1)
    a.const("frame", 1)
    a.mov_b_load(1, 0)
    a.add_imm(1, 0)
    a.mov_b_store(0, 1)
    a.const("lent", 7)
    a.const(P2 + FLASH, 4)
    a.mov_imm(0, 2)
    a.mov_b_load(7, 0)
    a.tst(0, 0)
    a.branch("bt", "not_lent")
    a.mov_b_store(2, 4)
    a.mov_b_store(2, 7)
    a.label("not_lent")
    a.const(THIRD + FLASH, 5)
    a.const(P2 + 4, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "under_way")
    a.mov_b_store(2, 5)
    a.label("under_way")
    a.mov_b_load(4, 1)
    a.const(P1 + FLASH, 6)
    a.mov_b_load(6, 0)
    a.or_(0, 1)
    a.mov_b_load(5, 2)
    a.tst(2, 2)
    a.branch("bt", "not_thirds")
    a.mov_imm(0, 0)
    a.op(0x8071)
    a.tst(1, 1)
    a.branch("bf", "both_move")
    a.rts()
    a.nop()
    a.label("not_thirds")
    a.mov(1, 0)
    a.op(0x8071)
    a.label("both_move")
    mode.jump(a, base.UPDATE)

    a.label("one")
    a.push_pr()
    a.push(4)
    a.call("stream")
    a.pull(4)
    a.pop_pr()
    a.const("lent", 7)
    a.op(0x8471)
    a.tst(0, 0)
    a.branch("bf", "one_waits")
    a.push_pr()
    a.push(8, 9)
    a.const(contact.PAD2, 8)
    a.op(0x6981)
    a.const(RAW, 1)
    a.op(0x6211)
    a.op(0x2821)
    a.get("b", rules.CPU, 4, 1)
    a.tst(1, 1)
    a.branch("bt", "ready")
    a.push(4)
    a.const(P2, 5)
    for field in (ABILITY, SCRIPT_BANK, REACTIONS):
        a.get("b", field, 5, 1)
        a.put("b", 1, field, 4)
    a.mov(4, 5)
    a.const(G, 4)
    a.call(SCRIPT_BAND)
    a.pull(4)
    a.label("ready")
    a.call(one)  # and keeps P2's difficulty, which adds to damage as well (DRA-042)
    a.op(0x2891)
    a.pull(9, 8)
    a.const("held_up", 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "one_holds")
    a.call("holds")
    a.branch("bf", "one_free")
    a.label("one_holds")
    a.const(P1, 4)
    a.call(base.ONE)
    a.label("one_free")
    a.pop_pr()
    a.label("one_waits")
    a.const(THIRD + FLASH, 1)
    a.mov_b_load(1, 2)
    a.tst(2, 2)
    a.branch("bt", "one_done")
    a.const(P2 + FLASH, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "one_done")
    a.mov_b_store(2, 1)
    a.const("lent", 1)
    a.mov_b_store(2, 1)
    a.label("one_done")
    a.rts()
    a.nop()

    a.label("held_p2")
    a.push_pr()
    a.const(P2, 4)
    a.call(base.ONE)
    a.call("holds")
    a.branch("bf", "held_by_p2")
    a.const("held_up", 1)
    a.mov_imm(1, 0)
    a.pop_pr()
    a.rts()
    a.mov_b_store(0, 1)
    a.label("held_by_p2")
    a.const(P1, 4)
    a.pop_pr()
    mode.jump(a, base.ONE)

    a.label("holds")
    a.const(P1 + THROW, 1)
    a.mov_b_load(1, 0)
    a.op(0x88FF)
    a.branch("bf", "holds_not")
    a.const(P1 + contact.LINK, 1)
    a.mov_l_load(1, 1)
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.label("holds_not")
    a.rts()
    a.nop()

    a.label("history")
    a.push_pr()
    a.call(0x06022B3C)
    a.const(NEWEST, 1)
    a.op(0x6511)
    a.op(0x4508)
    a.add(5, 5)
    a.const("places", 1)
    a.add(1, 5)
    a.const(THIRD, 4)
    a.call(KEEP_PLACE)
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()
    a.label("held_up")
    a.long(0)
    a.label("lent")
    a.data(bytes(4))
    a.label("drawn")
    a.long(0)
    a.label("places")
    a.data(bytes(32 * 8))


def turns_solo(a: Code) -> None:
    """Wait for both CPUs on Side 1 to finish poses before ending round."""
    a.label("posed")
    a.get("b", SIDE_OF, 4, 1)
    a.add_imm(1, 1)  # side 0 -> bit 0, side 1 -> bit 1
    a.mov(1, 0)
    a.op(0x8802)  # cmp/eq #2,r0 (Side 1?)
    a.branch("bf", "posed_mark")
    a.get("w", LIFE, 4, 2)
    a.op(0x4211)
    a.branch("bt", "posed_mark")
    for slot in (P2, THIRD):
        a.const(slot, 3)
        a.get("w", LIFE, 3, 2)
        a.op(0x4211)
        a.branch("bt", "not_yet")
    a.label("posed_mark")
    a.const(POSES_DONE, 3)
    a.mov_b_load(3, 2)
    a.or_(1, 2)
    a.mov_b_store(2, 3)
    a.label("not_yet")
    a.rts()
    a.nop()

    for name, (_, on) in THREW.items():
        a.label(name)
        a.const(on, 7)
        a.branch("bra", "threw")
        a.nop()
    a.label("threw")
    a.const(P1 + THROW, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "no_more")
    a.const(THIRD + THROW, 1)
    a.mov_b_load(1, 0)
    a.op(0x88FF)
    a.branch("bt", "no_more")
    a.add_imm(4, 15)
    a.pop_pr()
    mode.jump(a, UPDATE_AGAIN)
    a.label("no_more")
    a.op(0x472B)
    a.nop()
    a.flush()


def credit_solo(a: Code) -> None:
    """Redirect Side-1 meter gain to THIRD during PARTNERS_HIT; P1 always fills."""
    a.label("credit")
    a.const(P2, 1)
    a.cmp_eq(1, 14)
    a.branch("bf", "credited")
    a.const(PARTNERS_HIT, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "credited")
    a.const(THIRD, 14)
    a.label("credited")
    a.const(P1, 1)
    a.cmp_eq(1, 14)
    a.branch("bt", "may_fill")
    a.get("b", FIGHTER, 14, 1)
    a.const(NO_SUPERS, 0)
    a.op(0x011C)
    a.get("b", CLASSIC, 14, 0)
    a.op(0xC901)
    a.or_(0, 1)
    a.tst(1, 1)
    a.branch("bt", "may_fill")
    a.mov_imm(0, 5)
    a.label("may_fill")
    mode.jump(a, 0x0600BBA0)


def think_solo(a: Code) -> None:
    """Reuse dramatic.think() with THIRD targeting human P1 instead of P2."""
    with patch.object(mode, "P2", P1):
        mode.think(a)


def voices_solo(a: Code, second_cpu: int, linn: bool = False) -> None:
    """Side-1 dual of dramatic.voices() with clip streaming and P2-KO channels 3/4."""
    a.label("voice_b")
    a.const(SAY["voice_b"], 7)
    a.branch("bra", "voice")
    a.nop()
    a.label("voice_a")
    a.const(SAY["voice_a"], 7)
    a.label("voice")
    a.mov(6, 0)
    a.op(0x8800 | LOSING_CRY)
    a.branch("bf", "whose_voice")
    a.const(P2, 0)
    a.cmp_eq(0, 4)
    a.branch("bf", "whose_voice")
    a.const("p2_fell_first", 0)
    a.mov_b_load(0, 0)
    a.tst(0, 0)
    a.branch("bt", "whose_voice")
    a.const(THIRD, 4)
    a.label("whose_voice")
    a.const(THIRD, 0)
    a.cmp_eq(0, 4)
    a.branch("bt", "partners")
    a.tst(4, 4)
    a.branch("bf", "say")
    a.mov(6, 0)
    a.const(ROUND_1, 1)
    a.op(0x3018)
    a.op(0x8800 | FIGHT - ROUND_1)
    a.branch("bt", "fight_call")
    a.mov_imm(FIGHT - ROUND_1, 1)
    a.cmp_hs(1, 0)
    a.branch("bt", "say")
    a.push_pr()
    a.push(4, 5, 6)
    a.call("calls_back")
    a.pull(6, 5, 4)
    a.pop_pr()
    a.mov_imm(1, 0)
    a.branch("bra", "hush")
    a.nop()
    a.label("fight_call")
    a.mov_imm(0, 0)
    a.label("hush")
    a.const("hushed", 1)
    a.branch("bra", "say")
    a.mov_l_store(0, 1)
    a.label("partners")
    a.mov(6, 0)
    a.add_imm(-FIRST_VOICE, 0)
    a.mov_imm(64, 1)
    a.cmp_hs(1, 0)
    a.branch("bt", "say")
    a.push_pr()
    a.push(4, 5, 7, 8, 9, 10, 11, 12, 13, 14)
    a.call("speak")
    a.pull(14, 13, 12, 11, 10, 9, 8, 7, 5, 4)
    a.pop_pr()
    a.label("say")
    a.push(14)
    a.push_pr()
    a.add_imm(-8, 15)
    a.op(0x2F52)
    a.op(0x1F61)
    a.op(0x472B)
    a.tst(4, 4)

    a.label("speak")  # r6 = a sound for THIRD's voice r0
    a.push_pr()
    a.const(VOICES, 8)
    mode.who(a, second_cpu, 1)
    a.add_imm(1, 1)
    a.op(0x4108)  # shll2 r1
    a.const(SOUND_SIZES, 2)
    a.add(2, 1)
    a.mov_l_load(1, 1)
    if linn:
        a.const(THIRD + CLASSIC, 2)
        a.mov_b_load(2, 2)
        a.mov_imm(mode.LINN, 3)
        a.cmp_eq(2, 3)
        a.branch("bf", "own_sizes")
        a.const(mode.LINN_SIZES, 1)
        a.label("own_sizes")
    a.mov_l_load(1, 9, post=True)
    a.mov_l_load(1, 10)
    a.const(0x7FF, 11)
    a.add(9, 11)
    a.add(10, 11)
    a.const(0xFFFFF800, 1)
    a.op(0x2B19)
    a.add(8, 11)
    a.op(0x4008)
    a.add(0, 0)
    a.add(0, 11)
    a.add(8, 9)
    a.op(0x84B1)
    a.op(0x88FF)
    a.branch("bt", "no_voice")
    a.const("hushed", 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "has_voice")
    a.label("no_voice")
    a.const(OWN_ROW + 6, 6)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("has_voice")
    a.const("clips", 12)
    a.mov_l_load(12, 0)
    a.tst(0, 0)
    a.branch("bf", "bank_there")
    a.mov(8, 4)
    a.const(SOUND_RAM + TONES, 5)
    a.const((SONGS - TONES) // 2, 6)
    a.call("words")
    a.mov(9, 4)
    a.const(SOUND_RAM + SONGS, 5)
    a.mov(10, 6)
    a.op(0x4601)
    a.call("words")
    a.const("sound_map", 4)
    mode.map_place(a)
    a.mov_imm(10, 6)
    a.call("words")
    a.mov_imm(1, 0)
    a.mov_l_store(0, 12)
    a.const(CLIPS, 0)
    a.op(0x1C01)
    a.label("bank_there")
    # While P2 stands, THIRD uses (2, 6); once P2 is KO, Side-1 channels (3, 4) are
    # free while P1 keeps (0, 1) and the KO sound holds channel 2.
    a.op(0x85B0)  # mov.w @r11,r0: primary (0) vs secondary (1/6) in PLxxx.SET
    a.const(P2 + LIFE, 1)
    a.op(0x6111)
    a.op(0x4111)  # cmp/pz r1
    a.branch("bf", "p2_is_out")
    a.tst(0, 0)
    a.mov_imm(PARTNER_CHANNELS[0], 0)
    a.branch("bt", "channel_known")
    a.mov_imm(PARTNER_CHANNELS[1], 0)
    a.branch("bra", "channel_known")
    a.nop()
    a.label("p2_is_out")
    a.tst(0, 0)
    a.mov_imm(3, 0)
    a.branch("bt", "channel_known")
    a.mov_imm(4, 0)
    a.label("channel_known")
    a.const("channel", 1)
    a.mov_l_load(1, 2)
    a.cmp_eq(0, 2)
    a.branch("bt", "last_is_cut")
    a.mov_l_store(0, 1)
    a.op(0x1121)
    a.mov_imm((ROUND_CALLS_END - CLIPS) // CHUNK + 1, 10)
    a.label("last_whole")
    a.call("stream")
    a.dt(10)
    a.branch("bf", "last_whole")
    a.label("last_is_cut")
    a.mov_imm(0, 0)
    a.op(0x1C03)
    a.op(0x1C06)
    a.op(0x1C0A)
    a.mov_imm(-1, 0)
    a.op(0x1C07)
    a.op(0x1C0B)
    a.op(0x84B3)
    a.extu_b(0, 0)
    a.op(0x4008)
    a.add(9, 0)
    a.op(0x8502)
    a.op(0x600D)
    a.mov(0, 13)
    a.add(9, 13)
    a.op(0x85D2)
    a.op(0x600D)
    a.add(0, 13)
    a.const(SOUND_RAM + SONGS, 14)
    a.add(13, 14)
    a.op(0x3E98)
    a.mov_imm(0, 10)

    a.label("event")
    a.mov_b_load(13, 0)
    a.op(0xC880)
    a.branch("bt", "note")
    a.op(0x8883)
    a.branch("bt", "song_read")
    a.op(0xC9F0)
    a.op(0x4001)
    a.mov(0, 2)
    a.op(0x8840)
    a.branch("bt/s", "event_done")
    a.mov_imm(1, 1)
    a.op(0x8850)
    a.branch("bt/s", "event_done")
    a.mov_imm(4, 1)
    a.op(0x84D1)
    a.mov(0, 3)
    a.mov(2, 0)
    a.op(0x8858)
    a.branch("bf", "not_control")
    a.mov(3, 0)
    a.op(0x8820)
    a.branch("bf", "event_done")
    a.mov_imm(VOICE_BANK, 0)
    a.op(0x80E2)
    a.branch("bra", "event_done")
    a.nop()
    a.label("not_control")
    a.op(0x8860)
    a.branch("bf/s", "event_done")
    a.mov_imm(3, 1)
    a.mov(3, 10)
    a.label("event_done")
    a.add(1, 13)
    a.branch("bra", "event")
    a.add(1, 14)
    a.label("note")
    a.op(0x84D1)
    a.mov(0, 2)
    a.call("clip")
    a.branch("bra", "event_done")
    a.mov_imm(5, 1)
    a.label("song_read")

    a.const("channel", 4)
    a.op(0x50C6)
    a.op(0x51CA)
    a.add(1, 0)
    a.op(0x5242)
    a.op(0x1402)
    a.const(SHARED_CLIP, 1)
    a.op(0x3017)
    a.branch("bt", "too_long")
    a.op(0x3217)
    a.branch("bf", "channel_set")
    a.label("too_long")
    a.op(0x5141)  # r1 = previous channel
    a.mov_l_load(4, 2)  # r2 = current channel
    a.mov_imm(PARTNER_CHANNELS[0], 0)
    a.cmp_hs(0, 2)
    a.branch("bt", "cut_last")
    a.cmp_hs(0, 1)
    a.branch("bt", "channel_set")
    a.label("cut_last")
    # Never cut back onto KO-held channel 2 when P2 is KO.
    a.cmp_eq(0, 1)
    a.branch("bf", "do_cut")
    a.const(P2 + LIFE, 2)
    a.op(0x6221)
    a.op(0x4211)
    a.branch("bf", "channel_set")
    a.label("do_cut")
    a.mov_l_store(1, 4)
    a.label("channel_set")
    a.call("stream")
    a.op(0x50C2)
    a.add_imm(1, 0)
    a.op(0xC903)
    a.op(0x1C02)
    a.const(OWN_ROW, 6)
    a.add(0, 6)
    a.mov(6, 1)
    a.op(0x4108)
    a.add(1, 1)
    a.const(SOUND_ROWS, 2)
    a.add(2, 1)
    a.const("channel", 2)
    a.mov_l_load(2, 0)
    a.op(0x1201)
    a.op(0x8110)
    a.mov_imm(VOICE_BANK, 0)
    a.op(0x8012)
    a.op(0x84B3)
    a.op(0x8013)
    a.op(0x85B2)
    a.op(0x8112)
    a.mov_imm(0, 0)
    a.op(0x8113)
    a.pop_pr()
    a.rts()
    a.nop()

    a.label("clip")
    for key in (7, 11):
        a.op(0x50C0 | key)
        a.cmp_eq(2, 0)
        a.branch("bt", "clip_done")
    a.op(0x50C3)
    a.op(0x8802)
    a.branch("bt", "clip_done")
    a.mov(0, 7)
    a.add_imm(1, 0)
    a.op(0x1C03)
    a.op(0x4708)
    a.op(0x4708)
    a.add(12, 7)
    a.add_imm(16, 7)
    a.op(0x1723)
    a.mov(10, 1)
    a.add(1, 1)
    a.add(8, 1)
    a.op(0x8514)
    a.op(0x600D)
    a.mov(8, 3)
    a.add(0, 3)
    a.op(0x8432)
    a.mov(0, 4)
    a.add_imm(1, 4)
    a.add_imm(4, 3)
    a.label("layer")
    a.mov_b_load(3, 0)
    a.op(0x3207)
    a.branch("bt", "low_enough")
    a.cmp_eq(0, 2)
    a.branch("bf", "next_layer")
    a.label("low_enough")
    a.op(0x8431)
    a.op(0x3023)
    a.branch("bt", "layer_found")
    a.label("next_layer")
    a.dt(4)
    a.branch("bf/s", "layer")
    a.add_imm(32, 3)
    a.label("clip_done")
    a.rts()
    a.nop()
    a.label("layer_found")
    a.op(0x8534)
    a.op(0x600D)
    a.add_imm(3, 0)
    a.op(0x4001)
    a.add(0, 0)
    a.mov(0, 5)
    a.op(0x1702)
    a.op(0x51C1)
    a.add(1, 0)
    a.const(ROUND_CALLS_END, 4)
    a.op(0x3047)
    a.branch("bf", "clip_fits")
    a.const(CLIPS, 1)
    a.label("clip_fits")
    a.add(1, 5)
    a.op(0x1C51)
    a.const(SOUND_RAM, 0)
    a.add(1, 0)
    a.op(0x1701)
    a.const(TONES, 0)
    a.op(0x3108)
    a.const(SOUND_RAM + TONES, 6)
    a.add(3, 6)
    a.op(0x3688)
    a.op(0x8531)
    a.mov(0, 4)
    a.op(0xC90F)
    a.op(0x4028)
    a.mov(0, 5)
    a.op(0x8532)
    a.op(0x600D)
    a.add(5, 0)
    a.add(8, 0)
    a.op(0x1700)
    a.mov_imm(-16, 0)
    a.op(0x2409)
    a.mov(1, 0)
    a.op(0x4029)
    a.or_(4, 0)
    a.op(0x8161)
    a.mov(1, 0)
    a.op(0x8162)
    a.rts()
    a.nop()
    a.flush()

    a.label("stream")
    a.push_pr()
    a.push(8, 9)
    a.const("clips", 8)
    a.add_imm(16, 8)
    a.mov_imm(2, 9)
    a.label("stream_clip")
    a.op(0x5082)
    a.tst(0, 0)
    a.branch("bt", "stream_next")
    a.const(CHUNK, 6)
    a.op(0x3067)
    a.branch("bt", "stream_piece")
    a.mov(0, 6)
    a.label("stream_piece")
    a.op(0x3068)
    a.op(0x1802)
    a.op(0x5480)
    a.op(0x5581)
    a.op(0x4601)
    a.call("words")
    a.op(0x1840)
    a.op(0x1851)
    a.label("stream_next")
    a.dt(9)
    a.branch("bf/s", "stream_clip")
    a.add_imm(16, 8)
    a.pull(9, 8)
    a.pop_pr()
    a.rts()
    a.nop()

    a.label("words")
    a.op(0x6045)
    a.op(0x2501)
    a.dt(6)
    a.branch("bf/s", "words")
    a.add_imm(2, 5)
    a.rts()
    a.nop()

    a.label("keep_calls")
    a.const("clips", 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "announcer_done")
    a.const(SOUND_RAM + ROUND_CALLS, 4)
    a.const(ANNOUNCER, 5)
    a.branch("bra", "announcer_copy")
    a.push_pr()
    a.label("calls_back")
    a.const("clips", 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "announcer_done")
    a.push_pr()
    a.const(ANNOUNCER, 4)
    a.const(SOUND_RAM + ROUND_CALLS, 5)
    a.mov_imm(0, 0)
    a.mov_l_store(0, 1)
    a.op(0x1106)
    a.op(0x110A)
    a.label("announcer_copy")
    a.const((ROUND_CALLS_END - ROUND_CALLS) // 2, 6)
    a.call("words")
    a.pop_pr()
    a.label("announcer_done")
    a.rts()
    a.nop()
    a.flush()
    a.label("hushed")
    a.long(0)
    a.label("channel")
    for n in (PARTNER_CHANNELS[0], PARTNER_CHANNELS[0], 0):
        a.long(n)
    a.label("clips")
    a.data(bytes(16 + 2 * 16))
    a.label("sound_map")
    for kind, at, size in ((0, TONES, SONGS - TONES), (1, SONGS, CLIPS - SONGS)):
        a.long(kind << 28 | VOICE_BANK << 24 | at)
        a.long(1 << 31 | size)
    a.long(0xFF000000)


def paint_solo(a: Code, second_cpu: int) -> None:
    """Paint THIRD into PARTNER_BANK avoiding both P1_ROW and P2_ROW."""
    a.label("paint")
    a.push_pr()
    a.push(8)
    mode.who(a, second_cpu, 0)
    a.mov(0, 2)
    a.shll8(0)
    a.shll(0)
    for _ in range(2):
        a.op(0x4208)
    a.shll(2)
    a.op(0x3028)
    a.const(COLOURS, 4)
    a.add(0, 4)
    a.mov_imm(0, 0)
    for i in range(len(EFFECT_BANKS)):
        a.const(f"effect{i}", 1)
        a.mov_b_store(0, 1)
    a.mov_imm(0, 8)
    a.label("ps_try")
    for row in (STOCK_P1_ROW, P2_ROW):
        a.const(row, 5)
        a.call("same_row")
        a.branch("bt", "ps_taken")
    a.branch("bra", "ps_use")
    a.nop()
    a.label("ps_taken")
    a.const(COLOUR_SET, 1)
    a.add(1, 4)
    a.add_imm(1, 8)
    a.mov_imm(COLOUR_SETS, 1)
    a.cmp_eq(1, 8)
    a.branch("bf", "ps_try")
    a.label("ps_use")
    a.const("partner_set", 1)
    a.mov_l_store(4, 1)
    a.const(contact.ROW, 5)
    mode.longs(a, 8)
    a.const(contact.ROW, 4)
    a.const(contact.PLAIN, 5)
    mode.longs(a, 8)
    a.const(0x06053C06, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    a.pull(8)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("same_row")
    a.mov(4, 1)
    a.mov(5, 2)
    a.mov_imm(7, 6)
    a.label("compare")
    a.add_imm(4, 1)
    a.add_imm(4, 2)
    a.mov_l_load(1, 0)
    a.mov_l_load(2, 7)
    a.cmp_eq(0, 7)
    a.branch("bf", "differs")
    a.dt(6)
    a.branch("bf", "compare")
    a.label("differs")
    a.rts()
    a.nop()


def extra_solo(
    hooks: dict[int, tuple[int, int]],
    colours: bytes,
    second_cpu: int,
    one: int,
    linn: bool = False,
    talk: bool = False,
) -> bytes:
    """Cartridge code at EXTRA for Go Solo."""
    a = Code(EXTRA)
    far = [
        "install",
        "uninstall",
        "restart",
        "push",
        "both",
        "one",
        "history",
        "posed",
        "held_p2",
        *THREW,
        "think",
        "lines",
        "credit",
        "beret",
        "suit",
        "body_open",
        "body_close",
        "name",
        *SAY,
    ]
    for name in mode.SLOTS | SLOTS:
        a.branch("bra", name + "_far" if name in far else name)
        a.nop()
    for name, address in PARTNER_LISTS.items():
        assert a.pc == address
        for _ in range(KINDS[name][0]):
            a.long(name + "_one")
    if talk:
        assert a.pc == mode.TALK
        mode.opening_line(a)
    for name in far:
        a.label(name + "_far")
        mode.jump(a, name)
    a.flush()

    a.label("prepare")
    prepare_solo(a, second_cpu)
    a.flush()
    objects_solo(a)
    own_life_solo(a, second_cpu)
    a.flush()
    supers_solo(a, one)
    turns_solo(a)
    mode.lines(a)
    credit_solo(a)
    mode.beret(a, False)
    mode.suit(a)
    think_solo(a)
    recolour_solo(a)
    voices_solo(a, second_cpu, linn=linn)
    a.label("push")
    a.data(contact.even(pushing_solo(a.pc)))

    for name, field in (("install", 8), ("uninstall", 4)):
        a.label(name)
        if name == "uninstall":
            a.push_pr()
            a.call("calls_back")
            a.call("free_objects")
            a.pop_pr()
        a.const("hooks", 4)
        a.const(len(hooks), 6)
        a.label(name + "_more")
        a.mov_l_load(4, 5)
        a.op(0x5040 | field // 4)
        a.mov_l_store(0, 5)
        a.dt(6)
        a.branch("bf/s", name + "_more")
        a.add_imm(12, 4)
        mode.purge(a)
        a.rts()
        a.nop()
    a.label("free_objects")
    a.push_pr()
    a.push(8, 9)
    a.const(OBJECTS, 8)
    a.mov_imm(OBJECT_COUNT, 9)
    a.label("free_next")
    a.mov_b_load(8, 0)
    a.tst(0, 0)
    a.branch("bt", "not_to_free")
    a.op(0x518F)
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.branch("bf", "not_to_free")
    a.mov(8, 4)
    a.call(mode.FREE_OBJECT)
    a.label("not_to_free")
    a.const(OBJECT, 0)
    a.dt(9)
    a.branch("bf/s", "free_next")
    a.add(0, 8)
    a.pull(9, 8)
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()

    a.label("restart")
    a.push_pr()
    a.call("keep_calls")
    restart_solo(a, second_cpu)
    a.call("load_name")
    a.call("paint")
    a.pop_pr()
    a.rts()
    a.nop()

    a.label("mine")
    a.const(base.P2_CODE, 7)
    a.label("mine_more")
    a.mov_l_load(4, 0, post=True)
    a.mov(0, 1)
    a.op(0x3178)
    a.const(AREA, 2)
    a.cmp_hs(2, 1)
    a.branch("bt", "mine_plain")
    a.const(base.CART - base.P2_CODE, 2)
    a.add(2, 0)
    a.label("mine_plain")
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "mine_more")
    a.add_imm(4, 5)
    a.rts()
    a.nop()

    paint_solo(a, second_cpu)
    a.flush()
    a.label("p2_saved")
    a.data(bytes(128))
    a.label("hooks")
    for address, (stock, new) in hooks.items():
        a.data(base.pack([address, stock, new]))
    code: bytes = a.finish()
    assert len(code) <= CELLS - EXTRA, len(code)
    return code


def payload(
    program: bytes,
    player: bytes,
    table: bytes,
    second_cpu: int = 0x04,
    linn: bool = False,
    label: int | None = None,
    talk: bool = False,
) -> bytes:
    """Build Go Solo payload (``DRAMA.Z`` in prototype, ``SOLO.Z`` when integrated)."""
    partner_row = drawing.PALETTE + PARTNER_BANK * 32
    with (
        patch.object(drawing, "BANK", P2_BANK),
        patch.object(contact, "ROW", partner_row),
        patch.object(contact, "P1_ROW", P2_ROW),
    ):
        ram, new, one = area_solo()
        assert set(new) == set(mode.STOCK)
        hooks = {at: (mode.STOCK[at], new[at]) for at in new}
        start = contact.FILLED - PROGRAM_BASE
        old = program[start : start + 8]
        if old[:6] != bytes.fromhex("B17D0009D70F"):
            raise ValueError("unexpected tile cache code")
        changed = contact.FILLED_CODE + old[6:]
        for i in (0, 4):
            pair = (old[i : i + 4], changed[i : i + 4])
            hooks[contact.FILLED + i] = tuple(int.from_bytes(v) for v in pair)
        for at, (stock, name) in SOLO_HOOKS.items():
            hooks[at] = (stock, (SLOTS | PARTNER_LISTS)[name])
        hooks |= P2_OUT | mode.FINISH_JUMP | SPEECH | mode.POSED_JUMP | mode.THROW_JUMPS
        hooks |= HELD_JUMP_SOLO | MENU_ROW
        if label is not None:
            hooks[0x0602EEE0] = (0x060430F4, label)
        if talk:
            for i, (stock, at) in enumerate(mode.TALK_STEPS.items()):
                hooks[at] = (stock, mode.TALK + 4 * i)
        for at, (stock, _) in hooks.items():
            source, origin = (
                (program, PROGRAM_BASE) if at < 0x06060000 else (player, 0x06075C00)
            )
            if source[at - origin : at - origin + 4] != base.pack([stock]):
                raise ValueError(f"unexpected bytes at {at:#010x}")
        colours = mode.all_colours(program, table)
        cart = extra_solo(hooks, colours, second_cpu, one, linn=linn, talk=talk)

    a = Code(base.P2_CODE)
    parts = [
        ("ram", base.FREE[0], ram),
        ("cart", EXTRA, cart),
        ("sets", COLOURS, colours),
    ]
    for label, target, blob in parts:
        a.const(label, 4)
        a.const(target, 5)
        mode.longs(a, -(-len(blob) // 4))
    a.push_pr()
    mode.purge(a)
    a.pop_pr()
    mode.jump(a, mode.SLOTS["prepare"])
    a.flush()
    for label, _, blob in parts:
        a.align4()
        a.label(label)
        a.data(contact.even(blob))
    code: bytes = a.finish()
    assert len(code) <= AREA, len(code)
    return code

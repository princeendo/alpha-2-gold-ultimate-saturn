"""Dramatic Battle as a disc mode: menu row, loading and fallback (DRA-006).

``build`` patches a release's 0.BIN and SELECT.Z and makes the new file DRAMA.Z.

The mode is Akuma Mode with another opponent: that mode already is one choice of
fighter, one fight, then "all clear" or "game over". Its flag, G + 0x34, is only
ever tested for zero, so 2 there means Dramatic Battle.

DRAMA.Z holds stages 2 to 4's code (EXP-0090 to EXP-0092) for work RAM and the
code below for the cartridge. It is loaded in a Dramatic fight only. Its hooks
go in after the fight's files have loaded and come out when the fight ends.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "EXP-0092"))
import rules  # noqa: E402

sys.path.insert(0, str(HERE))
import partner_ai as ai  # noqa: E402
from lines import LINES  # noqa: E402

contact = rules.contact
drawing, base = contact.drawing, contact.base
P1, P2, THIRD, G = contact.P1, contact.P2, contact.THIRD, contact.G
fight_colours = import_module("research.experiments.EXP-0086.fight_colours")

PROGRAM, SELECT, PAYLOAD = "0.BIN", "SELECT.Z", "DRAMA.Z"
PROGRAM_BASE, SELECT_BASE = 0x06008000, 0x06066000
FLAG, DRAMATIC, GO_SOLO = 52, 2, 3  # G + FLAG: 1 Akuma, 2 Team Up, 3 Go Solo
SURVIVAL, SURV_DRAMATIC, SURV_MATCH = 0x33, 2, 0x54  # G +: 2 = Dramatic Survival
DEFEATED_MASK, COURSE_LIST = 0x50, 0xF2  # G +: bitmask and 8-entry course IDs
SURV_STATE = 0x0600B758  # 12B in CAVE tail (shared w/ SOLO_CACHE + submenu state)
SOLO_CACHE, SOLO_SECOND = SURV_STATE, SURV_STATE + 6
SOLO_FILE = "SOLO.Z"
SURV_FILE, SURV_CODE, SURV_MAGIC = "SURV.Z", 0x02580000, 0x53555256
SURV_SLOTS = {
    "move": SURV_CODE,
    "action": SURV_CODE + 4,
    "art": SURV_CODE + 8,
    "rank": SURV_CODE + 12,
    "stage": SURV_CODE + 16,
    "pad2": SURV_CODE + 20,
    "drama_action": SURV_CODE + 24,
    "solo_pair": SURV_CODE + 28,
}
SURV_SOLO = 3
SURV_PAIR = SURV_CODE + 44
SURV_MAGIC_AT = SURV_CODE + 32
SOLO_FILE_AT = SURV_CODE + 36
SETUP_PAD_LITERAL, SETUP_PAD_STOCK = 0x0607647C, 0x0607BCEC
SURV_ACTION, SURV_ACTION_SPAWN = 0x060276D2, 0x06027708
SURV_SELECT_NAME, SURV_TITLE_STR = 0x0606C2D4, 0x0604CCBD
RANK_TABLE, RANK_CHECK, RANK_SKIP = 0x0604EF84, 0x0603209E, 0x06032282
RANK_SLOTS = 0x06063FC2
MENU_PLANE, MENU_SFX = 0x060FD200, 0x060191AE
RECOVER_LITERAL, RECOVER_CALC, RECOVER_TOTAL = 0x06020208, 0x06023128, 0x0605398E
LOAD_ART, ART_LITERAL = 0x0600D938, 0x0601EACC
LOAD_PALETTE = 0x0601664C
RANK_FIGHTER, RANK_COSTUME = 0x110, 0x111
HUMANS, STAGE, DEMO, FIGHTER = 23, 0x40, 0x84, 0xA2  # G's first three; a slot's
BISON, BISON_STAGE = 0x0A, 0x0A
ONE_FIGHT = 0x8C  # G + this: set with the flag, it ends the game after one match
LAST = 0xA2  # G + this: the last opponent's place in the course, from 0
CONTINUES, MAY_CONTINUE = 0x0E, 0x5F  # G + these: the setting; this game's
JOIN = 0x0601D1FE  # what Start does for the side that is not playing; r5 is its slot
STAGES, LAST_STAGE = 0x0604B452, 0x060234E6  # by opponent; P1's own, if the last
CARTRIDGE, FOUR_MIB = 0x24FFFFFF, 0x5C  # the cartridge's own number
MAJOR, STEP = 0x0604F364, 0x0604F366  # 1 and 2 in a fight
CLEAR_STEP, CLEAR_KIND = 0x0604F368, 0x0604F412
# The talk before a fight (EXP-0041): G + this, its scene; G + this, who is human, 1 for
# P1 and 2 for P2; its loading, set-up and wait for a button, and where they are listed.
SCENE, HUMAN = 0x8B, 27
TALK_LOAD, TALK_SETUP, TALK_WAIT = 0x0600E2B4, 0x06024528, 0x06024974
TALK_STEPS = {TALK_LOAD: 0x0601EADC, TALK_SETUP: 0x0604B698, TALK_WAIT: 0x0604B6A4}
PORTRAIT = 0x7F  # a speaker's object, which makes the box; the next byte is its side
FREE_OBJECTS, OBJECT_POOL, FREE_OBJECT = 0x06052E55, 0x06052D54, 0x0601C18C
SPEAKERS, RECORDS = 0x06063C80, 0x06063C7C  # a byte a message; pointers to them

# After EXP-0086's 768 bytes and before its buffer; zero in every build.
CAVE, CAVE_END = 0x0600B310, 0x0600B768
LOADER = 0x060169FE  # r4 name, r5 destination
LOAD_FIGHTERS, LOAD_STAGE = 0x0600DE04, 0x0600DC98
FORGET, P2_FILES = 0x0600D0D0, 34  # mark a fighter's files as not loaded
NAMES_P2 = 0x060447F8
AREA = base.P2_CODE - base.P1_CODE  # work RAM for one fighter's code
EXTRA = base.CART + AREA  # this module's own cartridge code
SLOTS = {"prepare": EXTRA, "install": EXTRA + 4}
SLOTS |= {"uninstall": EXTRA + 8, "restart": EXTRA + 12}

# Variables, in the gap after EXP-0091's INPUT.
RAW, JOINED = 0x060A00D4, 0x060A00D6  # the partner's pad; pad 2 has been used
PARTNERS_HIT = 0x060A00DC  # 1 while the partner's hits are checked, given or taken
PAD1 = 0x06053928  # what is held, as PAD2 is; + 4 has only new presses
# With another fighter as the partner (EXP-0098): its artwork, and a pointer to it.
CELLS, ART = 0x024A0000, 0x060A00D8
NAMES_P1, NAMES_CELLS = 0x06044770, 0x06044648
P1_ART, P1_ART_COPY = 0x06053710, 0x06053714
POSES, INDEX = 0x70, 0x6C  # in a fighter's function table
OWNER = 0x3C  # an object's: the slot it belongs to
OBJECTS, OBJECT, OBJECT_COUNT = 0x0604FD84, 0x90, 40  # OBJECT_POOL's; 0 first: free
AFTERIMAGE, MAKER = 0x15, 0x40  # Guy's; it copies its owner from here when first run
SETUP, SETUP_CODE = 0x0607616E, 0x06076338  # round setup; its literal, P1's code
SETUP_X = 96  # how far to the left it moves side 0
COPY = 0x0603339C  # r2 from, r1 to, r0 bytes
PARTNER_SLOTS = {"objects": EXTRA + 16, "others": EXTRA + 20}
PARTNER_SLOTS |= {"open": EXTRA + 24, "close": EXTRA + 28, "object": EXTRA + 32}
PARTNER_SLOTS |= {"life": EXTRA + 36, "judge": EXTRA + 40, "bar": EXTRA + 44}
PARTNER_SLOTS |= {"name": EXTRA + 48, "bonus": EXTRA + 52, "finish": EXTRA + 56}
PARTNER_SLOTS |= {"throw_finish": EXTRA + 60, "push": EXTRA + 64}
PARTNER_SLOTS |= {"both": EXTRA + 68, "one": EXTRA + 72, "history": EXTRA + 76}
PARTNER_SLOTS |= {"shade": EXTRA + 80, "voice_a": EXTRA + 84, "voice_b": EXTRA + 88}
# Lists of routines for objects, one a kind: how many, and where the stock list is.
# The first two are copied to the stack before use, the others read in place.
KINDS = {"objects": (176, 0x060425B4), "others": (36, 0x06042874)}
KINDS |= {"shots": (64, 0x0600C200), "rest": (9, 0x06042904)}
PARTNER_SLOTS |= {"posed": EXTRA + 92, "threw_second": EXTRA + 96}
PARTNER_SLOTS |= {"threw_first": EXTRA + 100}
PARTNER_SLOTS |= {"think": EXTRA + 104, "lines": EXTRA + 108}
PARTNER_SLOTS |= {"credit": EXTRA + 112, "beret": EXTRA + 116}
PARTNER_SLOTS |= {"body_open": EXTRA + 120, "body_close": EXTRA + 124}
PARTNER_SLOTS |= {"held_p2": EXTRA + 128, "suit": EXTRA + 132}
SHOTS = EXTRA + 136
PARTNER_LISTS = {"shots": SHOTS, "rest": SHOTS + 4 * KINDS["shots"][0]}
TALK = PARTNER_LISTS["rest"] + 4 * KINDS["rest"][0]
# Classic Cammy's beret has parts of its own in the colours of bank 510 (EXP-0051),
# whose routine knows a side by its sprite memory, and the partner has their own.
BERET, BERET_LITERAL, BERET_CELLS = 0x060498DC, 0x06011E98, 5921
BERET_BANK, BERET_ROW = 0x510, 0x06053C0C + 2 * 0x510 + 16
BERET_RED = (0x801F, 0x801A, 0x8015, 0x8010, 0x800A)  # as EXP-0047's
SUIT_LITERAL, SUIT_CAVE = 0x06076560, 0x06049F6C
PARTNER_HOOKS = {  # literal: stock value and the routine in its place
    0x0601C430: (COPY, "objects"),
    0x0601C4D4: (COPY, "others"),
    0x0608488C: (0x0600C200, "shots"),
    0x0601C55C: (0x06042904, "rest"),
    0x06011888: (0x0600F650, "open"),
    0x0601187C: (0x0600F696, "close"),
    0x06046574: (0x060115A8, "object"),
    0x06046570: (0x060114AC, "shade"),
    0x0601FA24: (0x06020FC8, "judge"),
    0x0604C3C0: (0x060257A6, "bar"),
    0x0604E870: (0x0602F064, "bonus"),
    0x060768CC: (0x06028B86, "throw_finish"),
    0x0601F55C: (0x06022B3C, "history"),
    0x0600F43C: (0x06023D42, "lines"),
    0x060807B4: (0x0600BBA0, "credit"),
    BERET_LITERAL: (BERET, "beret"),
    SUIT_LITERAL: (SUIT_CAVE, "suit"),
}
# While a super combo starts, the game dims the stage and only that fighter moves. It
# asks this byte of its two slots. Trails replay a side's last 32 places and poses.
FLASH = 0x15D
HISTORY, P1_HISTORY, NEWEST = 0x0604CED8, 0x06063964, G + 0xFE
KEEP_PLACE = 0x06022C30  # r4 a slot, r5 where to
# The partner's colours: a super combo's finish repaints row 5F, the copy's (EXP-0105).
PARTNER_BANK = 0x1E
# Its drawing group: behind the fighters' 7, in front of the shades' 4 (EXP-0105).
FIGHTERS_GROUP, PARTNER_GROUP = b"\xe4\x07", b"\xe4\x05"  # mov #N,r4
FINISH, FINISH_TYPE = 0x64, 0x15F  # G +: the finish is on; a slot's, how it was won
WINS, BY_TIME = 0xC6, 4  # a slot's rounds won; from + 2 on, how each was won
# Each partner's own life (EXP-0099).
LIFE, RESULT, TIME_OVER = 0x5C, G + 0x4C, G + 0x4D  # result: 1 won, 2 lost
SCREEN = 0x060FD200  # the text layer, 64 cells of a long a row
BAR_END, FULL_CELL, EMPTY_CELL = SCREEN + 0x34C, 0x007D39B2, 0x007D399F
REDRAW = 0x0605600E
P2_ROW = 0x0605496C  # the opponent's colours
# The game's own copy of three of their rows, which it puts back after a burn or a move
# that paints them; not on a long's boundary. Its routine to copy a row, r4 to r5, which
# leaves both at the next (EXP-0141).
P2_USUAL, COPY_ROW = 0x0609F302, 0x06028548
MENU_TEXT_ROW = 0x6A  # see MENU_ROW
# A fighter has five colour rows: the body's, then four for effects such as fireballs.
# The partner's effects take P1_BANK's five as they are drawn; these replace them. The
# game draws with 7A in the opening lines only, and the pause menu leaves it alone, but
# not 67, 68, 79 and 7B to 7F (EXP-0115).
FIGHTER_ROWS, COLOUR_SETS = 5, 3
COLOUR_SET = 32 * FIGHTER_ROWS
COLOURS = 0x02570000  # every fighter's sets, after the announcer's voice
P1_BANK, EFFECT_BANKS = 0x70, (0x7A, MENU_TEXT_ROW)
# The start of the row that Bison brings for his body when a winning Cammy salutes him.
# The game puts his five in P1_BANK + 1 on (EXP-0137).
SALUTED = bytes.fromhex("DAD69080 A908A0C6 98849042 8800F35A")
NEXT_COMMAND, COMMANDS = 0x06056034, 0x06056038  # what VDP1 is to draw, 32 bytes each
BONUS = 0x0602F064  # turns the winner's life and the time left into points
# The hit test no longer marks the round lost when P1 is out, since no hit does any
# damage after that: mov #2,r2 becomes mov #0,r2.
P1_OUT = {0x06084930: (0x013CE202, 0x013CE200)}
# A super combo's finish. Many fighters' own files call it, such as Akuma's for the
# Raging Demon, so its first 12 bytes jump to ours, which goes on at FINISH_ON.
FINISH_ON = 0x06028AF4
FINISH_JUMP = {
    0x06028AE8: (0x2FE62FD6, 0xD001402B),  # mov.l @(4,pc),r0; jmp @r0
    0x06028AEC: (0x2FC64F22, 0x00090009),
    0x06028AF0: (0xDE459085, PARTNER_SLOTS["finish"]),
}
# Whoever lies still marks their side as done, and the round goes on once both sides
# are: too soon for the winner's "You win" if a partner is out (EXP-0114).
SIDE_OF, POSES_DONE = 0xA1, G + 0x4B
POSED_JUMP = {
    0x0607A8A8: (0x4F229041, 0xD001402B),  # mov.l @(4,pc),r0; jmp @r0
    0x0607A8AC: (0xD324044C, 0x00090009),
    0x0607A8B0: (0x614C430B, PARTNER_SLOTS["posed"]),
}
# When a throw begins, the game updates both fighters once more. After that it goes by
# FF in THROW of whoever is thrown, but looks only at P1 and P2 (EXP-0114).
THROW, UPDATE_AGAIN = 0x73, 0x06076076
THREW = {  # where P2's THROW is read, and where it goes on if that is 0
    "threw_second": (0x06075ECC, 0x06075EDA),
    "threw_first": (0x06075EF0, 0x06075F10),
}
THROW_JUMPS = {
    0x06075ECC: (0x62F2012C, 0xD001402B),
    0x06075ED0: (0x21188902, 0x00090009),
    0x06075ED4: (0x7F04A0CE, PARTNER_SLOTS["threw_second"]),
    0x06075EF0: (0x62F2E073, 0xD001402B),
    0x06075EF4: (0x012C2118, 0x00090009),
    0x06075EF8: (0x890A7F04, PARTNER_SLOTS["threw_first"]),
}
# While P2 is held, the game updates P1 and then P2, who is placed by the thrower's
# table. Held by the partner, P2 moves after them instead, while side 0's table is the
# partner's, not P1's (EXP-0121).
HELD_JUMP = {
    0x06076088: (0x00094F22, 0x0009D001),  # mov.l @(4,pc),r0; jmp @r0
    0x0607608C: (0xD41BB006, 0x402B0009),
    0x06076090: (0x0009D419, PARTNER_SLOTS["held_p2"]),
}
# The pause menu borrows colour row 1E, the partner's, for its white text. This row is
# in no fight's sprites (EXP-0114). The game puts back what was there, which can be
# the partner's effects.
MENU_ROW = {
    at: (0x01C00000 | rest, (MENU_TEXT_ROW - 0x10) * 32 << 16 | rest)
    for at, rest in ((0x060269BC, 0xFFFF), (0x06026C14, 0xFFFF), (0x06026CFC, 0xFF))
}
MENU_ROW |= {  # Continue, Button Config., Quit; 1P and 2P; the rest of that page
    at: (0x001E0000 | style, MENU_TEXT_ROW << 16 | style)
    for style, texts in (
        (1, (0x0604CAF4, 0x0604CB00, 0x0604CB18)),
        (2, (0x0604CA70, 0x0604CA7C)),
        (3, (0x0604CA64, *range(0x0604CA88, 0x0604CAF4, 12))),
    )
    for at in texts
}
MENU_ROW[0x06026F30] = (0xD841EA1E, 0xD841EA00 | MENU_TEXT_ROW)  # mov #ROW,r10
# The super meter is drawn only if P1 has supers, by a table of fighters or as classic
# Cammy. If only the partner has, these put it on the screen for the fight (EXP-0115).
NO_SUPERS = 0x06097248
SHOW_METER = {
    0x060256D4: (0x8B02D41C, 0x0009D41C),  # its frame: bf becomes nop
    0x06025BB8: (0x8D02ED08, 0xA002ED08),  # its bar: bt/s becomes bra
}
# The partner's own voice (EXP-0107). Sound memory has no room for a third voice bank,
# so a small one goes over the announcer's round numbers, heard only before a round:
# the partner's sound file without its clips, and a buffer that takes a clip at a time.
VOICES, ANNOUNCER = 0x02540000, 0x02560000  # that file, and what the bank covers
SOUND_FILES, SOUND_SIZES = 0x06047F49, 0x060488A0  # by fighter + 1: name; tone, songs
SOUND_ROWS, OWN_ROW = 0x060489E4, 0x14E  # 8 bytes a sound; four that no sound uses
SOUND_RAM, SOUND_MAP = 0x25A00000, 0x25A00530  # where the third bank's entry goes
ROUND_CALLS, ROUND_CALLS_END = 0xB656, 0x12C32
RETURN = 0x0600F3A2  # rts and nop
# The game counts screen lines at every horizontal blank, and cuts sprite drawing off
# once 239 pass before it ends. The vertical blank starts the count again. If it came
# between the count's load and its store, the new start was lost, and the next frame's
# drawing was cut off at once: the fighters stood still while the background moved
# (EXP-0117). This does the same with interrupts off (ldc r3,sr) from load to store.
LINE_COUNTER, SCREEN_LINES, DRAWING = 0x0600F45C, 0x060536FA, 0x060536F4
COUNT_LINES = (
    bytes.fromhex(
        "D310603120088B0BD00F61019219611D31278B05D30D"
        "E203D00AE10023112021D409634173 01000B2431"
    ),
    bytes.fromhex(
        "D310D411603120088B0761419219 31278B03D10E"
        "E20321012321E3F0430E63417301 2431000B00090009"
    ),
)
FRAME_STATE, FRAME_SHOWN = 0x060536EC, 2  # 1 while a done frame waits, 0 before that
LOSING_CRY = 0x63
ROUND_1, FIGHT = 0x140, 0x146  # the sounds "Round 1", and "Fight" after the last round
TONES, SONGS = 0xB660, 0xBA60  # no fighter's have more than 0x3DE and 0xA06 bytes
CLIPS = 0xC480
VOICE_BANK, FIRST_VOICE = 3, 0x60
PARTNER_CHANNELS = (2, 6)  # for the stock 0 and 1; knockouts use 2 too (EXP-0119)
SHARED_CLIP = 8848  # two sounds of up to this many bytes, and a next, fit from CLIPS on
CHUNK = 1024  # bytes of a clip a frame, some three times what is played in one
# The two routines that play a sound for a slot jump to ours, which goes on at SAY.
SAY = {"voice_a": 0x0601916C, "voice_b": 0x0601911E}
SPEECH = {
    0x06019160: (0x2FE62448, 0xD001402B),  # mov.l @(4,pc),r0; jmp @r0
    0x06019164: (0x4F227FF8, 0x00090009),
    0x06019168: (0x2F521F61, PARTNER_SLOTS["voice_a"]),
    0x06019110: (0x6EF62448, 0x6EF6D001),
    0x06019114: (0x2FE64F22, 0x402B0009),
    0x06019118: (0x7FF82F52, PARTNER_SLOTS["voice_b"]),
}
NAME_ROWS, NAME_IMAGES = 0x0604C844, 0x0604C7A4  # by fighter; two longs a row
UNPACK_NAME, NAME_BUFFER, SPRITE = 0x06010B24, 0x06002000, 0x06010AB0
HUD_SHOWN = 0x06063250  # set when the bars were updated, cleared once drawn
NAME_VRAM = 0x42D40  # blank in 107 saved fights (EXP-0099)
# For the partner's own AI (EXP-0115), of a slot: it strikes; the ground's height. Its
# state (+ 6) in a special move; one level of the super meter.
STRIKES, GROUND, SPECIAL_MOVE, LEVEL = 0x151, 0x70, 7, 48
# How able the game makes a CPU fighter (EXP-0138): the difficulty, 0 to 1F, 10 for a
# human, which adds damage too; which 32 of a table's 96 random choices of a script; a
# number the round's setup makes of the difficulty, 0 for a human; and the routine that
# goes on to the next table as life or time runs out.
ABILITY, SCRIPT_BANK, REACTIONS, HUMANS_ABILITY = 0xC7, 0x21A, 0x24F, 0x10
SCRIPT_BAND = 0x0601CFF8
NO_SCRIPTS = 0x15  # fighters from here on, and 13, have no CPU scripts
CAMMY = 0x1E
HERS = CAMMY * COLOUR_SET * COLOUR_SETS
SUIT = (0xC735, 0xB2B1, 0xA22C, 0x9188, 0x8108)  # classic Cammy's (EXP-0047)
# Choosing the partner on the select screen (EXP-0101, EXP-0143). There r4 is a cursor.
ROSTER, ROSTER_AT = 0x0606808E, 0x06082790  # each frame, while its player may pick
PICKED, PICKED_AT, BLINK = 0x060682A4, 0x06082794, 0x06068DEC  # after that; its look
VERSUS, VERSUS_AT = 0x060694F8, 0x06082E84  # the letters, waiting for two players
NAMEPLATE, NAMEPLATE_AT = 0x060695FA, 0x06082E80  # nameplate update; owner at +64
WIPE_STATE = 0x06053538  # +20 holds the closing wipe timer (> 0xB0 advances object+4)
SELECT_END = 0x0608F2C0  # end of relocated SELECT.Z region
PLAYING = 7  # G + this: 1 for P1, 2 for P2; HUMAN has the same once they have picked
PAD = 0x06053924  # pad 1's three longs, what it is and two of buttons; then pad 2's
WRITE = 0x0601DBE4  # r4 column, r5 row, r6 colour, r7 text
COLOUR, VARIANT, CLASSIC = 0xCC, 0x11E, 0x11F  # a slot's
LINN, LINN_SIZES = 2, 0x02600008  # as CLASSIC; tones and songs of her voice (EXP-0134)
LINN_NAME = 0x22700010  # writes her name to NAME_VRAM (EXP-0135)
SUPERS = 0xD2  # a slot's: 2 for classic Cammy, who has none (EXP-0047)
# "pick" holds the partner's variant, classic and fighter.

TITLES, ACTIONS = 0x0604CD4C, 0x0604CC64  # Mode Select's rows and what they start
TITLE_RECORDS = 0x0604CCEC
ROW = 6
AKUMA_ACTION, AKUMA_START = 0x0602779C, 0x060277C8
PRINT, MOVE, PAINT = 0x0601DD6A, 0x06027EDC, 0x06028020
FADE = 0x0602F9C2  # third step of "all clear"; the ending scene follows


class Code(contact.Code):  # type: ignore[misc, name-defined]
    pools = 0

    def const(self, value: int | str, n: int) -> None:
        self.mov_l_label(self.pool.setdefault(value, f"k{self.pools}-{value}"), n)

    def flush(self) -> None:
        """Put the constants here, since a routine can only reach 1 KiB on."""
        self.align4()
        for value, label in self.pool.items():
            self.label(label)
            self.long(value)
        self.pool = {}
        self.pools += 1


def dramatic(a: Code, other: str) -> None:
    """Go to ``other`` unless Team Up (2) or Go Solo (3). Uses r0, r1."""
    a.const(G + FLAG, 1)
    a.mov_b_load(1, 0)
    a.op(0xC802)  # tst #2,r0: T=1 for 0/1, T=0 for 2/3
    a.branch("bt", other)


def partner_pick_mode(a: Code, other: str, survival: bool) -> None:
    """Stay unless neither Dramatic Battle nor Dramatic Survival. Uses r0, r1."""
    if not survival:
        dramatic(a, other)
        return
    ok = f"_ok_{len(a.labels)}"
    a.const(G + FLAG, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | DRAMATIC)
    a.branch("bt", ok)
    a.const(G + SURVIVAL, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | SURV_DRAMATIC)
    a.branch("bf", other)
    a.label(ok)


def select_hooks(
    address: int, pick_at: int, select_name_at: int, survival: bool = False
) -> tuple[bytes, dict[str, int]]:
    """Partner-selection and nameplate hooks placed inside SELECT.Z (EXP-0157)."""
    a = Code(address)
    a.label("roster")
    partner_pick_mode(a, "stock_roster", survival)
    a.push_pr()
    a.push(4)
    a.const(PAD + 4, 4)  # pad 1's buttons move both cursors
    a.const(PAD + 16, 5)  # not the long before: with that changed, pad 2 goes dead
    longs(a, 2)
    a.pull(4)
    a.call(ROSTER)
    a.const(G + HUMAN, 1)
    a.mov_b_load(1, 0)
    a.op(0x8803)  # cmp/eq #3,r0: both have picked
    a.branch("bt", "both")
    a.tst(0, 0)
    a.branch("bt", "roster_done")
    a.mov_imm(3, 0)
    a.const("whom", 7)
    a.branch("bra", "joined")
    a.nop()
    a.label("both")
    a.const(P2, 2)
    a.const(pick_at, 3)
    a.get("b", FIGHTER, 2, 0)
    a.op(0x8032)  # mov.b r0,@(2,r3)
    a.get("b", COLOUR, 2, 0)
    a.op(0x8033)  # mov.b r0,@(3,r3)
    a.get("w", VARIANT, 2, 0)
    a.op(0x2301)  # mov.w r0,@r3
    a.mov_imm(0, 4)  # not the opponent's
    a.put("w", 4, VARIANT, 2)
    a.mov_imm(1, 0)
    if survival:
        a.const(G + SURVIVAL, 1)
        a.mov_b_load(1, 4)
        a.op(0x644C)  # extu.b r4,r4
        a.mov_imm(SURV_DRAMATIC, 5)
        a.cmp_eq(5, 4)
        a.branch("bf", "title_drama")
        a.const(SURV_SELECT_NAME, 7)
        a.branch("bra", "joined")
        a.nop()
        a.label("title_drama")
    a.const(select_name_at, 7)
    a.label("joined")
    a.const(G + PLAYING, 1)
    a.mov_b_store(0, 1)
    a.mov_imm(30, 4)  # show r7 where the select screen has the mode's name
    a.mov_imm(0, 5)
    a.const(0x801F, 6)
    a.call(WRITE)
    a.label("roster_done")
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("stock_roster")
    jump(a, ROSTER)

    a.label("picked")
    partner_pick_mode(a, "stock_picked", survival)
    a.get("l", 64, 4, 2)
    a.const(P1, 1)
    a.cmp_eq(1, 2)
    a.branch("bt", "fighter_picked")
    a.mov_imm(2, 0)
    a.op(0x8044)  # mov.b r0,@(4,r4)
    a.op(0x534F)  # mov.l @(60,r4),r3: partner cursor's rest[7] child (stock 0x060682C0)
    a.tst(3, 3)
    a.branch("bt", "p2_no_child")
    a.mov_b_store(
        0, 3
    )  # mark rest[7] act=2 so 0x0606C178 frees it cleanly via FREE_REST
    a.label("p2_no_child")
    a.mov_imm(1, 0)
    a.const(G + HUMAN, 1)
    a.rts()
    a.mov_b_store(0, 1)
    a.label("fighter_picked")  # P1's cursor blinks until the partner is picked
    a.const(G + PLAYING, 1)
    a.mov_b_load(1, 0)
    a.op(0xC802)  # tst #2,r0
    a.branch("bt", "stock_picked")
    jump(a, BLINK)
    a.label("stock_picked")
    jump(a, PICKED)

    a.label("versus")  # its letters come with a second player
    a.const(VERSUS, 3)
    partner_pick_mode(a, "stock_versus", survival)
    a.add_imm(0x30, 3)  # as if there were one player
    a.label("stock_versus")
    a.op(0x432B)  # jmp @r3
    a.nop()

    a.label("nameplate")
    partner_pick_mode(a, "np_stock", survival)
    a.op(0x8445)  # mov.b @(5,r4),r0
    a.tst(0, 0)
    a.branch("bt", "np_stock")
    a.get("l", 64, 4, 2)
    a.const(P2, 1)
    a.cmp_eq(1, 2)
    a.branch("bf", "np_stock")
    a.const(G + PLAYING, 1)
    a.mov_b_load(1, 0)
    a.op(0xC802)  # tst #2,r0: 3 while picking, then 1, and 0 from the closing wipe
    a.branch("bf", "np_stock")
    a.const(WIPE_STATE, 1)
    a.op(0x851A)  # mov.w @(20,r1),r0
    a.const(0x00B0, 2)
    a.op(0x3027)  # cmp/gt r2,r0
    a.branch("bf", "np_done")
    a.op(0x8444)  # mov.b @(4,r4),r0
    a.add_imm(1, 0)
    a.op(0x8044)  # mov.b r0,@(4,r4)
    a.label("np_done")
    a.rts()
    a.nop()
    a.label("np_stock")
    jump(a, NAMEPLATE)

    if survival:
        a.label("spawner")
        a.const(G + SURVIVAL, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | SURV_DRAMATIC)
        a.branch("bt", "sp_drama")
        jump(a, 0x06067C60)
        a.label("sp_drama")
        jump(a, 0x060678DE)

        a.label("wipe_step")
        a.mov(3, 0)
        a.op(0x8801)  # cmp/eq #1,r0: Akuma +1 (step 5); Team Up/Go Solo +2 (step 6)
        a.op(0x8542)  # mov.w @(4,r4),r0
        a.branch("bt", "ws_one")
        a.add_imm(1, 0)
        a.label("ws_one")
        a.add_imm(1, 0)
        a.op(0x8142)  # mov.w r0,@(4,r4)
        a.op(0x8148)  # mov.w r0,@(16,r4)
        a.mov(5, 0)
        for disp in (3, 4, 5, 9, 10):
            a.op(0x8140 | disp)
        a.rts()
        a.op(0x814B)  # mov.w r0,@(22,r4)

        a.label("cammy_gate")
        a.mov(7, 0)
        a.op(0x8801)  # cmp/eq #1,r0: only Akuma Mode (1) skips Cammy
        a.branch("bt", "cg_stock")
        a.mov_imm(0x2F, 0)
        a.op(0x002C)  # mov.b @(r0,r2),r0 (Versus byte)
        a.tst(0, 0)
        a.branch("bf", "cg_stock")
        jump(a, 0x06068FE6)
        a.label("cg_stock")
        jump(a, 0x06068FEC)

    a.flush()
    a.label("whom")
    a.data(text("PICK PARTNER ", 16))
    return a.finish(), a.labels


def jump(a: Code, target: int | str) -> None:
    a.const(target, 3)
    a.op(0x432B)  # jmp @r3
    a.nop()


def purge(a: Code) -> None:
    """Empty this CPU's cache, since code has changed. Uses r0, r1."""
    a.const(0xFFFFFE92, 1)
    a.mov_b_load(1, 0)
    a.op(0xCB10)  # or #16,r0
    a.mov_b_store(0, 1)
    for _ in range(4):
        a.nop()


def set_byte(a: Code, address: int, n: int) -> None:
    a.const(address, 1)
    a.mov_b_store(n, 1)


def text(value: str, size: int) -> bytes:
    data = value.encode() + b"\0"
    assert len(data) <= size, value
    return data.ljust(size, b"\0")


def choosing(a: Code) -> None:
    """P1 picks a fighter, then the partner with the game's second cursor (EXP-0143).

    P2 counts as joined from the first pick to the second. P1's own cursor waits
    before the menus of style and speed until then, and P2's never gets to them.
    """
    a.label("roster")
    dramatic(a, "stock_roster")
    a.push_pr()
    a.push(4)
    a.const(PAD + 4, 4)  # pad 1's buttons move both cursors
    a.const(PAD + 16, 5)  # not the long before: with that changed, pad 2 goes dead
    longs(a, 2)
    a.pull(4)
    a.call(ROSTER)
    a.const(G + HUMAN, 1)
    a.mov_b_load(1, 0)
    a.op(0x8803)  # cmp/eq #3,r0: both have picked
    a.branch("bt", "both")
    a.tst(0, 0)
    a.branch("bt", "roster_done")
    a.mov_imm(3, 0)
    a.const("whom", 7)
    a.branch("bra", "joined")
    a.nop()
    a.label("both")
    a.const(P2, 2)
    a.const("pick", 3)
    a.get("b", FIGHTER, 2, 0)
    a.op(0x8032)  # mov.b r0,@(2,r3)
    a.get("w", VARIANT, 2, 0)
    a.op(0x2301)  # mov.w r0,@r3
    a.mov_imm(0, 4)  # not the opponent's
    a.put("w", 4, VARIANT, 2)
    a.mov_imm(1, 0)
    a.const("select_name", 7)
    a.label("joined")
    a.const(G + PLAYING, 1)
    a.mov_b_store(0, 1)
    a.mov_imm(30, 4)  # show r7 where the select screen has the mode's name
    a.mov_imm(0, 5)
    a.const(0x801F, 6)
    a.call(WRITE)
    a.label("roster_done")
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("stock_roster")
    jump(a, ROSTER)

    a.label("picked")
    dramatic(a, "stock_picked")
    a.get("l", 64, 4, 2)
    a.const(P1, 1)
    a.cmp_eq(1, 2)
    a.branch("bt", "fighter_picked")
    # One player again, a frame after the pick: the partner's figure leaves with the
    # screen only if it has seen the pick. The game frees the cursor at this step; one
    # that stayed looped the draw list, and the game froze.
    a.mov_imm(2, 0)
    a.op(0x8044)  # mov.b r0,@(4,r4)
    a.op(0x534F)  # mov.l @(60,r4),r3: partner cursor's rest[7] child (stock 0x060682C0)
    a.tst(3, 3)
    a.branch("bt", "p2_no_child")
    a.mov_b_store(
        0, 3
    )  # mark rest[7] act=2 so 0x0606C178 frees it cleanly via FREE_REST
    a.label("p2_no_child")
    a.mov_imm(1, 0)
    a.const(G + HUMAN, 1)
    a.rts()
    a.mov_b_store(0, 1)
    a.label("fighter_picked")  # P1's cursor blinks until the partner is picked
    a.const(G + PLAYING, 1)
    a.mov_b_load(1, 0)
    a.op(0xC802)  # tst #2,r0
    a.branch("bt", "stock_picked")
    jump(a, BLINK)
    a.label("stock_picked")
    jump(a, PICKED)

    a.label("versus")  # its letters come with a second player
    a.const(VERSUS, 3)
    dramatic(a, "stock_versus")
    a.add_imm(0x30, 3)  # as if there were one player
    a.label("stock_versus")
    a.op(0x432B)  # jmp @r3
    a.nop()


def resident(
    course: bool = False,
    choose: bool = False,
    talk: bool = False,
    gallery: bool = False,
    survival: bool = False,
    partner: int | None = None,
) -> tuple[bytes, dict[str, int]]:
    """The code that stays in memory. Labels are the hooks and the tables."""
    a = Code(CAVE)
    # Mode Select.
    a.label("akuma")
    a.const("akuma_names", 4)
    a.push_pr()
    a.call("name")
    a.pop_pr()
    jump(a, AKUMA_ACTION)
    a.label("drama")  # as Akuma Mode's, but for the flag; pad 1 always leads
    if survival:
        a.const(SURV_STATE + 11, 1)
        a.mov_b_load(1, 0)
        a.const("drama_names", 4)
        a.push_pr()
        a.push(0)
        a.call("name")
        a.pull(6)
        a.add_imm(DRAMATIC, 6)  # 2 = Team Up, 3 = Go Solo
        jump(a, SURV_SLOTS["drama_action"])
    else:
        a.const("drama_names", 4)
        a.push_pr()
        a.call("name")
        a.mov_imm(0, 4)
        a.mov_imm(1, 5)
        a.mov_imm(DRAMATIC, 6)
        for address in (0x06053922, 0x0605393C, G + 1, G + 47, G + 48, G + 51):
            set_byte(a, address, 4)
        set_byte(a, G + HUMANS, 5)
        set_byte(a, G + FLAG, 6)
        a.const(0x060539D8, 1)
        a.mov_imm(-1, 0)
        a.op(0x2101)  # mov.w r0,@r1
        a.mov(5, 4)
        jump(a, AKUMA_START)
    a.label("name")
    if survival:
        a.const(SURV_STATE, 1)
        a.mov_imm(0, 0)
        for off in (0, 4, 8):
            a.op(0x1100 | (off >> 2))
    a.const("names", 5)
    a.mov_imm(7, 6)
    a.label("letters")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "letters")
    a.add_imm(4, 5)
    a.rts()
    a.nop()
    a.label("print")  # with 4 MiB, the row reads as any other
    if survival:
        a.const(SURV_STATE + 8, 1)
        a.mov_imm(0, 0)
        a.mov_l_store(0, 1)
    a.const(CARTRIDGE, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | FOUR_MIB)
    a.branch("bf", "printing")
    if survival:
        a.const(SURV_MAGIC_AT, 1)
        a.mov_l_load(1, 0)
        a.const(SURV_MAGIC, 2)
        a.cmp_eq(2, 0)
        a.branch("bt", "surv_loaded")
        a.push_pr()
        a.push(4)
        a.const("surv_file", 4)
        a.const(SURV_CODE, 5)
        a.call(LOADER)
        purge(a)
        a.pull(4)
        a.pop_pr()
        a.label("surv_loaded")
    a.const("open", 1)
    a.const("row", 2)
    for i in range(3):
        a.op(0x5010 | i)  # mov.l @(i*4,r1),r0
        a.op(0x1200 | i)  # mov.l r0,@(i*4,r2)
    a.label("printing")
    jump(a, PRINT)
    a.label("move")  # without 4 MiB, the cursor passes over the row
    a.const(CARTRIDGE, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | FOUR_MIB)
    a.branch("bt", "move_4mb" if survival else "stock_move")
    a.op(0x8541)  # mov.w @(2,r4),r0: buttons just pressed
    a.mov(0, 2)
    a.mov_b_load(4, 0)
    for old, button in ((ROW - 1, 0x2000), (ROW + 1, 0x1000)):
        a.const(button, 1)
        a.op(0x8800 | old)
        a.branch("bf", f"not{old}")
        a.tst(1, 2)
        a.branch("bf", "over")
        a.label(f"not{old}")
    a.label("stock_move")
    jump(a, MOVE)
    if survival:
        a.label("move_4mb")
        jump(a, SURV_SLOTS["move"])
        a.label("surv_action")
        a.const(CARTRIDGE, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | FOUR_MIB)
        a.branch("bt", "surv_action_4mb")
        jump(a, SURV_ACTION)
        a.label("surv_action_4mb")
        jump(a, SURV_SLOTS["action"])
        a.label("surv_rank")
        a.const(G + SURVIVAL, 1)
        a.mov_b_load(1, 0)
        a.op(0xC802)  # both enhanced Survival variants
        a.branch("bf", "surv_rank_4mb")
        jump(a, RANK_CHECK)
        a.label("surv_rank_4mb")
        jump(a, SURV_SLOTS["rank"])
    a.label("over")  # start from the row itself, then clear the old one
    a.push_pr()
    a.push(4, 0)
    a.mov_imm(ROW, 1)
    a.mov_b_store(1, 4)
    a.call(MOVE)
    a.pull(4, 5)
    a.pop_pr()
    a.mov_b_load(5, 5)
    a.mov_imm(0, 6)
    jump(a, PAINT)
    # Loading a fight.
    a.label("opponent")  # instead of the talk before an Akuma Mode or last fight
    dramatic(a, "stock_opponent")
    if course:  # the opponent the Arcade course has set, on their own stage
        a.mov_imm(0, 2)
        set_byte(a, G + ONE_FIGHT, 2)
        a.mov_imm(7, 0)
        a.const(G + LAST, 1)
        a.op(0x2101)  # mov.w r0,@r1
        a.const(G + CONTINUES, 1)
        a.mov_b_load(1, 0)
        set_byte(a, G + MAY_CONTINUE, 0)
        if talk:
            a.mov_imm(1, 2)
        set_byte(a, G + DEMO, 2)
        if talk:
            a.add_imm(SCENE - DEMO, 1)
            a.mov_b_store(2, 1)  # any last fight's; "talk" replaces its text
        if survival:
            a.const(G + FLAG, 1)
            a.mov_b_load(1, 0)
            a.op(0x8800 | GO_SOLO)
            a.branch("bf", "opp_not_solo")
            a.push_pr()
            a.push(4)
            a.call(SURV_SLOTS["solo_pair"])
            a.pull(4)
            a.pop_pr()
            a.label("opp_not_solo")
        a.const(P2 + FIGHTER, 1)
        a.mov_b_load(1, 0)
        a.extu_b(0, 0)
        a.const(STAGES, 1)
        a.op(0x021C)  # mov.b @(r0,r1),r2
        a.const(G + STAGE, 1)
        a.op(0x2121)  # mov.w r2,@r1
        a.const(P1, 5)
        jump(a, LAST_STAGE)
    else:
        a.mov_imm(BISON, 2)
        set_byte(a, P2 + FIGHTER, 2)
        a.mov_imm(BISON_STAGE, 2)
        a.const(G + STAGE, 1)
        a.op(0x2121)  # mov.w r2,@r1
        a.mov_imm(0, 2)
        set_byte(a, G + DEMO, 2)
        a.rts()
        a.nop()
    a.label("stock_opponent")  # EXP-0066's guard needs the caller's r3
    a.const(0x0600BCBC, 0)
    a.op(0x402B)  # jmp @r0
    a.nop()
    if course:
        a.label("join")  # pad 2 plays the partner, so it is no challenger
        dramatic(a, "stock_join")
        a.const(P1, 1)
        a.cmp_eq(1, 5)
        a.branch("bt", "stock_join")
        a.rts()
        a.nop()
        a.label("stock_join")
        jump(a, JOIN)
    if survival:
        a.label("art")
        a.const(G + SURVIVAL, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | SURV_DRAMATIC)
        a.branch("bf", "stock_art")
        jump(a, SURV_SLOTS["art"])
        a.label("stock_art")
        jump(a, LOAD_ART)
    a.label("fighters")
    if survival:
        a.const(G + SURVIVAL, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | SURV_DRAMATIC)
        a.branch("bt", "surv_team")
        a.op(0x8800 | SURV_SOLO)
        a.branch("bf", "fighters_not_surv")
        a.push_pr()
        a.call(SURV_PAIR)
        a.const(SOLO_FILE_AT, 4)
        a.branch("bra", "load_file_ok")
        a.nop()
        a.label("surv_team")
        # If either partner fell in a prior fight, run solo in stock Survival.
        a.const(SURV_STATE + 1, 1)
        a.mov_b_load(1, 0)
        a.op(0x8411)  # mov.b @(1,r1),r0
        a.mov(0, 2)
        a.mov_b_load(1, 0)
        a.or_(2, 0)
        a.tst(0, 0)
        a.branch("bf", "stock_fighters")
        a.branch("bra", "load_drama_fighters")
        a.nop()
        a.label("fighters_not_surv")
    dramatic(a, "stock_fighters")
    a.label("load_drama_fighters")
    a.push_pr()
    a.const("file", 4)
    if survival:
        a.const(G + FLAG, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | GO_SOLO)
        a.branch("bf", "load_file_ok")
        a.const(SOLO_FILE_AT, 4)
        a.label("load_file_ok")
    a.const(base.P2_CODE, 5)
    a.call(LOADER)
    purge(a)
    a.call(base.P2_CODE)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("stock_fighters")
    jump(a, LOAD_FIGHTERS)
    a.label("stage")
    if survival:
        a.const(G + SURVIVAL, 1)
        a.mov_b_load(1, 0)
        a.op(0xC802)  # both enhanced Survival variants
        a.branch("bt", "stage_not_surv")
        jump(a, SURV_SLOTS["stage"])
        a.label("stage_not_surv")
    dramatic(a, "stock_stage")
    a.label("install_drama_stage")
    a.push_pr()
    a.push(4)
    a.call(SLOTS["install"])
    a.pull(4)
    a.pop_pr()
    a.label("stock_stage")
    jump(a, LOAD_STAGE)
    # After "all clear": fade out, then end the game, without Akuma's scene.
    a.label("clear")
    a.push_pr()
    a.call(FADE)
    a.pop_pr()
    dramatic(a, "ending")
    a.const(CLEAR_KIND, 1)
    a.mov_b_load(1, 0)
    a.op(0x8801)  # cmp/eq #1,r0
    a.op(0x0029)  # movt r0
    a.add_imm(5, 0)  # the last step: 6 of one kind, 5 of the others
    a.const(CLEAR_STEP, 1)
    a.op(0x2101)  # mov.w r0,@r1
    a.label("ending")
    a.rts()
    a.nop()

    a.align4()
    if choose:
        a.label("pick")
        a.data(bytes(4))
    if survival:
        a.label("surv_file")
        a.data(text(SURV_FILE, 8))
    line = 16 if gallery else 19
    a.label("row")
    a.data(struct.pack(">4H", 4, line, 11, 1))
    a.long("refusal")
    a.label("open")
    a.data(struct.pack(">4H", 7, line, 10, 1))
    a.long("title")
    a.label("rows")  # the loop draws two at a time, so there are ten
    for i in (1 if gallery else 0, 1, 2, 3, 4, 5):
        a.long(TITLE_RECORDS + 12 * i)
    a.long("row")
    if gallery:  # its record replaces the heading's (EXP-0112)
        a.long(TITLE_RECORDS)
    a.long(TITLE_RECORDS + 12 * 6)
    a.long(TITLE_RECORDS + 12 * 7)
    if not gallery:
        a.long(TITLE_RECORDS)
    a.label("starts")
    a.data(struct.pack(">3I", 0x0602756A, 0x06027630, 0x06027682))
    if survival:
        a.long("surv_action")
    else:
        a.long(SURV_ACTION)
    a.long("akuma")
    a.long("drama")
    if gallery:
        a.long(ACTIONS)  # its code replaces the stock table
    a.data(struct.pack(">2I", 0x06027724, 0x06027734))
    a.label("refusal")
    a.data(text("DRAMATIC NEEDS 4MB@", 20))  # @ ends or pads, as in the stock rows
    a.label("title")
    a.data(text("DRAMATIC BATTLE@", 20))
    a.label("file")
    a.data(text(PAYLOAD, 8))
    a.label("akuma_names")
    a.data(text("  AKUMA MODE ", 16) + text("AKUMA MODE", 12))
    a.label("drama_names")
    a.data(text("DRAMATIC MODE", 16) + text(" DRAMATIC ", 12))
    a.label("names")
    a.label("select_name")
    a.data(text("  AKUMA MODE ", 16))
    a.label("fight_name")
    a.data(text("AKUMA MODE", 12))
    code = a.finish()
    assert CAVE + len(code) <= (SURV_STATE if survival else CAVE_END), hex(
        CAVE + len(code)
    )
    return code, a.labels


def patch_program(
    program: bytes, code: bytes, at: dict[str, int], gallery: bool = False
) -> bytes:
    data = bytearray(program)

    def put(address: int, old: bytes, new: bytes) -> None:
        start = address - PROGRAM_BASE
        if len(old) != len(new) or data[start : start + len(old)] != old:
            raise ValueError(f"unexpected bytes at {address:#010x}")
        data[start : start + len(new)] = new

    put(CAVE, bytes(len(code)), code)
    put(LINE_COUNTER, *COUNT_LINES)
    for address, old, new in (
        (0x060275F8, ACTIONS, "starts"),
        (0x06027EB4, TITLES, "rows"),
        (0x06028060, TITLES, "rows"),
        (0x06027EB8, PRINT, "print"),
        (0x0604CD8C, MOVE, "move"),
        (0x0602EED8, 0x060430DC, "fight_name"),
        (0x0601EABC, 0x0600BCBC, "opponent"),
        (0x0601EAD0, LOAD_FIGHTERS, "fighters"),
        (0x0601EAD8, LOAD_STAGE, "stage"),
        (0x0604EB90, FADE, "clear"),
        (0x0604EBA8, FADE, "clear"),
        (0x0604EBC4, FADE, "clear"),
        (0x0604EBDC, FADE, "clear"),
    ):
        put(address, struct.pack(">I", old), struct.pack(">I", at[new]))
    if "art" in at:
        put(ART_LITERAL, struct.pack(">I", LOAD_ART), struct.pack(">I", at["art"]))
    if "surv_rank" in at:
        put(
            RANK_TABLE,
            struct.pack(">I", RANK_CHECK),
            struct.pack(">I", at["surv_rank"]),
        )
    if "join" in at:
        put(0x06049920, struct.pack(">I", JOIN), struct.pack(">I", at["join"]))
    put(0x06027E0A, b"\x7c\x1c", b"\x7c\x20")  # add #28,r12: two more rows drawn
    put(0x06027F2E, b"\xe5\x07", b"\xe5\x08")  # mov #7,r5: the last row
    # Eight rows need the screen from line 1 to 26: stock lines, then new ones.
    lines = ((2, 1), (6, 4), (9, 7), (12, 10), (15, 13), (18, 16), (21, 22), (24, 25))
    if gallery:  # nine rows, without the heading
        lines = (
            (2, 1),
            (6, 1),
            (9, 4),
            (12, 7),
            (15, 10),
            (18, 13),
            (21, 22),
            (24, 25),
        )
    for i, (old, new) in enumerate(lines):
        address = TITLE_RECORDS + 12 * i + 2
        put(address, struct.pack(">H", old), struct.pack(">H", new))
    if gallery:
        menu = import_module("research.experiments.EXP-0111.gallery")
        for address, old, new in menu.menu_edits():
            put(address, old, new)
    return bytes(data)


def nameplate_guard(address: int) -> bytes:
    """Keep P2's select nameplate frozen on the partner once picked in Dramatic Battle.

    When P1 finishes the style/speed menus, 0x060231C6 writes Match 1's opponent into
    P2+0xA2. Stock 0x060695FA (at 0x06069698) sees the mismatch and redraws P2's
    nameplate. Once G+PLAYING == 1 (partner already locked in), skip straight to the
    closing-wipe timer check from 0x06069722.
    """
    a = Code(address)
    dramatic(a, "stock")
    a.op(0x8445)  # mov.b @(5,r4),r0
    a.tst(0, 0)
    a.branch("bt", "stock")
    a.get("l", 64, 4, 2)
    a.const(P2, 1)
    a.cmp_eq(1, 2)
    a.branch("bf", "stock")
    a.const(G + PLAYING, 1)
    a.mov_b_load(1, 0)
    a.op(0xC802)  # tst #2,r0: 3 while picking, then 1, and 0 from the closing wipe
    a.branch("bf", "stock")
    a.const(WIPE_STATE, 1)
    a.op(0x851A)  # mov.w @(20,r1),r0
    a.const(0x00B0, 2)
    a.op(0x3027)  # cmp/gt r2,r0
    a.branch("bf", "done")
    a.op(0x8444)  # mov.b @(4,r4),r0
    a.add_imm(1, 0)
    a.op(0x8044)  # mov.b r0,@(4,r4)
    a.label("done")
    a.rts()
    a.nop()
    a.label("stock")
    jump(a, NAMEPLATE)
    a.flush()
    return a.finish()


def patch_select(data: bytes, at: dict[str, int], survival: bool = False) -> bytes:
    out = bytearray(data)
    name = at["select_name"]
    choose: list[tuple[int, bytes, bytes]] = []
    if "pick" in at:
        out += bytes(-len(out) % 4)
        hooks_at = SELECT_BASE + len(out)
        hooks, labels = select_hooks(hooks_at, at["pick"], name, survival)
        if hooks_at + len(hooks) > SELECT_END:
            raise ValueError("SELECT.Z has no more room")
        out += hooks
        for address, stock, label in (
            (ROSTER_AT, ROSTER, "roster"),
            (PICKED_AT, PICKED, "picked"),
            (VERSUS_AT, VERSUS, "versus"),
            (NAMEPLATE_AT, NAMEPLATE, "nameplate"),
        ):
            choose.append((address, base.pack([stock]), base.pack([labels[label]])))
        if survival:
            for lit in (0x060664FC, 0x0606686C):
                choose.append(
                    (lit, base.pack([0x06067C60]), base.pack([labels["spawner"]]))
                )
            # Only Classic Survival (G+0x33 == 1) may free P2's cursor, nameplate,
            # and portrait objects; tst r1,r1 / bt -> shlr r1 / bf keeps them for 2.
            for addr, disp in (
                (0x06067F4C, 0x5E),
                (0x06069634, 0x16),
                (0x06069B38, 0x01),
            ):
                choose.append(
                    (
                        addr,
                        bytes((0x21, 0x18, 0x89, disp)),
                        bytes((0x41, 0x01, 0x8B, disp)),
                    )
                )
    if survival and "pick" in at:
        flag_edits = (
            (
                0x06068FDA,
                bytes.fromhex("27788B06E02F002C20088B02"),
                bytes.fromhex("D001402B0009")
                + base.pack([labels["cammy_gate"]])
                + bytes.fromhex("0009"),
            ),
            (0x06066A6C, bytes.fromhex("60302008"), bytes.fromhex("63302338")),
            (
                0x06066A74,
                bytes.fromhex("854270018142605381438144"),
                bytes.fromhex("D001402B00090009") + base.pack([labels["wipe_step"]]),
            ),
        )
    else:
        flag_edits = (
            # Akuma Mode's roster leaves out Cammy; only flag 1 may choose it now:
            # tst r7,r7 / bf becomes shlr r7 / bt.
            (0x06068FDA, bytes.fromhex("27788B06"), bytes.fromhex("47018906")),
            # Akuma Mode goes one step on, to a picture of him. Go on by the flag's
            # value instead, so Dramatic Battle goes straight to the closing wipe.
            (0x06066A6C, bytes.fromhex("60302008"), bytes.fromhex("63302338")),
            (0x06066A74, bytes.fromhex("85427001"), bytes.fromhex("8542303C")),
            # The wipe counts 0604F374 down from there, so the step number goes in
            # it too; the six clears after it move along by one instruction.
            (0x06066A7A, bytes.fromhex("60538143"), bytes.fromhex("81486053")),
            (0x06066A7E, bytes.fromhex("81448145"), bytes.fromhex("81438144")),
            (0x06066A82, bytes.fromhex("8149814A"), bytes.fromhex("81458149")),
            (0x06066A86, bytes.fromhex("A016814B"), bytes.fromhex("A016814A")),
            (0x06066AB6, bytes.fromhex("000B0009"), bytes.fromhex("000B814B")),
        )
    for address, old, new in (
        *choose,
        (0x060663BC, struct.pack(">I", 0x0606C2F4), struct.pack(">I", name)),
        *flag_edits,
    ):
        at = address - SELECT_BASE
        if out[at : at + len(old)] != old:
            raise ValueError(f"unexpected bytes at {address:#010x}")
        out[at : at + len(new)] = new
    return bytes(out)


def small(update: int, think: bool = False) -> tuple[bytes, dict[str, int]]:
    """Work RAM code in place of EXP-0089's timing hooks.

    A partner without CPU scripts copies pad 1, or with ``think`` plays for themself."""
    a = Code(base.STUB)
    a.label("leave")  # each main loop: take the hooks out once the fight is over
    a.const(MAJOR, 1)
    a.mov_l_load(1, 0)
    a.const(1 << 16 | 2, 2)
    a.cmp_eq(2, 0)
    a.branch("bf", "over")
    a.op(0x8512)  # mov.w @(4,r1),r0: 2 is the fight, 3 the win quote, 4 the map
    a.mov_imm(2, 2)
    a.op(0x3027)  # cmp/gt r2,r0
    a.branch("bt", "over")
    a.push_pr()  # colours first: a copy after the blank is seen as a line of dots
    a.call(base.AFTER_A[1])
    a.pop_pr()
    jump(a, drawing.FINISH)
    a.label("over")
    a.push_pr()
    a.push(4, 5, 6, 7)
    a.call(SLOTS["uninstall"])
    a.pull(7, 6, 5, 4)
    a.pop_pr()
    jump(a, base.AFTER_A[1])
    a.label("active")  # no third fighter until P1's first round setup
    a.const(THIRD, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "third")
    jump(a, base.UPDATE)
    a.label("third")
    jump(a, base.STUB + 0x200)
    # Who plays the partner: pad 2 once used, before that the CPU, or for a
    # fighter without CPU scripts what partner_ai.py says.
    a.label("who")
    a.const(contact.PAD2, 1)
    a.op(0x6211)  # mov.w @r1,r2
    a.const(JOINED, 4)
    a.mov_b_load(4, 0)
    a.tst(2, 2)
    a.branch("bt", "idle")
    a.mov_imm(1, 0)
    a.mov_b_store(0, 4)
    a.label("idle")
    a.mov_imm(1, 6)
    a.mov_imm(0, 5)
    a.tst(0, 0)
    a.branch("bf", "known")
    a.const(THIRD + FIGHTER, 1)
    a.mov_b_load(1, 0)
    a.op(0x8813)  # cmp/eq #0x13,r0
    a.branch("bt", "copy")
    a.mov_imm(NO_SCRIPTS, 1)
    a.op(0x3013)  # cmp/ge r1,r0
    a.branch("bt", "copy")
    a.branch("bra", "known")
    a.mov_imm(1, 5)
    a.label("copy")
    if think:
        a.push_pr()
        a.call(PARTNER_SLOTS["think"])
        a.pop_pr()
        a.mov_imm(1, 6)
        a.mov_imm(0, 5)
    else:
        a.const(PAD1, 1)
        a.op(0x6211)
        a.mov_imm(0, 6)
    a.label("known")
    a.const(RAW, 1)
    a.op(0x2121)  # mov.w r2,@r1
    set_byte(a, THIRD + rules.CPU, 5)
    set_byte(a, THIRD + 2, 6)  # the pad whose buttons the game reads for them
    jump(a, update)
    code = a.finish()
    assert len(code) <= 0x200, len(code)
    return code, a.labels


def area(partner: int | None = None) -> tuple[bytes, dict[int, int], int]:
    """Work RAM from base.FREE[0] on, the hooks into it by address, and the routine
    that updates the third."""
    ram = bytearray(base.FREE[1] - base.FREE[0])

    def put(at: int, blob: bytes, end: int) -> None:
        start = at - base.FREE[0]
        assert at + len(blob) <= end and not any(ram[start : start + len(blob)])
        ram[start : start + len(blob)] = blob

    put(contact.DUMMY, b"\1", contact.DUMMY + 1)
    put(drawing.CACHE, drawing.cache(), drawing.JOBS)
    late = drawing.draw_late()
    if partner is not None:
        for old, new in (
            (base.TABLE + POSES, base.OTHER + POSES),
            (base.TABLE + INDEX, base.OTHER + INDEX),
            (P1_ART, ART),
            (0x0600F650, PARTNER_SLOTS["body_open"]),
            (0x0600F696, PARTNER_SLOTS["body_close"]),
        ):
            assert late.count(base.pack([old])) == 1
            late = late.replace(base.pack([old]), base.pack([new]))
        assert late.count(FIGHTERS_GROUP) == 1
        late = late.replace(FIGHTERS_GROUP, PARTNER_GROUP)
        put(ART, base.pack([CELLS]), ART + 4)
    put(drawing.STUB, late, drawing.FINISH)
    put(drawing.FINISH, drawing.finish(RETURN, late=True), drawing.PENDING)
    hits = contact.even(contact.hits(True, None if partner is None else PARTNERS_HIT))
    put(contact.HITS, hits, contact.HITS_END)
    push = contact.HITS + len(hits)
    if partner is None:
        put(push, contact.pushing(push), contact.HITS_END)
    else:
        push = PARTNER_SLOTS["push"]

    raw, contact.PAD2 = contact.PAD2, RAW
    try:
        labels: dict[str, int] = small(0, partner is not None)[1]
        code, entry = contact.frame(
            True, labels["active"], AREA, SLOTS["restart"], partner is not None
        )
    finally:
        contact.PAD2 = raw
    put(contact.FRAME, code, contact.LEND)
    put(contact.LEND, contact.lending(), contact.END)
    life = None if partner is None else PARTNER_SLOTS["life"]
    code, rule = rules.rules(1, entry["update"], contact.HITS, life)
    put(rules.RULES, code, base.STUB)
    code, labels = small(rule["update"], partner is not None)
    put(base.STUB, code, base.STUB + 0x200)
    stub = base.stubs(True)[0][0x200:]
    calls = {base.ONE: entry["one"]}
    if partner is not None:
        calls = {base.ONE: PARTNER_SLOTS["one"], base.UPDATE: PARTNER_SLOTS["both"]}
    for old, new in ((P1, contact.INPUT - 0x126), *calls.items()):
        assert stub.count(base.pack([old])) == 1
        stub = stub.replace(base.pack([old]), base.pack([new]))
    put(base.STUB + 0x200, stub, contact.FRAME)

    hooks = {
        base.AFTER_A[0]: labels["leave"],
        base.UPDATE_LITERAL: labels["who"],
        contact.HITS_LITERAL: rule["hits"],
        contact.PUSH_LITERAL: push,
        rules.METER_LITERAL: rule["meter"],
        contact.LEND_LITERAL: contact.LEND,
        drawing.HOOK: drawing.STUB if partner is None else PARTNER_SLOTS["name"],
    }
    hooks |= {at: entry["special"] for at in contact.SPECIALS}
    hooks |= {at: rule[f"camera{i}"] for i, (at, _, _) in enumerate(rules.CAMERA)}
    return bytes(ram), hooks, entry["one"]


STOCK = {
    base.AFTER_A[0]: base.AFTER_A[1],
    base.UPDATE_LITERAL: base.UPDATE,
    contact.HITS_LITERAL: contact.ALL_HITS,
    contact.PUSH_LITERAL: contact.PUSH,
    rules.METER_LITERAL: rules.METER_NEXT,
    contact.LEND_LITERAL: contact.LEND_LONG,
    drawing.HOOK: drawing.NEXT,
    **{at: contact.SPECIAL for at in contact.SPECIALS},
    **{at: stock for at, stock, _ in rules.CAMERA},
}


def longs(a: Code, count: int) -> None:
    """Copy ``count`` longs from r4 to r5. Uses r0, r6."""
    label = f"copy{a.pc:x}"
    a.const(count, 6)
    a.label(label)
    a.mov_l_load(4, 0, post=True)
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", label)
    a.add_imm(4, 5)


def who(a: Code, partner: int, n: int) -> None:
    """rN = the partner's number. ``partner`` is that, or where to find it."""
    if partner < 0x100:
        a.mov_imm(partner, n)
    else:
        a.const(partner, n)
        a.mov_b_load(n, n)


def prepare_partner(a: Code, partner: int) -> None:
    """As ``prepare``, with another fighter's code and artwork for the third."""
    a.push_pr()
    a.push(8)
    for names, target in ((NAMES_P2, base.P2_CODE), (NAMES_P1, base.P1_CODE)):
        a.const(names, 4)
        a.call("partner_file")
        a.const(target, 5)
        a.call(LOADER)
    purge(a)
    a.const(base.P2_CODE, 4)
    a.const(base.CART, 5)
    longs(a, AREA // 4)
    relocate(a)
    a.const(NAMES_CELLS, 4)
    a.call("partner_file")
    a.const(CELLS, 5)
    a.call(LOADER)
    who(a, partner, 4)
    a.add_imm(1, 4)
    a.op(0x4408)  # shll2 r4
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
            a.op(0x8813)  # cmp/eq #0x13,r0, as in ``prepare``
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
    a.label("partner_file")  # r4 = the partner's file name in the list r4
    who(a, partner, 0)
    a.op(0x8813)  # cmp/eq #0x13,r0, as in ``prepare``
    a.branch("bf", "partner_own")
    a.mov_imm(0x11, 0)
    a.label("partner_own")
    a.op(0x4008)  # shll2 r0
    a.rts()
    a.op(0x044E)  # mov.l @(r0,r4),r4


def setup_partner(a: Code, partner: int, linn: bool) -> None:
    """The game's own round setup for the third, whose fighter is not P1's.

    It moves the slot, calls the fighter's code and fills the function table."""
    a.op(0x5194)  # mov.l @(16,r9),r1
    a.const(SETUP_X << 16, 2)
    a.add(2, 1)
    a.op(0x1914)  # mov.l r1,@(16,r9)
    who(a, partner, 1)
    a.put("b", 1, FIGHTER, 9)
    a.mov_imm(0, 1)  # or P1 would get classic Cammy's colours too
    a.put("b", 1, CLASSIC, 9)
    a.mov_imm(0, 0)
    a.op(0x1901)  # mov.l r0,@(4,r9): its state
    a.const(SETUP_CODE, 1)
    a.const(base.CART, 2)
    a.mov_l_store(2, 1)
    a.const(SETUP, 3)
    a.jsr(3)
    a.mov(9, 4)
    if partner >= 0x100:
        a.const(partner - 1, 1)
        a.mov_b_load(1, 1)
        a.put("b", 1, CLASSIC, 9)
        if linn:
            a.mov(1, 0)
            a.op(0x8800 | LINN)
            a.branch("bt", "has_supers")
        a.tst(1, 1)
        a.branch("bt", "has_supers")
        a.mov_imm(2, 1)
        a.put("b", 1, SUPERS, 9)
        a.label("has_supers")
    a.const(SETUP_CODE, 1)
    a.const(base.P1_CODE, 2)
    a.mov_l_store(2, 1)
    a.mov_imm(1, 0)
    a.op(0x8092)  # mov.b r0,@(2,r9): still on pad 2
    for source, target in ((base.TABLE, base.OTHER), (base.OWN, base.TABLE)):
        a.const(source, 4)
        a.const(target, 5)
        longs(a, base.TABLE_LONGS)


def shade(a: Code) -> None:
    """Draw the shade in r4. The game's own routine only draws a pose still in P1's
    tile cache; the third's cache is too small to keep old poses, so its shades take
    the pose it is drawn in."""
    a.label("shade")
    a.op(0x514F)  # mov.l @(OWNER,r4),r1
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.branch("bt", "shade_third")
    jump(a, 0x060114AC)
    a.label("shade_third")
    a.push_pr()
    a.push(14)
    a.mov(4, 14)
    a.const("drawn", 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "shade_done")
    a.op(0x1E06)  # mov.l r0,@(24,r14)
    a.push(8, 13)
    a.op(0x8502)  # mov.w @(4,r0),r0
    a.const(base.OTHER + POSES, 1)
    a.mov_l_load(1, 13)
    a.add(0, 13)
    a.mov(13, 6)
    a.const(drawing.CACHE, 4)
    a.const(0x060137EA, 3)
    a.jsr(3)
    a.mov_imm(31, 5)
    a.op(0x4011)  # cmp/pz r0: its place in the cache
    a.branch("bf", "shade_gone")
    a.mov(0, 8)
    a.put("b", 8, 0x77, 14)
    a.mov_imm(0, 1)
    a.put("b", 1, 0x76, 14)
    a.const(0x0606355C, 2)
    a.op(0x2211)  # mov.w r1,@r2: no tiles yet
    a.const(drawing.CACHE + 34, 1)  # the pose is not in use for longer than it was
    a.add(1, 8)
    a.mov_b_load(8, 0)
    a.push(0)
    a.const(drawing.CACHE, 4)
    a.mov(14, 5)
    a.op(0x66D5)  # mov.w @r13+,r6
    a.op(0x666D)  # extu.w r6,r6
    a.call(0x060135C0)
    a.pull(0)
    a.mov_b_store(0, 8)
    a.mov(13, 4)
    a.const(0x0605E074, 5)
    a.const(drawing.VRAM >> 3, 6)
    a.const(0x0601193C, 3)
    a.jsr(3)
    a.mov(14, 7)
    a.label("shade_gone")
    a.pull(13, 8)
    a.label("shade_done")
    a.pull(14)
    a.pop_pr()
    a.rts()
    a.nop()


def objects(a: Code) -> None:
    """Give the third's objects its table and artwork, not P1's."""
    # The game runs its objects through lists of routines, with the kind * 4 in r0.
    # These lists hold one routine in every place, which looks up the stock one.
    for name, (_, table) in KINDS.items():
        if name not in PARTNER_LISTS:  # in place of a copy: r1 to, r0 bytes
            a.label(name)
            a.const(name + "_one", 2)
            a.op(0x4009)  # shlr2 r0
            a.label(name + "_more")
            a.mov_l_store(2, 1)
            a.dt(0)
            a.branch("bf/s", name + "_more")
            a.add_imm(4, 1)
            a.rts()
            a.nop()
        a.label(name + "_one")
        a.const(table, 3)
        a.op(0x033E)  # mov.l @(r0,r3),r3
        a.op(0x514F)  # mov.l @(OWNER,r4),r1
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
        a.op(0x432B)  # jmp @r3
        a.nop()
        a.label(name + "_third")
        a.push_pr()
        a.push(3, 4)
        a.const(base.OTHER, 4)
        a.const(base.TABLE, 5)
        longs(a, base.TABLE_LONGS)
        a.pull(4, 3)
        a.const("places", 0)
        a.const(HISTORY, 1)
        a.jsr(3)
        a.mov_l_store(0, 1)
        a.const(P1_HISTORY, 0)
        a.const(HISTORY, 1)
        a.mov_l_store(0, 1)
        a.const(base.OWN, 4)
        a.const(base.TABLE, 5)
        longs(a, base.TABLE_LONGS)
        a.pop_pr()
        a.rts()
        a.nop()
    a.label("theirs")  # the artwork of the third, then of P1; uses r0, r1, r2
    for name, table, art in (("theirs", base.OTHER, ART), ("p1s", None, P1_ART_COPY)):
        if table is None:
            a.label(name)
            table = base.OWN
        for field in (POSES, INDEX):
            a.const(table + field, 1)
            a.mov_l_load(1, 0)
            a.const(base.TABLE + field, 2)
            a.mov_l_store(0, 2)
        a.const(art, 1)
        a.mov_l_load(1, 0)
        a.const(P1_ART, 2)
        a.rts()
        a.mov_l_store(0, 2)
    a.label("open")  # before an object in r14 is drawn; r4 is an argument
    a.push_pr()
    a.op(0x51EF)  # mov.l @(OWNER,r14),r1
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.branch("bf", "not_theirs")
    a.call("theirs")
    a.call("note_commands")
    a.label("not_theirs")
    a.pop_pr()
    jump(a, 0x0600F650)
    a.label("body_open")  # around the partner's own pose: P1's rows until it is drawn
    a.push_pr()
    a.call("note_commands")
    a.pop_pr()
    jump(a, 0x0600F650)
    a.label("body_close")
    a.push_pr()
    a.call("recolour")
    a.pop_pr()
    jump(a, 0x0600F696)
    a.label("close")
    a.push_pr()
    a.op(0x51EF)
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.branch("bf", "not_changed")
    a.call("recolour")
    a.call("p1s")
    a.label("not_changed")
    a.pop_pr()
    jump(a, 0x0600F696)
    shade(a)
    a.label("object")  # the same for the kind drawn through a table; r4 is it
    a.op(0x514F)
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.branch("bt", "object_third")
    jump(a, 0x060115A8)
    a.label("object_third")
    a.push_pr()
    a.call("theirs")
    a.call("note_commands")
    a.call(0x060115A8)
    a.call("recolour")
    a.call("p1s")
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()


def opponent_colours(a: Code, partner: int) -> None:
    """An opponent who looks just like the partner gets colours of the same fighter's
    that neither P1 nor the partner has. The partner is already painted."""
    a.const(P2 + FIGHTER, 1)
    a.mov_b_load(1, 1)
    who(a, partner, 0)
    a.cmp_eq(0, 1)
    a.branch("bf", "painted")
    a.const(contact.ROW, 4)
    a.const(P2_ROW, 5)
    a.call("same_row")
    a.branch("bf", "painted")
    a.push(8)
    who(a, partner, 0)
    a.mov(0, 2)
    a.shll8(0)
    a.shll(0)
    for _ in range(2):
        a.op(0x4208)  # shll2 r2
    a.shll(2)
    a.op(0x3028)  # sub r2,r0
    a.const(COLOURS, 4)
    a.add(0, 4)
    a.mov_imm(0, 8)
    a.label("next_set")
    for row in (contact.P1_ROW, contact.ROW):
        a.const(row, 5)
        a.call("same_row")
        a.branch("bt", "taken")
    a.const(P2_ROW, 5)
    longs(a, COLOUR_SET // 4)
    a.const(P2 + COLOUR, 1)
    a.mov_b_store(8, 1)  # for their portraits
    a.const(P2_ROW, 4)
    a.const(P2_USUAL, 5)
    for _ in range(3):
        a.call(COPY_ROW)
    a.branch("bra", "opponent_painted")
    a.nop()
    a.label("taken")
    a.const(COLOUR_SET, 1)
    a.add(1, 4)
    a.add_imm(1, 8)
    a.mov_imm(COLOUR_SETS, 1)
    a.cmp_eq(1, 8)
    a.branch("bf", "next_set")
    a.label("opponent_painted")
    a.pull(8)


def recolour(a: Code) -> None:
    """Give what an object of the partner's drew the partner's colours, not P1's."""
    a.label("note_commands")
    a.const(NEXT_COMMAND, 1)
    a.op(0x6111)  # mov.w @r1,r1
    a.const("first_command", 2)
    a.rts()
    a.mov_w_store(1, 2)

    a.label("recolour")
    a.push(4, 5, 6, 7, 8, 9)
    a.const("first_command", 1)
    a.op(0x6111)
    a.op(0x611D)  # extu.w r1,r1
    a.const(NEXT_COMMAND, 9)
    a.op(0x6991)  # mov.w @r9,r9
    a.op(0x699D)  # extu.w r9,r9
    a.op(0x3918)  # sub r1,r9: how many
    a.op(0x4108)  # shll2 r1
    a.op(0x4108)
    a.shll(1)
    a.const(COMMANDS + 6, 8)  # their colours
    a.add(1, 8)
    a.label("next_command")
    a.op(0x4915)  # cmp/pl r9
    a.branch("bf", "all_recoloured")
    a.op(0x6081)  # mov.w @r8,r0
    a.op(0x4009)  # shlr2 r0
    a.op(0x4009)
    a.op(0xC97F)  # and #0x7f,r0
    a.add_imm(-P1_BANK, 0)
    a.mov_imm(FIGHTER_ROWS, 1)
    a.cmp_hs(1, 0)
    a.branch("bt", "recoloured")
    a.mov_imm(PARTNER_BANK, 7)
    a.tst(0, 0)
    a.branch("bt", "new_row")
    a.const(drawing.PALETTE + 32 * (P1_BANK + 1) + 4, 1)
    a.mov_l_load(1, 1)
    a.const(int.from_bytes(SALUTED[4:8], "big"), 4)
    a.cmp_eq(4, 1)
    a.branch("bt", "recoloured")
    a.mov(0, 5)
    # Two of the rows can be in use at once: one that is this already, else one that
    # this frame has not used.
    a.const("frame", 1)
    a.mov_b_load(1, 6)
    for i in range(len(EFFECT_BANKS)):
        a.const(f"effect{i}", 4)
        a.mov_b_load(4, 0)
        a.cmp_eq(0, 5)
        a.branch("bt", "has_row")
    for i in range(len(EFFECT_BANKS)):
        a.const(f"effect{i}", 4)
        a.op(0x8441)  # mov.b @(1,r4),r0
        a.cmp_eq(0, 6)
        a.branch("bf", "take_row")
    a.branch("bra", "recoloured")
    a.nop()
    a.label("take_row")
    a.mov_b_store(5, 4)
    a.push(4, 5, 6)
    a.mov(5, 0)
    a.op(0x5541)  # mov.l @(4,r4),r5: where the row is
    a.const("partner_set", 4)
    a.mov_l_load(4, 4)
    a.op(0x4008)  # shll2 r0 twice and shll: 32 bytes a row
    a.op(0x4008)
    a.shll(0)
    a.add(0, 4)
    longs(a, 8)
    a.const(0x06053C06, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)  # colours have changed
    a.pull(6, 5, 4)
    a.label("has_row")
    a.mov(6, 0)
    a.op(0x8041)  # mov.b r0,@(1,r4)
    a.op(0x8442)  # mov.b @(2,r4),r0
    a.mov(0, 7)
    a.label("new_row")
    a.op(0x6081)  # mov.w @r8,r0
    a.const(0xF80F, 1)
    a.op(0x2109)  # and r0,r1
    a.op(0x4708)  # shll2 r7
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
    a.label("p1_fell_first")
    a.data(bytes(2))
    a.data(bytes(2))
    a.label("partner_set")  # the five rows of the colours the partner has
    a.long(COLOURS)
    for i, bank in enumerate(EFFECT_BANKS):
        # Which of the five it holds, when it was used last, its number and place.
        a.label(f"effect{i}")
        a.data(bytes((0, 0xFF, bank, 0)))
        a.long(drawing.PALETTE + bank * 32)


def lines(a: Code) -> None:
    """The game copies the background's line scroll table in every vertical blank, but
    its other scroll values only if the frame is done. In a late frame the two do not
    match and the background tears (EXP-0117). So the table waits for the frame too."""
    a.label("lines")
    a.const(FRAME_STATE, 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.op(0x8800 | FRAME_SHOWN)  # cmp/eq #N,r0
    a.branch("bf", "lines_wait")
    jump(a, 0x06023D42)
    a.label("lines_wait")
    a.rts()
    a.nop()


def credit(a: Code) -> None:
    """Before the meter changes by r5 for the slot r14. The game gives a hit to a side,
    so the partner's went to P1's slot. And who has no supers does not fill the meter
    that both share (EXP-0119)."""
    a.label("credit")
    a.const(P1, 1)
    a.cmp_eq(1, 14)
    a.branch("bf", "credited")
    a.const(PARTNERS_HIT, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "credited")
    a.const(THIRD, 14)
    a.label("credited")
    a.const(P2, 1)
    a.cmp_eq(1, 14)
    a.branch("bt", "may_fill")
    a.get("b", FIGHTER, 14, 1)
    a.const(NO_SUPERS, 0)
    a.op(0x011C)  # mov.b @(r0,r1),r1
    a.get("b", CLASSIC, 14, 0)  # classic Cammy (1) only; Linn (2) has supers
    a.op(0xC901)  # and #1,r0
    a.or_(0, 1)
    a.tst(1, 1)
    a.branch("bt", "may_fill")
    a.mov_imm(0, 5)
    a.label("may_fill")
    jump(a, 0x0600BBA0)


def beret(a: Code, linn: bool) -> None:
    """Draw classic Cammy's beret red as the partner too. r8 is the part's cell, r12
    the next drawing command; only r0 to r2 are free."""
    a.label("beret")
    a.const(BERET_CELLS, 0)
    a.op(0x3802)  # cmp/hs r0,r8
    a.branch("bt", "beret_part")
    a.rts()
    a.nop()
    a.label("beret_part")
    a.const(drawing.VRAM >> 3, 1)
    a.op(0x50F4)  # mov.l @(16,r15),r0: the fighter's sprite memory
    a.cmp_eq(1, 0)
    a.branch("bt", "partners_beret")
    a.const(BERET, 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    a.label("partners_beret")
    a.const(THIRD + CLASSIC, 1)
    a.mov_b_load(1, 0)
    if linn:
        a.op(0x8800 | LINN)
        a.branch("bt", "beret_done")
    a.tst(0, 0)
    a.branch("bt", "beret_done")
    a.mov(12, 2)
    a.add_imm(6 - 32, 2)  # the part's colour
    a.op(0x6021)  # mov.w @r2,r0
    a.const(0xF800, 1)
    a.op(0x2019)  # and r1,r0
    a.const(BERET_BANK, 1)
    a.or_(1, 0)
    a.op(0x2201)  # mov.w r0,@r2
    a.label("beret_done")
    a.rts()
    a.nop()


def suit(a: Code) -> None:
    """Skip Cammy's P1/P2 six-colour paint for the partner (r14 == THIRD).

    EXP-0086's ``SUIT_CAVE`` jumps into P1's fighter code at ``0x060BD678``, which
    P1 overwrites whenever its file exceeds ``0x1AA78`` bytes (Linn, Rose, Zangief,
    Gen, Evil Ryu, Shin Akuma). Partner Cammy is coloured by ``paint``. Keeps r1,
    r2, r5, and r14.
    """
    a.label("suit")
    a.const(THIRD, 0)
    a.cmp_eq(0, 14)
    a.branch("bf", "stock_suit")
    a.rts()
    a.nop()
    a.label("stock_suit")
    a.const(SUIT_CAVE, 0)
    a.op(0x402B)  # jmp @r0
    a.nop()


def think(a: Code) -> None:
    """r2 = what the partner's own AI holds on its pad this frame (partner_ai.py)."""
    a.flush()
    a.label("think")
    a.push_pr()
    a.push(8, 9, 10, 11, 12)
    a.const(THIRD, 8)
    a.const(P2, 9)
    a.const("mind", 10)
    a.op(0x51A1)  # mov.l @(4,r10),r1: the last random number
    a.mov(1, 2)
    a.op(0x4208)  # shll2 r2
    a.add(2, 1)
    a.const(0x3C6EF35F, 2)
    a.add(2, 1)
    a.op(0x1A11)  # mov.l r1,@(4,r10)

    a.op(0x8588)  # mov.w @(16,r8),r0: where the partner is
    a.mov(0, 11)
    a.op(0x8598)  # mov.w @(16,r9),r0
    a.mov_imm(ai.BACK, 12)
    a.mov(0, 1)
    a.op(0x31B8)  # sub r11,r1
    a.op(0x4111)  # cmp/pz r1
    a.branch("bf", "to_the_left")
    a.shll(12)
    a.mov(1, 11)
    a.branch("bra", "far_apart")
    a.nop()
    a.label("to_the_left")
    a.op(0x3B08)  # sub r0,r11
    a.label("far_apart")  # r11 pixels, r12 the pad's direction towards the opponent

    for slot in (8, 9):  # nothing to do once either is out
        a.get("w", LIFE, slot, 1)
        a.op(0x4111)  # cmp/pz r1
        a.branch("bt", f"alive{slot}")
        a.branch("bra", "stop")
        a.nop()
        a.label(f"alive{slot}")

    # The opponent strikes: guard, three times out of four.
    a.get("b", STRIKES, 9, 1)
    a.op(0x84AA)  # mov.b @(10,r10),r0
    a.mov(0, 2)
    a.mov(1, 0)
    a.op(0x80AA)  # mov.b r0,@(10,r10)
    a.tst(1, 1)
    a.branch("bt", "go_on")
    a.tst(2, 2)
    a.branch("bf", "go_on")
    a.get("b", STRIKES, 8, 1)
    a.tst(1, 1)
    a.branch("bf", "go_on")
    a.call("random")
    a.op(0xC803)  # tst #3,r0
    a.branch("bt", "go_on")
    a.mov_imm(ai.MIDDLE, 1)
    a.op(0x3B17)  # cmp/gt r1,r11
    a.branch("bf", "guard")
    a.op(0x8496)  # mov.b @(6,r9),r0
    a.op(0x8800 | SPECIAL_MOVE)  # cmp/eq #7,r0: from afar only a special matters
    a.branch("bf", "go_on")
    a.label("guard")
    a.call("airborne")
    a.mov_imm(ai.NAMES.index("guard high"), 1)
    a.branch("bt", "start")
    a.mov_imm(ai.NAMES.index("guard low"), 1)
    a.branch("bra", "start")
    a.nop()

    a.label("go_on")
    a.mov_l_load(10, 4)
    a.tst(4, 4)
    a.branch("bf", "step")
    a.mov_imm(ai.CLOSE, 1)
    a.mov_imm(0, 5)
    a.op(0x3B17)  # cmp/gt r1,r11
    a.branch("bf", "band")
    a.add_imm(16, 5)
    a.mov_imm(ai.MIDDLE, 1)
    a.op(0x3B17)
    a.branch("bf", "band")
    a.add_imm(16, 5)
    a.branch("bra", "choose")
    a.nop()
    a.label("band")
    a.call("airborne")
    a.mov_imm(ai.OWN + ai.JUMP, 0)
    a.branch("bt", "ai_chosen")
    a.label("choose")
    a.call("random")
    a.mov(0, 6)
    a.mov(5, 0)
    a.op(0x8820)  # cmp/eq #32,r0: from afar
    a.branch("bt", "no_urge")
    # Three times in eight, a super if there is one to spend. Evil Ryu's nearly all come
    # off, so he tries one time in eight (EXP-0142).
    a.mov_imm(0x30, 1)
    a.get("b", FIGHTER, 8, 0)
    a.op(0x8800 | ai.EVIL_RYU)  # cmp/eq #N,r0
    a.branch("bf", "eager")
    a.mov_imm(0x10, 1)
    a.label("eager")
    a.mov(6, 0)
    a.op(0xC970)  # and #0x70,r0
    a.cmp_hs(1, 0)
    a.branch("bt", "no_urge")
    a.get("w", rules.METER, 8, 2)
    a.mov_imm(LEVEL, 3)
    a.op(0x3233)  # cmp/ge r3,r2
    a.branch("bf", "no_urge")
    a.get("b", SUPERS, 8, 2)
    a.tst(2, 2)
    a.mov_imm(ai.OWN + ai.SUPER, 0)
    a.branch("bt", "ai_chosen")
    a.label("no_urge")
    a.mov(6, 0)
    a.op(0xC90F)  # and #15,r0
    a.add(5, 0)
    a.const("choices", 1)
    a.op(0x001C)  # mov.b @(r0,r1),r0
    a.label("ai_chosen")
    a.mov(0, 1)
    a.op(0xC800 | ai.OWN)  # tst #OWN,r0
    a.branch("bt", "start")
    a.op(0x8800 | ai.OWN + ai.SUPER)  # cmp/eq #N,r0
    a.branch("bf", "ai_special")
    a.get("w", rules.METER, 8, 2)
    a.mov_imm(LEVEL, 3)
    a.op(0x3233)  # cmp/ge r3,r2
    a.branch("bf", "no_super")
    a.get("b", SUPERS, 8, 2)
    a.tst(2, 2)
    a.branch("bt", "ai_special")
    a.label("no_super")
    a.mov_imm(ai.OWN + ai.MID, 1)
    a.label("ai_special")
    a.get("b", FIGHTER, 8, 2)
    a.add_imm(-ai.FIRST, 2)
    a.shll(2)
    a.op(0x4208)  # shll2 r2
    a.mov(1, 0)
    a.op(0xC907)  # and #7,r0
    a.add(2, 0)
    a.const("specials", 1)
    a.op(0x011C)  # mov.b @(r0,r1),r1

    a.label("start")  # script r1
    a.shll(1)
    a.mov(1, 0)
    a.const("ai_starts", 1)
    a.op(0x041D)  # mov.w @(r0,r1),r4
    a.const("scripts", 1)
    a.add(1, 4)
    a.mov_imm(0, 0)
    a.op(0x80A8)  # mov.b r0,@(8,r10)
    a.label("step")  # r4 the next step
    a.op(0x84A8)  # mov.b @(8,r10),r0: frames left of this one
    a.tst(0, 0)
    a.branch("bf", "held")
    a.mov_b_load(4, 0, post=True)
    a.op(0x80A9)  # mov.b r0,@(9,r10)
    a.mov_b_load(4, 0, post=True)
    a.tst(0, 0)
    a.branch("bt", "stop")
    a.label("held")
    a.add_imm(-1, 0)
    a.op(0x80A8)
    a.mov_l_store(4, 10)

    a.op(0x84A9)  # mov.b @(9,r10),r0: the command
    a.mov(0, 1)
    a.op(0xC900 | ai.DOWN | ai.UP)  # and #N,r0
    a.mov(0, 2)
    a.mov(1, 0)
    a.op(0xC800 | ai.FORWARD)
    a.branch("bt", "not_forward")
    a.or_(12, 2)
    a.label("not_forward")
    a.op(0xC800 | ai.BACK)
    a.branch("bt", "not_back")
    a.mov_imm(3 << 5, 3)
    a.shll(3)  # both directions
    a.op(0x23CA)  # xor r12,r3
    a.or_(3, 2)
    a.label("not_back")
    a.shll8(2)
    for button, bit in ai.BUTTONS.items():
        a.op(0xC800 | button)
        a.branch("bt", f"not_{button}")
        a.const(bit, 3)
        a.or_(3, 2)
        a.label(f"not_{button}")
    a.label("thought")
    a.pull(12, 11, 10, 9, 8)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("stop")
    a.mov_imm(0, 2)
    a.mov_l_store(2, 10)
    a.branch("bra", "thought")
    a.nop()

    a.label("random")  # r0
    a.op(0x50A1)  # mov.l @(4,r10),r0
    a.rts()
    a.op(0x4029)  # shlr16 r0
    a.label("airborne")  # T = the opponent is. The ground is at + 0x70, up is less
    a.get("w", GROUND, 9, 1)
    a.add_imm(-16, 1)
    a.op(0x859A)  # mov.w @(20,r9),r0
    a.rts()
    a.op(0x3107)  # cmp/gt r0,r1
    a.flush()
    a.label("mind")  # the script's next step, the random number, then a byte each:
    a.long(0)  # frames left, the command, whether the opponent was striking
    a.long(1)
    a.long(0)
    steps, starts = ai.scripts()
    a.label("ai_starts")
    a.data(struct.pack(f">{len(starts)}H", *starts))
    for name, table in (
        ("scripts", steps),
        ("choices", ai.choices()),
        ("specials", ai.specials()),
    ):
        a.label(name)
        a.data(table)


def show_meter(a: Code, partner: int) -> None:
    """Show the shared super meter if P1 has no supers and the partner has."""
    for fighter, classic, mixed in (
        (P1 + FIGHTER, P1 + CLASSIC, "bt"),
        (partner, partner - 1, "bf"),
    ):
        a.const(fighter, 1)
        a.mov_b_load(1, 0)
        a.const(NO_SUPERS, 1)
        a.op(0x001C)  # mov.b @(r0,r1),r0
        a.mov(0, 2)
        a.const(classic, 1)
        a.mov_b_load(1, 0)
        a.op(0xC901)  # and #1,r0: classic Cammy (1) only, not Linn (2)
        a.or_(2, 0)
        a.tst(0, 0)
        a.branch(mixed, "meter_as_it_was")
    for at, (_, new) in SHOW_METER.items():
        a.const(at, 1)
        a.const(new, 0)
        a.mov_l_store(0, 1)
    a.label("meter_as_it_was")


def supers(a: Code, one: int) -> None:
    """The start of a super combo, for three. ``one`` updates the third."""
    a.label("both")  # in place of P1's and the opponent's update
    a.const("held_up", 1)
    a.mov_imm(0, 0)
    a.mov_b_store(0, 1)
    a.const("frame", 1)
    a.mov_b_load(1, 0)
    a.add_imm(1, 0)
    a.mov_b_store(0, 1)
    a.const("lent", 7)
    a.const(P1 + FLASH, 4)
    a.mov_imm(0, 2)
    a.mov_b_load(7, 0)
    a.tst(0, 0)
    a.branch("bt", "not_lent")
    a.mov_b_store(2, 4)
    a.mov_b_store(2, 7)
    a.label("not_lent")
    a.const(THIRD + FLASH, 5)
    a.const(P1 + 4, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "under_way")
    a.mov_b_store(2, 5)  # a round's setup must run
    a.label("under_way")
    a.mov_b_load(4, 1)
    a.const(P2 + FLASH, 6)
    a.mov_b_load(6, 0)
    a.or_(0, 1)
    a.mov_b_load(5, 2)
    a.tst(2, 2)
    a.branch("bt", "not_partners")
    a.mov_imm(0, 0)
    a.op(0x8071)  # mov.b r0,@(1,r7)
    a.tst(1, 1)
    a.branch("bf", "both_move")
    a.rts()
    a.nop()
    a.label("not_partners")
    a.mov(1, 0)
    a.op(0x8071)  # the third waits for another's super
    a.label("both_move")
    jump(a, base.UPDATE)

    a.label("one")  # in place of the third's; r4 is it
    a.push_pr()
    a.push(4)
    a.call("stream")
    a.pull(4)
    a.pop_pr()
    a.const("lent", 7)
    a.op(0x8471)  # mov.b @(1,r7),r0
    a.tst(0, 0)
    a.branch("bf", "one_waits")
    # The game takes buttons from pad 2 itself, so what the partner's AI holds has to
    # be there. The real pad comes back after.
    a.push_pr()
    a.push(8, 9)
    a.const(contact.PAD2, 8)
    a.op(0x6981)  # mov.w @r8,r9
    a.const(RAW, 1)
    a.op(0x6211)  # mov.w @r1,r2
    a.op(0x2821)  # mov.w r2,@r8
    # The game readies only its own two fighters for the CPU. The partner gets what the
    # opponent has, but the difficulty only while they think and move.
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
    a.call(one)
    a.const(THIRD, 4)
    a.mov_imm(HUMANS_ABILITY, 1)
    a.put("b", 1, ABILITY, 4)
    a.op(0x2891)  # mov.w r9,@r8
    a.pull(9, 8)
    a.const("held_up", 1)  # held as the frame began, though perhaps let go since
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "one_holds")
    a.call("holds")
    a.branch("bf", "one_free")
    a.label("one_holds")
    a.const(P2, 4)
    a.call(base.ONE)
    a.label("one_free")
    a.pop_pr()
    a.label("one_waits")  # P1's slot shows the third's flash to the rest of the game
    a.const(THIRD + FLASH, 1)
    a.mov_b_load(1, 2)
    a.tst(2, 2)
    a.branch("bt", "one_done")
    a.const(P1 + FLASH, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "one_done")
    a.mov_b_store(2, 1)
    a.const("lent", 1)
    a.mov_b_store(2, 1)
    a.label("one_done")
    a.rts()
    a.nop()

    a.label("held_p2")  # the update while P2 is held, or P1 has begun a throw
    a.push_pr()
    a.const(P1, 4)
    a.call(base.ONE)
    a.call("holds")
    a.branch("bf", "held_by_p1")
    a.const("held_up", 1)
    a.mov_imm(1, 0)
    a.pop_pr()
    a.rts()
    a.mov_b_store(0, 1)
    a.label("held_by_p1")
    a.const(P2, 4)
    a.pop_pr()
    jump(a, base.ONE)

    a.label("holds")  # T = the partner holds P2
    a.const(P2 + THROW, 1)
    a.mov_b_load(1, 0)
    a.op(0x88FF)  # cmp/eq #-1,r0
    a.branch("bf", "holds_not")
    a.const(P2 + contact.LINK, 1)
    a.mov_l_load(1, 1)
    a.const(THIRD, 2)
    a.cmp_eq(1, 2)
    a.label("holds_not")
    a.rts()
    a.nop()

    a.label("history")  # keep the third's place beside the other two's
    a.push_pr()
    a.call(0x06022B3C)
    a.const(NEWEST, 1)
    a.op(0x6511)  # mov.w @r1,r5
    a.op(0x4508)  # shll2 r5
    a.add(5, 5)
    a.const("places", 1)
    a.add(1, 5)
    a.const(THIRD, 4)
    a.call(KEEP_PLACE)
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()
    a.label("held_up")  # P2 waits for the third, who holds P2
    a.long(0)
    a.label("lent")  # P1's flash is the third's; the third waits
    a.data(bytes(4))
    a.label("drawn")  # the pose the third is drawn in this frame
    a.long(0)
    a.label("places")
    a.data(bytes(32 * 8))


def turns(a: Code) -> None:
    """Whose turn it is to move after a throw or a round, for three."""
    a.label("posed")  # r4 lies still, or has posed
    a.get("b", SIDE_OF, 4, 1)
    a.add_imm(1, 1)  # side 0 is bit 0, side 1 bit 1
    a.mov(1, 0)
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf", "posed_mark")
    a.get("w", LIFE, 4, 2)
    a.op(0x4211)  # cmp/pz r2
    a.branch("bt", "posed_mark")
    for slot in (P1, THIRD):  # out, while the other still stands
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
    a.const(P2 + THROW, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "no_more")
    a.const(THIRD + THROW, 1)
    a.mov_b_load(1, 0)
    a.op(0x88FF)  # cmp/eq #-1,r0
    a.branch("bt", "no_more")
    a.add_imm(4, 15)
    a.pop_pr()
    jump(a, UPDATE_AGAIN)
    a.label("no_more")
    a.op(0x472B)  # jmp @r7
    a.nop()
    a.flush()


def map_place(a: Code) -> None:
    """r5 = where the third bank's entry goes. Two of a kind share one bank, and the
    driver stops at the end of a shorter map (DRA-040). Uses r0."""
    a.const(SOUND_MAP - 16, 5)
    a.mov_b_load(5, 0)
    for end in (-1, VOICE_BANK):  # the map's end, or this entry from before
        a.op(0x8800 | end & 0xFF)
        a.branch("bt", "map_place")
    a.add_imm(16, 5)
    a.label("map_place")


def voices(a: Code, partner: int, linn: bool) -> None:
    """The partner's voice, from their own sound file."""
    a.label("voice_b")
    a.const(SAY["voice_b"], 7)
    a.branch("bra", "voice")
    a.nop()
    a.label("voice_a")
    a.const(SAY["voice_a"], 7)
    a.label("voice")  # r4 is the slot, r5 its side, r6 the sound
    a.mov(6, 0)  # the losing cry is asked of P1, but it is whoever fell last
    a.op(0x8800 | LOSING_CRY)  # cmp/eq #N,r0
    a.branch("bf", "whose_voice")
    a.const(P1, 0)
    a.cmp_eq(0, 4)
    a.branch("bf", "whose_voice")
    a.const("p1_fell_first", 0)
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
    a.op(0x3018)  # sub r1,r0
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
    a.mov_imm(1, 0)  # the partner is silent until "Fight"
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
    a.label("say")  # what the jump replaced
    a.push(14)
    a.push_pr()
    a.add_imm(-8, 15)
    a.op(0x2F52)  # mov.l r5,@r15
    a.op(0x1F61)  # mov.l r6,@(4,r15)
    a.op(0x472B)  # jmp @r7
    a.tst(4, 4)

    a.label("speak")  # r6 = a sound for the partner's voice r0
    a.push_pr()
    a.const(VOICES, 8)
    who(a, partner, 1)
    a.add_imm(1, 1)
    a.op(0x4108)  # shll2 r1
    a.const(SOUND_SIZES, 2)
    a.add(2, 1)
    a.mov_l_load(1, 1)
    if linn:
        a.const(THIRD + CLASSIC, 2)
        a.mov_b_load(2, 2)
        a.mov_imm(LINN, 3)
        a.cmp_eq(2, 3)
        a.branch("bf", "own_sizes")
        a.const(LINN_SIZES, 1)
        a.label("own_sizes")
    a.mov_l_load(1, 9, post=True)
    a.mov_l_load(1, 10)
    a.const(0x7FF, 11)  # the rows start the next sector of the file
    a.add(9, 11)
    a.add(10, 11)
    a.const(0xFFFFF800, 1)
    a.op(0x2B19)  # and r1,r11
    a.add(8, 11)
    a.op(0x4008)  # shll2 r0
    a.add(0, 0)
    a.add(0, 11)
    a.add(8, 9)  # the songs
    a.op(0x84B1)  # mov.b @(1,r11),r0
    a.op(0x88FF)  # cmp/eq #-1,r0
    a.branch("bt", "no_voice")
    a.const("hushed", 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "has_voice")
    a.label("no_voice")
    a.const(OWN_ROW + 6, 6)  # a stock row that is silent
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
    a.op(0x4601)  # shlr r6
    a.call("words")
    a.const("sound_map", 4)
    map_place(a)
    a.mov_imm(10, 6)
    a.call("words")
    a.mov_imm(1, 0)
    a.mov_l_store(0, 12)
    a.const(CLIPS, 0)
    a.op(0x1C01)  # mov.l r0,@(4,r12)
    a.label("bank_there")
    # Two of the fighter's sounds can overlap, on the two channels of P1's side. While
    # P1 may use those, the partner has two others. A knockout's sound then holds the
    # first of them for seconds, but P1's own are free once P1 is out.
    a.op(0x85B0)  # mov.w @r11,r0: the channel
    a.const(P1 + LIFE, 1)
    a.op(0x6111)  # mov.w @r1,r1
    a.op(0x4111)  # cmp/pz r1
    a.branch("bf", "channel_known")
    a.tst(0, 0)
    a.mov_imm(PARTNER_CHANNELS[0], 0)
    a.branch("bt", "channel_known")
    a.mov_imm(PARTNER_CHANNELS[1], 0)
    a.label("channel_known")
    a.const("channel", 1)
    a.mov_l_load(1, 2)
    a.cmp_eq(0, 2)
    a.branch("bt", "last_is_cut")
    a.mov_l_store(0, 1)
    a.op(0x1121)  # mov.l r2,@(4,r1): the last one's
    a.mov_imm((ROUND_CALLS_END - CLIPS) // CHUNK + 1, 10)
    a.label("last_whole")  # the last sound goes on, so it needs the rest of its clips
    a.call("stream")
    a.dt(10)
    a.branch("bf", "last_whole")
    a.label("last_is_cut")
    a.mov_imm(0, 0)
    a.op(0x1C03)  # no clips yet: their number, what is left of each, their keys
    a.op(0x1C06)
    a.op(0x1C0A)
    a.mov_imm(-1, 0)
    a.op(0x1C07)
    a.op(0x1C0B)
    a.op(0x84B3)  # mov.b @(3,r11),r0: the song
    a.extu_b(0, 0)
    a.op(0x4008)
    a.add(9, 0)
    a.op(0x8502)  # mov.w @(4,r0),r0: the low half of where it is
    a.op(0x600D)  # extu.w r0,r0
    a.mov(0, 13)
    a.add(9, 13)
    a.op(0x85D2)  # mov.w @(4,r13),r0: to its events
    a.op(0x600D)
    a.add(0, 13)
    a.const(SOUND_RAM + SONGS, 14)
    a.add(13, 14)
    a.op(0x3E98)  # sub r9,r14
    a.mov_imm(0, 10)

    a.label("event")
    a.mov_b_load(13, 0)
    a.op(0xC880)  # tst #0x80,r0
    a.branch("bt", "note")
    a.op(0x8883)  # cmp/eq #0x83,r0
    a.branch("bt", "song_read")
    a.op(0xC9F0)  # and #0xF0,r0
    a.op(0x4001)  # shlr r0, for compares with a signed byte
    a.mov(0, 2)
    a.op(0x8840)
    a.branch("bt/s", "event_done")
    a.mov_imm(1, 1)
    a.op(0x8850)
    a.branch("bt/s", "event_done")
    a.mov_imm(4, 1)
    a.op(0x84D1)  # mov.b @(1,r13),r0
    a.mov(0, 3)
    a.mov(2, 0)
    a.op(0x8858)
    a.branch("bf", "not_control")
    a.mov(3, 0)
    a.op(0x8820)
    a.branch("bf", "event_done")
    a.mov_imm(VOICE_BANK, 0)
    a.op(0x80E2)  # mov.b r0,@(2,r14)
    a.branch("bra", "event_done")
    a.nop()
    a.label("not_control")
    a.op(0x8860)
    a.branch("bf/s", "event_done")
    a.mov_imm(3, 1)
    a.mov(3, 10)  # the tone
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

    # Clips too long to leave the last sound's alone go on its channel, to cut it off,
    # unless that was in the fight and P1 is out: see the knockout's sound above.
    # shortcut: a sound before the last is not looked at; it would have to be long, and
    # both others said within a second of it.
    a.const("channel", 4)
    a.op(0x50C6)  # mov.l @(24,r12),r0: bytes left of each
    a.op(0x51CA)
    a.add(1, 0)
    a.op(0x5242)  # mov.l @(8,r4),r2: the last sound's
    a.op(0x1402)
    a.const(SHARED_CLIP, 1)
    a.op(0x3017)  # cmp/gt r1,r0
    a.branch("bt", "too_long")
    a.op(0x3217)  # cmp/gt r1,r2
    a.branch("bf", "channel_set")
    a.label("too_long")
    a.op(0x5141)  # mov.l @(4,r4),r1
    a.mov_l_load(4, 2)
    a.mov_imm(PARTNER_CHANNELS[0], 0)
    a.cmp_hs(0, 2)
    a.branch("bt", "cut_last")
    a.cmp_hs(0, 1)
    a.branch("bt", "channel_set")
    a.label("cut_last")
    a.mov_l_store(1, 4)
    a.label("channel_set")
    a.call("stream")
    a.op(0x50C2)  # mov.l @(8,r12),r0: the last row used
    a.add_imm(1, 0)
    a.op(0xC903)  # and #3,r0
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
    a.op(0x1201)  # mov.l r0,@(4,r2)
    a.op(0x8110)  # mov.w r0,@r1
    a.mov_imm(VOICE_BANK, 0)
    a.op(0x8012)  # mov.b r0,@(2,r1)
    a.op(0x84B3)
    a.op(0x8013)
    a.op(0x85B2)  # mov.w @(4,r11),r0: priority and volume
    a.op(0x8112)
    a.mov_imm(0, 0)
    a.op(0x8113)
    a.pop_pr()
    a.rts()
    a.nop()

    a.label("clip")  # find room for the clip of tone r10's key r2
    for key in (7, 11):
        a.op(0x50C0 | key)  # mov.l @(4*key,r12),r0
        a.cmp_eq(2, 0)
        a.branch("bt", "clip_done")
    a.op(0x50C3)  # mov.l @(12,r12),r0
    a.op(0x8802)
    a.branch("bt", "clip_done")
    a.mov(0, 7)
    a.add_imm(1, 0)
    a.op(0x1C03)
    a.op(0x4708)  # shll2 r7
    a.op(0x4708)
    a.add(12, 7)
    a.add_imm(16, 7)
    a.op(0x1723)  # mov.l r2,@(12,r7)
    a.mov(10, 1)
    a.add(1, 1)
    a.add(8, 1)
    a.op(0x8514)  # mov.w @(8,r1),r0
    a.op(0x600D)
    a.mov(8, 3)
    a.add(0, 3)
    a.op(0x8432)  # mov.b @(2,r3),r0: how many layers, less one
    a.mov(0, 4)
    a.add_imm(1, 4)
    a.add_imm(4, 3)
    a.label("layer")
    a.mov_b_load(3, 0)
    a.op(0x3207)  # cmp/gt r0,r2
    a.branch("bt", "low_enough")
    a.cmp_eq(0, 2)
    a.branch("bf", "next_layer")
    a.label("low_enough")
    a.op(0x8431)
    a.op(0x3023)  # cmp/ge r2,r0
    a.branch("bt", "layer_found")
    a.label("next_layer")
    a.dt(4)
    a.branch("bf/s", "layer")
    a.add_imm(32, 3)
    a.label("clip_done")
    a.rts()
    a.nop()
    a.label("layer_found")
    a.op(0x8534)  # mov.w @(8,r3),r0: its last sample
    a.op(0x600D)
    a.add_imm(3, 0)
    a.op(0x4001)  # shlr r0, and back: whole words
    a.add(0, 0)
    a.mov(0, 5)
    a.op(0x1702)  # mov.l r0,@(8,r7)
    a.op(0x51C1)  # mov.l @(4,r12),r1: where the last clip ended
    a.add(1, 0)
    a.const(ROUND_CALLS_END, 4)
    a.op(0x3047)  # cmp/gt r4,r0
    a.branch("bf", "clip_fits")
    a.const(CLIPS, 1)
    a.label("clip_fits")
    a.add(1, 5)
    a.op(0x1C51)
    a.const(SOUND_RAM, 0)
    a.add(1, 0)
    a.op(0x1701)
    a.const(TONES, 0)
    a.op(0x3108)  # sub r0,r1: the clip's place from the bank's start
    a.const(SOUND_RAM + TONES, 6)
    a.add(3, 6)
    a.op(0x3688)  # sub r8,r6: the layer in sound memory
    a.op(0x8531)  # mov.w @(2,r3),r0
    a.mov(0, 4)
    a.op(0xC90F)  # and #15,r0
    a.op(0x4028)  # shll16 r0
    a.mov(0, 5)
    a.op(0x8532)
    a.op(0x600D)
    a.add(5, 0)
    a.add(8, 0)
    a.op(0x1700)
    a.mov_imm(-16, 0)
    a.op(0x2409)  # and r0,r4
    a.mov(1, 0)
    a.op(0x4029)  # shlr16 r0
    a.or_(4, 0)
    a.op(0x8161)
    a.mov(1, 0)
    a.op(0x8162)
    a.rts()
    a.nop()
    a.flush()

    a.label("stream")  # each frame, the next piece of the clips being loaded
    a.push_pr()
    a.push(8, 9)
    a.const("clips", 8)
    a.add_imm(16, 8)
    a.mov_imm(2, 9)
    a.label("stream_clip")
    a.op(0x5082)  # mov.l @(8,r8),r0: bytes left
    a.tst(0, 0)
    a.branch("bt", "stream_next")
    a.const(CHUNK, 6)
    a.op(0x3067)  # cmp/gt r6,r0
    a.branch("bt", "stream_piece")
    a.mov(0, 6)
    a.label("stream_piece")
    a.op(0x3068)  # sub r6,r0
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

    a.label("words")  # copy r6 halfwords from r4 to r5, leaving both after the last
    a.op(0x6045)  # mov.w @r4+,r0
    a.op(0x2501)  # mov.w r0,@r5
    a.dt(6)
    a.branch("bf/s", "words")
    a.add_imm(2, 5)
    a.rts()
    a.nop()

    # The partner may speak between a round's setup and its call, so the calls are kept
    # at the setup, before the bank is first there, and put back only when one is asked.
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
    a.label("hushed")  # from a round's call until "Fight"
    a.long(0)
    a.label("channel")  # the last sound's, the one's before, and its bytes of clips
    for n in (PARTNER_CHANNELS[0], PARTNER_CHANNELS[0], 0):
        a.long(n)
    a.label("clips")  # bank is there; end of the last clip; last row; clips asked for
    a.data(bytes(16 + 2 * 16))  # two clips: from, to, bytes left, key
    a.label("sound_map")
    for kind, at, size in ((0, TONES, SONGS - TONES), (1, SONGS, CLIPS - SONGS)):
        a.long(kind << 28 | VOICE_BANK << 24 | at)
        a.long(1 << 31 | size)
    a.long(0xFF000000)


def own_life(a: Code, partner: int, linn: bool) -> None:
    """Each partner has their own life. One bar shows whoever was hit last, and a
    round is lost when both are out."""
    a.label("life")  # after each update and hit test; r8 is P1, r9 the third
    a.push_pr()
    a.get("w", LIFE, 9, 2)
    a.get("w", LIFE, 8, 1)
    a.mov_imm(0, 0)
    a.op(0x4111)  # cmp/pz r1
    a.branch("bt", "p1_stands")
    a.mov_imm(1, 0)
    a.op(0x4211)  # cmp/pz r2
    a.branch("bf", "both_out")
    a.label("p1_stands")
    a.const("p1_fell_first", 3)
    a.mov_b_store(0, 3)
    a.label("both_out")
    a.op(0x4111)  # cmp/pz r1
    a.branch("bt", "marked")
    a.get("b", WINS, 8, 1)  # the winner's pose marks the win, but P1 is out
    a.tst(1, 1)
    a.branch("bt", "marked")
    a.const(P1 + WINS + 1, 2)
    a.add(1, 2)
    a.mov_b_load(2, 0)
    a.tst(0, 0)
    a.branch("bf", "marked")
    a.const(P2 + FINISH_TYPE, 1)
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
    a.const(TIME_OVER, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "life_done")
    a.const(RESULT, 2)
    a.mov_b_load(2, 3)
    a.mov_imm(2, 0)
    a.or_(0, 3)
    for slot in (8, 9):
        a.get("w", LIFE, slot, 1)
        a.op(0x4111)  # cmp/pz r1
        a.branch("bt", "life_stands")
    a.branch("bra", "life_set")
    a.nop()
    a.label("life_stands")
    a.mov_imm(1, 0)
    a.op(0x2309)  # and r0,r3: not lost
    a.const(P2 + LIFE, 1)
    a.op(0x6111)  # mov.w @r1,r1
    a.op(0x4111)
    a.branch("bf", "life_set")
    a.mov_imm(0, 1)  # the fight goes on, so forget how a partner went down
    for slot in (P1, P2, THIRD):
        a.const(slot + FINISH_TYPE, 4)
        a.mov_b_store(1, 4)
    a.label("life_set")
    a.mov_b_store(3, 2)
    a.label("life_done")
    a.pop_pr()
    a.rts()
    a.nop()

    # A super combo's finish hides the stage until the next round, so it must wait for
    # the knockout that ends this one: P2's, or the second partner's.
    for name in ("finish", "throw_finish"):
        a.label(name)
        a.const(P2 + LIFE, 1)
        a.op(0x6011)  # mov.w @r1,r0
        a.op(0x4011)  # cmp/pz r0
        a.branch("bf", f"{name}_shown")
        for slot in (P1, THIRD):
            a.const(slot + LIFE, 1)
            a.op(0x6011)
            a.op(0x4011)
            a.branch("bt", f"{name}_skipped")
        a.label(f"{name}_shown")
        if name == "finish":  # what the jump replaced
            a.push(14, 13, 12)
            a.push_pr()
            a.const(G, 14)
            a.const(FINISH_ON, 3)
            a.mov_imm(0x54, 0)
            a.op(0x432B)  # jmp @r3
            a.add(0, 0)  # 0xA8
        else:
            jump(a, 0x06028B86)
        a.label(f"{name}_skipped")
        a.rts()
        a.mov_imm(0, 0)

    a.label("judge")  # time over: the partners' life together
    a.push_pr()
    a.push(8, 9)
    a.const(P1 + LIFE, 8)
    a.op(0x6981)  # mov.w @r8,r9
    a.mov_imm(0, 1)
    for i, address in enumerate((P1 + LIFE, THIRD + LIFE)):
        a.const(address, 2)
        a.op(0x6221)  # mov.w @r2,r2
        a.op(0x4211)  # cmp/pz r2
        a.branch("bf", f"judge{i}")
        a.add(2, 1)
        a.label(f"judge{i}")
    a.op(0x2811)  # mov.w r1,@r8
    a.call(0x06020FC8)
    a.op(0x2891)  # mov.w r9,@r8
    a.pull(9, 8)
    a.pop_pr()
    a.rts()
    a.nop()

    a.label("bar")  # in place of the routine that draws both sides' life
    a.push_pr()
    a.push(8, 9, 10, 11)
    a.const(P1, 8)
    a.const(THIRD, 9)
    a.const("shown", 10)
    a.mov_l_load(10, 11)
    a.op(0x52A1)  # mov.l @(4,r10),r2: P1's life last time
    a.op(0x53A2)  # and the third's
    a.get("w", LIFE, 8, 4)
    a.get("w", LIFE, 9, 5)
    a.op(0x1A41)  # mov.l r4,@(4,r10)
    a.op(0x1A52)
    a.op(0x3353)  # cmp/ge r5,r3
    a.branch("bf", "bar_new")  # more life than before: a round begins
    a.op(0x3357)  # cmp/gt r5,r3
    a.branch("bt/s", "bar_chosen")
    a.mov(9, 6)
    a.op(0x3243)  # cmp/ge r4,r2
    a.branch("bf", "bar_new")
    a.op(0x3247)  # cmp/gt r4,r2
    a.branch("bt/s", "bar_chosen")
    a.mov(8, 6)
    a.mov(11, 6)
    a.get("l", LIFE, 11, 1)  # life and the end that follows it
    a.mov_imm(-1, 0)
    a.cmp_eq(0, 1)
    a.branch("bf", "bar_chosen")
    a.mov(8, 6)  # empty: the other's, if there is any left
    a.cmp_eq(8, 11)
    a.branch("bf", "bar_other")
    a.mov(9, 6)
    a.label("bar_other")
    a.get("w", LIFE, 6, 1)
    a.op(0x4111)  # cmp/pz r1
    a.branch("bt", "bar_chosen")
    a.branch("bra", "bar_chosen")
    a.mov(11, 6)
    a.label("bar_new")
    a.mov(8, 6)
    a.label("bar_chosen")
    a.cmp_eq(6, 11)
    a.branch("bt", "bar_same")
    a.mov(6, 11)
    a.op(0x2AB2)  # mov.l r11,@r10
    # The game only draws the cells that change, so fill in the others.
    a.get("w", LIFE + 2, 11, 1)
    a.const(BAR_END - 4 * 18, 2)
    a.const(FULL_CELL, 3)
    a.const(EMPTY_CELL, 4)
    a.mov_imm(17 * 8, 0)
    a.extu_b(0, 0)
    a.label("bar_more")
    a.op(0x3013)  # cmp/ge r1,r0
    a.branch("bt/s", "bar_cell")
    a.mov(4, 5)
    a.mov(3, 5)
    a.label("bar_cell")
    a.op(0x2252)  # mov.l r5,@r2
    a.add_imm(4, 2)
    a.add_imm(-8, 0)
    a.op(0x4011)  # cmp/pz r0
    a.branch("bt", "bar_more")
    a.const(REDRAW, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    a.label("bar_same")
    a.cmp_eq(8, 11)
    a.branch("bt", "bar_p1s")
    a.call("bar_swap")
    a.call(0x060257A6)
    a.call("bar_swap")
    a.branch("bra", "bar_done")
    a.nop()
    a.label("bar_p1s")
    a.call(0x060257A6)
    a.label("bar_done")
    a.pull(11, 10, 9, 8)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("bonus")  # the winner's life as points: the partner's if P1 is out
    a.push_pr()
    a.push(8, 9)
    a.const(P1, 8)
    a.const(THIRD, 9)
    a.get("w", LIFE, 8, 1)
    a.op(0x4111)  # cmp/pz r1
    a.branch("bt", "bonus_p1s")
    a.call("bar_swap")
    a.call(BONUS)
    a.call("bar_swap")
    a.branch("bra", "bonus_done")
    a.nop()
    a.label("bonus_p1s")
    a.call(BONUS)
    a.label("bonus_done")
    a.pull(9, 8)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("bar_swap")
    a.get("l", LIFE, 8, 1)
    a.get("l", LIFE, 9, 2)
    a.put("l", 2, LIFE, 8)
    a.put("l", 1, LIFE, 9)
    a.rts()
    a.nop()
    a.flush()
    a.label("shown")  # whose life the bar shows, and both partners' life then
    a.data(base.pack([P1, 0, 0]))
    a.label("named")
    a.data(base.pack([0]))

    a.label("name")  # the partner's, left of P1's, before the third is drawn
    a.push_pr()
    a.push(4, 5, 6, 7)
    a.const(drawing.SHOWN + 24, 1)
    a.mov_l_load(1, 0)
    a.const("drawn", 1)
    a.mov_l_store(0, 1)
    a.const(HUD_SHOWN, 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.tst(0, 0)
    a.branch("bt", "name_done")
    for hidden in (4, FINISH):
        a.const(G + hidden, 1)
        a.mov_b_load(1, 0)
        a.tst(0, 0)
        a.branch("bf", "name_done")
    a.const(0x0600F650, 3)  # as the stock names: in drawing group 6
    a.jsr(3)
    a.mov_imm(6, 4)
    a.mov_imm(36, 0)
    a.push(0)
    a.mov_imm(48, 0)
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
    jump(a, drawing.STUB)
    a.label("load_name")  # once a fight: the letters are only there as it loads
    a.push_pr()
    a.const("named", 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "name_loaded")
    a.mov_l_store(1, 1)
    if linn:
        a.const(partner - 1, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | LINN)
        a.branch("bf", "stock_name")
        a.call(LINN_NAME)
        a.branch("bra", "name_loaded")
        a.nop()
        a.label("stock_name")
    who(a, partner, 0)
    a.op(0x4008)  # shll2 r0
    a.const(NAME_ROWS, 1)
    a.op(0x011E)  # mov.l @(r0,r1),r1
    a.op(0x4108)  # shll2 r1
    a.shll(1)
    a.const(NAME_IMAGES + 4, 0)
    a.op(0x041E)  # mov.l @(r0,r1),r4
    a.const(NAME_BUFFER, 5)
    a.const(0x05C00000 + NAME_VRAM, 6)
    a.call(UNPACK_NAME)
    a.label("name_loaded")
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()


def relocate(a: Code) -> None:
    """Point the third's code at itself. A fighter's file for side 2 (a copy at
    base.CART) differs from side 1's, at base.P1_CODE, by AREA in each address."""
    a.const(base.P1_CODE, 4)
    a.const(base.CART, 5)
    a.const(AREA // 4, 6)
    a.const(AREA, 7)
    a.const(base.CART - base.P1_CODE, 8)
    a.label("move")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_load(5, 1)
    a.mov(1, 2)
    a.op(0x3208)  # sub r0,r2
    a.cmp_eq(7, 2)
    a.branch("bf", "same")
    a.add(8, 0)
    a.mov_l_store(0, 5)
    a.label("same")
    a.dt(6)
    a.branch("bf/s", "move")
    a.add_imm(4, 5)


def prepare_copy(a: Code) -> None:
    """Load the fighters, and put a copy of P1's code in the cartridge."""
    a.push_pr()
    a.push(8)
    a.const(P1 + FIGHTER, 1)
    a.mov_b_load(1, 0)
    a.extu_b(0, 8)
    a.mov(8, 0)
    a.op(0x8813)  # cmp/eq #0x13,r0: it shares fighter 11's files, as at 0x0600DE22
    a.branch("bf", "itself")
    a.mov_imm(0x11, 8)
    a.label("itself")
    a.mov(8, 0)
    a.op(0x4008)  # shll2 r0
    a.const(NAMES_P2, 4)
    a.op(0x044E)  # mov.l @(r0,r4),r4
    a.const(base.P2_CODE, 5)
    a.call(LOADER)
    a.const(base.P2_CODE, 4)
    a.const(base.CART, 5)
    longs(a, AREA // 4)
    a.const(FORGET, 3)
    a.jsr(3)
    a.mov(8, 4)
    a.const(P2 + FIGHTER, 1)
    a.mov_b_load(1, 4)
    a.extu_b(4, 4)
    a.const(FORGET, 3)
    a.jsr(3)
    a.add_imm(P2_FILES, 4)
    a.call(LOAD_FIGHTERS)
    relocate(a)
    a.pull(8)
    a.pop_pr()
    a.rts()
    a.nop()


def opening_line(a: Code) -> None:
    """The opponent's message.

    A fighter's talk file has the portraits of that fighter, as the human, and of three
    opponents only. So the opponent is the human while the game loads and sets up the
    talk, and P1 is again when it waits for a button.
    """
    for stock in TALK_STEPS:
        a.branch("bra", f"talk-{stock}")
        a.nop()
    a.label(f"talk-{TALK_LOAD}")
    a.push_pr()
    a.mov_imm(2, 0)
    set_byte(a, G + HUMAN, 0)
    a.call(TALK_LOAD)
    a.mov_imm(1, 0)
    set_byte(a, G + HUMAN, 0)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label(f"talk-{TALK_SETUP}")
    a.push_pr()
    a.mov_imm(2, 0)
    set_byte(a, G + HUMAN, 0)
    a.call(TALK_SETUP)
    a.const("speakers", 0)
    a.const(SPEAKERS, 1)
    a.mov_l_store(0, 1)
    a.const(P2 + FIGHTER, 1)
    a.mov_b_load(1, 0)
    a.op(0x4008)  # shll2 r0
    a.const("records", 1)
    a.add(1, 0)
    a.const(RECORDS, 1)
    a.mov_l_store(0, 1)
    # The second speaker's portrait, the last object made, would draw an empty box.
    a.const(FREE_OBJECTS, 1)
    a.mov_b_load(1, 0)
    a.op(0x600C)  # extu.b r0,r0
    a.op(0x4008)  # shll2 r0
    a.const(OBJECT_POOL, 1)
    a.op(0x041E)  # mov.l @(r0,r1),r4
    a.op(0x8541)  # mov.w @(2,r4),r0
    a.const(PORTRAIT << 8 | 1, 1)
    a.op(0x3010)  # cmp/eq r1,r0
    a.branch("bf", "talk_boxes")
    a.call(FREE_OBJECT)
    a.label("talk_boxes")
    a.pop_pr()
    a.rts()
    a.nop()
    a.label(f"talk-{TALK_WAIT}")
    a.mov_imm(1, 0)
    set_byte(a, G + HUMAN, 0)
    jump(a, TALK_WAIT)
    a.flush()
    a.label("speakers")
    a.data(b"\0\xff\0\0")  # the human, then the end
    a.label("records")
    for fighter in range(len(LINES)):
        a.long(f"record{fighter}")
    for fighter in range(len(LINES)):
        lines = LINES[fighter]
        assert len(lines) == 3 and all(len(line) <= 30 for line in lines)
        a.label(f"record{fighter}")
        a.data(bytes([3, 0, 0, 0, 0, 0, 0, 0]))  # the game fills in the rest
        for i in range(3):
            a.long(f"line{fighter}-{i}")
        for i, line in enumerate(lines):
            a.label(f"line{fighter}-{i}")
            a.data(text(line, len(line) + 4 & ~3))


def extra(
    hooks: dict[int, tuple[int, int]],
    colours: bytes,
    partner: int | None = None,
    talk: bool = False,
    one: int = base.ONE,
    linn: bool = False,
    survival: bool = False,
    labels_out: dict[str, int] | None = None,
) -> bytes:
    """The cartridge code. ``hooks`` maps an address to its stock and new long."""
    a = Code(EXTRA)
    far = []  # what a branch from the slots does not reach
    if partner is not None:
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
    for name in SLOTS if partner is None else SLOTS | PARTNER_SLOTS:
        a.branch("bra", name + "_far" if name in far else name)
        a.nop()
    if partner is not None:
        for name, address in PARTNER_LISTS.items():
            assert a.pc == address
            for _ in range(KINDS[name][0]):
                a.long(name + "_one")
    if talk:
        assert a.pc == TALK
        opening_line(a)
    for name in far:
        a.label(name + "_far")
        jump(a, name)
    a.flush()

    # In place of the fighters' loading: also put the partner's code here.
    a.label("prepare")
    if partner is None:
        prepare_copy(a)
    else:
        prepare_partner(a, partner)
        a.flush()
        objects(a)
        own_life(a, partner, linn)
        a.flush()
        supers(a, one)
        turns(a)
        lines(a)
        credit(a)
        beret(a, linn)
        suit(a)
        think(a)
        recolour(a)
        voices(a, partner, linn)
        a.label("push")
        a.data(contact.even(contact.pushing(a.pc, separate=True)))

    for name, field in (("install", 8), ("uninstall", 4)):
        a.label(name)
        if partner is not None and name == "uninstall":
            a.push_pr()
            a.call("calls_back")
            a.call("free_objects")
            a.pop_pr()
        a.const("hooks", 4)
        a.const(len(hooks), 6)
        a.label(name + "_more")
        a.mov_l_load(4, 5)
        a.op(0x5040 | field // 4)  # mov.l @(field,r4),r0
        a.mov_l_store(0, 5)
        a.dt(6)
        a.branch("bf/s", name + "_more")
        a.add_imm(12, 4)
        if partner is not None and partner >= 0x100 and name == "install":
            show_meter(a, partner)
        purge(a)
        a.rts()
        a.nop()
    if partner is not None:
        # One that outlives the mode would be drawn from P1's artwork: Bison, whom a
        # winning Cammy salutes, then hung VDP1 at the win quote (EXP-0137).
        # shortcut: only this pool; the other three hold what an attack throws off,
        # which is over by the win quote.
        a.label("free_objects")
        a.push_pr()
        a.push(8, 9)
        a.const(OBJECTS, 8)
        a.mov_imm(OBJECT_COUNT, 9)
        a.label("free_next")
        a.mov_b_load(8, 0)
        a.tst(0, 0)
        a.branch("bt", "not_to_free")
        a.op(0x518F)  # mov.l @(OWNER,r8),r1
        a.const(THIRD, 2)
        a.cmp_eq(1, 2)
        a.branch("bf", "not_to_free")
        a.mov(8, 4)
        a.call(FREE_OBJECT)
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

    # Each round, once P1 is set up. The caller has THIRD in r9.
    a.label("restart")
    a.push_pr()
    if partner is not None:
        a.call("keep_calls")
    a.const(base.TABLE, 4)
    a.const(base.OWN, 5)
    longs(a, base.TABLE_LONGS)
    a.const(base.TABLE, 4)
    a.const(base.OTHER, 5)
    a.const(base.TABLE_LONGS, 6)
    a.call("mine")
    contact.restart(a, AREA)
    if partner is not None:
        setup_partner(a, partner, linn)
        if survival:
            # Restore partner's carried-over life and Pad 2 join flag on Fight 2+.
            a.const(G + SURVIVAL, 1)
            a.mov_b_load(1, 0)
            a.op(0x8800 | SURV_DRAMATIC)
            a.branch("bf", "surv_no_restore")
            a.const(G + SURV_MATCH, 1)
            a.op(0x6011)  # mov.w @r1,r0
            a.tst(0, 0)
            a.branch("bt", "surv_no_restore")
            a.const(SURV_STATE + 4, 1)
            a.mov_b_load(1, 0)
            a.const(JOINED, 2)
            a.mov_b_store(0, 2)
            a.const(SURV_STATE + 6, 1)
            a.op(0x6311)  # mov.w @r1,r3 (signed 16-bit third_life)
            a.const(THIRD, 2)
            a.put("w", 3, LIFE, 2)
            a.put("w", 3, LIFE + 2, 2)
            a.label("surv_no_restore")
        a.call("load_name")
    a.call("paint")
    a.pop_pr()
    a.rts()
    a.nop()
    if survival:
        # Hooked via RECOVER_LITERAL (0x06020208 -> stock 0x06023128).
        a.label("surv_recover")
        a.push_pr()
        a.call(RECOVER_CALC)
        a.const(G + SURVIVAL, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | SURV_DRAMATIC)
        a.branch("bf", "surv_rec_done")
        a.const(RECOVER_TOTAL, 1)
        a.op(0x6211)  # mov.w @r1,r2
        a.op(0x622D)  # extu.w r2,r2
        a.const(P1 + LIFE, 1)
        a.op(0x6611)  # mov.w @r1,r6 (signed p1_hp)
        a.const(THIRD + LIFE, 1)
        a.op(0x6711)  # mov.w @r1,r7 (signed third_hp)
        a.const(SURV_STATE, 4)
        a.mov_imm(1, 0)
        a.mov_b_store(0, 4)  # active = 1
        a.const(JOINED, 1)
        a.mov_b_load(1, 0)
        a.tst(0, 0)
        a.branch("bt", "surv_no_p2")
        a.mov_imm(1, 0)
        a.op(0x8044)  # pad2_joined = 1
        a.label("surv_no_p2")
        a.op(0x4611)  # cmp/pz r6 (p1 alive?)
        a.branch("bf", "surv_p1_dead")
        a.op(0x4711)  # cmp/pz r7 (third alive?)
        a.branch("bf", "surv_third_dead")
        # Both alive: clear KO flags, recover partner capped at 144.
        a.add(2, 7)
        a.const(144, 0)
        a.op(0x3707)  # cmp/gt r0,r7
        a.branch("bf", "surv_cap_ok")
        a.mov(0, 7)
        a.label("surv_cap_ok")
        a.mov_imm(0, 0)
        a.op(0x8041)  # mov.b r0,@(1,r4) p1_dead = 0
        a.op(0x8042)  # mov.b r0,@(2,r4) third_dead = 0
        a.op(0x8043)  # mov.b r0,@(3,r4) handoff = 0
        a.put("w", 7, 6, 4)
        a.branch("bra", "surv_rec_done")
        a.nop()
        a.label("surv_third_dead")
        # Partner KO'd, P1 alive.
        a.mov_imm(0, 0)
        a.op(0x8041)  # p1_dead = 0
        a.op(0x8043)  # handoff = 0
        a.mov_imm(1, 0)
        a.op(0x8042)  # third_dead = 1
        a.mov_imm(-1, 7)
        a.put("w", 7, 6, 4)
        a.branch("bra", "surv_rec_done")
        a.nop()
        a.label("surv_p1_dead")
        a.op(0x4711)  # cmp/pz r7 (third alive?)
        a.branch("bf", "surv_both_dead")
        # P1 KO'd, partner alive: hand off to P1 next fight, recover from third_hp.
        a.mov_imm(1, 0)
        a.op(0x8041)  # p1_dead = 1
        a.op(0x8043)  # handoff = 1
        a.mov_imm(0, 0)
        a.op(0x8042)  # third_dead = 0
        a.op(0x8444)  # mov.b @(4,r4),r0 (pad2_joined)
        a.op(0x8045)  # mov.b r0,@(5,r4) (pad2_solo)
        a.mov_imm(-1, 2)
        a.put("w", 2, 6, 4)
        a.const(P1, 5)
        a.put("w", 7, LIFE, 5)
        a.put("w", 7, LIFE + 2, 5)
        a.branch("bra", "surv_rec_done")
        a.nop()
        a.label("surv_both_dead")
        a.mov_imm(1, 0)
        a.op(0x8041)  # p1_dead = 1
        a.op(0x8042)  # third_dead = 1
        a.mov_imm(0, 0)
        a.op(0x8043)  # handoff = 0
        a.mov_imm(-1, 2)
        a.put("w", 2, 6, 4)
        a.label("surv_rec_done")
        a.pop_pr()
        a.rts()
        a.nop()
    a.label("mine")  # copy r6 longs from r4 to r5, P1's code becoming the third's
    a.const(base.P1_CODE, 7)
    a.label("mine_more")
    a.mov_l_load(4, 0, post=True)
    a.mov(0, 1)
    a.op(0x3178)  # sub r7,r1
    a.const(AREA, 2)
    a.cmp_hs(2, 1)
    a.branch("bt", "mine_plain")
    a.const(base.CART - base.P1_CODE, 2)
    a.add(2, 0)
    a.label("mine_plain")
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "mine_more")
    a.add_imm(4, 5)
    a.rts()
    a.nop()

    # The partner's colours: the fighter's other set, or for Cammy pink.
    a.label("paint")
    a.push_pr()
    if partner is None:
        a.const(P1 + FIGHTER, 1)
        a.mov_b_load(1, 0)
        a.extu_b(0, 0)
    else:
        who(a, partner, 0)
    a.mov(0, 2)
    a.shll8(0)
    a.shll(0)
    for _ in range(2):
        a.op(0x4208)  # shll2 r2
    a.shll(2)
    a.op(0x3028)  # sub r2,r0: 480 bytes a fighter
    a.const("colours" if partner is None else COLOURS, 4)
    a.add(0, 4)
    if partner is not None:
        a.const("partner_set", 1)
        a.mov_l_store(4, 1)
        a.mov_imm(0, 0)
        for i in range(len(EFFECT_BANKS)):
            a.const(f"effect{i}", 1)
            a.mov_b_store(0, 1)
        who(a, partner, 0)
    else:
        a.const(P1 + FIGHTER, 1)
        a.mov_b_load(1, 0)
    a.op(0x8800 | CAMMY)
    a.branch("bt", "cammy")
    if partner is not None and partner >= 0x100:
        a.const(partner + 1, 1)
        a.mov_b_load(1, 0)
        a.extu_b(0, 0)
        a.op(0xC901)  # and #1,r0: 0 (X/Y/Z) or 1 (A/B/C)
        a.tst(0, 0)
        a.branch("bt", "pick_base")
        a.const(COLOUR_SET, 1)
        a.add(1, 4)
        a.label("pick_base")
        a.push(0)  # preserved across same_row; call() clobbers r3
        a.const(contact.P1_ROW, 5)
        a.call("same_row")
        a.pull(0)
        a.branch("bf", "chosen")
        a.const(COLOUR_SET, 1)
        a.tst(0, 0)
        a.branch("bt", "pick_bump")
        a.op(0x3418)  # sub r1,r4: collision on set 1 -> fall back to set 0
        a.branch("bra", "chosen")
        a.nop()
        a.label("pick_bump")
        a.add(1, 4)
    else:
        a.const(contact.P1_ROW, 5)
        a.call("same_row")
        a.branch("bf", "chosen")
        a.const(COLOUR_SET, 1)
        a.add(1, 4)
    a.label("chosen")
    if partner is not None:
        a.const("partner_set", 1)
        a.mov_l_store(4, 1)
    a.const(contact.ROW, 5)
    longs(a, 8)
    if partner is not None:
        opponent_colours(a, partner)
    a.branch("bra", "painted")
    a.nop()
    a.label("cammy")
    a.const(contact.P1_ROW if partner is None else "cammy_row", 4)
    a.const(contact.ROW, 5)
    longs(a, 8)
    if partner is not None and partner >= 0x100:
        a.branch("bra", "cammy_chosen")
        a.nop()
    else:
        if partner is not None:
            a.const(THIRD + CLASSIC, 1)
            a.mov_b_load(1, 0)
            a.tst(0, 0)
            a.branch("bt", "modern")
            for row in (BERET_ROW, BERET_ROW + 0x1000):  # as the game keeps them, twice
                a.const("beret_red", 4)
                a.const(row, 5)
                longs(a, 2)
                a.op(0x6041)  # mov.w @r4,r0
                a.op(0x2501)  # mov.w r0,@r5
            a.const("suit_colours", 4)
            a.const(contact.P1_ROW + 16, 5)
            a.mov_l_load(4, 0)
            a.mov_l_load(5, 1)
            a.cmp_eq(0, 1)
            a.branch("bf", "pink_free")
            a.label("modern")
        a.const("pink", 4)
        a.const(contact.P1_ROW + 16, 5)
        a.mov_l_load(4, 0)
        a.mov_l_load(5, 1)
        a.cmp_eq(0, 1)
        a.branch("bf", "pink_free")
        a.const("green", 4)
        a.label("pink_free")
        if partner is not None:  # her cloak is of the green set, but with the pink
            a.const("pink", 1)
            a.cmp_eq(1, 4)
            a.branch("bt", "red_cloak")
            a.const(COLOURS + HERS + COLOUR_SET, 0)
            a.const("partner_set", 1)
            a.mov_l_store(0, 1)
            a.label("red_cloak")
        a.const(contact.ROW + 16, 5)
        longs(a, 3)
    a.label("painted")
    a.const(contact.ROW, 4)
    a.const(contact.PLAIN, 5)
    longs(a, 8)
    a.const(0x06053C06, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)  # colours have changed
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("same_row")  # T = the row r4 is the row r5, but for the first two colours
    a.mov(4, 1)
    a.mov(5, 2)
    a.mov_imm(7, 6)
    a.label("compare")  # the first colour is never seen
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
    if partner is not None and partner >= 0x100:
        # Kept after same_row so opponent_colours' conditional branches reach painted.
        a.label("cammy_chosen")
        # Use the button choice saved at pick[0] (0..5 = X, A, Y, B, Z, C).
        a.const(partner - 2, 1)
        a.mov_b_load(1, 6)
        a.extu_b(6, 6)
        a.mov_imm(6, 0)
        a.cmp_hs(0, 6)
        a.branch("bf", "cammy_choice_ok")
        a.mov_imm(0, 6)
        a.label("cammy_choice_ok")
        a.const(THIRD + CLASSIC, 1)
        a.mov_b_load(1, 0)
        a.tst(0, 0)
        a.branch("bt", "cammy_alpha")
        # Classic Cammy partner: pick suit + beret from EXP-0086 tables.
        a.const("classic_suits", 7)
        a.call("cammy_pick_suit")
        # Leave P1's beret bank alone if P1 is also Classic Cammy.
        a.const(P1 + FIGHTER, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | CAMMY)
        a.branch("bf", "cammy_set_beret")
        a.const(P1 + CLASSIC, 1)
        a.mov_b_load(1, 0)
        a.op(0x8801)  # cmp/eq #1,r0
        a.branch("bt", "cammy_classic_cloak")
        a.label("cammy_set_beret")
        a.mov(6, 7)
        a.op(0x4708)  # shll2 r7: 4 * r6
        a.mov(7, 0)
        a.shll(0)  # 8 * r6
        a.add(0, 7)  # 12 * r6
        a.const("classic_berets", 3)
        a.add(7, 3)
        for row in (BERET_ROW, BERET_ROW + 0x1000):  # as the game keeps them, twice
            a.mov(3, 4)
            a.const(row, 5)
            longs(a, 2)
            a.op(0x6041)  # mov.w @r4,r0
            a.op(0x2501)  # mov.w r0,@r5
        a.label("cammy_classic_cloak")
        a.const(COLOURS + HERS + COLOUR_SET, 0)
        a.const("partner_set", 1)
        a.mov_l_store(0, 1)
        a.branch("bra", "painted")
        a.nop()
        a.label("cammy_alpha")
        a.const("alpha_suits", 7)
        a.call("cammy_pick_suit")
        a.mov(6, 0)
        a.op(0xC801)  # tst #1,r0: A/B/C take set 1 cloak; X/Y/Z keep set 0
        a.branch("bt", "cammy_alpha_done")
        a.const(COLOURS + HERS + COLOUR_SET, 0)
        a.const("partner_set", 1)
        a.mov_l_store(0, 1)
        a.label("cammy_alpha_done")
        a.branch("bra", "painted")
        a.nop()
        a.label("cammy_pick_suit")  # r7 = 6x12-byte table, r6 = choice; writes ROW+16
        a.mov(6, 4)
        a.op(0x4408)  # shll2 r4
        a.mov(4, 0)
        a.shll(0)
        a.add(0, 4)
        a.add(7, 4)
        a.const(contact.P1_ROW + 16, 5)
        a.mov_l_load(4, 0)
        a.mov_l_load(5, 1)
        a.cmp_eq(0, 1)
        a.branch("bf", "cammy_suit_ok")
        a.mov_imm(1, 0)
        a.op(0x260A)  # xor r0,r6: flip 0<->1, 2<->3, 4<->5
        a.mov(6, 4)
        a.op(0x4408)  # shll2 r4
        a.mov(4, 0)
        a.shll(0)
        a.add(0, 4)
        a.add(7, 4)
        a.label("cammy_suit_ok")
        a.push(6)
        a.const(contact.ROW + 16, 5)
        longs(a, 3)
        a.pull(6)
        a.rts()
        a.nop()
    a.flush()

    a.label("hooks")
    for address, (stock, new) in hooks.items():
        a.data(base.pack([address, stock, new]))
    if partner is not None and partner >= 0x100:
        a.align4()
        a.label("alpha_suits")
        a.data(colours[HERS + 16 : HERS + 28])
        a.data(colours[HERS + COLOUR_SET + 16 : HERS + COLOUR_SET + 28])
        for choice in range(2, 6):
            a.data(struct.pack(">6H", *fight_colours.REGULAR[choice]))
        a.label("classic_suits")
        for choice in range(6):
            a.data(struct.pack(">6H", *fight_colours.CLASSIC[choice]))
        a.label("classic_berets")
        for choice in range(6):
            a.data(struct.pack(">6H", *fight_colours.berets(choice), 0))
    else:
        a.label("pink")
        a.data(drawing.PINK)
        a.label("green")
        a.data(colours[HERS + 16 : HERS + 28])
        if partner is not None:
            a.label("suit_colours")
            a.data(struct.pack(">5H", *SUIT))
            a.data(colours[HERS + 26 : HERS + 28])
            a.label("beret_red")
            a.data(struct.pack(">6H", *BERET_RED, 0))
    if partner is not None:
        a.label("cammy_row")
        a.data(colours[HERS : HERS + 32])
    if partner is None:
        a.label("colours")
        a.data(colours)
    code = a.finish()
    if labels_out is not None:
        labels_out.update(a.labels)
    # shortcut: the partner's artwork comes next; move data up as COLOURS was if full.
    assert partner is None or len(code) <= CELLS - EXTRA, len(code)
    return code


def all_colours(program: bytes, table: bytes) -> bytes:
    """Three of each fighter's colour sets, 160 bytes each, from PLAYER.COL. The
    classic versions and Cammy have only two, so their first comes again."""
    at = 0x0604EFEC - PROGRAM_BASE
    offsets = struct.unpack_from(f">{CAMMY + 1}H", program, at)
    ends = sorted((*offsets, len(table)))
    sets = bytearray()
    for start in offsets:
        end = next(n for n in ends if n > start)
        for i in range(COLOUR_SETS):
            this = start + i * COLOUR_SET
            this = this if this < end else start
            sets += table[this : this + COLOUR_SET]
    return bytes(sets)


def payload(
    program: bytes,
    player: bytes,
    table: bytes,
    partner: int | None = None,
    label: int | None = None,
    talk: bool = False,
    linn: bool = False,
    survival: bool = False,
) -> bytes:
    """``label`` is the text that a fight shows in place of PRESS START."""
    bank, row = drawing.BANK, contact.ROW
    if partner is not None:
        # Drawn as P1, then given their own rows: a pose has parts in the rows after
        # the body's too, and those after 1E are the stage's (EXP-0119).
        bank, row = P1_BANK, drawing.PALETTE + PARTNER_BANK * 32
    with patch.object(drawing, "BANK", bank), patch.object(contact, "ROW", row):
        return payload_code(
            program, player, table, partner, label, talk, linn, survival
        )


def payload_code(
    program: bytes,
    player: bytes,
    table: bytes,
    partner: int | None,
    label: int | None,
    talk: bool,
    linn: bool,
    survival: bool = False,
) -> bytes:
    ram, new, one = area(partner)
    assert set(new) == set(STOCK)
    hooks = {at: (STOCK[at], new[at]) for at in new}
    # EXP-0091's call after the tile caches fill is code, two longs here.
    start = contact.FILLED - PROGRAM_BASE
    old = program[start : start + 8]
    if old[:6] != bytes.fromhex("B17D0009D70F"):
        raise ValueError("unexpected tile cache code")
    changed = contact.FILLED_CODE + old[6:]
    for i in (0, 4):
        pair = (old[i : i + 4], changed[i : i + 4])
        hooks[contact.FILLED + i] = tuple(int.from_bytes(v) for v in pair)
    if partner is not None:
        for at, (stock, name) in PARTNER_HOOKS.items():
            hooks[at] = (stock, (PARTNER_SLOTS | PARTNER_LISTS)[name])
        hooks |= P1_OUT | FINISH_JUMP | SPEECH
        hooks |= POSED_JUMP | THROW_JUMPS | HELD_JUMP | MENU_ROW
        # Stock until "install" knows who fights.
        hooks |= {at: (stock, stock) for at, (stock, _) in SHOW_METER.items()}
    if label is not None:
        hooks[0x0602EEE0] = (0x060430F4, label)
    if talk:
        for i, (stock, at) in enumerate(TALK_STEPS.items()):
            hooks[at] = (stock, TALK + 4 * i)
    if survival:
        hooks[RECOVER_LITERAL] = (RECOVER_CALC, RECOVER_CALC)
    for at, (stock, _) in hooks.items():
        source, origin = (
            (program, PROGRAM_BASE) if at < 0x06060000 else (player, 0x06075C00)
        )
        if source[at - origin : at - origin + 4] != base.pack([stock]):
            raise ValueError(f"unexpected bytes at {at:#010x}")

    colours = all_colours(program, table)
    if survival:
        labels: dict[str, int] = {}
        first = extra(hooks, colours, partner, talk, one, linn, True, labels)
        hooks[RECOVER_LITERAL] = (RECOVER_CALC, labels["surv_recover"])
        cart = extra(hooks, colours, partner, talk, one, linn, True)
        assert len(cart) == len(first)
    else:
        cart = extra(hooks, colours, partner, talk, one, linn)
    a = Code(base.P2_CODE)
    parts = [("ram", base.FREE[0], ram), ("cart", EXTRA, cart)]
    if partner is not None:
        parts.append(("sets", COLOURS, colours))
    for label, target, blob in parts:
        a.const(label, 4)
        a.const(target, 5)
        longs(a, -(-len(blob) // 4))
    a.push_pr()
    purge(a)
    a.pop_pr()
    jump(a, SLOTS["prepare"])
    a.flush()
    for label, _, blob in parts:
        a.align4()
        a.label(label)
        a.data(contact.even(blob))
    code = a.finish()
    assert len(code) <= AREA
    return code


def surv_payload(
    rows_at: int, partner: int | None, labels_out: dict[str, int] | None = None
) -> bytes:
    """4 MiB-only Survival & Dramatic submenu module ``SURV.Z`` at ``0x02580000``."""
    a = Code(SURV_CODE)
    for target in (
        "surv_move",
        "surv_action",
        "surv_art",
        "surv_rank",
        "surv_stage",
        "surv_pad2",
        "drama_action",
        "solo_pair",
    ):
        a.branch("bra", target)
        a.nop()
    a.long(SURV_MAGIC)
    assert a.pc == SOLO_FILE_AT, hex(a.pc)
    a.data(text(SOLO_FILE, 8))

    assert a.pc == SURV_PAIR
    import_module("research.experiments.EXP-0161.survival_pair").emit_pair(a)

    # 1. surv_move: Mode Select submenus for Survival (row 4) and Dramatic (row 6).
    a.label("surv_move")
    a.const(SURV_STATE + 8, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "sm_open")
    # Submenu closed: intercept confirm (0x0E00, leaving B=0x0100 stock) on row 4 or 6.
    a.op(0x8541)  # mov.w @(2,r4),r0
    a.op(0x600D)  # extu.w r0,r0
    a.const(0x0E00, 2)
    a.tst(2, 0)
    a.branch("bt", "sm_stock")
    a.mov_b_load(4, 0)
    a.op(0x8804)  # cmp/eq #4,r0 (Survival)
    a.branch("bt", "sm_open_surv")
    a.op(0x8800 | ROW)  # cmp/eq #6,r0 (Dramatic Battle)
    a.branch("bt", "sm_open_drama")
    a.label("sm_stock")
    jump(a, MOVE)
    a.label("sm_open_surv")
    a.mov_imm(1, 2)
    a.const("surv_head", 7)
    a.branch("bra", "sm_enter")
    a.nop()
    a.label("sm_open_drama")
    a.mov_imm(2, 2)
    a.const("drama_head", 7)
    a.label("sm_enter")
    a.push_pr()
    a.mov_b_store(2, 1)  # sub_mode = 1 or 2
    a.mov_imm(0, 0)
    a.op(0x8011)  # sub_choice = 0
    a.push(7)
    a.const(0x00FF, 4)
    a.mov_imm(3, 5)
    a.call(MENU_SFX)
    a.call("sm_clear")
    a.pull(4)
    a.call(PRINT)
    a.call("sm_draw")
    a.pop_pr()
    a.rts()
    a.nop()

    # Submenu open: UP/DOWN cycle choices, B cancel, Start/A/C confirm.
    a.label("sm_open")
    a.op(0x8541)  # mov.w @(2,r4),r0
    a.op(0x600D)  # extu.w r0,r0
    a.const(0x3000, 2)
    a.tst(2, 0)
    a.branch("bt", "sm_not_dir")
    a.push_pr()
    a.mov_b_load(1, 3)
    a.add_imm(1, 1)
    a.mov_imm(1, 0)
    a.cmp_eq(0, 3)
    a.branch("bf", "sm_toggle")
    a.const(0x2000, 2)
    a.op(0x8541)
    a.tst(2, 0)
    a.mov_b_load(1, 0)
    a.branch("bt", "sm_up")
    a.add_imm(1, 0)
    a.op(0x8803)
    a.branch("bf", "sm_store")
    a.mov_imm(0, 0)
    a.branch("bra", "sm_store")
    a.nop()
    a.label("sm_up")
    a.tst(0, 0)
    a.branch("bf", "sm_decrement")
    a.mov_imm(3, 0)
    a.label("sm_decrement")
    a.add_imm(-1, 0)
    a.branch("bra", "sm_store")
    a.nop()
    a.label("sm_toggle")
    a.mov_b_load(1, 0)
    a.mov_imm(1, 2)
    a.op(0x202A)  # xor r2,r0
    a.label("sm_store")
    a.mov_b_store(0, 1)
    a.const(0x00FF, 4)
    a.mov_imm(2, 5)
    a.call(MENU_SFX)
    a.call("sm_draw")
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("sm_not_dir")
    a.const(0x0100, 2)
    a.tst(2, 0)
    a.branch("bt", "sm_not_cancel")
    a.push_pr()
    a.push(4)
    a.push(12)
    a.push(13)
    a.const(SURV_STATE + 8, 1)
    a.mov_b_load(1, 0)
    a.mov_imm(4, 2)
    a.op(0x8801)
    a.branch("bt", "sm_cancel_row")
    a.mov_imm(ROW, 2)
    a.label("sm_cancel_row")
    a.push(2)
    a.const(0x00FF, 4)
    a.mov_imm(2, 5)
    a.call(MENU_SFX)
    a.const(SURV_STATE + 8, 1)
    a.mov_imm(0, 0)
    a.mov_l_store(0, 1)  # clear sub_mode, sub_choice, surv_pick, drama_pick
    a.call("sm_clear")
    a.const(rows_at, 12)
    a.mov_imm(10, 13)
    a.label("sm_redraw")
    a.mov_l_load(12, 4, post=True)
    a.call(PRINT)
    a.dt(13)
    a.branch("bf", "sm_redraw")
    a.const(0x06063CD4, 1)
    a.mov_l_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "sm_vs_ok")
    a.mov_imm(2, 4)
    a.mov_imm(2, 5)
    a.mov_imm(11, 6)
    a.call(PAINT)
    a.label("sm_vs_ok")
    a.pull(4)
    a.mov(4, 5)
    a.mov_imm(0, 6)
    a.call(PAINT)
    a.pull(13)
    a.pull(12)
    a.pull(4)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("sm_not_cancel")
    a.const(0x0E00, 2)
    a.tst(2, 0)
    a.branch("bt", "sm_idle")
    a.const(SURV_STATE + 8, 1)
    a.mov_b_load(1, 0)
    a.op(0x8801)
    a.op(0x8411)  # mov.b @(1,r1),r0 (sub_choice)
    a.mov_imm(0, 2)
    a.branch("bf", "sm_pick_drama")
    a.op(0x8012)  # surv_pick = sub_choice
    a.mov(2, 0)
    a.op(0x8013)  # drama_pick = 0
    a.branch("bra", "sm_pick_done")
    a.nop()
    a.label("sm_pick_drama")
    a.op(0x8013)  # drama_pick = sub_choice
    a.mov(2, 0)
    a.op(0x8012)  # surv_pick = 0
    a.label("sm_pick_done")
    a.mov_imm(0, 0)
    a.mov_b_store(0, 1)  # sub_mode = 0
    a.op(0x8011)  # sub_choice = 0
    jump(a, MOVE)
    a.label("sm_idle")
    a.rts()
    a.nop()

    a.label("sm_clear")
    a.const(MENU_PLANE, 1)
    a.const(0x780, 2)
    a.mov_imm(0, 0)
    a.label("sm_clr_loop")
    a.mov_l_store(0, 1)
    a.dt(2)
    a.branch("bf/s", "sm_clr_loop")
    a.add_imm(4, 1)
    a.rts()
    a.nop()

    a.label("sm_draw")
    a.push_pr()
    a.const(SURV_STATE + 8, 1)
    a.mov_b_load(1, 2)  # sub_mode
    a.op(0x8411)  # mov.b @(1,r1),r0 (sub_choice)
    a.tst(0, 0)
    a.branch("bf", "sm_sel1")
    a.mov_imm(0, 6)
    a.mov_imm(10, 3)
    a.branch("bra", "sm_mode")
    a.nop()
    a.label("sm_sel1")
    a.mov_imm(10, 6)
    a.mov_imm(0, 3)
    a.label("sm_mode")
    a.mov(2, 0)
    a.op(0x8802)
    a.branch("bt", "sm_draw_drama")
    for choice in range(3):
        a.const(SURV_STATE + 9, 1)
        a.mov_b_load(1, 0)
        a.op(0x8800 | choice)
        a.mov_imm(0, 6)
        a.branch("bt", f"highlight_{choice}")
        a.mov_imm(10, 6)
        a.label(f"highlight_{choice}")
        a.const(f"sub_opt{choice}", 4)
        a.put("w", 6, 4, 4)
        a.call(PRINT)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("sm_draw_drama")
    a.const("drama_opt0", 4)
    a.put("w", 6, 4, 4)
    a.const("drama_opt1", 5)
    a.put("w", 3, 4, 5)
    a.push(3)
    a.call(PRINT)
    a.const("drama_opt1", 4)
    a.call(PRINT)
    a.pull(3)
    a.const("drama_cap", 4)
    a.tst(3, 3)
    a.branch("bt", "sm_show_cap")
    a.const("drama_cap_blank", 4)
    a.label("sm_show_cap")
    a.call(PRINT)
    a.pop_pr()
    a.rts()
    a.nop()

    # 2. surv_action: Classic (stock), Dramatic (2) or Go Solo (3).
    a.label("surv_action")
    a.const(SURV_STATE, 1)
    a.mov_imm(0, 0)
    a.mov_l_store(0, 1)  # clear +0..+3
    a.op(0x1101)  # mov.l r0,@(4,r1) clear +4..+7
    a.op(0x841A)  # mov.b @(10,r1),r0 (surv_pick)
    a.mov(0, 2)
    a.mov_imm(0, 0)
    a.op(0x1102)  # mov.l r0,@(8,r1) clear +8..+11
    a.tst(2, 2)
    a.branch("bf", "surv_drama")
    jump(a, SURV_ACTION)
    a.label("surv_drama")
    a.push_pr()
    a.mov_imm(0, 4)
    a.mov(2, 3)
    a.add_imm(1, 3)  # Dramatic 2 or Go Solo 3
    a.const(0x060539D8, 1)
    a.mov_imm(-1, 0)
    a.op(0x2101)  # mov.w r0,@r1
    for addr in (
        0x06053922,
        0x0605393C,
        G + 1,
        G + 47,
        G + 48,
        G + 52,
        0x06053995,
        0x06053996,
        0x06053997,
    ):
        set_byte(a, addr, 4)
    set_byte(a, G + SURVIVAL, 3)
    jump(a, SURV_ACTION_SPAWN)

    # 3. surv_art: Match 0 clear (+0..+7 only) and P1->partner handoff before LOAD_ART.
    a.label("surv_art")
    a.const(G + SURV_MATCH, 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.tst(0, 0)
    a.branch("bf", "sa_keep")
    a.const(SURV_STATE, 1)
    a.mov_imm(0, 0)
    a.mov_l_store(0, 1)  # clear +0..+3
    a.op(0x1101)  # mov.l r0,@(4,r1) clear +4..+7
    a.branch("bra", "sa_stock")
    a.nop()
    a.label("sa_keep")
    a.const(SURV_STATE + 3, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "sa_stock")
    a.const(P1, 2)
    if partner is not None and partner >= 0x100:
        a.const(partner, 1)
        a.mov_b_load(1, 3)
        a.put("b", 3, FIGHTER, 2)
        a.put("b", 3, RANK_FIGHTER, 2)
        a.const(partner - 1, 1)
        a.mov_b_load(1, 3)
        a.put("b", 3, CLASSIC, 2)
        a.op(0x663C)  # extu.b r3,r6
        a.op(0x4608)  # shll2 r6
        a.op(0x4608)  # shll2 r6 (classic << 4)
        a.const(partner - 2, 1)
        a.mov_b_load(1, 3)
        a.put("b", 3, VARIANT, 2)
        a.const(partner + 1, 1)
        a.mov_b_load(1, 3)
        a.put("b", 3, COLOUR, 2)
        a.mov(3, 0)
        a.op(0xC90F)  # and #0x0F,r0
        a.or_(6, 0)
        a.mov(0, 3)
        a.put("b", 3, RANK_COSTUME, 2)
    else:
        a.mov_imm(0 if partner is None else partner, 3)
        a.put("b", 3, FIGHTER, 2)
        a.put("b", 3, RANK_FIGHTER, 2)
        a.mov_imm(0, 3)
        a.put("b", 3, CLASSIC, 2)
        a.put("b", 3, VARIANT, 2)
        a.put("b", 3, COLOUR, 2)
        a.put("b", 3, RANK_COSTUME, 2)
    a.const(SURV_STATE + 3, 1)
    a.mov_imm(0, 0)
    a.mov_b_store(0, 1)
    a.push_pr()
    a.call(LOAD_PALETTE)
    a.pop_pr()
    a.label("sa_stock")
    jump(a, LOAD_ART)

    # 4. surv_rank: keep both enhanced modes out of Classic rankings.
    a.label("surv_rank")
    a.const(RANK_SLOTS, 1)
    a.mov_imm(6, 0)
    for off in range(4):
        a.op(0x8010 | off)
    a.const(0x00A5, 0)
    a.op(0x035C)  # mov.b @(r0,r5),r3
    a.add_imm(1, 3)
    a.op(0x0534)  # mov.b r3,@(r0,r5)
    jump(a, RANK_SKIP)

    # 5. Go Solo leaves both handoff bytes zero, so always installs its hooks.
    a.label("surv_stage")
    a.const(SURV_STATE + 1, 1)
    a.mov_b_load(1, 0)
    a.op(0x8411)  # mov.b @(1,r1),r0
    a.mov(0, 2)
    a.mov_b_load(1, 0)
    a.or_(2, 0)
    a.tst(0, 0)
    a.branch("bf", "ss_solo")
    a.push_pr()
    a.push(4)
    a.call(SLOTS["install"])
    a.pull(4)
    a.pop_pr()
    jump(a, LOAD_STAGE)
    a.label("ss_solo")
    a.const(SURV_STATE + 5, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "ss_stock")
    a.const(SETUP_PAD_LITERAL, 1)
    a.const(SURV_SLOTS["pad2"], 2)
    a.mov_l_store(2, 1)
    a.label("ss_stock")
    jump(a, LOAD_STAGE)

    # 6. surv_pad2: post-SETUP hook; SETUP runs for P2 then P1 on the same frame.
    # Keep 0x0607647C armed across P2's call, then restore it on P1's call (or any
    # non-Dramatic-Survival call) and write P1+2 = 1 when pad2_solo is set.
    a.label("surv_pad2")
    a.const(G + SURVIVAL, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | SURV_DRAMATIC)
    a.branch("bf", "sp2_restore")
    a.const(SURV_STATE + 5, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bt", "sp2_restore")
    a.mov_imm(1, 0)
    set_byte(a, P1 + 2, 0)
    a.const(P1, 1)
    a.cmp_eq(1, 4)
    a.branch("bf", "sp2_done")
    a.label("sp2_restore")
    a.const(SETUP_PAD_LITERAL, 1)
    a.const(SETUP_PAD_STOCK, 2)
    a.mov_l_store(2, 1)
    a.label("sp2_done")
    jump(a, SETUP_PAD_STOCK)

    # 7. drama_action: start Team Up (r6=2) or Go Solo (r6=3); pr already on stack.
    a.label("drama_action")
    a.mov_imm(0, 4)
    a.mov_imm(1, 5)
    for address in (0x06053922, 0x0605393C, G + 1, G + 47, G + 48, G + 51):
        set_byte(a, address, 4)
    set_byte(a, G + HUMANS, 5)
    set_byte(a, G + FLAG, 6)
    a.const(0x060539D8, 1)
    a.mov_imm(-1, 0)
    a.op(0x2101)  # mov.w r0,@r1
    a.mov(5, 4)
    jump(a, AKUMA_START)

    # 8. solo_pair: compute & continue-cache Go Solo's 2nd CPU (THIRD).
    a.label("solo_pair")
    a.const(G + DEFEATED_MASK, 1)
    a.mov_l_load(1, 2)  # r2 = current defeated bitmask
    a.const(SOLO_CACHE, 1)
    a.op(0x8414)  # mov.b @(4,r1),r0 (valid)
    a.tst(0, 0)
    a.branch("bt", "sp_fresh")
    a.mov_l_load(1, 3)  # r3 = last_mask
    a.cmp_eq(2, 3)
    a.branch("bf", "sp_fresh")
    # Continue retry: restore cached lead + match index, keep SOLO_SECOND.
    a.op(0x8415)  # cached_lead
    a.const(P2 + FIGHTER, 3)
    a.mov_b_store(0, 3)
    a.op(0x8417)  # cached_match
    a.extu_b(0, 0)
    a.const(G + SURV_MATCH, 3)
    a.op(0x2301)  # mov.w r0,@r3
    a.rts()
    a.nop()
    a.label("sp_fresh")
    a.const(G + SURV_MATCH, 3)
    a.op(0x6331)  # mov.w @r3,r3
    a.mov_imm(7, 0)
    a.op(0x2309)  # and r0,r3 (m = 0..7)
    a.const(P2 + FIGHTER, 4)
    a.mov_b_load(4, 4)
    a.extu_b(4, 4)  # r4 = lead
    a.const(G + COURSE_LIST, 5)
    a.mov_imm(1, 6)  # k = 1..7
    a.label("sp_scan")
    a.mov(3, 0)
    a.add(6, 0)
    a.op(0xC907)  # and #7,r0
    a.op(0x075C)  # mov.b @(r0,r5),r7
    a.extu_b(7, 7)
    a.cmp_eq(4, 7)
    a.branch("bf", "sp_found")
    a.add_imm(1, 6)
    a.mov_imm(8, 0)
    a.cmp_eq(0, 6)
    a.branch("bf", "sp_scan")
    a.mov(4, 7)
    a.add_imm(1, 7)
    a.mov_imm(0x0F, 0)
    a.op(0x2709)  # fallback (lead + 1) & 0x0F
    a.label("sp_found")
    a.mov_l_store(2, 1)  # last_mask = mask
    a.mov_imm(1, 0)
    a.op(0x8014)  # valid = 1
    a.mov(4, 0)
    a.op(0x8015)  # cached_lead = lead
    a.mov(7, 0)
    a.op(0x8016)  # SOLO_SECOND = cand
    a.mov(3, 0)
    a.op(0x8017)  # cached_match = m
    a.rts()
    a.nop()

    a.flush()
    a.align4()
    a.label("surv_head")
    a.data(struct.pack(">4H", 9, 4, 8, 1))
    a.long(SURV_TITLE_STR)
    a.label("sub_opt0")
    a.data(struct.pack(">4H", 13, 11, 0, 1))
    a.long("str_classic")
    a.label("sub_opt1")
    a.data(struct.pack(">4H", 12, 15, 10, 1))
    a.long("str_dramatic")
    a.label("sub_opt2")
    a.data(struct.pack(">4H", 13, 19, 10, 1))
    a.long("str_gosolo")
    a.label("drama_head")
    a.data(struct.pack(">4H", 5, 4, 8, 1))
    a.long("str_drama_head")
    a.label("drama_opt0")
    a.data(struct.pack(">4H", 13, 11, 0, 1))
    a.long("str_teamup")
    a.label("drama_opt1")
    a.data(struct.pack(">4H", 13, 15, 10, 1))
    a.long("str_gosolo")
    a.label("drama_cap")
    a.data(struct.pack(">4H", 6, 20, 0, 3))
    a.long("str_cap")
    a.label("drama_cap_blank")
    a.data(struct.pack(">4H", 6, 20, 0, 3))
    a.long("str_cap_blank")
    a.label("str_classic")
    a.data(text("CLASSIC@", 12))
    a.label("str_dramatic")
    a.data(text("DRAMATIC@", 12))
    a.label("str_drama_head")
    a.data(text("DRAMATIC BATTLE@", 20))
    a.label("str_teamup")
    a.data(text("TEAM UP@", 12))
    a.label("str_gosolo")
    a.data(text("GO SOLO@", 12))
    a.label("str_cap")
    a.data(text("FIGHT TWO OPPONENTS AT ONCE.@", 32))
    a.label("str_cap_blank")
    a.data(text(" " * 28 + "@", 32))
    code = a.finish()
    if labels_out is not None:
        labels_out.update(a.labels)
    return code


def build(
    files: dict[str, bytes],
    partner: int | None = None,
    course: bool = False,
    choose: bool = False,
    talk: bool = False,
    gallery: bool = False,
    linn: bool = False,
    survival: bool = False,
) -> dict[str, bytes]:
    """``partner`` is the fighter who joins P1; None makes a copy of P1. ``course``
    plays P1's eight Arcade opponents in place of one match with M. Bison. With
    ``choose``, P1 picks the partner on the select screen. With ``course`` and
    ``talk``, each opponent says a line before the fight. ``gallery`` adds a ninth row
    to Mode Select, for the picture viewer (EXP-0112). With ``survival``, Dramatic
    Survival hooks and ``SURV.Z`` are included (EXP-0156, EXP-0157)."""
    if choose:
        code, labels = resident(course, choose, talk, gallery, survival)
        partner = labels["pick"] + 2
        if survival:
            code, labels = resident(course, choose, talk, gallery, True, partner)
    else:
        code, labels = resident(course, choose, talk, gallery, survival, partner)
    out = {
        PROGRAM: patch_program(files[PROGRAM], code, labels, gallery),
        SELECT: patch_select(files[SELECT], labels, survival),
        PAYLOAD: payload(
            files[PROGRAM],
            files["PLAYER.Z"],
            files["PLAYER.COL"],
            partner,
            labels["fight_name"] if course else None,
            talk,
            linn,
            survival,
        ),
    }
    if survival:
        solo_mod = import_module("research.experiments.EXP-0158.solo")
        out[SURV_FILE] = surv_payload(labels["rows"], partner)
        out[SOLO_FILE] = solo_mod.payload(
            files[PROGRAM],
            files["PLAYER.Z"],
            files["PLAYER.COL"],
            second_cpu=SOLO_SECOND,
            label=labels["fight_name"] if course else None,
            talk=talk,
            linn=linn,
        )
    return out

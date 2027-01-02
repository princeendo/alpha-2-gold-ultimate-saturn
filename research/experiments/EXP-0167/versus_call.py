"""The announcer calls Linn by her own name on the Versus list (LIN-018, EXP-0167).

The list calls a fighter's name by ID, and hers is Chun-Li's. The arcade's announcer has
her name (sample 06), so for her the list plays that, from a bank of its own in the part
of sound memory that side 2's voices take as the fight loads. Chun-Li's own call is in
the common bank and stays as it was, so the two can overlap.
"""

from __future__ import annotations

import math
import struct
from importlib import import_module
from typing import Any

choose = import_module("research.experiments.EXP-0134.choose")
install = import_module("research.experiments.EXP-0129.install")
mode = import_module("research.experiments.EXP-0093.dramatic")
sounds = import_module("research.experiments.EXP-0133.sounds")

CALL_WORD, CALL = 0x060153B4, 0x060191AE  # literal; r4 side, r5 sound, r14 the slot
BANK_AT, BANK_ROOM = 0x67000, 0x11000  # clear on the list, and in side 2's bank
BANK, KEY = mode.VOICE_BANK, 0x3C
CLIP = sounds.VOICE + 36  # where the clip is in the bank


def bank(chun_li: bytes, clip: bytes, rate: float) -> tuple[bytes, int]:
    """(a sound file of one sound, its tones' length), with PL040.SET's header"""
    voice = sounds.VOICE
    head = bytearray(chun_li[:CLIP])
    struct.pack_into(">2H", head, 8, voice, voice)
    head[voice + 2] = 0  # keys, less one
    row = voice + 4
    head[row : row + 2] = bytes([KEY, KEY])
    size = len(clip)
    struct.pack_into(">I2H", head, row + 2, 0x20100000 | len(head), size, size)
    head[row + 25 : row + 27] = bytes(sounds.tuning(KEY, rate))
    tones = bytes(head) + clip + bytes(2 + len(clip) % 2)
    ticks = math.ceil(len(clip) / rate * sounds.TICKS) + 2
    music = struct.pack(">HI", 1, 6) + sounds.song(BANK, 0, KEY, ticks)
    data = tones + music + bytes(len(music) % 2)
    if len(data) > BANK_ROOM:
        raise ValueError("her call is too long")
    return data, len(tones)


def code(a: Any, data: bytes, tones: int) -> None:
    a.label("versus call")
    for field, value in (
        (choose.FIGHTER, choose.CHUN_LI),
        (choose.MARK, choose.LINN),
    ):
        a.get("b", field, 14, 0)
        a.op(0x8800 | value)
        a.branch("bf", "versus plain call")
    install.words(
        a, "call words", "call data", mode.SOUND_RAM + BANK_AT, len(data) // 2
    )
    a.const(install.LOADED_VOICES, 1)  # side 2's voices are not there any more
    a.mov_imm(-1, 0)
    a.op(0x2101)  # mov.w r0,@r1
    a.const(mode.SOUND_ROWS + 8 * mode.OWN_ROW, 1)
    for value in (0x01020000 | BANK << 8, 0x007C0000):  # as the other names'
        a.const(value, 0)
        a.mov_l_store(0, 1)
        a.add_imm(4, 1)
    mode.map_place(a)
    for value in (
        BANK << 24 | BANK_AT,
        1 << 31 | tones,
        1 << 28 | BANK << 24 | BANK_AT + tones,
        1 << 31 | len(data) - tones,
        0xFF000000,
    ):
        a.const(value, 0)
        a.mov_l_store(0, 5)
        a.add_imm(4, 5)
    a.const(mode.OWN_ROW, 5)
    a.label("versus plain call")
    a.const(CALL, 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    a.flush()
    a.label("call data")
    a.data(data + bytes(-len(data) % 4))

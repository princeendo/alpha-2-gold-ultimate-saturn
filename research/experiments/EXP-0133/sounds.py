"""Build Linn's sound files from the arcade's clips (LIN-007, EXP-0133).

usage: sounds.py PL040.SET AVSP_ZIP OUT

A fighter's ``.SET`` has tones (which clip a key plays, and how fast), the clips, a song
of one key for each sound, and from the next 2 KB the rows of sounds 60 to 9F:
channel, bank, song, priority and level. Rows 60 to 7F are for side 1 and 80 to 9F for
side 2. Each side has a bank. (Two of a kind share one in the game, from another file;
two of her need not.) The header and the losing cry's echo are Chun-Li's.
"""

from __future__ import annotations

import math
import struct
import sys
import zipfile
from importlib import import_module
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
qsound = import_module("research.experiments.EXP-0127.avsp_qsound")

VOICE, SECOND = 0x36, 0x23A  # the two tones: a header of 4 bytes, and rows of 32
FIRST_KEY, KEYS, SECOND_KEYS = 0x3C, 16, 2
CLIPS, STOCK_SONGS, STOCK_SONGS_SIZE = 0x27E, 0x17C0A, 0x60E
TOTAL = 0x19000  # a side's share of sound memory
SECTOR = 0x800
ECHO = 0x0F  # Chun-Li's song of the losing cry
TICKS = 96  # of a song's clock in a second
TAPS = 48


class Clip(NamedTuple):
    sample: int
    pitch: float = 1  # as the arcade plays it
    seconds: float = 9  # at most
    level: float = 27  # on average, about Chun-Li's


CRY = "cry"
SAMPLES = {
    "pain": Clip(0x4D),
    CRY: Clip(0x16, seconds=1.0, level=36),
    "kick": Clip(0xD5),
    "throw": Clip(0xC0),
    "win": Clip(0x06),  # the arcade's announcer, with her name
    "leap": Clip(0xB7),
    "spin": Clip(0x52),
    "cyclone": Clip(0xD7),
    "super": Clip(0xAD),
    "burst": Clip(0xB1),
    "jab": Clip(0x25),
    "pistol": Clip(0x7E),
    "katana": Clip(0x47, 0x0D70 / 0x1000),
}
PISTOL, KATANA, LEAP, SPIN, CYCLONE = 0x72, 0x73, 0x74, 0x75, 0x76
# Sound: clip, channel of its side, level. What the game itself asks for is 60 to 63 and
# 6D to 71, and 7F when she is thrown out of a move.
SOUNDS = {
    0x60: ("pain", 1, 0x74),
    0x61: ("pain", 1, 0x78),
    0x62: ("pain", 1, 0x74),
    0x63: (CRY, 1, 0x7D),
    0x64: ("jab", 0, 0x78),
    0x65: ("jab", 0, 0x78),
    0x66: ("kick", 0, 0x78),
    0x67: ("kick", 0, 0x78),
    0x68: ("super", 0, 0x7C),
    0x69: ("burst", 0, 0x7C),
    0x6A: ("throw", 0, 0x7C),
    0x6B: ("kick", 0, 0x7C),
    0x6C: ("throw", 0, 0x7C),
    0x6D: ("win", 0, 0x7B),
    0x6E: ("super", 0, 0x7C),  # a win, and her yell as she continues (EXP-0146)
    0x6F: ("win", 0, 0x7B),
    0x70: ("win", 1, 0x7B),
    0x71: ("win", 1, 0x7B),
    PISTOL: ("pistol", 1, 0x74),
    KATANA: ("katana", 1, 0x74),
    LEAP: ("leap", 0, 0x7C),
    SPIN: ("spin", 0, 0x7C),
    CYCLONE: ("cyclone", 0, 0x7C),
    0x7F: ("pain", 0, 0x78),
}


def signed(data: bytes) -> list[int]:
    return [b - 256 if b > 127 else b for b in data]


def level(data: bytes) -> float:
    return math.sqrt(sum(v * v for v in signed(data)) / len(data))


def louder(data: bytes, target: float) -> bytes:
    """Raise a clip to an average level, with its peaks rounded off"""
    gain = 1.0
    while True:
        wave = [round(127 * math.tanh(gain * v / 127)) for v in signed(data)]
        out = bytes(v & 0xFF for v in wave)
        if gain > 4 or level(out) >= target:
            return out
        gain += 0.05


def half(pcm: bytes) -> bytes:
    """Signed 8-bit sound at half the rate, without what is above the new limit"""
    middle = (TAPS - 1) / 2
    taps = []
    for i in range(TAPS):
        x = (i - middle) * 0.46
        window = 0.54 - 0.46 * math.cos(2 * math.pi * i / (TAPS - 1))
        taps.append((math.sin(math.pi * x) / (math.pi * x) if x else 1) * window)
    # Whole numbers, so that a tie is a tie on each system (EXP-0169).
    taps = [round(t * 2**24) for t in taps]
    scale = sum(taps)
    data = [*[0] * (TAPS // 2), *signed(pcm), *[0] * TAPS]
    out = bytearray()
    for at in range(0, len(pcm), 2):
        value = sum(t * data[at + i] for i, t in enumerate(taps)) / scale
        out.append(max(-128, min(127, round(value))) & 0xFF)
    return bytes(out)


def tuning(key: int, rate: float) -> tuple[int, int]:
    """The base key and fine tune (128 is half a semitone) at which ``key`` plays a clip
    at ``rate``; the chip's own is 44,100 Hz."""
    # shortcut: only the upper half of a semitone, as in the game's files. A rate in the
    # lower half is up to 50 cents flat; hers are not. See if the byte is signed if so.
    steps = 12 * math.log2(rate / 44100)
    base = math.ceil(-steps - 0.004)
    return key + base, min(127, max(0, round((steps + base) * 256)))


def song(bank: int, tone: int, key: int, ticks: int) -> bytes:
    if not 0 < ticks < 256:
        raise ValueError("a clip is too long for one note")
    head = struct.pack(">HHHHHHI", 0x30, 1, 0x10, 8, 0, ticks, 500000)[:16]
    use = 0xB0, 0x20, bank, 0, 0xC0, tone, 0
    return head + bytes([*use, 0xB0, 7, 0x7F, 0, 0, key, 0x7F, ticks, 0, 0x83, 0])


def songs(data: bytes, at: int) -> list[bytes]:
    count = struct.unpack_from(">H", data, at)[0]
    starts = struct.unpack_from(f">{count}I", data, at + 2)
    # The last is as long as the first: both are of one note.
    ends = [*starts[1:], starts[-1] + starts[1] - starts[0]]
    return [data[at + a : at + b] for a, b in zip(starts, ends, strict=True)]


def echo(stock: bytes, bank: int, key: int) -> bytes:
    """Chun-Li's fading losing cry with another bank and key"""
    out = bytearray(stock)
    for at in range(16, len(out) - 2):
        if out[at] in (0xB0, 0xB1) and out[at + 1] == 0x20:
            out[at + 2] = bank
        if out[at] < 2 and out[at + 1] == 0x4B and out[at + 2] == 0x7F:
            out[at + 1] = key
    return bytes(out)


def clips(arcade: Path) -> dict[str, tuple[bytes, float]]:
    """name: the sound and its rate"""
    with zipfile.ZipFile(arcade) as z:
        rom, pcm = z.read("avp.01"), z.read("avp.11m") + z.read("avp.12m")
    table = qsound.parse_sample_table(rom)
    out = {}
    for name, clip in SAMPLES.items():
        row = table[clip.sample]
        data = half(pcm[row.start : row.end])
        rate = qsound.RATE / 2 * clip.pitch
        limit = int(clip.seconds * rate)
        if len(data) > limit:
            fade = limit // 8
            wave = signed(data[:limit])
            for i in range(fade):
                wave[limit - fade + i] = round(wave[limit - fade + i] * (1 - i / fade))
            data = bytes(v & 0xFF for v in wave)
        out[name] = louder(data, clip.level), rate
    return out


def build(
    stock: bytes, sound: dict[str, tuple[bytes, float]]
) -> tuple[bytes, tuple[int, int], dict[str, int]]:
    """(the file, its tones' and songs' lengths, where each clip is), from Chun-Li's"""
    out = bytearray(stock[:CLIPS])
    names = list(sound)
    keys = {}
    for i in range(KEYS + SECOND_KEYS):
        name = names[min(i, len(names) - 1)]
        second = i >= KEYS
        row = SECOND + 4 + 32 * (i - KEYS) if second else VOICE + 4 + 32 * i
        key = FIRST_KEY + (i - KEYS if second else i)
        data, rate = sound[name]
        if name not in keys:
            keys[name] = int(second), key, len(out), len(data)
            out += data + bytes(2 + len(data) % 2)
        _, _, start, size = keys[name]
        like = out[VOICE + 4 : VOICE + 36]  # one that does not loop
        like[0:2] = bytes([key, key])
        struct.pack_into(">I", like, 2, 0x20100000 | start)
        struct.pack_into(">HH", like, 6, size, size)
        like[25:27] = bytes([*tuning(key, rate)])
        out[row : row + 32] = like
    out += bytes(len(out) % 2)
    tones = len(out)
    echoing = songs(stock, STOCK_SONGS)[ECHO]
    tunes, rows = [], bytearray()
    for side in (1, 2):
        for number in range(0x60, 0x80):
            if number not in SOUNDS:
                rows += bytes.fromhex("00ff000000000000")
                continue
            name, channel, level = SOUNDS[number]
            tone, key, _, size = keys[name]
            if name == CRY:
                tune = echo(echoing, side, key)
            else:
                ticks = math.ceil(size / sound[name][1] * TICKS) + 2
                tune = song(side, tone, key, ticks)
            place = channel if side == 1 else 3 + channel
            priority = 8 if name == CRY else 16
            rows += bytes([0, place, side, len(tunes), priority, level, 0, 0])
            tunes.append(tune)
    at = 2 + 4 * len(tunes)
    out += struct.pack(">H", len(tunes))
    for tune in tunes:
        out += struct.pack(">I", at)
        at += len(tune)
    out += b"".join(tunes)
    if len(out) > TOTAL:
        raise ValueError(f"{len(out) - TOTAL} bytes too many for sound memory")
    lengths = tones, len(out) - tones
    out += bytes(-len(out) % SECTOR) + rows
    where = {name: start for name, (_, _, start, _) in keys.items()}
    return bytes(out + bytes(-len(out) % SECTOR)), lengths, where


def main() -> None:
    stock, arcade, out = map(Path, sys.argv[1:4])
    sound = clips(arcade)
    for name, (data, rate) in sound.items():
        print(f"{name:8} {len(data):6} {rate:7.0f} Hz level {level(data):5.1f}")
    data, lengths, _ = build(stock.read_bytes(), sound)
    out.write_bytes(data)
    print(len(data), *map(hex, lengths))


if __name__ == "__main__":
    main()

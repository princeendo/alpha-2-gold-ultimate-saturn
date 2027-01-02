"""Linn's voice file (EXP-0133), with made-up clips only."""

import math
import struct
from importlib import import_module

import pytest

from tools.linn_addon import clips

sounds = import_module("research.experiments.EXP-0133.sounds")


def rate(played: int, base: int, fine: int) -> float:
    return 44100 * 2 ** ((played - base + fine / 256) / 12)


@pytest.mark.parametrize("hz", (10094, 11025, 12019, 22050))
def test_tuning_gives_the_clip_its_own_rate(hz: int) -> None:
    base, fine = sounds.tuning(0x40, hz)
    assert 0 <= fine <= 127
    assert abs(12 * math.log2(rate(0x40, base, fine) / hz)) < 0.02


def test_songs_reads_back_what_song_writes() -> None:
    tunes = [sounds.song(1, 0, 0x3C + i, 20 + i) for i in range(3)]
    data, at = struct.pack(">H", 3), 14
    for tune in tunes:
        data += struct.pack(">I", at)
        at += len(tune)
    assert sounds.songs(data + b"".join(tunes), 0) == tunes


def test_a_note_longer_than_a_byte_is_refused() -> None:
    with pytest.raises(ValueError, match="too long"):
        sounds.song(1, 0, 0x3C, 256)


def test_half_keeps_low_sound_and_drops_what_would_fold_back() -> None:
    def tone(step: float) -> bytes:
        return bytes(round(100 * math.sin(step * i)) & 0xFF for i in range(2000))

    low, high = clips.half(tone(0.2)), clips.half(tone(math.pi * 0.8))
    assert len(low) == 1000
    assert clips.level(low[50:-50]) > 65
    assert clips.level(high[50:-50]) < 3


def test_louder_reaches_the_level_without_wrapping() -> None:
    quiet = bytes(round(20 * math.sin(0.3 * i)) & 0xFF for i in range(1000))
    loud = clips.louder(quiet, 27)
    assert 27 <= clips.level(loud) < 30
    for a, b in zip(clips.signed(quiet), clips.signed(loud), strict=True):
        assert a * b >= 0

"""Synthetic checks for the EXP-0127 QSound tables (LIN-001)."""

import wave
from importlib import import_module
from pathlib import Path

aq = import_module("research.experiments.EXP-0127.avsp_qsound")


def test_sample_table_reads_little_endian_and_stops_at_a_bad_row() -> None:
    rom = bytearray(0x10000)
    rom[0x8000:0x8008] = bytes([1, 0x00, 0x80, 0x98, 0xFB, 0xA4, 0xFB, 0x48])
    rom[0x8008:0x8010] = bytes([0x40, 0, 0, 1, 0, 2, 0, 0x3C])  # past the 4 MiB
    got = aq.parse_sample_table(bytes(rom))
    assert got == [aq.QSoundSample(0, 0x18000, 0x1FB98, 0x1FBA4, 0x48)]


def test_wav_is_unsigned_and_clamped_to_the_pcm(tmp_path: Path) -> None:
    sample = aq.QSoundSample(0, 1, 2, 99, 0x3C)
    path = tmp_path / "s.wav"
    aq.export_wav(bytes([0, 0x80, 0x00, 0x7F]), sample, path)
    with wave.open(str(path)) as w:
        assert (w.getnchannels(), w.getsampwidth()) == (1, 1)
        assert w.getframerate() == aq.RATE
        assert w.readframes(9) == bytes([0x00, 0x80, 0xFF])


def test_commands_give_class_priority_and_channels() -> None:
    rom = bytearray(0x20000)
    rom[0x9000:0x9002] = b"\0\2"
    rom[0x9006 + 4 : 0x9006 + 7] = b"\x01\x00\x00"  # command 1; command 0 is null
    rom[0x10000] = 6
    rom[0x10001 + 2 * 12 : 0x10001 + 2 * 12 + 2] = b"\x01\x23"
    assert aq.commands(bytes(rom)) == {1: ("sfx", 6, [12], 0x10000)}

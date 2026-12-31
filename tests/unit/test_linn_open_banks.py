"""The MIDI file that FluidSynth gets has a tick for each sample (LIN-014)."""

import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "assets/linn_ending/music")
)
open_banks = import_module("open_banks")


def test_events_keep_their_sample_and_the_file_its_length() -> None:
    data = open_banks.midi([[100, 0x90, 60, 90], [-24_000, 0xC0, 27, 0]])
    assert data[12:14] == (24_000).to_bytes(2, "big")
    track = data[22:]
    assert track[7:10] == b"\0\xc0\x1b"  # at once, and one byte of data
    assert track[10:16] == b"\x81\xbc\x24\x90\x3c\x5a"  # 24,100 ticks later
    assert track[-3:] == b"\xff\x2f\0"

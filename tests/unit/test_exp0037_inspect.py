"""Synthetic checks for the EXP-0037 patcher-output inspector's CUE reading."""

from importlib import import_module

inspect = import_module("research.experiments.EXP-0037.inspect_output")

STOCK = """FILE "Disc (Track 1).bin" BINARY
  TRACK 01 MODE1/2352
    INDEX 01 00:00:00
FILE "Disc (Track 2).bin" BINARY
  TRACK 02 AUDIO
    INDEX 00 00:00:00
    INDEX 01 00:02:00
"""

MERGED = """FILE "Disc.bin" BINARY
  TRACK 01 MODE1/2352
    INDEX 01 00:00:00
  TRACK 02 AUDIO
    INDEX 00 00:10:00
    INDEX 01 00:12:00
"""


def test_msf_counts_frames() -> None:
    assert inspect.msf("00:02:00") == 150
    assert inspect.msf("01:00:74") == 4574


def test_separate_files_span_to_each_end() -> None:
    tracks = inspect.parse_cue(STOCK)
    assert [(t.number, t.mode, t.file) for t in tracks] == [
        (1, "MODE1/2352", "Disc (Track 1).bin"),
        (2, "AUDIO", "Disc (Track 2).bin"),
    ]
    sizes = {"Disc (Track 1).bin": 2352 * 1000, "Disc (Track 2).bin": 2352 * 400}
    assert inspect.track_spans(tracks, sizes) == [(0, 1000), (150, 400)]


def test_a_merged_file_ends_each_track_at_the_next_pregap() -> None:
    tracks = inspect.parse_cue(MERGED)
    assert tracks[1].indexes == {0: 750, 1: 900}
    assert inspect.track_spans(tracks, {"Disc.bin": 2352 * 1200}) == [
        (0, 750),
        (900, 1200),
    ]

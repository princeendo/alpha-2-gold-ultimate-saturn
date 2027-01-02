"""Linn's theme in the game: the music of the arcade's first stage (LIN-007, EXP-0133).

The add-on tool's code cuts it from a recording at the sound chip's own rate. Discs up
to EXP-0169 had one cut from a recording at 48 kHz, which is not the same file on each
system (EXP-0171).
"""

from tools.linn_addon.theme import NAMES, cut

__all__ = ("ASKED", "CUE", "NAMES", "TEMPLATES", "cut")
ASKED, CUE = 0x3C, 0x3F  # the last cue the game takes, and the files' number
TEMPLATES = ("S3C0.MUS;1", "S3C1.MUS;1")

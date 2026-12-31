"""The tune of Linn's ending, from a recording of one's own (LIN-012, EXP-0147).

The game refuses a cue above 3C and all up to it are taken, so her ending asks for
Ryu's, which is one file and plays once, and the number is changed as the file is named.
"""

from importlib import import_module
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

encoder = import_module("research.experiments.EXP-0006.build_cue")

ASKED, CUE = 0x20, 0x40  # the cue asked for, and the file's number
CHANGE = 20  # frames between two pictures, which the tune does not wait for
NAME, TEMPLATE = "S400.MUS", "S200.MUS;1"


def render(wav: Path) -> bytes:
    """The whole of a 48 kHz stereo PCM16 file, at 32 kHz, in whole blocks"""
    rate, samples = wavfile.read(wav)
    if rate != 48_000 or samples.dtype != np.int16 or samples.shape[1:] != (2,):
        raise ValueError(f"{wav} is not 48 kHz stereo PCM16")
    # The game plays a file's first channel on the right (EXP-0133).
    audio = signal.resample_poly(samples[:, ::-1].astype(np.float64), 2, 3, axis=0)
    audio, _ = encoder.limit(audio, False)
    short = -len(audio) % encoder.BLOCK
    return encoder.encode(np.pad(audio, ((0, short), (0, 0))))

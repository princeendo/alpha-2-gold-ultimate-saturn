"""Arrangement-tolerant match of a Saturn MUS against XvSF cues (CAM-022).

usage: chroma_match.py SWEEP-DIR MUS [--from S] [--span S]

Builds 12-bin chromagrams (STFT 4,096 at 8 kHz, hop 1,024, 55-2,000 Hz,
each frame normalised) of SPAN seconds of MUS from FROM and of each cue's
recording after its injection at 15.1 s. Scores = the best mean cosine over
every time offset and all 12 transpositions. Waveform correlation
(match_cues.py) finds encodes; this finds the same melody and harmony when the
instruments, mix or key differ. Highest first.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match_cues

RATE, FFT, HOP, CUE_AT = 8000, 4096, 1024, 15.1


def chroma(mono: np.ndarray) -> np.ndarray:
    freqs, _, z = signal.stft(mono, RATE, nperseg=FFT, noverlap=FFT - HOP)
    power = np.abs(z) ** 2
    keep = (freqs >= 55) & (freqs <= 2000)
    pitch = np.round(12 * np.log2(freqs[keep] / 440.0)).astype(int) % 12
    out = np.zeros((12, power.shape[1]))
    np.add.at(out, pitch, power[keep])
    return out / np.maximum(np.linalg.norm(out, axis=0), 1e-9)


def best(query: np.ndarray, target: np.ndarray) -> tuple[float, int, float]:
    frames = query.shape[1]
    top = (0.0, 0, 0.0)
    for shift in range(12):
        rolled = np.roll(query, shift, axis=0)
        for start in range(0, target.shape[1] - frames + 1):
            score = float(
                np.mean(np.sum(rolled * target[:, start : start + frames], 0))
            )
            if score > top[0]:
                top = (score, shift, start * HOP / RATE)
    return top


def to_mono8k(audio: np.ndarray, rate: int) -> np.ndarray:
    return match_cues.compare_stream.resample(audio.astype(np.float64), rate).mean(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sweep", type=Path)
    parser.add_argument("mus", type=Path)
    parser.add_argument("--from", dest="start", type=float, default=0.0)
    parser.add_argument("--span", type=float, default=12.0)
    args = parser.parse_args()
    music = match_cues.read_mus(args.mus)
    a = round(args.start * match_cues.RATE)
    b = a + round(args.span * match_cues.RATE)
    query = chroma(to_mono8k(music[a:b], match_cues.RATE))
    rows = []
    for wav in sorted(args.sweep.glob("*/run.wav")):
        rate, audio = wavfile.read(wav)
        target = chroma(to_mono8k(audio[round(CUE_AT * rate) :], rate))
        if target.shape[1] >= query.shape[1]:
            rows.append((*best(query, target), wav.parent.name))
    for score, shift, at, cue in sorted(rows, reverse=True):
        print(f"{cue}  {score:.3f}  shift {shift:2d}  at {at:6.2f} s")


if __name__ == "__main__":
    main()

"""Score recorded XvSF cues against a Saturn MUS stream (CAM-022, EXP-0057).

usage: match_cues.py SWEEP-DIR MUS [MUS...] [--span S] [--starts T,T,...]

For each MUS file (a stereo 32 kHz Saturn stream, two 2,048-sample channel
planes per block, as in EXP-0004), cuts SPAN-second excerpts at STARTS and
scores each against every SWEEP-DIR/*/run.wav with the EXP-0004 normalised
correlation at 8 kHz (both channels averaged). Prints, per cue, the best
score and its recording time for every excerpt, highest mean first.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0004"))
import compare_stream

RATE = 32000


def read_mus(path: Path) -> np.ndarray:
    samples = np.frombuffer(path.read_bytes(), dtype=">i2").astype(np.float64)
    planes = compare_stream.PLANE_SAMPLES
    return samples.reshape(-1, 2, planes).transpose(0, 2, 1).reshape(-1, 2)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sweep", type=Path)
    parser.add_argument("mus", type=Path, nargs="+")
    parser.add_argument("--span", type=float, default=3.0)
    parser.add_argument("--starts", default="0.5,2,10,20,40")
    args = parser.parse_args()
    starts = [float(t) for t in args.starts.split(",")]

    excerpts = []
    for path in args.mus:
        music = read_mus(path)
        for start in starts:
            a, b = round(start * RATE), round((start + args.span) * RATE)
            if b <= len(music):
                excerpt = compare_stream.resample(music[a:b], RATE)
                excerpts.append((f"{path.stem}@{start:g}", excerpt))

    rows = []
    for wav in sorted(args.sweep.glob("*/run.wav")):
        rate, audio = wavfile.read(wav)
        recorded = compare_stream.resample(audio.astype(np.float64), rate)
        found = []
        for _, excerpt in excerpts:
            if np.ptp(excerpt) == 0 or len(excerpt) > len(recorded):
                found.append((0.0, 0.0))
                continue
            left = compare_stream.correlation(recorded[:, 0], excerpt[:, 0])
            right = compare_stream.correlation(recorded[:, 1], excerpt[:, 1])
            scores = (left + right) / 2
            peak = int(np.argmax(scores))
            found.append((float(scores[peak]), peak / compare_stream.ANALYSIS_RATE))
        rows.append((np.mean([s for s, _ in found]), wav.parent.name, found))

    print("cue  mean  " + "  ".join(name for name, _ in excerpts))
    for mean, cue, found in sorted(rows, reverse=True):
        cells = "  ".join(f"{s:.3f}@{t:.2f}" for s, t in found)
        print(f"{cue}  {mean:.3f}  {cells}")


if __name__ == "__main__":
    main()

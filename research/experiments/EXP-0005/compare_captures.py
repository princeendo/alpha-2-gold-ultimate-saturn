"""Find where a recorded PCM excerpt recurs in another stereo WAV."""

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0004"))
from compare_stream import ANALYSIS_RATE, correlation, resample


def read_mono(path: Path) -> np.ndarray:
    rate, audio = wavfile.read(path)
    if audio.ndim != 2 or audio.shape[1] != 2:
        raise ValueError(f"expected stereo recording: {path}")
    return resample(audio.astype(np.float64).mean(axis=1), rate)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("recording", type=Path)
    parser.add_argument("offset", type=float, help="reference excerpt start in seconds")
    parser.add_argument("span", type=float, help="reference excerpt length in seconds")
    parser.add_argument("--from", dest="start", type=float, default=0)
    parser.add_argument("--to", dest="end", type=float)
    args = parser.parse_args()

    reference = read_mono(args.reference)
    recording = (
        reference if args.reference == args.recording else read_mono(args.recording)
    )
    begin = round(args.offset * ANALYSIS_RATE)
    end = begin + round(args.span * ANALYSIS_RATE)
    start = round(args.start * ANALYSIS_RATE)
    stop = len(recording) if args.end is None else round(args.end * ANALYSIS_RATE)
    if not 0 <= begin < end <= len(reference):
        parser.error("excerpt must fall inside the reference")
    if not 0 <= start < stop <= len(recording) or stop - start < end - begin:
        parser.error(
            "search interval must fit inside the recording and hold the excerpt"
        )

    excerpt = reference[begin:end]
    search = recording[start:stop]
    scores = correlation(search, excerpt)
    # Ignore silence and low-level dither that can give spuriously high scores.
    energy = np.r_[0, np.cumsum(search**2)]
    window_energy = energy[len(excerpt) :] - energy[: -len(excerpt)]
    scores[window_energy < 0.01 * np.dot(excerpt, excerpt)] = -np.inf
    spacing = ANALYSIS_RATE // 2
    print("position (s)     delay (s)   correlation")
    for _ in range(3):
        index = int(scores.argmax())
        if not np.isfinite(scores[index]):
            break
        time = (index + start) / ANALYSIS_RATE
        print(f"{time:12.4f} {time - args.offset:13.4f} {scores[index]:13.4f}")
        scores[max(0, index - spacing) : index + spacing + 1] = -np.inf


if __name__ == "__main__":
    main()

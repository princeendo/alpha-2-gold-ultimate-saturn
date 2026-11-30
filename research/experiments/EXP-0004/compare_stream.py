"""Compare a Saturn MUS excerpt with a recorded stereo WAV."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

PLANE_SAMPLES = 2048
ANALYSIS_RATE = 8000


def read_music(catalog_path: Path, filename: str) -> np.ndarray:
    catalog = json.loads(catalog_path.read_text())
    entry = next(
        (item for item in catalog["files"] if item["path"] == f"{filename};1"), None
    )
    if entry is None:
        raise ValueError(f"file missing from catalog: {filename}")

    size = entry["size_bytes"]
    if size % (PLANE_SAMPLES * 4):
        raise ValueError(f"file does not contain whole stereo blocks: {filename}")
    with Path(catalog["track"]).open("rb") as track:
        track.seek(entry["lsn"] * 2352)
        payload = b"".join(track.read(2352)[16:2064] for _ in range(size // 2048))
    if hashlib.sha256(payload).hexdigest() != entry["sha256"]:
        raise ValueError(f"disc extent differs from catalog: {filename}")

    samples = np.frombuffer(payload, dtype=">i2").astype(np.float64)
    # Convert each block's two contiguous channel planes to stereo frames.
    return samples.reshape(-1, 2, PLANE_SAMPLES).transpose(0, 2, 1).reshape(-1, 2)


def resample(samples: np.ndarray, source_rate: int) -> np.ndarray:
    divisor = math.gcd(source_rate, ANALYSIS_RATE)
    return signal.resample_poly(
        samples, ANALYSIS_RATE // divisor, source_rate // divisor, axis=0
    )


def correlation(recording: np.ndarray, reference: np.ndarray) -> np.ndarray:
    count = len(reference)
    centered = reference - reference.mean()
    reference_power = np.dot(centered, centered)
    if reference_power <= 0:
        raise ValueError("choose an excerpt with audible content")
    cumulative = np.r_[0, np.cumsum(recording)]
    squares = np.r_[0, np.cumsum(recording**2)]
    window_sum = cumulative[count:] - cumulative[:-count]
    window_power = squares[count:] - squares[:-count] - window_sum**2 / count
    numerator = signal.correlate(recording, centered, mode="valid", method="fft")
    return numerator / np.sqrt(reference_power * np.maximum(window_power, 1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("wav", type=Path)
    parser.add_argument("file")
    parser.add_argument("start", type=float, help="excerpt start in the MUS file")
    parser.add_argument("span", type=float, help="excerpt length in seconds")
    parser.add_argument("--rate", type=int, default=32000, help="MUS playback rate")
    parser.add_argument("--peaks", type=int, default=3)
    args = parser.parse_args()
    if args.rate <= 0 or args.peaks <= 0:
        parser.error("rate and peaks must be positive")

    music = read_music(args.catalog, args.file)
    start = round(args.start * args.rate)
    end = start + round(args.span * args.rate)
    if not 0 <= start < end <= len(music):
        parser.error("excerpt must fall within the MUS file")

    recording_rate, audio = wavfile.read(args.wav)
    if audio.ndim != 2 or audio.shape[1] != 2:
        parser.error("recording must contain two audio channels")
    recorded = resample(audio.astype(np.float64), recording_rate)
    reference = resample(music[start:end], args.rate)
    if not 1 < len(reference) <= len(recorded):
        parser.error("excerpt must fit inside the recording")

    left = correlation(recorded[:, 0], reference[:, 0])
    right = correlation(recorded[:, 1], reference[:, 1])
    scores = (left + right) / 2
    print("excerpt at (s)    file zero (s)     left    right")
    min_spacing = ANALYSIS_RATE // 2
    for _ in range(args.peaks):
        index = int(scores.argmax())
        if not np.isfinite(scores[index]):
            break
        at = index / ANALYSIS_RATE
        print(
            f"{at:14.5f} {at - args.start:16.5f} {left[index]:8.4f} {right[index]:8.4f}"
        )
        scores[max(index - min_spacing, 0) : index + min_spacing + 1] = -np.inf


if __name__ == "__main__":
    main()

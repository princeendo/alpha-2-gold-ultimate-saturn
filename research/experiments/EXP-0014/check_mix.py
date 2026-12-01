"""Check native Soul Spark, stock Lariat, and the overlapping stage music."""

import argparse
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy.io import wavfile

VOICE = "8a9cb1887b90a670afb329784d33db02190cfbac91c77474cb95a17859ada246"
PROJECTILE = "4d676b43e406a730c38dfa063e023b252d2892f6e9b55d7b5e5f01a5aa81186e"
LARIAT = "742d1b9b22d2eac8bc4110de3fb6f6dc87c6365e6972940f0b4785ab7e31dfd3"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rose_side", type=int, choices=(1, 2))
    parser.add_argument("catalog", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("wav", type=Path)
    parser.add_argument("--music", required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0008"))
    samples = import_module("verify_samples")
    music = import_module("research.experiments.EXP-0004.compare_stream")
    events = [
        dict(field.split("=", 1) for field in line.split()[1:])
        for line in args.trace.read_text().splitlines()
        if line.startswith("GOLD_SCSP_KEYON ")
    ]
    calls = [event for event in events if event["sha256"] == VOICE]
    shots = [event for event in events if event["sha256"] == PROJECTILE]
    if len(calls) != 2 or len(shots) != 2:
        raise ValueError("expected two complete native Soul Sparks")
    for call, shot in zip(calls, shots, strict=True):
        start, release = int(call["sample"]), int(shot["sample"])
        if not any(
            item["sha256"] == LARIAT and start < int(item["sample"]) < release
            for item in events
        ):
            raise ValueError("Zangief's Lariat did not start during the call")
        if (call["regs"][32:36], shot["regs"][32:36]) != ("7156", "7000"):
            raise ValueError("unexpected Rose pitch word")
        pan = "f500" if args.rose_side == 1 else "e700"
        if (call["regs"][44:48], shot["regs"][44:48]) != (pan, pan):
            raise ValueError("unexpected Rose pan and send")
        print(f"SCSP call {start}, projectile after {(release - start) / 44100:.3f} s")

    source = samples.read_rose_banks(args.catalog)
    call_pcm = samples.find_sample(calls[0], source)
    call_wav = samples.playback(calls[0], call_pcm)
    template = music.resample(call_wav[:9000], 48000)
    raw_rate, raw = wavfile.read(args.wav)
    recording = music.resample(raw.astype(float), raw_rate)
    rate = music.ANALYSIS_RATE
    stereo = music.resample(music.read_music(args.catalog, args.music), 32000)

    # A quiet excerpt fixes the stage body's phase before the two shots.
    cue_excerpt = stereo[8 * rate : 9 * rate]
    scores = np.stack(
        [music.correlation(recording[:, ch], cue_excerpt[:, ch]) for ch in (0, 1)]
    )
    peak = int(scores.mean(axis=0).argmax())
    if np.min(scores[:, peak]) < 0.4:
        raise ValueError("the stage body reference did not align in both channels")
    body = peak - 8 * rate
    begin = body + 8 * rate
    end = body + 40 * rate
    scores = music.correlation(recording[begin:end, args.rose_side - 1], template)
    peaks = []
    for _ in range(2):
        best = int(scores.argmax())
        peaks.append((begin + best, scores[best]))
        scores[max(0, best - rate) : best + rate] = -np.inf
    if min(score for _, score in peaks) < 0.45:
        raise ValueError("the two mirror calls did not match the recording")
    for onset, score in sorted(peaks):
        # The effect and Lariat have both started at 0.28 s in these replays.
        start = onset + round(0.28 * rate)
        count = round(0.30 * rate)
        radius = round(0.008 * rate)
        data = stereo[start - body : start - body + count]
        window = recording[start - radius : start + count + radius]
        combined = np.stack(
            [music.correlation(window[:, ch], data[:, ch]) for ch in (0, 1)]
        )
        best = int(combined.mean(axis=0).argmax())
        print(
            f"WAV call {onset / rate:.4f}s r={score:.3f}; "
            f"BGM overlap L/R {combined[0, best]:.3f}/{combined[1, best]:.3f}, "
            f"phase adjustment {(best - radius) * 1000 / rate:+.2f} ms"
        )


if __name__ == "__main__":
    main()

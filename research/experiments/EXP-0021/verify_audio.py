"""Verify Gen's stereo stream, round transition, and matched non-music events."""

import argparse
import hashlib
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy.io import wavfile

stream = import_module("research.experiments.EXP-0004.compare_stream")
RATE = stream.ANALYSIS_RATE
CUES = {
    "saturn": ("S120.MUS", "S121.MUS", 51.96),
    "arcade": ("S3D0.MUS", "S3D1.MUS", 50.49),
}


def audio_file(folder: Path) -> np.ndarray:
    rate, audio = wavfile.read(folder / "run.wav")
    return stream.resample(audio.astype(float), rate)


def align(audio, template, offset, bounds):
    source = round(offset * RATE)
    count = RATE // 2
    first, last = (round((bound + offset) * RATE) for bound in bounds)
    scores = np.stack(
        [
            stream.correlation(
                audio[first : last + count, channel],
                template[source : source + count, channel],
            )
            for channel in (0, 1)
        ]
    )
    peak = int(scores.mean(axis=0).argmax())
    return (first + peak - source) / RATE, tuple(float(x) for x in scores[:, peak])


def non_music_events(log: Path) -> list[tuple[str, ...]]:
    events = []
    for line in log.read_text().splitlines():
        if not line.startswith("GOLD_SCSP_KEYON "):
            continue
        fields = dict(item.split("=", 1) for item in line.split()[1:])
        seconds = int(fields["sample"]) / 44100
        if 52.5 <= seconds < 71 and int(fields["start"], 16) < 0x78000:
            registers = fields["regs"]
            events.append(
                (fields["sha256"], fields["bytes"], registers[32:36], registers[44:48])
            )
    return events


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("mode", choices=CUES)
    parser.add_argument("loop_replay", type=Path)
    parser.add_argument("round_replay", type=Path)
    args = parser.parse_args()

    intro_file, body_file, expected_period = CUES[args.mode]
    intro, body = (
        stream.resample(stream.read_music(args.catalog, name), 32000)
        for name in (intro_file, body_file)
    )
    long_audio = audio_file(args.loop_replay)
    intro_time, intro_scores = align(long_audio, intro, 2.5, (50.35, 51.05))
    body_time, body_scores = align(long_audio, body, 5.25, (57.2, 59.3))
    repeat_time, repeat_scores = align(long_audio, body, 5.25, (107.0, 111.75))
    period = repeat_time - body_time
    if min(*intro_scores, *body_scores, *repeat_scores) < 0.42:
        raise ValueError("intro, resumed body, or repeat does not match in stereo")
    if abs(period - expected_period) > 0.03:
        raise ValueError(f"unexpected body repeat period {period:.4f}s")

    round_audio = audio_file(args.round_replay)
    origin, _ = align(round_audio, body, 5.25, (57.4, 58.8))
    bounds = origin - 0.015, origin + 0.015
    phase, round_scores = align(round_audio, body, 27.5, bounds)
    _, quit_scores = align(round_audio, body, 31, bounds)
    if min(round_scores) < 0.40 or max(map(abs, quit_scores)) > 0.15:
        raise ValueError("round two or pause before Quit did not match")

    events = non_music_events(args.loop_replay / "mednafen.log")
    if len(events) != 9:
        raise ValueError("expected the nine non-music events in the matched replay")
    print(f"{intro_file} at {intro_time:.4f}s, scores {intro_scores}")
    print(f"{body_file} resume origin {body_time:.4f}s, scores {body_scores}")
    print(f"repeat period {period:.4f}s, scores {repeat_scores}")
    print(
        f"round two phase delta {(phase - origin) * 1000:.2f}ms, scores {round_scores}"
    )
    print(f"pause before Quit scores {quit_scores}")
    digest = hashlib.sha256(repr(events).encode()).hexdigest()
    print(f"nine non-music events SHA-256 {digest}")


if __name__ == "__main__":
    main()

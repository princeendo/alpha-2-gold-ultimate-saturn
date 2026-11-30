"""Match Rose's SCSP samples to the pinned disc and the stock recording."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from compare_audio import best_match, residual
from scipy.signal import resample_poly


def sound_events(trace: Path) -> list[dict[str, str]]:
    elapsed = 0
    events = []
    for line in trace.read_text().splitlines():
        if line.startswith("REPLAY_KEY "):
            elapsed = int(line.split()[1])
        in_shot = 4800 <= elapsed <= 5350 or 8300 <= elapsed <= 8950
        if in_shot and line.startswith("GOLD_SCSP_KEYON "):
            events.append(dict(field.split("=", 1) for field in line.split()[1:]))
    if len(events) != 4:
        raise ValueError(f"expected two key-ons per shot: {trace}")
    for first, second in zip(events[:2], events[2:], strict=True):
        if any(first[field] != second[field] for field in ("sha256", "regs")):
            raise ValueError(f"second shot selected different PCM or settings: {trace}")
    return events[:2]


def read_rose_banks(catalog_path: Path) -> dict[str, bytes]:
    catalog = json.loads(catalog_path.read_text())
    banks: dict[str, bytes] = {}
    with Path(catalog["track"]).open("rb") as track:
        for entry in catalog["files"]:
            name = entry["path"]
            if name not in ("PL090.SET;1", "PL091.SET;1"):
                continue
            data = bytearray()
            sectors = (entry["size_bytes"] + 2047) // 2048
            for lsn in range(entry["lsn"], entry["lsn"] + sectors):
                track.seek(lsn * 2352 + 16)
                data.extend(track.read(2048))
            payload = bytes(data[: entry["size_bytes"]])
            if hashlib.sha256(payload).hexdigest() != entry["sha256"]:
                raise ValueError(f"disc file differs from catalog: {name}")
            banks[name] = payload
    return banks


def find_sample(event: dict[str, str], banks: dict[str, bytes]) -> bytes:
    prefix = bytes.fromhex(event["prefix"])
    length = int(event["bytes"])
    matches = []
    for name, data in banks.items():
        offset = data.find(prefix)
        while offset >= 0:
            sample = data[offset : offset + length]
            if hashlib.sha256(sample).hexdigest() == event["sha256"]:
                matches.append((name, offset, sample))
            offset = data.find(prefix, offset + 1)
    if len(matches) != 1:
        raise ValueError(f"expected one disc match for {event['sha256']}")
    name, offset, sample = matches[0]
    print(f"{name} + {offset:#x}, {length} bytes, SHA-256 {event['sha256']}")
    return sample


def playback(event: dict[str, str], sample: bytes) -> np.ndarray:
    words = [int(event["regs"][i : i + 4], 16) for i in range(0, 64, 4)]
    if words[0] & 0x3F0 != 0x10 or words[8] & 0x8000 or words[9]:
        raise ValueError("expected linear signed 8-bit one-shot PCM without LFO")
    pitch = words[8]
    fraction = pitch & 0x7FF
    octave = (pitch >> 11) & 0xF
    step = ((0x400 ^ fraction) << (octave ^ 8)) >> 4
    positions = np.arange(len(sample) * 16384 // step) * step
    pcm = np.frombuffer(sample, dtype=np.int8).astype(np.float64)
    index = positions >> 14
    fraction_64 = (positions >> 8) & 63
    audio = (
        pcm[index] * (64 - fraction_64)
        + pcm[np.minimum(index + 1, len(pcm) - 1)] * fraction_64
    ) / 64
    pan = (words[11] >> 8) & 0x1F
    level = words[11] >> 13
    print(
        f"  pitch={pitch:#06x}, PCM rate={44100 * step / 16384:.2f} Hz,"
        f" pan={pan:#04x}, level={level}"
    )
    return resample_poly(audio, 160, 147)


def locate(
    recording: np.ndarray, reference: np.ndarray, start: float, end: float, count: float
) -> tuple[int, float, float]:
    first, last, length = (round(value * 48000) for value in (start, end, count))
    excerpt = reference[:length]
    offset, score = best_match(excerpt, recording[first : last + length])
    onset = first + offset
    gain = float(recording[onset : onset + length] @ excerpt / (excerpt @ excerpt))
    return onset, score, gain


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("side", type=int, choices=(1, 2))
    parser.add_argument("catalog", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("action", type=Path)
    parser.add_argument("control", type=Path)
    args = parser.parse_args()
    rate, difference = residual(args.action, args.control)
    if rate != 48000:
        raise ValueError("expected a 48 kHz recording")
    banks = read_rose_banks(args.catalog)
    voice, effect = [
        playback(event, find_sample(event, banks)) for event in sound_events(args.trace)
    ]
    signal = difference[:, args.side - 1]
    for expected in (4.69, 8.06):
        onset, call_score, gain = locate(
            signal, voice, expected - 0.08, expected + 0.12, 0.19
        )
        remainder = signal.copy()
        remainder[onset : onset + len(voice)] -= voice * gain
        effect_onset, effect_score, _ = locate(
            remainder, effect, expected + 0.12, expected + 0.40, 0.45
        )
        print(
            f"  call {onset / rate:.5f}s r={call_score:.4f},"
            f" effect {effect_onset / rate:.5f}s r={effect_score:.4f}"
        )


if __name__ == "__main__":
    main()

"""Build a private Gen cue trial from the pinned Gold disc and isolated WAV."""

import argparse
import hashlib
import shutil
import struct
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

from tools.disc import build_noop
from tools.disc.hash_source import identify_source

WAV_HASH = "dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59"
SOURCE_RATE = 48_000
SECTOR = 2352
USER = 2048
BLOCK = 2048  # samples per channel
INTRO_BLOCKS = 60
BODY_BLOCKS = 789
WAV_START = 805_200
WAV_PERIOD = 2_422_273
# (pinned WAV SHA-256, cue onset sample, intro blocks, body blocks, period in
# source samples). The body is one period resampled to whole blocks.
GEN = (WAV_HASH, WAV_START, INTRO_BLOCKS, BODY_BLOCKS, WAV_PERIOD)
DIRECTORY_LBA = 26
STREAMS = (
    (b"S120.MUS;1", 1408, 98_438, 589_824),
    (b"S121.MUS;1", 1452, 98_726, 6_651_904),
)


def encode(samples):
    return (
        np.rint(samples)
        .clip(-32768, 32767)
        .astype(">i2")
        .reshape(-1, BLOCK, 2)
        .transpose(0, 2, 1)
        .tobytes()
    )


class Clipping(ValueError):
    pass


# Peak limiter (BGM-003, EXP-0033): ceiling -0.1 dBFS, linked stereo, gain
# reduction held for 2 ms either side of each over and smoothed over the
# same span, so it starts and ends gradually and never exceeds the needed gain.
CEILING = 32767 * 10 ** (-0.1 / 20)
HOLD = 64  # samples at 32 kHz


def limit(part, wrap):
    """Limit a stereo part to CEILING; wrap=True treats it as a loop."""
    need = np.minimum(1.0, CEILING / np.maximum(np.abs(part).max(axis=1), 1e-9))
    if need.min() >= 1.0:
        return part, need
    span = 2 * HOLD + 1
    padded = np.pad(need, 2 * HOLD, mode="wrap" if wrap else "edge")
    held = np.lib.stride_tricks.sliding_window_view(padded, span).min(axis=1)
    window = np.hanning(span + 2)[1:-1]
    gain = np.convolve(held, window / window.sum(), mode="valid")
    return part * gain[:, None], gain


def apply_gain(parts, gain_db, limiter=False, loops=None):
    """Scale each part by gain_db.

    Without the limiter, raise Clipping if a rounded sample overflows. With
    it, limit each part to CEILING; ``loops`` marks the parts that repeat.
    """
    scale = 10 ** (gain_db / 20)
    parts = [part * scale for part in parts]
    if limiter:
        loops = loops or [False] * len(parts)
        return [limit(part, wrap)[0] for part, wrap in zip(parts, loops, strict=True)]
    over = sum(
        int(((np.rint(part) > 32767) | (np.rint(part) < -32768)).sum())
        for part in parts
    )
    if over:
        peak = max(np.abs(part).max() for part in parts)
        raise Clipping(
            f"gain {gain_db:+.2f} dB would clip {over} samples "
            f"(peak {20 * np.log10(peak / 32768):+.2f} dBFS)"
        )
    return parts


def render(wav, gain_db=0.0, limiter=False, cue=GEN, right_first=False):
    """Encode the intro and body payloads of ``cue`` (default Gen's).

    ``gain_db`` (BGM-003, EXP-0033) scales the resampled PCM before
    encoding. The default 0.0 reproduces the EXP-0006 payloads. Without
    ``limiter``, a gain that would put any rounded sample outside the 16-bit
    range raises Clipping. With it, peaks above CEILING are limited, the
    body as a loop. The game plays a file's first channel on the right
    (LIN-007, EXP-0133), so ``right_first`` keeps the recording's sides. The
    builder uses it for every theme since EXP-0145; discs up to 0.7.9 are mirrored.
    """
    wav_hash, wav_start, intro_blocks, body_blocks, wav_period = cue
    if identify_source(wav, "isolated cue").sha256 != wav_hash:
        raise ValueError("WAV differs from the pinned recording")
    rate, samples = wavfile.read(wav)
    if rate != SOURCE_RATE or samples.dtype != np.int16 or samples.shape[1:] != (2,):
        raise ValueError("expected 48 kHz stereo PCM16")
    if right_first:
        samples = samples[:, ::-1]
    context = 2400
    split = intro_blocks * BLOCK
    length = body_blocks * BLOCK
    end = wav_start + split * 3 // 2 + wav_period
    audio = signal.resample_poly(
        samples[wav_start - context : end + context].astype(np.float64), 2, 3, axis=0
    )
    origin = context * 2 // 3
    source_cut = origin + split
    intro = audio[origin:source_cut]
    positions = source_cut + np.arange(length) * (wav_period * 2 / 3 / length)
    grid = np.arange(len(audio))
    body = np.column_stack(
        [np.interp(positions, grid, audio[:, ch]) for ch in range(2)]
    )

    # End on the waveform immediately before the loop start. The first pass
    # still enters from the original intro without a splice at that boundary.
    blend = 320
    weight = ((1 - np.cos(np.linspace(0, np.pi, blend))) / 2)[:, None]
    body[-blend:] += weight * (audio[source_cut - blend : source_cut] - body[-blend:])
    if gain_db:
        intro, body = apply_gain((intro, body), gain_db, limiter, [False, True])
    return encode(intro), encode(body)


def both_endian(value):
    return struct.pack("<I", value) + struct.pack(">I", value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("wav", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sector-tool", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sector_tool.resolve().parent))
    from iso_to_bin import encode_mode1_sector, verify_mode1_sector

    payloads = render(args.wav)
    cue = build_noop.build_noop(args.source, args.output)
    try:
        with (args.output / build_noop.COMPONENTS[0].filename).open("r+b") as track:
            track.seek(DIRECTORY_LBA * SECTOR)
            directory = track.read(SECTOR)
            user = bytearray(directory[16 : 16 + USER])
            if encode_mode1_sector(user, DIRECTORY_LBA) != directory:
                raise ValueError(
                    "sector encoder did not reproduce the source directory"
                )

            def write_sector(lba, data):
                encoded = encode_mode1_sector(data, lba)
                verify_mode1_sector(encoded, lba)
                track.seek(lba * SECTOR)
                track.write(encoded)

            for (name, offset, lba, old_size), payload in zip(
                STREAMS, payloads, strict=True
            ):
                if (
                    user[offset + 32] != len(name)
                    or user[offset + 33 : offset + 33 + len(name)] != name
                    or user[offset + 2 : offset + 18]
                    != both_endian(lba) + both_endian(old_size)
                    or len(payload) > old_size
                    or len(payload) % USER
                ):
                    raise ValueError(f"unexpected ISO record or payload for {name!r}")
                for position in range(0, len(payload), USER):
                    write_sector(
                        lba + position // USER, payload[position : position + USER]
                    )
                user[offset + 10 : offset + 18] = both_endian(len(payload))
                digest = hashlib.sha256(payload).hexdigest()
                print(f"{name.decode()} {lba} {len(payload)} {digest}")
            write_sector(DIRECTORY_LBA, user)
    except BaseException:
        shutil.rmtree(args.output)
        raise
    print(cue)


if __name__ == "__main__":
    main()

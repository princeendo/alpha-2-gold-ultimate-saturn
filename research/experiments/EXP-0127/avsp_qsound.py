"""List and export the QSound samples of the arcade set (LIN-001, EXP-0127).

``avp.01`` is the plain Z80 program. At ``0x8000`` it has 8-byte sample rows: bank,
then start, loop and end as little-endian words, then a base note. The address in
``avp.11m + avp.12m`` (8-bit signed) is ``bank << 16 | word``; the rows are in order
and nearly gap-free, which fixes the field order.

At ``0x9000`` it has the sound commands of the 68000: a count, then from ``0x9006``
4-byte rows with a 24-bit address into ``avp.01``. There, the first byte is 0 for
music or an effect's priority, and 16 words point to one track for each channel.
(That second layout is a lead from ``lamb2k/avpsaturn``, checked against the ROM.)

usage: avsp_qsound.py AVSP_ZIP WAV_DIR TSV_OUT
"""

import csv
import struct
import sys
import wave
import zipfile
from pathlib import Path
from typing import NamedTuple

RATE = 24038  # 60 MHz / 2 / 1248, the chip's rate at pitch 0x1000
PCM_SIZE = 0x400000


class QSoundSample(NamedTuple):
    index: int
    start: int
    loop: int
    end: int
    note: int


def parse_sample_table(rom: bytes, offset: int = 0x8000) -> list[QSoundSample]:
    out: list[QSoundSample] = []
    while True:
        row = struct.unpack_from("<B3HB", rom, offset + 8 * len(out))
        bank, start, loop, end, note = row
        base = bank << 16
        if base >= PCM_SIZE or not start < end or not start <= loop <= end:
            return out
        out.append(QSoundSample(len(out), base + start, base + loop, base + end, note))


def export_wav(pcm: bytes, sample: QSoundSample, path: Path, rate: int = RATE) -> None:
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 1, rate, 0, "NONE", ""))
        w.writeframes(bytes(b ^ 0x80 for b in pcm[sample.start : sample.end]))


def commands(rom: bytes) -> dict[int, tuple[str, int, list[int], int]]:
    """Class, priority, channels and address of each command in use."""
    out = {}
    for n in range(struct.unpack_from(">H", rom, 0x9000)[0]):
        at = int.from_bytes(rom[0x9006 + 4 * n : 0x9009 + 4 * n], "big")
        if at:
            tracks = struct.unpack_from(">16H", rom, at + 1)
            channels = [i for i, t in enumerate(tracks) if t]
            out[n] = ("sfx" if rom[at] else "music", rom[at], channels, at)
    return out


def main() -> None:
    with zipfile.ZipFile(sys.argv[1]) as z:
        rom, pcm = z.read("avp.01"), z.read("avp.11m") + z.read("avp.12m")
    folder = Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    samples = parse_sample_table(rom)
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            ["sample", "start", "loop", "end", "note", "bytes", "seconds", "peak"]
        )
        for s in samples:
            data = pcm[s.start : s.end]
            peak = max(abs(b - 256 if b > 127 else b) for b in data)
            place = [f"{v:06X}" for v in (s.start, s.loop, s.end)]
            time = f"{len(data) / RATE:.2f}"
            w.writerow(
                [f"{s.index:02X}", *place, f"{s.note:02X}", len(data), time, peak]
            )
            export_wav(pcm, s, folder / f"{s.index:02X}.wav")
    used = commands(rom)
    music = sum(c[0] == "music" for c in used.values())
    print(len(samples), "samples,", len(used), "commands,", music, "of them music")


if __name__ == "__main__":
    main()

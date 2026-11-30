"""Build a private Gold image with both versions of Gen's stage cue."""

import argparse
import hashlib
import shutil
import sys
from importlib import import_module
from pathlib import Path

from tools.disc import build_noop

arcade = import_module("research.experiments.EXP-0006.build_cue")
USER = 2048
RAW = 2352
PVD = 16
DIRECTORY = 28
TAIL = 200_774
TRACK_END = 200_924
VOLUME_END = 204_607
LAST_MUSIC = (b"S3C0.MUS;1", b"S3C1.MUS;1")
NEW_MUSIC = (b"S3D0.MUS;1", b"S3D1.MUS;1")


def iso_records(sector: bytes):
    offset = 0
    while offset < USER and sector[offset]:
        end = offset + sector[offset]
        if end > USER or end - offset < 34:
            raise ValueError("invalid record in stock root directory")
        yield sector[offset:end]
        offset = end


def name(record: bytes) -> bytes:
    return record[33 : 33 + record[32]]


def music_record(template: bytes, filename: bytes, lba: int, size: int) -> bytes:
    if len(filename) != template[32]:
        raise ValueError("new identifier must fit the original record")
    entry = bytearray(template)
    entry[2:10] = arcade.both_endian(lba)
    entry[10:18] = arcade.both_endian(size)
    entry[33 : 33 + len(filename)] = filename
    return bytes(entry)


def with_payloads(track, payloads, encode_sector, verify_sector):
    def read_sector(lba):
        track.seek(lba * RAW)
        raw = track.read(RAW)
        verify_sector(raw, lba)
        return raw[16 : 16 + USER]

    def write_sector(lba, payload):
        raw = encode_sector(payload, lba)
        verify_sector(raw, lba)
        track.seek(lba * RAW)
        track.write(raw)

    volume = bytearray(read_sector(PVD))
    if volume[:7] != b"\x01CD001\x01" or volume[80:88] != arcade.both_endian(
        VOLUME_END
    ):
        raise ValueError("unexpected volume descriptor")
    directory = list(iso_records(read_sector(DIRECTORY)))
    last_sector = list(iso_records(read_sector(DIRECTORY + 1)))
    old_names = [name(entry) for entry in directory + last_sector]
    if any(filename in old_names for filename in NEW_MUSIC):
        raise ValueError("new music filenames already exist")
    template_at = old_names.index(LAST_MUSIC[0])
    templates = directory[template_at : template_at + 2]
    if tuple(map(name, templates)) != LAST_MUSIC:
        raise ValueError("unexpected stock music records")
    padding = [read_sector(lba) for lba in range(TAIL, TRACK_END)]
    if any(any(sector) for sector in padding):
        raise ValueError("stock Track 1 padding contains data")

    lba = TAIL
    additions = []
    for template, filename, payload in zip(templates, NEW_MUSIC, payloads, strict=True):
        if not payload or len(payload) % USER:
            raise ValueError("music payload must contain whole user sectors")
        additions.append(music_record(template, filename, lba, len(payload)))
        print(filename.decode(), lba, len(payload), hashlib.sha256(payload).hexdigest())
        for offset in range(0, len(payload), USER):
            write_sector(lba, payload[offset : offset + USER])
            lba += 1

    # Preserve the existing alphabetical directory order and root extent.
    insert = template_at + len(templates)
    directory[insert:insert] = additions
    cut = len(directory)
    while sum(map(len, directory[:cut])) > USER:
        cut -= 1
    for sector, records in (
        (DIRECTORY, directory[:cut]),
        (DIRECTORY + 1, directory[cut:] + last_sector),
    ):
        data = b"".join(records)
        if len(data) > USER:
            raise ValueError("new records exceed the stock root extent")
        write_sector(sector, data.ljust(USER, b"\x00"))

    volume[80:88] = arcade.both_endian(VOLUME_END + lba - TAIL)
    write_sector(PVD, volume)
    for sector in padding:
        write_sector(lba, sector)
        lba += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("wav", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sector-tool", required=True, type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sector_tool.resolve().parent))
    from iso_to_bin import encode_mode1_sector, verify_mode1_sector

    payloads = arcade.render(args.wav)
    cue = build_noop.build_noop(args.source, args.output)
    try:
        track_path = args.output / build_noop.COMPONENTS[0].filename
        with track_path.open("r+b") as track:
            with_payloads(track, payloads, encode_mode1_sector, verify_mode1_sector)
    except BaseException:
        shutil.rmtree(args.output)
        raise
    print(cue)


if __name__ == "__main__":
    main()

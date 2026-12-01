"""Build a private Gold disc for the native Rose versus Zangief sound trial."""

import argparse
import hashlib
import shutil
import sys
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path

from tools.disc import build_noop

ROOT = Path(__file__).resolve().parents[3]
USER = 2048
RAW = 2352
PVD = 16
DIRECTORY = range(20, 30)
TAIL = 200_774
TRACK_END = 200_924
VOLUME_END = 204_607
ROSE = "PL090.SET"
ZANGIEF = "PL100.SET"
NAMES = {
    (1, ROSE): "AR090.SET",
    (1, ZANGIEF): "AZ200.SET",
    (2, ROSE): "AR090.SET",
    (2, ZANGIEF): "AZ100.SET",
}


@dataclass(frozen=True)
class Bank:
    name: str
    base: int
    tone: int
    size: int
    records: tuple[tuple[int, int], ...]
    payload: bytes


def align(value: int, width: int) -> int:
    return (value + width - 1) // width * width


def prepare_banks(files: dict[str, bytes]) -> tuple[tuple[Bank, Bank], ...]:
    layout = import_module("research.experiments.EXP-0011.overlay")
    orders = []
    for rose_side, pair in enumerate(((ROSE, ZANGIEF), (ZANGIEF, ROSE)), 1):
        base = layout.START
        banks = []
        for slot, name in enumerate(pair):
            packed, tone, low = layout.pack_bank(files, name, base)
            scratch = files[name][0x19000:0x19200]
            if len(scratch) != 512:
                raise ValueError("missing original SET scratch record")
            chunks = (
                (0x25A00000 + base, packed),
                (0x06048CE4 + slot * 0x500, scratch),
                *(
                    (0x25A00000 + address, data)
                    for address, data in sorted(low.items())
                ),
            )
            records = tuple((align(len(data), 4), dest) for dest, data in chunks)
            payload = b"".join(
                data.ljust(align(len(data), USER), b"\0") for _, data in chunks
            )
            banks.append(
                Bank(NAMES[rose_side, name], base, tone, len(packed), records, payload)
            )
            base = align(base + len(packed), 4)
        if base > layout.END:
            raise ValueError("packed banks overlap the stock stage PCM buffer")
        orders.append(tuple(banks))
    return tuple(orders)


def both_endian(value: int) -> bytes:
    return value.to_bytes(4, "little") + value.to_bytes(4, "big")


def records(data: bytes):
    offset = 0
    while offset < USER and data[offset]:
        end = offset + data[offset]
        if end > USER or end - offset < 34:
            raise ValueError("unexpected root directory record")
        yield data[offset:end]
        offset = end


def identifier(record: bytes) -> bytes:
    return record[33 : 33 + record[32]]


def install(track, banks, sector, program: bytes | None):
    def read(lba):
        track.seek(lba * RAW)
        raw = track.read(RAW)
        sector.verify_mode1_sector(raw, lba)
        return raw[16 : 16 + USER]

    def write(lba, payload):
        raw = sector.encode_mode1_sector(payload, lba)
        sector.verify_mode1_sector(raw, lba)
        track.seek(lba * RAW)
        track.write(raw)

    volume = bytearray(read(PVD))
    if volume[80:88] != both_endian(VOLUME_END):
        raise ValueError("unexpected stock volume size")
    directory = [read(lba) for lba in DIRECTORY]
    entries = [record for data in directory for record in records(data)]
    new_files = {}
    for order in banks:
        for bank in order:
            previous = new_files.setdefault(bank.name, bank.payload)
            if previous != bank.payload:
                raise ValueError(f"inconsistent shared payload for {bank.name}")

    if program is not None:
        for offset in range(0, len(program), USER):
            lba = 30 + offset // USER
            stock = read(lba)
            chunk = program[offset : offset + USER]
            data = chunk + stock[len(chunk) :]
            if data != stock:
                write(lba, data)

    template = next(row for row in entries if identifier(row) == b"PL090.SET;1")
    first_pending = next(
        i for i, row in enumerate(entries) if identifier(row) > b"AR090.SET;1"
    )
    for index, row in enumerate(entries):
        if index and identifier(row) < identifier(entries[index - 1]):
            raise ValueError("stock root directory ordering differs")
    tail = [read(lba) for lba in range(TAIL, TRACK_END)]
    if any(any(data) for data in tail):
        raise ValueError("nonzero user bytes in original Track 1 padding")
    lba = TAIL
    additions = []
    for filename, payload in sorted(new_files.items()):
        entry = bytearray(template)
        article = f"{filename};1".encode()
        entry[2:10] = both_endian(lba)
        entry[10:18] = both_endian(len(payload))
        entry[33 : 33 + len(article)] = article
        additions.append(bytes(entry))
        print(filename, lba, len(payload), hashlib.sha256(payload).hexdigest())
        for offset in range(0, len(payload), USER):
            write(lba, payload[offset : offset + USER])
            lba += 1

    all_rows = entries[:first_pending] + additions + entries[first_pending:]
    cursor = 0
    for index, directory_lba in enumerate(DIRECTORY):
        data = bytearray()
        while cursor < len(all_rows) and len(data) + len(all_rows[cursor]) <= USER:
            data += all_rows[cursor]
            cursor += 1
        padded = data.ljust(USER, b"\0")
        if padded != directory[index]:
            write(directory_lba, padded)
    if cursor != len(all_rows):
        raise ValueError("new files exceed the stock directory extent")
    volume[80:88] = both_endian(VOLUME_END + lba - TAIL)
    write(PVD, volume)
    for data in tail:
        write(lba, data)
        lba += 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--assets-only", action="store_true")
    args = parser.parse_args()
    residency = import_module("research.experiments.EXP-0009.analyze_residency")
    assembler = (
        import_module("research.experiments.EXP-0014.native_hook")
        if not args.assets_only
        else None
    )
    files = residency.disc_files(args.catalog, {ROSE, ZANGIEF, "PL091.SET", "0.BIN"})
    banks = prepare_banks(files)
    program = assembler.patch_program(files["0.BIN"], banks) if assembler else None
    sys.path.insert(0, str(ROOT.parent / "sor_collection_saturn/tools/disc"))
    sector = import_module("iso_to_bin")
    cue = build_noop.build_noop(args.source, args.output)
    try:
        with (args.output / build_noop.COMPONENTS[0].filename).open("r+b") as track:
            install(track, banks, sector, program)
    except BaseException:
        shutil.rmtree(args.output)
        raise
    print(cue)


if __name__ == "__main__":
    main()

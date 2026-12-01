"""Test Rose's two mirror samples in a live mixed Versus sound-RAM layout."""

import argparse
import hashlib
import struct
import sys
import time
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/mednafen"))

START = 0x45818
END = 0x78000
MAP = 0x500
ADDR = 0xFFFFF
ROSE_ROWS = (*range(0x3C, 0x23C, 32), *range(0x240, 0x2DE, 32))
ZANGIEF_ROWS = tuple(range(0x3A, 0x2BB, 32))
ROSE_UPGRADES = {0x3C, 0x240}
ZANGIEF_MOVES = {0x25A: (0xA140, 0xB000), 0x27A: (0x6800, 0x7000)}
BANK_LAYOUTS = {
    "PL090.SET": (0x2DE, 0x18638, 0x18E2A, ROSE_ROWS),
    "PL100.SET": (0x2D8, 0x17FBA, 0x18870, ZANGIEF_ROWS),
}


def sample_fields(bank: bytes, row: int) -> tuple[int, int]:
    addr, start, end = struct.unpack_from(">I2H", bank, row)
    if addr & 0xDFF00000 != 0x00100000 or not start or start != end:
        raise ValueError(f"unexpected 8-bit one-shot descriptor at {row:#x}")
    return addr & ADDR, end


def pack_bank(
    files: dict[str, bytes], name: str, base: int
) -> tuple[bytes, int, dict[int, bytes]]:
    header_end, tone_end, seq_end, rows = BANK_LAYOUTS[name]
    stock = files[name]
    rose = name == "PL090.SET"
    tone = bytearray(stock[:header_end])
    low = {}
    for row in sorted(rows, key=lambda row: sample_fields(stock, row)[0]):
        source = files["PL091.SET"] if rose and row in ROSE_UPGRADES else stock
        offset, count = sample_fields(source, row)
        source_end = 0x2D744 if source is not stock else tone_end
        if offset < header_end or offset + count + 2 > source_end:
            raise ValueError(f"{name} sample {row:#x} escaped its source tone area")
        pcm = source[offset : offset + count + 2]
        if not rose and row in ZANGIEF_MOVES:
            address, limit = ZANGIEF_MOVES[row]
            if address + len(pcm) > limit:
                raise ValueError(f"relocated PCM at {address:#x} exceeds traced range")
            low[address] = pcm
        else:
            address = base + len(tone)
            tone.extend(pcm)
            if len(tone) & 1:
                tone.append(0)
        # Keep the stock sequence, but use the mirror voice/effect descriptor.
        tone[row : row + 30] = source[row : row + 30]
        descriptor = int.from_bytes(tone[row : row + 4], "big")
        # The driver adds the bank base across the pointer and control bits.
        value = (descriptor & ~ADDR) + address - base
        struct.pack_into(">I", tone, row, value)
        print(
            f"{name} row={row:#05x} {offset:#07x}->{address:#07x} "
            f"bytes={count} sha256={hashlib.sha256(pcm[:count]).hexdigest()}"
        )
    return bytes(tone) + stock[tone_end:seq_end], len(tone), low


def map_entry(stock: bytes, base: int, tone: int, total: int) -> bytes:
    sizes = (base, tone, base + tone, total - tone)
    flags = struct.unpack(">4I", stock)
    return struct.pack(
        ">4I", *((word & ~ADDR) | size for word, size in zip(flags, sizes, strict=True))
    )


def write_span(start: int, data: bytes) -> list[str]:
    return [
        f"write scspram {start + i:X} {data[i : i + 1024].hex()}"
        for i in range(0, len(data), 1024)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rose_side", type=int, choices=(1, 2))
    parser.add_argument("catalog", type=Path)
    parser.add_argument("agent_dir", type=Path)
    parser.add_argument("--wait-music", type=Path)
    args = parser.parse_args()
    agent_module = import_module("agent")
    residency = import_module("research.experiments.EXP-0009.analyze_residency")
    files = residency.disc_files(args.catalog, {*BANK_LAYOUTS, "PL091.SET"})
    order = ["PL090.SET", "PL100.SET"]
    if args.rose_side == 2:
        order.reverse()
    agent = agent_module.Agent(args.agent_dir)
    if args.wait_music:
        deadline = time.monotonic() + 40
        with args.wait_music.open() as log:
            while time.monotonic() < deadline:
                line = log.readline()
                if line.startswith("GOLD_SCSP_KEYON") and "start=78000" in line:
                    break
                if not line:
                    time.sleep(0.02)
            else:
                raise ValueError("the stage music did not start")
    for _ in range(120):
        stock_map = agent.read("scspram", MAP, 48)
        entries = tuple(struct.iter_unpack(">4I", stock_map))
        if tuple(word[0] for word in entries) == (0xB000, 0x1046000, 0x205F000):
            break
        time.sleep(0.025)
    else:
        raise ValueError("expected the live stock mixed fighter-bank map")
    base = START
    desired_map = bytearray(stock_map[:16])
    writes = []
    for index, name in enumerate(order, 1):
        loaded_base, tone, sequence, end = (word & ADDR for word in entries[index])
        _, expected_tone, expected_size, _ = BANK_LAYOUTS[name]
        if (tone, sequence - loaded_base, end) != (
            expected_tone,
            expected_tone,
            expected_size - expected_tone,
        ):
            raise ValueError(f"the live bank does not match the expected {name}")
        header_end = BANK_LAYOUTS[name][0]
        if agent.read("scspram", loaded_base, header_end) != files[name][:header_end]:
            raise ValueError(f"the live tone table does not match {name}")
        packed, new_tone, extra = pack_bank(files, name, base)
        desired_map.extend(
            map_entry(stock_map[index * 16 :][:16], base, new_tone, len(packed))
        )
        print(f"{name} packed at {base:#07x}..{base + len(packed):#07x}")
        writes.extend(write_span(base, packed))
        for address, pcm in extra.items():
            if any(agent.read("scspram", address, len(pcm))):
                raise ValueError(f"live destination was occupied at {address:#x}")
            writes.extend(write_span(address, pcm))
        base = (base + len(packed) + 3) & ~3
    if base > END:
        raise ValueError("packed fighter banks reach the stage music")
    writes.extend(write_span(MAP, desired_map))
    agent.command(*writes)
    if agent.read("scspram", MAP, len(desired_map)) != desired_map:
        raise ValueError("the live map did not accept the write")
    print(f"packed layout ends at {base:#07x}")


if __name__ == "__main__":
    main()

"""Check the staged archive, published pointers, and inactive cart memory."""

import argparse
import hashlib
import struct
from importlib import import_module
from pathlib import Path

reader = import_module("research.experiments.EXP-0009.analyze_residency")
probe = import_module("research.experiments.EXP-0017.build_probe")

CART_BASE = 0x22400000
CART_SIZE = 0x400000
ZANGIEF = "PL10_CHA.BIN"


def first_two_archives(catalog: Path, directory: Path, configuration: str) -> None:
    files = reader.disc_files(catalog, {ZANGIEF, probe.ROSE})
    zangief = files[ZANGIEF]
    rose = files[probe.ROSE]
    use_cart = configuration == "extram4"
    low = (directory / "workraml.bin").read_bytes()
    if len(low) != 0x100000 or not low.startswith(zangief):
        raise ValueError("stock Zangief archive differs in low work RAM")

    rose_address = probe.CART_START if use_cart else probe.WORK_RAM + probe.STOCK_OFFSET
    pointers = (directory / "pointers.bin").read_bytes()
    if struct.unpack(">2I", pointers) != (probe.WORK_RAM, rose_address):
        raise ValueError("the stock pointer table differs from the expected layout")

    if not use_cart:
        rose_end = probe.STOCK_OFFSET + len(rose)
        if low[probe.STOCK_OFFSET : rose_end] != rose:
            raise ValueError("fallback Rose archive differs in low work RAM")
    elif rose in low:
        raise ValueError("a full Rose archive remains in low work RAM")

    if configuration != "none":
        cart = (directory / "cart.bin").read_bytes()
        if len(cart) != CART_SIZE:
            raise ValueError("incorrect expansion RAM window size")
        if use_cart:
            start = probe.CART_START - CART_BASE
            payload_end = start + len(rose)
            if cart[start:payload_end] != rose:
                raise ValueError("full Rose archive differs in cartridge RAM")
            padding_end = (payload_end + probe.USER - 1) // probe.USER * probe.USER
            if any(cart[:start]) or any(cart[padding_end:]):
                raise ValueError("nonzero cartridge bytes outside the staged sectors")
            print(f"Cartridge window SHA-256 {hashlib.sha256(cart).hexdigest()}")
        elif any(cart):
            raise ValueError("nonzero bytes in the 1 MiB cartridge window")

    print(
        f"{configuration}: Zangief at {probe.WORK_RAM:#010x}, "
        f"Rose at {rose_address:#010x}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("configuration", choices=("none", "extram1", "extram4"))
    args = parser.parse_args()
    first_two_archives(args.catalog, args.directory, args.configuration)


if __name__ == "__main__":
    main()

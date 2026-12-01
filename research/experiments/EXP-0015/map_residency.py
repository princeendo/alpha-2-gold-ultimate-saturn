"""Locate complete Track 1 fighter payloads in direct debugger dumps."""

import argparse
from importlib import import_module
from pathlib import Path

disc_files = import_module("research.experiments.EXP-0009.analyze_residency").disc_files

FILES = (
    "PP10_CHA.BIN",
    "PL10_CHA.BIN",
    "PL09_CHA.BIN",
    "PL1F0.Z",
    "PL100.Z",
    "PL091.Z",
)
SPACES = {
    "workraml": (0x00200000, 0x100000),
    "workramh": (0x06000000, 0x100000),
    "vdp1vram": (0x05C00000, 0x80000),
    "vdp2vram": (0x05E00000, 0x80000),
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("dump_dirs", nargs="+", type=Path)
    args = parser.parse_args()

    files = disc_files(args.catalog, FILES)
    if files.keys() != set(FILES):
        raise ValueError("catalog is missing one or more fighter files")

    for directory in args.dump_dirs:
        print(directory.name)
        for space, (base, size) in SPACES.items():
            ram = (directory / f"{space}.bin").read_bytes()
            if len(ram) != size:
                raise ValueError(f"unexpected {space} dump size in {directory}")
            for name in FILES:
                data = files[name]
                offset = ram.find(data)
                while offset >= 0:
                    start = base + offset
                    end = start + len(data)
                    print(
                        f"  {space:9} {name:12} {start:#010x}..{end:#010x} {len(data)}"
                    )
                    offset = ram.find(data, offset + 1)


if __name__ == "__main__":
    main()

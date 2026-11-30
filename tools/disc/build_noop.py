"""Build a byte-identical control image from the pinned USA Gold disc."""

from __future__ import annotations

import argparse
import shutil
from collections.abc import Sequence
from pathlib import Path

from tools.disc.hash_source import SourceIdentity, identify_source

DISC = "Street Fighter Collection (USA) (Disc 2)"
CUE_NAME = f"{DISC}.cue"
# Write the CUE last so incomplete tracks cannot be opened through it.
COMPONENTS = (
    SourceIdentity(
        f"{DISC} (Track 1).bin",
        472_573_248,
        "75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9",
        DISC,
    ),
    SourceIdentity(
        f"{DISC} (Track 2).bin",
        8_662_416,
        "77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2",
        DISC,
    ),
    SourceIdentity(
        CUE_NAME,
        250,
        "a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345",
        DISC,
    ),
)


def build_noop(source: Path, output: Path) -> Path:
    """Copy and verify the pinned components in a new output directory."""
    output.mkdir(parents=True)
    try:
        for component in COMPONENTS:
            destination = output / component.filename
            shutil.copyfile(source / component.filename, destination)
            actual = identify_source(destination, component.description)
            if actual != component:
                raise ValueError(
                    f"{source / component.filename} did not copy as the pinned input "
                    f"(expected {component.size_bytes} bytes and {component.sha256}, "
                    f"got {actual.size_bytes} bytes and {actual.sha256})"
                )
    except BaseException:
        shutil.rmtree(output)
        raise
    return output / CUE_NAME


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory with the pinned image")
    parser.add_argument("output", type=Path, help="new output directory")
    args = parser.parse_args(argv)
    try:
        cue = build_noop(args.source, args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(cue)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

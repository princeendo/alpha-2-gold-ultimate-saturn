"""Reproduce the four EXP-0036 xdelta failures after a verified decode."""

import argparse
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.disc.build_noop import COMPONENTS
from tools.disc.make_patch import REPO_ROOT, decode, sha256_file
from tools.release.make_zips import track_patch


def invert(source: Path, dest: Path, offset: int) -> None:
    shutil.copyfile(source, dest)
    with dest.open("r+b") as handle:
        handle.seek(offset)
        byte = handle.read(1)
        if not byte:
            raise ValueError(f"missing byte at {offset}")
        handle.seek(offset)
        handle.write(bytes([byte[0] ^ 255]))


def expect_failure(source: Path, patch: Path, output: Path, reason: str) -> None:
    result = subprocess.run(
        ["xdelta3", "-d", "-s", source, patch, output],
        capture_output=True,
        text=True,
    )
    print(output.name, result.returncode, result.stderr.strip())
    if result.returncode != 1 or reason not in result.stderr:
        raise ValueError(f"{output.name}: expected exit 1 and {reason!r}")


def check(source: Path, patch: Path, work: Path, record: Path) -> None:
    expected = track_patch(json.loads(record.read_text()))
    for item in COMPONENTS:
        if sha256_file(source / item.filename) != item.sha256:
            raise ValueError(f"unexpected source {item.filename}")
    if sha256_file(patch) != expected["patch_sha256"]:
        raise ValueError("unexpected patch")
    first, second = (source / item.filename for item in COMPONENTS[:2])
    control = work / "control.bin"
    decode("xdelta3", first, patch, control)
    if sha256_file(control) != expected["target_sha256"]:
        raise ValueError("control decode mismatch")
    changed = work / "changed.bin"
    damaged = work / "damaged.xdelta"
    invert(first, changed, 100_000 * 2352 + 16)
    invert(patch, damaged, patch.stat().st_size // 2)
    mismatch = "target window checksum mismatch"
    expect_failure(control, patch, work / "patched-twice.bin", mismatch)
    expect_failure(changed, patch, work / "one-byte.bin", mismatch)
    expect_failure(second, patch, work / "track2.bin", "source file too short")
    expect_failure(first, damaged, work / "damaged-patch.bin", mismatch)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("scratch_parent", type=Path)
    parser.add_argument(
        "--record",
        type=Path,
        default=REPO_ROOT / "release/alpha_2_gold_ultimate_v0.1.0.json",
    )
    args = parser.parse_args()
    with TemporaryDirectory(dir=args.scratch_parent) as folder:
        check(args.source, args.patch, Path(folder), args.record)


if __name__ == "__main__":
    main()

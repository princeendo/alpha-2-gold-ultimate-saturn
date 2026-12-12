"""Apply the release zip to a fresh copy of the source image (REL-001).

Adapted from the Night Warriors Deluxe repository, ``tools/release/check_zips.py``
at commit ``876cd71192cd0c6e6df979bf402169d14db3471d`` (MIT). Changed: the
check copies every source component into the work folder, verifies the copies
against the record, applies the zip's patch as its README says, puts the result
in place of Track 1, and compares every component of the finished folder with
the record. It keeps the patched folder so it can be booted.

Prints one JSON object per component: its name, size, SHA-256, and whether it
equals the record. Exits 1 on any difference.

Run from the repository root, for example:

    ./invenv.sh python -m tools.release.check_zips 0.1.0 build/release/v0.1.0 \\
        build/release/v0.1.0-check --record release/alpha_2_gold_ultimate_v0.1.0.json
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import zipfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from tools.disc.hash_source import identify_source
from tools.disc.make_patch import REPO_ROOT, SOURCE_DIR, decode, sha256_file
from tools.release.make_zips import PREFIX, track_patch, zip_name

WORK_ROOTS = ("build", "local")


def check_zip(
    bundle: Path,
    record: dict[str, Any],
    source_dir: Path,
    work: Path,
    xdelta: str = "xdelta3",
) -> list[dict[str, object]]:
    """Patch a fresh copy in ``work/disc`` without replacing existing paths."""
    work = work.resolve()
    for path in (source_dir.resolve(), bundle.resolve().parent):
        if work.is_relative_to(path) or path.is_relative_to(work):
            raise ValueError(f"work folder overlaps input {path}")
    patch = track_patch(record)
    kept = {str(c["component"]): c for c in record["unchanged_components"]}
    track01 = str(patch["component"])
    names = [track01, *kept, str(patch["patch"])]
    if any(Path(name).name != name or name in {"", ".."} for name in names):
        raise ValueError("expected plain component filenames")
    work.mkdir(parents=True)
    disc = work / "disc"
    disc.mkdir()
    package = work / "package"
    patch_name = str(patch["patch"])
    with zipfile.ZipFile(bundle) as archive:
        if sorted(archive.namelist()) != sorted(["README.txt", patch_name]):
            raise ValueError("unexpected ZIP members")
        if archive.getinfo(patch_name).file_size != patch["patch_size"]:
            raise ValueError("unexpected patch size")
        archive.extractall(package)
    if sha256_file(package / patch_name) != patch["patch_sha256"]:
        raise ValueError("unexpected patch digest")
    sources = {track01: patch["source_sha256"]} | {
        name: item["sha256"] for name, item in kept.items()
    }
    for name, expected in sources.items():
        shutil.copyfile(source_dir / name, disc / name)
        if identify_source(disc / name).sha256 != expected:
            raise ValueError(f"{source_dir / name} is not the recorded source")
    patched = work / "Track 1 patched.bin"
    try:
        decode(xdelta, disc / track01, work / "package" / str(patch["patch"]), patched)
    except subprocess.CalledProcessError:
        patched.unlink(missing_ok=True)
        raise
    patched.replace(disc / track01)
    expected_outputs = {
        track01: (patch["target_size"], patch["target_sha256"]),
        **{name: (item["size"], item["sha256"]) for name, item in kept.items()},
    }
    results: list[dict[str, object]] = []
    for name, expected_output in sorted(expected_outputs.items()):
        actual = identify_source(disc / name)
        results.append(
            {
                "component": name,
                "size": actual.size_bytes,
                "sha256": actual.sha256,
                "matches": (actual.size_bytes, actual.sha256) == expected_output,
            }
        )
    return results


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("version", help="release version, e.g. 0.1.0")
    parser.add_argument("zips", type=Path, help="folder holding the release zip")
    parser.add_argument("work", type=Path, help="new scratch folder (must not exist)")
    parser.add_argument("--record", type=Path, required=True, help="make_patch JSON")
    parser.add_argument(
        "--source-dir", type=Path, default=SOURCE_DIR, help="untouched image folder"
    )
    parser.add_argument("--prefix", default=PREFIX, help="zip file name prefix")
    parser.add_argument("--xdelta", default="xdelta3")
    args = parser.parse_args(argv)
    work = args.work.resolve()
    roots = [(REPO_ROOT / r).resolve() for r in WORK_ROOTS]
    if not any(root in work.parents for root in roots):
        parser.error(f"work folder must be under {' or '.join(map(str, roots))}")
    if shutil.which(args.xdelta) is None:
        parser.error(f"{args.xdelta} not found; install xdelta3")
    try:
        record = args.record.resolve()
        if record.is_relative_to(work) or work.is_relative_to(record):
            raise ValueError("work folder overlaps release record")
        results = check_zip(
            args.zips / zip_name(args.version, args.prefix),
            json.loads(args.record.read_text()),
            args.source_dir,
            work,
            args.xdelta,
        )
    except (
        OSError,
        ValueError,
        zipfile.BadZipFile,
        subprocess.CalledProcessError,
    ) as error:
        print(f"error: {error}")
        return 1
    for result in results:
        print(json.dumps(result))
    return 0 if all(r["matches"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

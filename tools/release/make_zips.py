"""Zip the release patch with a README (REL-001).

Adapted from the Night Warriors Deluxe repository, ``tools/release/make_zips.py``
at commit ``876cd71192cd0c6e6df979bf402169d14db3471d`` (MIT). Changed: one
record and one xdelta zip instead of variants and kinds; defaults name Street
Fighter Alpha 2 Gold Ultimate; the README lists every source component, the
patched size, and the tested xdelta3 version from the record.

Reads the release record (``make_patch``'s ``STEM.json``, metadata that may be
committed) and the built patch. Zip members get a fixed timestamp, so the zip
is reproducible. The zip holds a game-derived patch: it goes under ``build/``
and is published only as a release asset.

Run from the repository root, for example:

    ./invenv.sh python -m tools.release.make_zips 0.1.0 build/release/v0.1.0 \\
        --record release/alpha_2_gold_ultimate_v0.1.0.json \\
        --patches build/release/v0.1.0-patch
"""

from __future__ import annotations

import argparse
import json
import zipfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from tools.disc.make_patch import REPO_ROOT, sha256_file

PREFIX = "alpha_2_gold_ultimate"
TITLE = "Street Fighter Alpha 2 Gold Ultimate (Saturn)"
IMAGE = "Street Fighter Collection (USA) (Disc 2), T-1222H V1.000"
URL = "https://github.com/princeendo/alpha-2-gold-ultimate-saturn"
WHEN = (1980, 1, 1, 0, 0, 0)


def zip_name(version: str, prefix: str = PREFIX) -> str:
    return f"{prefix}_{version}_xdelta.zip"


def track_patch(record: dict[str, Any]) -> dict[str, Any]:
    """The one Track 1 patch the record describes."""
    patches = record["patches"]
    if len(patches) != 1:
        raise ValueError(f"the record has {len(patches)} patches; expected track 1")
    return dict(patches[0])


def readme(version: str, record: dict[str, Any], title: str, image: str) -> str:
    patch = track_patch(record)
    kept = record["unchanged_components"]
    return "\n".join(
        [
            f"{title} {version}",
            "(xdelta patch)",
            "",
            f'For the US Saturn image "{image}".',
            "Only Track 1 changes; keep Track 2 and the CUE sheet.",
            "",
            "Untouched files, SHA-256:",
            f"  {patch['component']} ({patch['source_size']:,} bytes)",
            f"    {patch['source_sha256']}",
            *(
                line
                for item in kept
                for line in (
                    f"  {item['component']} ({item['size']:,} bytes)",
                    f"    {item['sha256']}",
                )
            ),
            "",
            f"Patch: {patch['patch']} ({patch['patch_size']:,} bytes)",
            f"  file SHA-256:     {patch['patch_sha256']}",
            f"  patched Track 1:  {patch['target_sha256']}",
            f"                    ({patch['target_size']:,} bytes)",
            "",
            f"Apply (xdelta3 {record['xdelta3_version']} is tested):",
            f'  xdelta3 -d -s "{patch["component"]}" \\',
            f'    {patch["patch"]} "Track 1 patched.bin"',
            "Check the patched file's SHA-256. Then put it in place of Track 1,",
            "under the same name.",
            "",
            "Full instructions, the change list and known limits:",
            f"  {URL}/blob/main/release/README.md",
            "",
        ]
    )


def make_zip(
    version: str,
    record_path: Path,
    patches: Path,
    out: Path,
    title: str = TITLE,
    image: str = IMAGE,
    prefix: str = PREFIX,
) -> Path:
    """Write the xdelta zip under ``out`` and return its path."""
    record = json.loads(record_path.read_text())
    patch = track_patch(record)
    path = patches / str(patch["patch"])
    if (
        path.stat().st_size != patch["patch_size"]
        or sha256_file(path) != patch["patch_sha256"]
    ):
        raise ValueError(f"{path} differs from its record")
    out.mkdir(parents=True, exist_ok=True)
    name = out / zip_name(version, prefix)
    members = {
        "README.txt": readme(version, record, title, image).encode(),
        path.name: path.read_bytes(),
    }
    with zipfile.ZipFile(name, "w") as bundle:
        for member, data in members.items():
            info = zipfile.ZipInfo(member, WHEN)
            info.create_system = 3  # Match the original Unix ZIP on Windows too.
            info.compress_type = zipfile.ZIP_DEFLATED
            bundle.writestr(info, data)
    return name


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("version", help="release version, e.g. 0.1.0")
    parser.add_argument("out", type=Path, help="output folder (under build/)")
    parser.add_argument("--record", type=Path, required=True, help="make_patch JSON")
    parser.add_argument("--patches", type=Path, required=True, help="patch folder")
    parser.add_argument("--title", default=TITLE)
    parser.add_argument("--image", default=IMAGE, help="source image named in readme")
    parser.add_argument("--prefix", default=PREFIX, help="zip file name prefix")
    args = parser.parse_args(argv)
    build_root = (REPO_ROOT / "build").resolve()
    if build_root not in args.out.resolve().parents:
        parser.error(f"output must be under {build_root}")
    try:
        name = make_zip(
            args.version,
            args.record,
            args.patches,
            args.out,
            args.title,
            args.image,
            args.prefix,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(name, name.stat().st_size, sha256_file(name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

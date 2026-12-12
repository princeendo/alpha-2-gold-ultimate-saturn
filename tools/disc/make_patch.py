"""Make and verify an xdelta3 (VCDIFF) release patch for a built image (REL-001).

Adapted from the Night Warriors Deluxe repository, ``tools/disc/make_patch.py``
at commit ``876cd71192cd0c6e6df979bf402169d14db3471d`` (MIT). Changed: defaults
target *Street Fighter Collection* (USA) Disc 2 and ``references/README.md``;
hashing uses ``tools.disc.hash_source``; the disc header is read straight from
the raw MODE1/2352 sector instead of through the sibling ISO 9660 reader;
``--expect`` (the QA-verified Track 1 SHA-256) replaces ``--reference``; the
record also carries component sizes. Its behaviour is validated here by the
synthetic tests and EXP-0036 before its output is evidence.

The patch turns the untouched source image into a built image. Every component
that differs gets its own patch. Byte-identical components (Track 2 and the CUE
sheet) are listed as unchanged and need no patch.

- Source components are only read, and each SHA-256 must appear in the tracked
  source manifest.
- The built Track 1 must have the ``--expect`` hash and keep the source's disc
  header, the first 512 bytes of sector 0 user data.
- Patches are written under ``build/``: their bytes include game-derived data.
- xdelta3 runs with fixed flags (``XDELTA_ENCODE``): no secondary compressor, so
  any VCDIFF patcher can apply it; no application header, so no local file
  names are stored; and the largest input window. Each patch is encoded twice
  and must be byte-identical, then decoded and compared with the built file.
- The JSON record (hashes, sizes, xdelta3 version, flags) is metadata only and
  may be committed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path

from tools.disc.hash_source import identify_source

REPO_ROOT = Path(__file__).resolve().parents[2]
# -W 16 MiB (xdelta3's largest input window): later copies of repeated new data
# can copy from earlier output instead of being stored again.
XDELTA_ENCODE = ("-e", "-9", "-S", "none", "-A", "-W", "16777216", "-f")
SOURCE_DIR = Path("local/disc_images/saturn_gold_us")
SOURCE_MANIFEST = Path("references/README.md")
TRACK01 = "Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
OUT_DIR = Path("build/release")
SYNC = b"\x00" + b"\xff" * 10 + b"\x00"
USER_DATA = 16  # Sync (12) and header (4) precede a Mode 1 sector's user data.
# RetroAchievements hashes a Saturn disc as the MD5 of these bytes.
RA_HEADER = 512


def sha256_file(path: Path) -> str:
    return identify_source(path).sha256


def load_manifest_hashes(manifest: Path) -> set[str]:
    """Every 64-digit lowercase hex token in the manifest."""
    return set(
        re.findall(
            r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])",
            manifest.read_text(encoding="utf-8"),
        )
    )


def components(directory: Path) -> dict[str, Path]:
    """Image components (BIN and CUE files) by name."""
    return {
        p.name: p
        for p in sorted(directory.iterdir())
        if p.is_file() and p.suffix.lower() in (".bin", ".cue")
    }


def compare_images(
    source: dict[str, Path], built: dict[str, Path]
) -> tuple[list[str], list[str]]:
    """(differing, unchanged) component names; the name sets must match."""
    if set(source) != set(built):
        raise ValueError(f"component names differ: {sorted(set(source) ^ set(built))}")
    differing: list[str] = []
    unchanged: list[str] = []
    for name in sorted(source):
        same = sha256_file(source[name]) == sha256_file(built[name])
        (unchanged if same else differing).append(name)
    return differing, unchanged


def ra_header(track: Path) -> bytes:
    """The first 512 bytes of sector 0's user data in a MODE1/2352 track."""
    with track.open("rb") as stream:
        sector = stream.read(USER_DATA + RA_HEADER)
    if sector[: len(SYNC)] != SYNC or len(sector) != USER_DATA + RA_HEADER:
        raise ValueError(f"{track} does not start with a raw Mode 1 sector")
    return sector[USER_DATA:]


def ra_hash(track: Path) -> str:
    return hashlib.md5(ra_header(track)).hexdigest()


def patch_name(stem: str, component: str) -> str:
    """Patch filename: the release stem plus the component's track label."""
    track = re.search(r"\((Track \d+)\)", component)
    label = track.group(1).replace(" ", "") if track else Path(component).stem
    return f"{stem}.{label}.xdelta"


def xdelta_version(xdelta: str) -> str:
    result = subprocess.run([xdelta, "-V"], capture_output=True, text=True)
    match = re.search(r"Xdelta version (\S+)", result.stdout + result.stderr)
    if not match:
        raise RuntimeError("cannot read the xdelta3 version")
    return match.group(1).rstrip(",")


def encode(xdelta: str, source: Path, target: Path, out: Path) -> None:
    subprocess.run(
        [xdelta, *XDELTA_ENCODE, "-s", str(source), str(target), str(out)],
        check=True,
    )


def decode(xdelta: str, source: Path, patch: Path, out: Path) -> None:
    subprocess.run(
        [xdelta, "-d", "-f", "-s", str(source), str(patch), str(out)], check=True
    )


def check_inputs(
    parser: argparse.ArgumentParser, args: argparse.Namespace
) -> tuple[dict[str, Path], dict[str, Path], list[str], list[str]]:
    """Validate the manifest, component sets, disc header, and expected hash.

    Returns (source components, built components, differing, unchanged).
    """
    source, built = components(args.source_dir), components(args.built_dir)
    if args.track01 not in source:
        parser.error(f"no {args.track01!r} in {args.source_dir}")
    known = load_manifest_hashes(args.manifest)
    unknown = [n for n, p in source.items() if sha256_file(p) not in known]
    if unknown:
        parser.error(f"source components not in the manifest: {unknown}")
    try:
        differing, unchanged = compare_images(source, built)
        same_header = ra_header(built[args.track01]) == ra_header(source[args.track01])
    except ValueError as error:
        parser.error(str(error))
    if not same_header:
        parser.error("built track 1 changes the disc header RetroAchievements hashes")
    if sha256_file(built[args.track01]) != args.expect:
        parser.error(f"built track 1 is not the expected image {args.expect}")
    if any(not n.lower().endswith(".bin") for n in differing):
        parser.error(f"only BIN tracks may differ: {differing}")
    return source, built, differing, unchanged


def checked_out_dir(parser: argparse.ArgumentParser, out_dir: Path) -> Path:
    """``out_dir`` resolved; it must be under the repository's ``build/``."""
    resolved = out_dir.resolve()
    build_root = (REPO_ROOT / "build").resolve()
    if build_root not in resolved.parents and resolved != build_root:
        parser.error(f"output must be under {build_root}")
    return resolved


def make_patch(
    parser: argparse.ArgumentParser, xdelta: str, source: Path, built: Path, patch: Path
) -> dict[str, object]:
    """Encode twice, decode once, and describe the verified patch."""
    again = patch.with_name(patch.name + ".again")
    check = patch.with_name(patch.name + ".decoded")
    encode(xdelta, source, built, patch)
    encode(xdelta, source, built, again)
    deterministic = patch.read_bytes() == again.read_bytes()
    again.unlink()
    decode(xdelta, source, patch, check)
    target = identify_source(built)
    round_trip = identify_source(check).sha256 == target.sha256
    check.unlink()
    if not (deterministic and round_trip):
        patch.unlink()
        parser.error(f"{patch.name}: {deterministic=} {round_trip=}")
    origin = identify_source(source)
    return {
        "component": built.name,
        "patch": patch.name,
        "patch_size": patch.stat().st_size,
        "patch_sha256": sha256_file(patch),
        "source_size": origin.size_bytes,
        "source_sha256": origin.sha256,
        "target_size": target.size_bytes,
        "target_sha256": target.sha256,
        "deterministic": deterministic,
        "round_trip": round_trip,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--built-dir", type=Path, required=True)
    parser.add_argument("--source-dir", type=Path, default=SOURCE_DIR)
    parser.add_argument("--track01", default=TRACK01, help="track 1's file name")
    parser.add_argument("--manifest", type=Path, default=SOURCE_MANIFEST)
    parser.add_argument(
        "--expect", required=True, help="SHA-256 the built track 1 must have"
    )
    parser.add_argument("--stem", required=True, help="patch filename stem")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--record", type=Path, help="also write the JSON record here")
    parser.add_argument("--xdelta", default="xdelta3")
    args = parser.parse_args(argv)

    out_dir = checked_out_dir(parser, args.out_dir)
    xdelta = shutil.which(args.xdelta)
    if xdelta is None:
        parser.error(f"{args.xdelta} not found; install xdelta3")
    source, built, differing, unchanged = check_inputs(parser, args)

    out_dir.mkdir(parents=True, exist_ok=True)
    patches = [
        make_patch(
            parser, xdelta, source[n], built[n], out_dir / patch_name(args.stem, n)
        )
        for n in differing
    ]
    record = {
        "tool": "tools.disc.make_patch",
        "ra_md5": ra_hash(source[args.track01]),
        "xdelta3_version": xdelta_version(xdelta),
        "xdelta3_encode_flags": " ".join(XDELTA_ENCODE),
        "patches": patches,
        "unchanged_components": [
            {
                "component": n,
                "size": source[n].stat().st_size,
                "sha256": sha256_file(source[n]),
            }
            for n in unchanged
        ],
    }
    text = json.dumps(record, indent=1) + "\n"
    (out_dir / f"{args.stem}.json").write_text(text)
    if args.record:
        args.record.parent.mkdir(parents=True, exist_ok=True)
        args.record.write_text(text)
    print(
        json.dumps(
            [{k: p[k] for k in ("patch", "patch_size", "round_trip")} for p in patches]
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

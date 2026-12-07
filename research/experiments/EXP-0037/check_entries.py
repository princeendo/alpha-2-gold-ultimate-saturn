"""Check an .ssp's entries with tools that do not share make_ssp's code.

Usage: python -m research.experiments.EXP-0037.check_entries SSP RECORD SOURCE

- ``zipfile.testzip`` checks every member's CRC.
- Each ``._DFR`` is applied by an external ``bspatch`` (``--bspatch``,
  default the one on the path) to the original file read from ``SOURCE``;
  the output's SHA-256 must equal the record's ``target_sha256``.
- Each ``._NEW`` member's SHA-256 must equal the record's.
- ``changes.md5`` must list exactly the ``._DFR`` files, with the MD5 of
  each original file.
- ``driveOrder.txt`` must have one line per ISO 9660 entry, by extent.

Prints one JSON summary and exits 1 on any mismatch.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from tools.disc.iso9660 import Track, primary_volume, walk


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("ssp", type=Path)
    parser.add_argument("record", type=Path)
    parser.add_argument("source", type=Path, help="the untouched Track 1")
    parser.add_argument("--bspatch", default="bspatch")
    args = parser.parse_args()
    bspatch = shutil.which(args.bspatch)
    if bspatch is None:
        parser.error(f"{args.bspatch} not found")
    record = json.loads(args.record.read_text())
    failures: list[str] = []
    archive = zipfile.ZipFile(args.ssp)
    bad_member = archive.testzip()
    if bad_member is not None:
        failures.append(f"CRC error in {bad_member}")
    names = archive.namelist()

    with args.source.open("rb") as stream:
        track = Track(stream, args.source.stat().st_size)
        volume = primary_volume(track)
        listing = list(
            walk(track, int(str(volume["root_lsn"])), int(str(volume["root_size"])))
        )
        files = {e.path.split(";")[0]: e for e in listing if not e.is_dir}
        md5_lines = archive.read("changes.md5").decode("ascii").split("\r\n")
        md5 = dict(line.split(":") for line in md5_lines if line)
        dfr = []
        with tempfile.TemporaryDirectory() as tmp:
            for item in record["files"]:
                name = item["name"]
                entry = files[name]
                old = track.read(entry.lsn, entry.size_bytes)
                old_path, new_path, patch_path = (
                    Path(tmp) / f"{name}.{kind}" for kind in ("old", "new", "dfr")
                )
                old_path.write_bytes(old)
                patch_path.write_bytes(archive.read(f"{name}._DFR"))
                subprocess.run(
                    [bspatch, str(old_path), str(new_path), str(patch_path)],
                    check=True,
                )
                got = hashlib.sha256(new_path.read_bytes()).hexdigest()
                ok = got == item["target_sha256"]
                if not ok:
                    failures.append(f"{name}: bspatch output {got}")
                if md5.get(name) != hashlib.md5(old).hexdigest().upper():
                    failures.append(f"{name}: changes.md5 differs")
                dfr.append({"name": name, "bspatch_sha256_matches": ok})

    if set(md5) != {i["name"] for i in record["files"]}:
        failures.append("changes.md5 does not list exactly the ._DFR files")
    new = []
    for item in record["new_files"]:
        got = hashlib.sha256(archive.read(f"{item['name']}._NEW")).hexdigest()
        ok = got == item["target_sha256"]
        if not ok:
            failures.append(f"{item['name']}: ._NEW is {got}")
        new.append({"name": item["name"], "sha256_matches": ok})
    expected_members = (
        [f"{i['name']}._DFR" for i in record["files"]]
        + [f"{i['name']}._NEW" for i in record["new_files"]]
        + ["version.txt", "readme.txt", "driveOrder.txt", "changes.md5", "meta.txt"]
    )
    if names != expected_members:
        failures.append(f"members differ: {names}")
    order = archive.read("driveOrder.txt").decode("ascii").split("\r\n")
    order = [line for line in order if line]
    indexes = [int(line.split(",")[1]) for line in order]
    if len(order) != record["drive_order_entries"] or indexes != list(
        range(len(order))
    ):
        failures.append("driveOrder.txt is not one numbered line per entry")
    summary = {
        "bspatch": bspatch,
        "members": len(names),
        "dfr": dfr,
        "new": new,
        "drive_order_lines": len(order),
        "version": archive.read("version.txt").decode("ascii").strip(),
        "meta": archive.read("meta.txt").decode("ascii").split("\r\n"),
        "failures": failures,
    }
    print(json.dumps(summary, indent=1))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

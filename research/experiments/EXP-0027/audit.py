"""Audit the INT-001 image against the stock catalog and the prototypes.

usage: audit.py TRACK1 CATALOG WAV PORTRAIT [UNLOCK [CAMMY_MUSIC]]

1. Runs the EXP-0025 directory audit with the five files this build
   patches in place: every stock entry keeps its LBA and size, and every
   other payload matches the catalog.
2. Rebuilds each prototype's 0.BIN with its own component at its own
   addresses and compares the SHA-256 with the value in its record.
3. Checks that the 0.BIN on the image differs from stock only where one
   component claims the byte. Each claimed byte must equal that
   component's patch, after moving the animation blocks for the
   ``combined`` layout.
4. With ``stage``, checks that each EXP-0031 stage overlay on the image is
   the stock overlay with its race window masked.

UNLOCK is the image's ``--unlock`` rule (``default`` or ``earned``), and
CAMMY_MUSIC its ``--cammy-music`` rule (``stage`` or ``theme``). The
prototype comparison in step 2 always uses ``earned`` and ``theme``.
"""

import hashlib
import json
import sys
from importlib import import_module
from pathlib import Path

build = import_module("research.experiments.EXP-0027.build_combined")
directory_audit = import_module("research.experiments.EXP-0025.audit_image")
reader = import_module("research.experiments.EXP-0009.analyze_residency")

PROTOTYPE_PROGRAMS = {  # SHA-256 of 0.BIN in each prototype record
    "rose": "1e4b2fd63ab2f227b956133e4cf2e1a517c49b8c10868c4425ef2ce04a4b6353",
    "animation": "d28cb044ee9c4b8458204029c21b5869720a44e1df2fc48fc5fb2689a0dbf975",
    "music": "dbbc830eadffbf91d6ecb58c1e07e2d17095e1651766e808f27c7ed0ba326fe4",
    "cammy": "f3158399899d51f04b8d7b220c2b30fc852f2df9a96725b40f8e438db82408f5",
}


def image_file(track: Path, catalog: dict, name: str) -> bytes:
    entry = next(e for e in catalog["files"] if e["path"] == f"{name};1")
    count = (entry["size_bytes"] + 2047) // 2048
    with track.open("rb") as handle:
        data = directory_audit.read(handle, entry["lsn"], count)
    return data[: entry["size_bytes"]]


def main() -> None:
    track, catalog_path, wav, portrait = map(Path, sys.argv[1:5])
    unlock = sys.argv[5] if len(sys.argv) > 5 else build.UNLOCKS[0]
    music = sys.argv[6] if len(sys.argv) > 6 else build.CAMMY_MUSIC[0]
    rules = {"prototype": ("earned", "theme"), "combined": (unlock, music)}
    patched = (build.PROGRAM, "OPTION.Z", *build.CAMMY_FILES)
    if music == "stage":
        patched += build.STAGE_FILES
    directory_audit.PATCHED = {f"{name};1" for name in patched}
    sys.argv = [sys.argv[0], str(track), str(catalog_path)]
    directory_audit.main()

    catalog = json.loads(catalog_path.read_text())
    files = reader.disc_files(catalog_path, build.WANTED)
    stock = files[build.PROGRAM]
    final = image_file(track, catalog, build.PROGRAM)
    print("image 0.BIN", hashlib.sha256(final).hexdigest())
    owned: dict[int, str] = {}
    for layout in ("prototype", "combined"):
        for component in build.build_components(
            files, wav, portrait, layout, *rules[layout]
        ):
            patched = component.files[build.PROGRAM]
            if layout == "prototype":
                digest = hashlib.sha256(patched).hexdigest()
                match = digest == PROTOTYPE_PROGRAMS[component.name]
                print(f"prototype {component.name} 0.BIN {digest} matches={match}")
                if not match:
                    raise SystemExit(f"{component.name} does not reproduce its record")
                continue
            for offset in build.claims(build.PROGRAM, stock, patched, component.blocks):
                if final[offset] != patched[offset]:
                    raise SystemExit(f"{component.name} byte {offset:#x} differs")
                owned[offset] = component.name
    stray = [i for i, (a, b) in enumerate(zip(stock, final, strict=True)) if a != b]
    stray = [i for i in stray if i not in owned]
    if stray:
        raise SystemExit(f"unclaimed 0.BIN changes at {stray[:8]}")
    counts: dict[str, int] = {}
    for name in owned.values():
        counts[name] = counts.get(name, 0) + 1
    changed = sum(a != b for a, b in zip(stock, final, strict=True))
    print(f"0.BIN {changed} bytes differ from stock; claimed bytes {counts}")
    if music == "stage":
        race = import_module("research.experiments.EXP-0031.build_race")
        for name in build.STAGE_FILES:
            image = image_file(track, catalog, name)
            if image != race.patch_overlay(name, files[name]):
                raise SystemExit(f"{name} is not the EXP-0031 overlay")
            changed = sum(a != b for a, b in zip(files[name], image, strict=True))
            digest = hashlib.sha256(image).hexdigest()
            print(f"{name} race window masked, {changed} bytes changed, {digest}")


if __name__ == "__main__":
    main()

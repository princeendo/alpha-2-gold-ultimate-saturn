"""Make ``add_linn.pyz``, the add-on in one file (LIN-023).

usage: python -m tools.linn_addon.package RECIPE THEMED_TRACK1 OUT

THEMED_TRACK1 is that of our own build with her theme. The tool has its SHA-256.

The same input gives the same file: each entry has one fixed time and place.
"""

from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

from tools.linn_addon.recipe import load, save

ROOT = Path(__file__).resolve().parents[2]
MODULES = ("__init__", "__main__", "arcade", "clips", "convert", "disc", "pictures")
FILES = (
    "LICENSE",
    "tools/__init__.py",
    "tools/disc/__init__.py",
    "tools/disc/iso9660.py",
    "tools/disc/sector.py",
    *(f"tools/linn_addon/{name}.py" for name in (*MODULES, "recipe", "theme")),
)
# In words that any Python 3 can read, for the message to be seen.
START = b"""import sys

if sys.version_info < (3, 12):
    sys.exit("add_linn: needs Python 3.12 or later. This is " + sys.version.split()[0])
from tools.linn_addon.__main__ import run

sys.exit(run())
"""


def build(recipe: Path, themed: Path, out: Path) -> Path:
    found = load(recipe.read_bytes())
    with themed.open("rb") as track:
        found.results["theme"] = hashlib.file_digest(track, "sha256").hexdigest()
    data = save(found)
    files = {name: (ROOT / name).read_bytes() for name in FILES}
    files = {name: text.replace(b"\r\n", b"\n") for name, text in files.items()}
    files |= {"__main__.py": START, "tools/linn_addon/linn.recipe": data}
    script = "tools/linn_addon/theme.lua"
    files[script] = (ROOT / script).read_bytes().replace(b"\r\n", b"\n")
    with out.open("wb") as handle:
        handle.write(b"#!/usr/bin/env python3\n")
        with zipfile.ZipFile(handle, "w") as archive:
            for name, content in sorted(files.items()):
                info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.create_system, info.external_attr = 3, 0o644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, content)
    return out


if __name__ == "__main__":
    print(build(*map(Path, sys.argv[1:4])))

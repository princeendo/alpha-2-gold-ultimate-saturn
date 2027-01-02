"""Add Linn Kurosawa to your patched Street Fighter Alpha 2 Gold disc.

She is made from your own arcade set of Alien vs. Predator (avsp, Europe 940520).
Your disc and your set are only read. The new disc goes in a new folder.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import pkgutil
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

from tools.linn_addon import convert, disc
from tools.linn_addon.recipe import Recipe, follow, load

UNTOUCHED = "75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9"
SPARE = 1 << 20


class Refused(Exception):
    """With what to tell the player"""


def own_recipe() -> Recipe:
    try:
        data = pkgutil.get_data("tools.linn_addon", "linn.recipe")
    except OSError:
        data = None
    if data is None:
        raise Refused("this copy of the tool has no recipe. Use add_linn.pyz.")
    return load(data)


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def check_disc(track: Path, recipe: Recipe) -> None:
    found = sha256(track)
    if found == recipe.public:
        return
    if found == UNTOUCHED:
        raise Refused(f"{track} is the untouched disc: apply the patch first.")
    if found in recipe.results.values():
        raise Refused(
            f"{track} already has Linn. To redo it, start from the patched disc."
        )
    raise Refused(
        f"{track} is not Track 1 of release {recipe.release}. Its SHA-256 is {found},"
        f" and the release's is {recipe.public}."
    )


def fill(track: Path, files: dict[str, bytes]) -> None:
    with track.open("r+b") as handle:
        for name, data in files.items():
            disc.replace(handle, name, data)


def add(cue: Path, arcade: Path, out: Path, recipe: Recipe) -> str:
    """The SHA-256 of the new Track 1"""
    part = out.with_name(out.name + ".part")
    for folder in (out, part):
        if folder.exists() or folder.is_symlink():
            raise Refused(
                f"{folder} is there already. Delete it or choose another name."
            )
    if not out.parent.is_dir():
        raise Refused(f"there is no folder {out.parent} to make {out.name} in.")
    tracks = disc.tracks(cue)
    sources = list(dict.fromkeys([cue, *tracks]))
    need = sum(path.stat().st_size for path in sources) + SPARE
    if shutil.disk_usage(out.parent).free < need:
        raise Refused(f"not enough space: {out.parent} needs {need >> 20} MB free.")
    print("Checking your disc", flush=True)
    check_disc(tracks[0], recipe)
    print("Checking your arcade set", flush=True)
    members = convert.read_set(arcade)
    print("Converting her pictures and sounds (this can take a minute)", flush=True)
    parts = convert.parts(members, recipe)
    with tracks[0].open("rb") as handle:
        files = {
            name: follow(steps, recipe.ours, parts, lambda n: disc.read(handle, n))
            for name, steps in recipe.steps.items()
        }
    print("Writing the new disc", flush=True)
    made = False
    try:
        part.mkdir()
        made = True
        for path in sources:
            shutil.copyfile(path, part / path.name)
        track = part / tracks[0].name
        fill(track, files)
        found, wanted = sha256(track), recipe.results["linn"]
        if found != wanted:
            raise Refused(
                "the new disc is not as it should be, and was removed: please report"
                f" this. Its SHA-256 was {found}, and should be {wanted}."
            )
        part.rename(out)
    except BaseException:
        if made:
            shutil.rmtree(part, ignore_errors=True)
        raise
    return found


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # a path may not fit a console's letters
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(prog="add_linn.pyz", description=__doc__)
    parser.add_argument("cue", type=Path, help="the .cue of your patched disc")
    parser.add_argument("set", type=Path, help="your avsp.zip")
    parser.add_argument(
        "--out", type=Path, required=True, help="a new folder for the disc with Linn"
    )
    args = parser.parse_args(argv)
    try:
        found = add(args.cue, args.set, args.out, own_recipe())
    except KeyboardInterrupt:
        message = "stopped. No new disc was made."
    except MemoryError:
        message = "there is not enough memory."
    except (Refused, OSError, ValueError) as error:
        message = str(error)
    else:
        print(f"Done: {args.out / args.cue.name}")
        print(f"SHA-256 of its Track 1, as published: {found}")
        return 0
    print("add_linn:", message.replace("\n", " "), file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

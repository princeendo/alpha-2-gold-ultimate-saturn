"""Files in and out of the data track of a disc image (LIN-023)."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import BinaryIO

from tools.disc import iso9660
from tools.disc.sector import RAW_SECTOR, regenerate

USER, USER_SIZE = 16, iso9660.USER_DATA  # where a sector's own data is
CUE_LIMIT = 1 << 20
FILE_LINE = re.compile(r'^\s*FILE\s+(?:"([^"]+)"|(\S+))', re.IGNORECASE | re.MULTILINE)


class DiscError(ValueError):
    """The disc image is not one that can be used."""


def tracks(cue: Path) -> list[Path]:
    """The files that a CUE names, in order"""
    try:
        with cue.open("rb") as handle:
            data = handle.read(CUE_LIMIT + 1)
    except OSError as error:
        raise DiscError(f"{cue} cannot be read ({error.strerror})") from error
    if len(data) > CUE_LIMIT or b"\0" in data:
        raise DiscError(f"{cue} is not a CUE file. Give the disc's .cue, not a track.")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252", "replace")
    out = []
    for quoted, plain in FILE_LINE.findall("\n".join(text.splitlines())):
        name = quoted or plain
        if name in (".", "..") or re.search(r"[/\\:]", name):
            raise DiscError(
                f"{cue} names {name}. The tracks must be in the same folder."
            )
        path = cue.parent / name
        if not path.is_file():
            raise DiscError(f"{cue} names {name}, which is not in its folder.")
        out.append(path)
    if not out:
        raise DiscError(f"{cue} names no tracks.")
    return out


def find(track: BinaryIO, name: str) -> tuple[iso9660.Track, iso9660.Entry]:
    try:
        image = iso9660.Track(track, track.seek(0, os.SEEK_END))
        volume = iso9660.primary_volume(image)
        root = int(str(volume["root_lsn"])), int(str(volume["root_size"]))
        for entry in iso9660.walk(image, *root):
            if entry.path.split(";")[0] == name and not entry.is_dir:
                return image, entry
    except iso9660.DiscFormatError as error:
        raise DiscError(f"not a data track ({error})") from error
    raise DiscError(f"the disc has no file {name}")


def read(track: BinaryIO, name: str) -> bytes:
    image, entry = find(track, name)
    return image.read(entry.lsn, entry.size_bytes)


def replace(track: BinaryIO, name: str, data: bytes) -> None:
    """Put ``data`` in place of a file of the same size."""
    _, entry = find(track, name)
    if len(data) != entry.size_bytes:
        raise DiscError(f"{name} is {entry.size_bytes} bytes, not {len(data)}")
    for n, at in enumerate(range(0, len(data), USER_SIZE)):
        place = (entry.lsn + n) * RAW_SECTOR
        track.seek(place)
        sector = bytearray(track.read(RAW_SECTOR))
        piece = data[at : at + USER_SIZE]
        sector[USER : USER + len(piece)] = piece
        track.seek(place)
        track.write(regenerate(sector))

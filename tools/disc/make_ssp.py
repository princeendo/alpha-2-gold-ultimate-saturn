"""Make and verify an optional Sega Saturn Patcher (.ssp) patch (REL-002).

Adapted from the Cyberbots repository, ``tools/disc/make_ssp.py`` at commit
``bac6fde`` (MIT), which came from XvSF and MSHvSF. Unchanged: the
``bsdiff40``/``bspatch`` code, the ``.ssp`` layout (``build_ssp``,
``drive_order``, ``read_ssp``, ``read_new``) and the ``--add-new`` idea of
storing added files whole as ``NAME._NEW``. Changed for this disc:

- Only the ``--add-new`` path exists. The release image adds six root files,
  so an in-place ``.ssp`` cannot describe it.
- The release Track 1 is 3,703 sectors longer than the source
  (EXP-0027 ``append_files``). The source is compared as if extended with
  blank Mode 1 sectors, and the PVD (LSN 16) may differ in its volume space
  size (bytes 80-87) only. Cyberbots required equal lengths and an
  unchanged PVD.
- The checks shared with the xdelta come from this repository's
  ``tools.disc.make_patch`` (``--expect`` in place of ``--reference``), and
  sector writes use the copied ``tools.disc.sector``.
- The title, author, URL and image name are this project's.

The ``.ssp`` is a ZIP archive. Its entries:

| Entry | Content |
| --- | --- |
| ``NAME._DFR`` | BSDIFF40 patch turning the original file ``NAME`` into the new one |
| ``NAME._NEW`` | a file the build adds, stored whole |
| ``version.txt`` | format version; the official patcher refuses a patch without it |
| ``readme.txt`` | text the official patcher shows |
| ``meta.txt`` | ``Key:Value`` lines (name, author, URL, version, description) |
| ``driveOrder.txt`` | every ISO 9660 entry of the built track by extent |
| ``changes.md5`` | ``NAME:MD5`` of each original file that has a ``._DFR`` |

The format notes are MSHvSF's (its EXP-0084) and Cyberbots' (EXP-0086,
EXP-0087). Cyberbots found that the official patcher 1.91 wrote its
``._NEW`` files with the right hashes but merged a 62-track disc into one
oversized BIN. How it rebuilds this two-track disc is untested; the
open-source ``saturn-patcher-egui`` ignores ``._NEW`` and cannot apply this
patch at all.

``rebuild_check`` proves the entries are complete, not how any patcher lays
them out: the source, extended to the built length with blank sectors, with
every ``._DFR`` applied, every ``._NEW`` file written at its built position,
and the built PVD and root directory sectors copied, must equal the built
track byte for byte.

Safety and reproducibility follow ``make_patch``: the source must be in the
tracked manifest, the built Track 1 must have the ``--expect`` hash and keep
the source's disc header, the patch is written under ``build/``, and it is
built twice and must be byte-identical.
"""

from __future__ import annotations

import argparse
import bz2
import hashlib
import io
import json
import zipfile
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from tools.disc.iso9660 import (
    FAD_OFFSET,
    RAW_SECTOR,
    SYNC,
    USER_DATA,
    Entry,
    Track,
    primary_volume,
    walk,
)
from tools.disc.make_patch import (
    OUT_DIR,
    SOURCE_DIR,
    SOURCE_MANIFEST,
    TRACK01,
    check_inputs,
    checked_out_dir,
    ra_hash,
    sha256_file,
)
from tools.disc.sector import regenerate

# The version the official patcher v1.3 wrote into MSHvSF's sample patch
# (EXP-0084). v1.95 reads "1.0" as its older text format and refuses a patch
# whose version is newer than itself, so the oldest bsdiff-format version is
# the safest.
SSP_VERSION = "1.3.7760.32512"
BSDIFF_MAGIC = b"BSDIFF40"
CHUNK = 2048
BACK = 4096
ZIP_TIME = (1980, 1, 1, 0, 0, 0)
META_KEYS = ("Name", "Author", "URL", "Version", "Description", "Contact")
PVD = 16
VOLUME_SIZE = slice(80, 88)  # both-endian volume space size in the PVD
AUTHOR = "Alpha 2 Gold Ultimate contributors"
URL = "https://github.com/princeendo/alpha-2-gold-ultimate-saturn"
TITLE = "Street Fighter Alpha 2 Gold Ultimate"
IMAGE = "Street Fighter Collection (USA) (Disc 2)"


def offtout(value: int) -> bytes:
    """bsdiff's 8-byte sign-magnitude little-endian integer."""
    magnitude = abs(value)
    if magnitude >= 1 << 63:
        raise ValueError(f"{value} does not fit")
    return (magnitude | (1 << 63 if value < 0 else 0)).to_bytes(8, "little")


def offtin(data: bytes) -> int:
    raw = int.from_bytes(data[:8], "little")
    magnitude = raw & ((1 << 63) - 1)
    return -magnitude if raw >> 63 else magnitude


def _add(base: bytes, delta: bytes, sign: int) -> bytes:
    """``base + sign * delta`` per byte, modulo 256; equal chunks skip the work."""
    out = bytearray(base)
    zero = bytes(CHUNK)
    for start in range(0, len(delta), CHUNK):
        piece = delta[start : start + CHUNK]
        if piece == zero[: len(piece)]:
            continue
        for i, value in enumerate(piece, start):
            out[i] = (out[i] + sign * value) & 0xFF
    return bytes(out)


def equal_count(a: bytes, b: bytes) -> int:
    """How many positions hold the same byte in two equal-length strings."""
    x = int.from_bytes(a, "little") ^ int.from_bytes(b, "little")
    return x.to_bytes(len(a), "little").count(0)


def common_prefix(a: bytes, i: int, b: bytes, j: int) -> int:
    """Length of the longest common prefix of ``a[i:]`` and ``b[j:]``."""
    limit = min(len(a) - i, len(b) - j)
    step, n = 1, 0
    while n < limit and a[i + n : i + n + step] == b[j + n : j + n + step]:
        n += step
        step *= 2
    while step > 1 and n < limit:
        step //= 2
        if a[i + n : i + n + step] == b[j + n : j + n + step]:
            n += step
    return min(n, limit)


class _Index:
    """Positions of each ``KEY``-byte string of ``old``, newest first."""

    KEY = 8
    CHAIN = 32

    def __init__(self, old: bytes) -> None:
        self.old = old
        self.head: dict[bytes, int] = {}
        self.prev = [-1] * len(old)
        for pos in range(len(old) - self.KEY + 1):
            key = old[pos : pos + self.KEY]
            self.prev[pos] = self.head.get(key, -1)
            self.head[key] = pos

    def longest(self, new: bytes, scan: int, hints: Sequence[int]) -> tuple[int, int]:
        """(length, old position) of the longest match for ``new[scan:]``."""
        best_len, best_pos = 0, 0
        candidates = [p for p in hints if 0 <= p < len(self.old)]
        pos = self.head.get(new[scan : scan + self.KEY], -1)
        while pos >= 0 and len(candidates) < self.CHAIN + len(hints):
            candidates.append(pos)
            pos = self.prev[pos]
        for pos in candidates:
            length = common_prefix(new, scan, self.old, pos)
            if length > best_len:
                best_len, best_pos = length, pos
        return best_len, best_pos


def _forward(old: bytes, opos: int, new: bytes, npos: int, limit: int) -> int:
    """bsdiff's forward extension: the prefix length maximising 2*matches - length."""
    limit = min(limit, len(old) - opos)
    s = best_s = best_len = i = 0
    while i < limit:
        size = min(CHUNK, limit - i)
        a = old[opos + i : opos + i + size]
        if a == new[npos + i : npos + i + size]:
            s, i = s + size, i + size
            if s * 2 - i > best_s * 2 - best_len:
                best_s, best_len = s, i
            continue
        for k in range(size):
            s += old[opos + i + k] == new[npos + i + k]
            if s * 2 - (i + k + 1) > best_s * 2 - best_len:
                best_s, best_len = s, i + k + 1
        i += size
    return best_len


def _backward(old: bytes, pos: int, new: bytes, scan: int, limit: int) -> int:
    """bsdiff's backward extension, capped at ``BACK`` bytes."""
    s = best_s = best_len = 0
    for i in range(1, min(limit, pos, BACK) + 1):
        s += old[pos - i] == new[scan - i]
        if s * 2 - i > best_s * 2 - best_len:
            best_s, best_len = s, i
    return best_len


def _sub(new: bytes, old: bytes) -> bytes:
    """``new - old`` per byte, modulo 256; equal chunks are zero."""
    out = bytearray(len(new))
    for start in range(0, len(new), CHUNK):
        a, b = old[start : start + CHUNK], new[start : start + CHUNK]
        if a != b:
            out[start : start + len(b)] = bytes(
                (y - x) & 0xFF for x, y in zip(a, b, strict=True)
            )
    return bytes(out)


def bsdiff40(old: bytes, new: bytes) -> bytes:
    """A BSDIFF40 patch from ``old`` to ``new``.

    This follows Colin Percival's bsdiff 4 scan: an exact match is taken when it
    beats continuing the current alignment by more than 8 bytes; each match is
    extended forward and backward approximately, and the gap between becomes
    extra bytes. Matches are found through an index of 8-byte strings (plus the
    current and the same-position alignments) instead of a suffix array, and
    the backward extension is capped; the output is a valid BSDIFF40 patch
    either way.
    """
    index = _Index(old)
    ctrl, diff, extra = bytearray(), bytearray(), bytearray()
    scan = length = pos = last_scan = last_pos = last_offset = 0
    while scan < len(new):
        old_score = 0
        scan += length
        scsc = scan
        while scan < len(new):
            length, pos = index.longest(new, scan, (scan + last_offset, scan))
            end = min(scan + length, len(old) - last_offset)
            if scsc < end:
                old_score += equal_count(
                    new[scsc:end], old[scsc + last_offset : end + last_offset]
                )
            scsc = max(scsc, scan + length)
            if (length == old_score and length != 0) or length > old_score + 8:
                break
            if scan + last_offset < len(old) and old[scan + last_offset] == new[scan]:
                old_score -= 1
            scan += 1
        if length == old_score and scan != len(new):
            continue
        lenf = _forward(old, last_pos, new, last_scan, scan - last_scan)
        lenb = 0
        if scan < len(new):
            lenb = _backward(old, pos, new, scan, scan - last_scan)
        if last_scan + lenf > scan - lenb:
            overlap = last_scan + lenf - (scan - lenb)
            s = best_s = lens = 0
            for i in range(overlap):
                s += (
                    new[last_scan + lenf - overlap + i]
                    == old[last_pos + lenf - overlap + i]
                )
                s -= new[scan - lenb + i] == old[pos - lenb + i]
                if s > best_s:
                    best_s, lens = s, i + 1
            lenf += lens - overlap
            lenb -= lens
        diff += _sub(new[last_scan : last_scan + lenf], old[last_pos : last_pos + lenf])
        extra += new[last_scan + lenf : scan - lenb]
        ctrl += offtout(lenf)
        ctrl += offtout(scan - lenb - (last_scan + lenf))
        ctrl += offtout(pos - lenb - (last_pos + lenf))
        last_scan, last_pos, last_offset = scan - lenb, pos - lenb, pos - scan
    parts = [bz2.compress(bytes(p), 9) for p in (ctrl, diff, extra)]
    header = BSDIFF_MAGIC + offtout(len(parts[0])) + offtout(len(parts[1]))
    return header + offtout(len(new)) + b"".join(parts)


def bspatch(old: bytes, patch: bytes) -> bytes:
    """Apply any BSDIFF40 patch (control triples of add, insert, seek)."""
    if patch[:8] != BSDIFF_MAGIC:
        raise ValueError("not a BSDIFF40 patch")
    ctrl_len, diff_len, size = (offtin(patch[8 + 8 * i : 16 + 8 * i]) for i in range(3))
    if min(ctrl_len, diff_len, size) < 0:
        raise ValueError("corrupt BSDIFF40 header")
    ctrl = bz2.decompress(patch[32 : 32 + ctrl_len])
    diff = bz2.decompress(patch[32 + ctrl_len : 32 + ctrl_len + diff_len])
    extra = bz2.decompress(patch[32 + ctrl_len + diff_len :])
    new = bytearray()
    old_pos = c = d = e = 0
    while len(new) < size:
        add, insert, seek = (offtin(ctrl[c + 8 * i : c + 8 * i + 8]) for i in range(3))
        c += 24
        if add < 0 or insert < 0 or len(new) + add + insert > size:
            raise ValueError("corrupt BSDIFF40 control")
        window = bytearray(add)
        lo, hi = max(old_pos, 0), min(old_pos + add, len(old))
        if lo < hi:
            window[lo - old_pos : hi - old_pos] = old[lo:hi]
        new += _add(bytes(window), diff[d : d + add], 1)
        d += add
        new += extra[e : e + insert]
        e += insert
        old_pos += add + seek
    return bytes(new)


@dataclass(frozen=True)
class FileChange:
    name: str
    lsn: int
    size: int
    old: bytes
    new: bytes


def disc_name(entry: Entry) -> str:
    """The patcher's name for an entry: no ``;1``, backslash separators."""
    return "\\".join(part.split(";")[0] for part in entry.path.split("/"))


def entries(path: Path) -> list[Entry]:
    with path.open("rb") as stream:
        track = Track(stream, path.stat().st_size)
        volume = primary_volume(track)
        lsn, size = int(str(volume["root_lsn"])), int(str(volume["root_size"]))
        return list(walk(track, lsn, size))


def _bcd(value: int) -> int:
    return ((value // 10) << 4) | (value % 10)


def blank_sector(lsn: int) -> bytes:
    """A Mode 1 sector at ``lsn`` with zero user data and valid EDC/ECC."""
    minute, rest = divmod(lsn + FAD_OFFSET, 75 * 60)
    second, frame = divmod(rest, 75)
    header = bytes([_bcd(minute), _bcd(second), _bcd(frame), 1])
    return regenerate(SYNC + header + bytes(RAW_SECTOR - 16))


def _source_sectors(stream: BinaryIO, count: int) -> Iterator[bytes]:
    """``count`` raw sectors: the source's, then blank sectors past its end."""
    stream.seek(0)
    for lsn in range(count):
        raw = stream.read(RAW_SECTOR)
        yield raw if len(raw) == RAW_SECTOR else blank_sector(lsn)


def root_sectors(track_path: Path) -> list[int]:
    with track_path.open("rb") as stream:
        volume = primary_volume(Track(stream, track_path.stat().st_size))
    root_lsn, root_size = int(str(volume["root_lsn"])), int(str(volume["root_size"]))
    return list(range(root_lsn, root_lsn + (root_size + USER_DATA - 1) // USER_DATA))


def _volume_size_only(source_raw: bytes, built_raw: bytes) -> bool:
    """Whether two PVD sectors differ in the volume space size alone."""
    a = bytearray(source_raw[16 : 16 + USER_DATA])
    b = bytearray(built_raw[16 : 16 + USER_DATA])
    a[VOLUME_SIZE] = b[VOLUME_SIZE]
    return a == b


def changed_and_new_files(
    source: Path, built: Path
) -> tuple[list[FileChange], list[FileChange], list[int]]:
    """(changed files, new root files, root directory LSNs).

    Every source entry must be in the built listing unchanged; the built
    listing may add root files only, and the built track may be longer. A
    differing sector must belong to a changed or new file or the root
    directory, or be the PVD with only its volume size changed. Sectors past
    the source's end are compared with blank sectors.
    """
    if built.stat().st_size < source.stat().st_size:
        raise ValueError("the built track is shorter than the source")
    old_listing = entries(source)
    new_listing = entries(built)
    key = [(e.path, e.lsn, e.size_bytes, e.flags) for e in old_listing]
    built_keys = {(e.path, e.lsn, e.size_bytes, e.flags) for e in new_listing}
    if not set(key) <= built_keys:
        raise ValueError("a source entry moved or changed size; an .ssp cannot move")
    added = [
        e for e in new_listing if (e.path, e.lsn, e.size_bytes, e.flags) not in key
    ]
    for entry in added:
        if entry.is_dir or "/" in entry.path:
            raise ValueError(f"{entry.path}: only new root files are supported")
    root = root_sectors(built)
    if root != root_sectors(source):
        raise ValueError("the root directory moved or changed size")
    owner: dict[int, Entry] = {}
    for entry in new_listing:
        if not entry.is_dir:
            for i in range((entry.size_bytes + USER_DATA - 1) // USER_DATA):
                owner[entry.lsn + i] = entry
    touched: dict[str, Entry] = {}
    count = built.stat().st_size // RAW_SECTOR
    with source.open("rb") as a, built.open("rb") as b:
        for index, raw_a in enumerate(_source_sectors(a, count)):
            raw_b = b.read(RAW_SECTOR)
            if raw_a == raw_b:
                continue
            owned = owner.get(index)
            if owned is not None:
                touched[owned.path] = owned
            elif index == PVD and _volume_size_only(raw_a, raw_b):
                continue
            elif index not in root:
                raise ValueError(f"LSN {index} differs outside any file")
    new_paths = {e.path for e in added}
    changes: list[FileChange] = []
    new_files: list[FileChange] = []
    with source.open("rb") as a, built.open("rb") as b:
        track_a = Track(a, source.stat().st_size)
        track_b = Track(b, built.stat().st_size)
        for entry in sorted(touched.values(), key=lambda e: e.lsn):
            if "/" in entry.path:
                raise ValueError(f"{entry.path}: only root files are supported")
            if entry.path in new_paths:
                continue
            old = track_a.read(entry.lsn, entry.size_bytes)
            new = track_b.read(entry.lsn, entry.size_bytes)
            changes.append(
                FileChange(disc_name(entry), entry.lsn, entry.size_bytes, old, new)
            )
        for entry in added:  # whole, even where its sectors equal the source's
            data = track_b.read(entry.lsn, entry.size_bytes)
            new_files.append(
                FileChange(disc_name(entry), entry.lsn, entry.size_bytes, b"", data)
            )
    return changes, sorted(new_files, key=lambda c: c.lsn), root


def read_new(ssp: bytes) -> dict[str, bytes]:
    """The ``._NEW`` entries of an ``.ssp``, by file name."""
    with zipfile.ZipFile(io.BytesIO(ssp)) as archive:
        return {
            n.removesuffix("._NEW"): archive.read(n)
            for n in archive.namelist()
            if n.endswith("._NEW")
        }


def read_ssp(ssp: bytes) -> tuple[dict[str, str], dict[str, bytes]]:
    """(``changes.md5`` by name, ``._DFR`` patch by name)."""
    with zipfile.ZipFile(io.BytesIO(ssp)) as archive:
        names = archive.namelist()
        if "version.txt" not in names or "driveOrder.txt" not in names:
            raise ValueError("not an .ssp: version.txt or driveOrder.txt is missing")
        md5 = {}
        for line in archive.read("changes.md5").decode("ascii").splitlines():
            if line.strip():
                name, digest = line.split(":")
                md5[name.strip()] = digest.strip().upper()
        patches = {
            n.removesuffix("._DFR"): archive.read(n)
            for n in names
            if n.endswith("._DFR")
        }
    return md5, patches


def rebuild_check(ssp: bytes, source: Path, built: Path, target: Path) -> bool:
    """Whether the ``.ssp``'s entries fully describe ``built``.

    ``target``: ``source`` extended to ``built``'s length with blank sectors,
    every ``._DFR`` applied in place, every ``._NEW`` file written at its
    position in ``built``, and ``built``'s PVD and root directory sectors
    copied. True when it equals ``built``. This checks the patch's content,
    not how any patcher lays the files out.
    """
    md5, patches = read_ssp(ssp)
    added = read_new(ssp)
    old_files = {disc_name(e): e for e in entries(source) if not e.is_dir}
    new_files = {disc_name(e): e for e in entries(built) if not e.is_dir}
    spans: dict[int, bytes] = {}

    def place(lsn: int, size: int, data: bytes) -> None:
        if len(data) != size:
            raise ValueError(f"LSN {lsn}: {len(data)} bytes for a {size}-byte file")
        for i in range((size + USER_DATA - 1) // USER_DATA):
            if lsn + i in spans:
                raise ValueError(f"entries overlap at LSN {lsn + i}")
            spans[lsn + i] = data[i * USER_DATA : (i + 1) * USER_DATA]

    with source.open("rb") as stream:
        track = Track(stream, source.stat().st_size)
        for name, patch in sorted(patches.items()):
            entry = old_files[name]
            old = track.read(entry.lsn, entry.size_bytes)
            if hashlib.md5(old).hexdigest().upper() != md5[name]:
                raise ValueError(f"{name}: the source file's MD5 does not match")
            place(entry.lsn, entry.size_bytes, bspatch(old, patch))
    for name, data in sorted(added.items()):
        entry = new_files[name]
        place(entry.lsn, entry.size_bytes, data)
    copied = {PVD, *root_sectors(built)}
    count = built.stat().st_size // RAW_SECTOR
    with source.open("rb") as src, built.open("rb") as b, target.open("wb") as dst:
        for index, raw in enumerate(_source_sectors(src, count)):
            if index in copied:
                b.seek(index * RAW_SECTOR)
                raw = b.read(RAW_SECTOR)
            elif index in spans:
                piece = spans[index]
                user = piece + raw[16 + len(piece) : 16 + USER_DATA]
                raw = regenerate(raw[:16] + user + raw[16 + USER_DATA :])
            dst.write(raw)
    return sha256_file(target) == sha256_file(built)


def drive_order(listing: Sequence[Entry]) -> str:
    """``driveOrder.txt``: entries by extent, as the official patcher lists them.

    The XA mode is 0: the patcher derives it from extended attributes, which
    MSHvSF's directory records do not have (EXP-0084). Whether the official
    patcher needs anything else for this disc is unknown.
    """
    ordered = sorted(listing, key=lambda e: e.lsn)
    return "".join(f"{disc_name(e)},{i},0\r\n" for i, e in enumerate(ordered))


def build_ssp(
    changes: Sequence[FileChange],
    listing: Sequence[Entry],
    meta: dict[str, str],
    image: str = IMAGE,
    new: Sequence[FileChange] = (),
) -> bytes:
    """The .ssp bytes; identical inputs give identical bytes.

    ``new``: files to add, stored whole as ``NAME._NEW``.
    """
    md5 = "".join(
        f"{c.name.upper()}:{hashlib.md5(c.old).hexdigest().upper()}\r\n"
        for c in changes
    )
    readme = "\r\n".join(
        [
            meta["Name"],
            f"Version {meta['Version']}",
            meta["Description"],
            "",
            "Apply to an untouched Redump image of",
            f"{image}. Source and instructions:",
            meta["URL"],
            "",
        ]
    )
    members = [(f"{c.name.upper()}._DFR", bsdiff40(c.old, c.new)) for c in changes]
    members += [(f"{c.name.upper()}._NEW", c.new) for c in new]
    members += [
        ("version.txt", f"{SSP_VERSION}\r\n".encode("ascii")),
        ("readme.txt", readme.encode("ascii")),
        ("driveOrder.txt", drive_order(listing).encode("ascii")),
        ("changes.md5", md5.encode("ascii")),
        ("meta.txt", "".join(f"{k}:{meta[k]}\r\n" for k in META_KEYS).encode("ascii")),
    ]
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, data in members:
            info = zipfile.ZipInfo(name, ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0
            archive.writestr(info, data, compresslevel=9)
    return out.getvalue()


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
    parser.add_argument("--release-version", required=True, help="e.g. 0.1.0")
    parser.add_argument("--description", default="", help="one line for meta.txt")
    parser.add_argument("--title", default=TITLE, help="meta.txt Name")
    parser.add_argument("--author", default=AUTHOR, help="meta.txt Author")
    parser.add_argument("--url", default=URL, help="meta.txt URL; Contact adds /issues")
    parser.add_argument("--image", default=IMAGE, help="source image named in readme")
    args = parser.parse_args(argv)

    out_dir = checked_out_dir(parser, args.out_dir)
    source, built, differing, _ = check_inputs(parser, args)
    track01 = args.track01
    if differing != [track01]:
        parser.error(f"an .ssp patches track 1 only; differing: {differing}")
    target_sha256 = sha256_file(built[track01])

    meta = {
        "Name": args.title,
        "Author": args.author,
        "URL": args.url,
        "Version": args.release_version,
        "Description": args.description,
        "Contact": args.url + "/issues",
    }
    try:
        changes, new, _ = changed_and_new_files(source[track01], built[track01])
    except ValueError as error:
        parser.error(str(error))
    listing = entries(built[track01])
    ssp = build_ssp(changes, listing, meta, args.image, new)
    deterministic = ssp == build_ssp(changes, listing, meta, args.image, new)
    out_dir.mkdir(parents=True, exist_ok=True)
    patch = out_dir / f"{args.stem}.ssp"
    patch.write_bytes(ssp)
    check = out_dir / f"{args.stem}.ssp.rebuilt.bin"
    round_trip = rebuild_check(ssp, source[track01], built[track01], check)
    check.unlink()
    if not (deterministic and round_trip):
        parser.error(f"{patch.name}: {deterministic=} {round_trip=}")
    with zipfile.ZipFile(io.BytesIO(ssp)) as archive:
        sizes = {i.filename: i.compress_size for i in archive.infolist()}
    record = {
        "tool": "tools.disc.make_ssp",
        "expect": args.expect,
        "ra_md5": ra_hash(source[track01]),
        "ssp_version": SSP_VERSION,
        "patch": patch.name,
        "patch_size": len(ssp),
        "patch_sha256": hashlib.sha256(ssp).hexdigest(),
        "component": track01,
        "source_size": source[track01].stat().st_size,
        "source_sha256": sha256_file(source[track01]),
        "target_size": built[track01].stat().st_size,
        "target_sha256": target_sha256,
        "deterministic": deterministic,
        "round_trip": round_trip,
        "round_trip_kind": (
            "rebuild_check: source extended with blank sectors, ._DFR applied,"
            " ._NEW written at the built positions, the built PVD and root"
            " directory copied (the entries are complete; no patcher's layout"
            " is tested)"
        ),
        "drive_order_entries": len(listing),
        "new_files": [
            {
                "name": c.name,
                "lsn": c.lsn,
                "size": c.size,
                "target_sha256": hashlib.sha256(c.new).hexdigest(),
                "new_stored_size": sizes[f"{c.name.upper()}._NEW"],
            }
            for c in new
        ],
        "files": [
            {
                "name": c.name,
                "lsn": c.lsn,
                "size": c.size,
                "source_md5": hashlib.md5(c.old).hexdigest(),
                "target_sha256": hashlib.sha256(c.new).hexdigest(),
                "dfr_stored_size": sizes[f"{c.name.upper()}._DFR"],
            }
            for c in changes
        ],
    }
    text = json.dumps(record, indent=1) + "\n"
    (out_dir / f"{args.stem}.ssp.json").write_text(text)
    if args.record:
        args.record.parent.mkdir(parents=True, exist_ok=True)
        args.record.write_text(text)
    print(json.dumps({k: record[k] for k in ("patch", "patch_size", "round_trip")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

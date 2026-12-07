"""Tests for ``tools.disc.make_ssp`` (REL-002), synthetic data only.

The bsdiff tests are copied from the Cyberbots repository,
``tests/unit/test_make_ssp.py`` at commit ``bac6fde`` (MIT). The image tests
are new: they cover a built track that is longer than the source and a PVD
whose volume size changes, as in this project's release image.
"""

from __future__ import annotations

import io
import shutil
import struct
import subprocess
import zipfile
from pathlib import Path

import pytest

from tests.unit.test_iso9660 import dir_record, make_image, raw_sector
from tools.disc.iso9660 import RAW_SECTOR, check_track
from tools.disc.make_ssp import (
    BSDIFF_MAGIC,
    IMAGE,
    SSP_VERSION,
    blank_sector,
    bsdiff40,
    bspatch,
    build_ssp,
    changed_and_new_files,
    entries,
    offtin,
    offtout,
    read_new,
    read_ssp,
    rebuild_check,
)
from tools.disc.sector import is_valid, regenerate

META = {
    "Name": "Test",
    "Author": "Someone",
    "URL": "https://example.invalid",
    "Version": "0.0.1",
    "Description": "synthetic",
    "Contact": "https://example.invalid/issues",
}
SOURCE_SECTORS = 24  # make_image: LSN 0-23


def valid_image() -> bytes:
    raw = make_image()
    return b"".join(
        regenerate(raw[i : i + RAW_SECTOR]) for i in range(0, len(raw), RAW_SECTOR)
    )


def put(raw: bytearray, lsn: int, user: bytes) -> None:
    raw[lsn * RAW_SECTOR : (lsn + 1) * RAW_SECTOR] = regenerate(raw_sector(lsn, user))


def grown(
    tmp_path: Path,
    *,
    a_lsn: int = 20,
    pvd_extra: bool = False,
    volume: int = 27,
) -> tuple[Path, Path]:
    """Source, and a build that changes A.BIN, adds C.BIN past the source's
    end (LSN 24-25), keeps one blank padding sector (LSN 26) and raises the
    PVD volume size, the shape of EXP-0027 ``append_files``."""
    source = tmp_path / "source.bin"
    source.write_bytes(valid_image())
    raw = bytearray(source.read_bytes())
    raw += b"".join(blank_sector(lsn) for lsn in range(SOURCE_SECTORS, 27))
    root = (
        dir_record(b"\x00", 18, 2048, 2)
        + dir_record(b"\x01", 18, 2048, 2)
        + dir_record(b"A.BIN;1", a_lsn, 5, 0)
        + dir_record(b"C.BIN;1", 24, 2051, 0)
        + dir_record(b"SUB", 19, 2048, 2)
    )
    pvd = bytearray(raw[16 * RAW_SECTOR + 16 : 16 * RAW_SECTOR + 16 + 2048])
    struct.pack_into("<I", pvd, 80, volume)
    struct.pack_into(">I", pvd, 84, volume)
    if pvd_extra:
        pvd[40] ^= 0x20
    put(raw, 16, bytes(pvd))
    put(raw, 18, root)
    put(raw, 20, b"HELLO")
    put(raw, 24, b"N" * 2048)
    put(raw, 25, b"EW!")
    built = tmp_path / "built.bin"
    built.write_bytes(bytes(raw))
    return source, built


def test_offt_round_trips_sign_magnitude() -> None:
    for value in (0, 1, 2352, -1, -(1 << 40)):
        assert offtin(offtout(value)) == value
    assert offtout(-1) == b"\x01" + bytes(6) + b"\x80"


def test_bsdiff40_round_trips() -> None:
    old = bytes(range(256)) * 40
    new = bytearray(old)
    new[5000:5010] = b"0123456789"
    patch = bsdiff40(old, bytes(new))
    assert patch[:8] == BSDIFF_MAGIC
    assert offtin(patch[24:32]) == len(new)
    assert bspatch(old, patch) == bytes(new)


def test_bsdiff40_matches_moved_data() -> None:
    blob = bytes((i * 7919 + (i >> 5) * 31) % 251 for i in range(20000))
    old = blob + bytes(1000)
    new = bytes(1000) + blob
    patch = bsdiff40(old, new)
    assert bspatch(old, patch) == new
    assert len(patch) < 600
    assert bspatch(b"", bsdiff40(b"", b"abc")) == b"abc"


@pytest.mark.skipif(shutil.which("bspatch") is None, reason="no system bspatch")
def test_system_bspatch_applies_the_patch(tmp_path: Path) -> None:
    old = bytes(range(256)) * 40
    new = old[:100] + b"\xff" * 300 + old[400:]
    (tmp_path / "old").write_bytes(old)
    (tmp_path / "p").write_bytes(bsdiff40(old, new))
    subprocess.run(
        ["bspatch", str(tmp_path / "old"), str(tmp_path / "new"), str(tmp_path / "p")],
        check=True,
    )
    assert (tmp_path / "new").read_bytes() == new


def test_blank_sector_is_a_valid_addressed_mode1_sector() -> None:
    data = b"".join(blank_sector(lsn) for lsn in (0, 4350, 204_626))
    assert all(is_valid(data[i : i + RAW_SECTOR]) for i in range(0, len(data), 2352))
    check = check_track(io.BytesIO(blank_sector(0)), RAW_SECTOR)
    assert (check.bad_sync, check.non_mode1, check.address_mismatch) == (0, 0, 0)
    assert blank_sector(4350)[12:16] == bytes([0x01, 0x00, 0x00, 0x01])  # 1:00:00


def test_a_longer_track_is_described_and_rebuilt(tmp_path: Path) -> None:
    source, built = grown(tmp_path)
    changes, new, root = changed_and_new_files(source, built)
    assert [(c.name, c.lsn, c.old, c.new) for c in changes] == [
        ("A.BIN", 20, b"hello", b"HELLO")
    ]
    assert [(c.name, c.lsn, c.new) for c in new] == [
        ("C.BIN", 24, b"N" * 2048 + b"EW!")
    ]
    assert root == [18]
    listing = entries(built)
    ssp = build_ssp(changes, listing, META, new=new)
    assert ssp == build_ssp(changes, listing, META, new=new)
    archive = zipfile.ZipFile(io.BytesIO(ssp))
    assert archive.namelist() == [
        "A.BIN._DFR",
        "C.BIN._NEW",
        "version.txt",
        "readme.txt",
        "driveOrder.txt",
        "changes.md5",
        "meta.txt",
    ]
    assert archive.read("version.txt") == f"{SSP_VERSION}\r\n".encode()
    assert archive.read("driveOrder.txt") == (
        b"SUB,0,0\r\nA.BIN,1,0\r\nSUB\\B.DAT,2,0\r\nC.BIN,3,0\r\n"
    )
    assert f"{IMAGE}. Source".encode() in archive.read("readme.txt")
    assert read_new(ssp) == {"C.BIN": b"N" * 2048 + b"EW!"}
    assert read_ssp(ssp)[0] == {"A.BIN": "5D41402ABC4B2A76B9719D911017C592"}
    rebuilt = tmp_path / "rebuilt.bin"
    assert rebuild_check(ssp, source, built, rebuilt)
    assert rebuilt.read_bytes() == built.read_bytes()


def test_rebuild_check_fails_without_the_new_entry(tmp_path: Path) -> None:
    source, built = grown(tmp_path)
    changes, _, _ = changed_and_new_files(source, built)
    ssp = build_ssp(changes, entries(built), META)
    assert not rebuild_check(ssp, source, built, tmp_path / "rebuilt.bin")


def test_rebuild_check_refuses_a_different_source(tmp_path: Path) -> None:
    source, built = grown(tmp_path)
    changes, new, _ = changed_and_new_files(source, built)
    ssp = build_ssp(changes, entries(built), META, new=new)
    other = bytearray(source.read_bytes())
    put(other, 20, b"jello")
    wrong = tmp_path / "wrong.bin"
    wrong.write_bytes(bytes(other))
    with pytest.raises(ValueError, match="MD5"):
        rebuild_check(ssp, wrong, built, tmp_path / "rebuilt.bin")


def test_other_pvd_changes_are_refused(tmp_path: Path) -> None:
    source, built = grown(tmp_path, pvd_extra=True)
    with pytest.raises(ValueError, match="LSN 16 differs outside any file"):
        changed_and_new_files(source, built)


def test_unowned_padding_must_be_blank(tmp_path: Path) -> None:
    source, built = grown(tmp_path)
    raw = bytearray(built.read_bytes())
    put(raw, 26, b"junk")
    built.write_bytes(bytes(raw))
    with pytest.raises(ValueError, match="LSN 26 differs outside any file"):
        changed_and_new_files(source, built)


def test_a_moved_source_entry_is_refused(tmp_path: Path) -> None:
    source, built = grown(tmp_path, a_lsn=23)
    with pytest.raises(ValueError, match="moved"):
        changed_and_new_files(source, built)


def test_a_shorter_track_is_refused(tmp_path: Path) -> None:
    source, built = grown(tmp_path)
    with pytest.raises(ValueError, match="shorter"):
        changed_and_new_files(built, source)

"""Her files in and out of a data track (LIN-023), on a made-up disc."""

import io
from pathlib import Path

import pytest

from tests.unit.test_iso9660 import make_image
from tools.disc.sector import RAW_SECTOR, is_valid, regenerate
from tools.linn_addon import disc


def made_up_track() -> bytes:
    """A.BIN (5 bytes, in sector 20) and SUB/B.DAT (2,050 bytes, in 21 and 22)"""
    image = make_image()
    starts = range(0, len(image), RAW_SECTOR)
    return b"".join(regenerate(image[at : at + RAW_SECTOR]) for at in starts)


def test_a_replaced_file_reads_back_and_its_sectors_are_valid() -> None:
    before = made_up_track()
    track = io.BytesIO(before)
    new = bytes(i * 7 & 0xFF for i in range(2050))
    disc.replace(track, "SUB/B.DAT", new)
    after = track.getvalue()
    assert disc.read(track, "SUB/B.DAT") == new
    assert disc.read(track, "A.BIN") == b"hello"
    assert len(after) == len(before)
    for n in range(len(after) // RAW_SECTOR):
        at = slice(n * RAW_SECTOR, (n + 1) * RAW_SECTOR)
        assert is_valid(after[at])
        assert (after[at] != before[at]) == (n in (21, 22))
    disc.replace(track, "SUB/B.DAT", b"X" * 2048 + b"YZ")
    assert track.getvalue() == before


def test_only_a_file_of_the_same_size_and_name_is_replaced() -> None:
    track = io.BytesIO(made_up_track())
    with pytest.raises(disc.DiscError, match=r"A\.BIN"):
        disc.replace(track, "A.BIN", b"hello!")
    for name in ("NONE.BIN", "SUB"):
        with pytest.raises(disc.DiscError, match=name):
            disc.replace(track, name, b"")
    assert track.getvalue() == made_up_track()


def test_what_is_not_a_disc_is_refused() -> None:
    for data in (b"", b"x", bytes(30 * RAW_SECTOR)):
        with pytest.raises(disc.DiscError):
            disc.read(io.BytesIO(data), "A.BIN")


@pytest.mark.parametrize("encoding", ("utf-8", "utf-8-sig", "cp1252"))
def test_the_cue_names_the_tracks(tmp_path: Path, encoding: str) -> None:
    folder = tmp_path / "my discs é"
    folder.mkdir()
    names = ["gold (été).bin", "Track 2.bin"]
    for name in names:
        (folder / name).write_bytes(b"")
    cue = folder / "a disc.cue"
    text = f'FILE "{names[0]}" BINARY\r\n  TRACK 01 MODE1/2352\r\nfile "{names[1]}" '
    cue.write_bytes((text + "BINARY\r\n  TRACK 02 AUDIO\r\n").encode(encoding))
    assert disc.tracks(cue) == [folder / name for name in names]


@pytest.mark.parametrize("end", ("\n", "\r\n", "\r"))
def test_each_kind_of_line_end(tmp_path: Path, end: str) -> None:
    for name in ("a.bin", "b.bin"):
        (tmp_path / name).write_bytes(b"")
    text = end.join(('FILE "a.bin" BINARY', "  TRACK 01", 'FILE "b.bin" BINARY', ""))
    (tmp_path / "a.cue").write_bytes(text.encode())
    found = disc.tracks(tmp_path / "a.cue")
    assert found == [tmp_path / "a.bin", tmp_path / "b.bin"]


def test_a_cue_may_have_names_without_quotes(tmp_path: Path) -> None:
    (tmp_path / "a.bin").write_bytes(b"")
    (tmp_path / "a.cue").write_text("FILE a.bin BINARY\n")
    assert disc.tracks(tmp_path / "a.cue") == [tmp_path / "a.bin"]


@pytest.mark.parametrize(
    "text, words",
    (
        ("", "no tracks"),
        ('FILE "none.bin" BINARY\n', r"none\.bin"),
        ('FILE "../a.bin" BINARY\n', "same folder"),
        ('FILE "/a.bin" BINARY\n', "same folder"),
        ('FILE "b\\a.bin" BINARY\n', "same folder"),
    ),
)
def test_a_cue_that_cannot_be_followed(tmp_path: Path, text: str, words: str) -> None:
    (tmp_path / "a.cue").write_text(text)
    with pytest.raises(disc.DiscError, match=words):
        disc.tracks(tmp_path / "a.cue")


def test_a_track_given_as_the_cue(tmp_path: Path) -> None:
    (tmp_path / "a.bin").write_bytes(made_up_track())
    for name in ("a.bin", "none.cue"):
        with pytest.raises(disc.DiscError, match=name):
            disc.tracks(tmp_path / name)

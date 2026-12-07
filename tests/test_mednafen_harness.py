from pathlib import Path

import pytest

from tools.mednafen_harness import cue_files, identity


def test_cue_files_and_identities(tmp_path: Path) -> None:
    cue = tmp_path / "disc.cue"
    cue.write_text('FILE "track one.bin" BINARY\nFILE track2.bin BINARY\n')
    (tmp_path / "track one.bin").write_bytes(b"abc")
    (tmp_path / "track2.bin").write_bytes(b"")
    files = cue_files(cue)
    assert [p.name for p in files] == ["track one.bin", "track2.bin"]
    assert identity(files[0])["sha256"] == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
    assert identity(files[0])["bytes"] == 3


def test_cue_without_tracks_is_rejected(tmp_path: Path) -> None:
    cue = tmp_path / "empty.cue"
    cue.write_text("REM no files\n")
    with pytest.raises(ValueError, match="no FILE"):
        cue_files(cue)

from pathlib import Path

import pytest

from tools.disc import build_noop
from tools.disc.hash_source import identify_source


@pytest.fixture
def source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    track = source_dir / "track.bin"
    track.write_bytes(b"synthetic track")
    cue = source_dir / build_noop.CUE_NAME
    cue.write_bytes(b'FILE "track.bin" BINARY\r\n')
    monkeypatch.setattr(
        build_noop, "COMPONENTS", (identify_source(track), identify_source(cue))
    )
    return source_dir


def test_build_copies_bytes_and_rejects_existing_output(source: Path) -> None:
    output = source.parent / "build" / "control"
    cue = build_noop.build_noop(source, output)

    assert cue.read_bytes() == (source / cue.name).read_bytes()
    assert (output / "track.bin").read_bytes() == (source / "track.bin").read_bytes()
    with pytest.raises(FileExistsError):
        build_noop.build_noop(source, output)
    assert cue.is_file()


def test_unpinned_component_leaves_no_build(source: Path) -> None:
    cue = source / build_noop.CUE_NAME
    cue.write_bytes(b"different cue")
    output = source.parent / "build" / "control"

    with pytest.raises(ValueError, match="pinned input"):
        build_noop.build_noop(source, output)

    assert not output.exists()
    assert cue.read_bytes() == b"different cue"

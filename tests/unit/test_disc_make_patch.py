"""Tests for ``tools.disc.make_patch`` (REL-001), synthetic data only.

Adapted from the Night Warriors Deluxe repository,
``tests/unit/test_disc_make_patch.py`` at commit
``876cd71192cd0c6e6df979bf402169d14db3471d`` (MIT). Changed: synthetic raw
sectors replace the sibling image fixtures, and ``--expect`` replaces the
reference file.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from tools.disc import make_patch
from tools.disc.make_patch import (
    SYNC,
    TRACK01,
    compare_images,
    components,
    decode,
    encode,
    load_manifest_hashes,
    patch_name,
    ra_hash,
    ra_header,
)

needs_xdelta = pytest.mark.skipif(
    shutil.which("xdelta3") is None, reason="needs xdelta3"
)
TRACK = "s (Track 1).bin"
# Synthetic: the field layout of a Saturn system ID, not the disc's bytes.
HEADER = b"SEGA SEGASATURN SEGA TP T-00    T-0000H   V1.000".ljust(512, b" ")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mode1_track(*users: bytes) -> bytes:
    """Raw 2352-byte Mode 1 sectors; address and EDC/ECC bytes are not read."""
    return b"".join(
        SYNC + b"\x00\x02\x00\x01" + u.ljust(2048, b"\x00") + bytes(288) for u in users
    )


def synthetic_release(tmp_path: Path, built_header: bytes = HEADER) -> list[str]:
    """Source and built images (one changed and one added sector) and arguments."""
    source, built = tmp_path / "source", tmp_path / "built"
    source.mkdir()
    built.mkdir()
    (source / TRACK).write_bytes(mode1_track(HEADER, b"files", b"stock"))
    target = mode1_track(built_header, b"files", b"patched", b"appended")
    (built / TRACK).write_bytes(target)
    for folder in (source, built):
        (folder / "s.cue").write_text("FILE")
    manifest = tmp_path / "manifest.md"
    manifest.write_text(
        " | ".join(f"`{sha(p.read_bytes())}`" for p in source.iterdir())
    )
    return [
        *("--source-dir", str(source), "--built-dir", str(built)),
        *("--track01", TRACK, "--manifest", str(manifest)),
        *("--expect", sha(target), "--stem", "t"),
        *("--out-dir", str(tmp_path / "build" / "release")),
    ]


def test_compare_images_lists_differing_and_unchanged(tmp_path: Path) -> None:
    for folder, track in (("a", b"1"), ("b", b"2")):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "x (Track 1).bin").write_bytes(track)
        (tmp_path / folder / "x.cue").write_bytes(b"c")
        (tmp_path / folder / "notes.txt").write_text(folder)
    source, built = components(tmp_path / "a"), components(tmp_path / "b")
    assert compare_images(source, built) == (["x (Track 1).bin"], ["x.cue"])
    del built["x.cue"]
    with pytest.raises(ValueError, match="component names differ"):
        compare_images(source, built)


def test_patch_name_uses_the_track_label() -> None:
    assert patch_name("a2g", TRACK01) == "a2g.Track1.xdelta"
    assert patch_name("a2g", "disc.bin") == "a2g.disc.xdelta"


def test_manifest_hashes_are_whole_64_digit_tokens(tmp_path: Path) -> None:
    manifest = tmp_path / "manifest.md"
    manifest.write_text(f"| `x.bin` | 5 | `{'ab' * 32}` |\n{'c' * 65} {'d' * 40}")
    assert load_manifest_hashes(manifest) == {"ab" * 32}


def test_ra_header_is_sector_0_user_data_only(tmp_path: Path) -> None:
    a, b, c = tmp_path / "a.bin", tmp_path / "b.bin", tmp_path / "c.bin"
    a.write_bytes(mode1_track(HEADER + b"boot code", b"files"))
    b.write_bytes(mode1_track(HEADER + b"other code", b"ultimate"))
    c.write_bytes(bytes(2352))
    assert ra_header(a) == HEADER
    assert ra_hash(a) == ra_hash(b) == hashlib.md5(HEADER).hexdigest()
    with pytest.raises(ValueError, match="raw Mode 1 sector"):
        ra_header(c)


@needs_xdelta
def test_xdelta_round_trip_and_wrong_source(tmp_path: Path) -> None:
    source, target = tmp_path / "s.bin", tmp_path / "t.bin"
    data = bytes(range(256)) * 400
    source.write_bytes(data)
    target.write_bytes(data[:1000] + b"GOLD!" + data[1005:])
    patch, out = tmp_path / "p.xdelta", tmp_path / "o.bin"
    encode("xdelta3", source, target, patch)
    decode("xdelta3", source, patch, out)
    assert out.read_bytes() == target.read_bytes()
    wrong = tmp_path / "w.bin"
    wrong.write_bytes(bytes(len(data)))
    with pytest.raises(subprocess.CalledProcessError):
        decode("xdelta3", wrong, patch, tmp_path / "w_out.bin")


@needs_xdelta
def test_make_patch_end_to_end(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(make_patch, "REPO_ROOT", tmp_path)
    args = synthetic_release(tmp_path)
    committed = tmp_path / "release" / "t.json"
    assert make_patch.main([*args, "--record", str(committed)]) == 0
    out = tmp_path / "build" / "release"
    record = json.loads((out / "t.json").read_text())
    assert committed.read_text() == (out / "t.json").read_text()
    assert sorted(p.name for p in out.iterdir()) == ["t.Track1.xdelta", "t.json"]
    patch = record["patches"][0]
    assert patch["patch"] == "t.Track1.xdelta"
    assert patch["round_trip"] is True and patch["deterministic"] is True
    assert (patch["source_size"], patch["target_size"]) == (3 * 2352, 4 * 2352)
    assert patch["target_sha256"] == args[args.index("--expect") + 1]
    assert patch["patch_sha256"] == sha((out / "t.Track1.xdelta").read_bytes())
    assert record["unchanged_components"] == [
        {"component": "s.cue", "size": 4, "sha256": sha(b"FILE")}
    ]
    assert record["ra_md5"] == hashlib.md5(HEADER).hexdigest()


def refused(args: list[str], tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> str:
    with pytest.raises(SystemExit):
        make_patch.main(args)
    assert not (tmp_path / "build").exists()
    return capsys.readouterr().err


@needs_xdelta
def test_refusals_write_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(make_patch, "REPO_ROOT", tmp_path)
    args = synthetic_release(tmp_path)

    wrong = [*args]
    wrong[wrong.index("--expect") + 1] = "0" * 64
    assert "not the expected image" in refused(wrong, tmp_path, capsys)

    outside = [*args[:-1], str(tmp_path / "elsewhere")]
    assert "must be under" in refused(outside, tmp_path, capsys)
    assert not (tmp_path / "elsewhere").exists()

    (tmp_path / "manifest.md").write_text("no hashes")
    assert "not in the manifest" in refused(args, tmp_path, capsys)


@needs_xdelta
def test_a_changed_disc_header_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(make_patch, "REPO_ROOT", tmp_path)
    args = synthetic_release(tmp_path, HEADER.replace(b"V1.000", b"V1.001"))
    assert "RetroAchievements" in refused(args, tmp_path, capsys)


@needs_xdelta
def test_a_changed_cue_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(make_patch, "REPO_ROOT", tmp_path)
    args = synthetic_release(tmp_path)
    (tmp_path / "built" / "s.cue").write_text("FILE changed")
    assert "only BIN tracks may differ" in refused(args, tmp_path, capsys)

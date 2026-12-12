"""Tests for ``tools.release.make_zips`` and ``check_zips`` (REL-001).

Adapted from the Night Warriors Deluxe repository,
``tests/unit/test_release_zips.py`` at commit
``876cd71192cd0c6e6df979bf402169d14db3471d`` (MIT). Changed: one record and one
zip, and the check covers every component of the patched folder. Synthetic
data only.
"""

from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

import pytest

from tests.unit.test_disc_make_patch import TRACK, synthetic_release
from tools.disc import make_patch
from tools.release import check_zips, make_zips

pytestmark = pytest.mark.skipif(shutil.which("xdelta3") is None, reason="needs xdelta3")


@pytest.fixture
def release(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path, Path]:
    """(source folder, record, patch folder) for one synthetic release."""
    monkeypatch.setattr(make_patch, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(make_zips, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(check_zips, "REPO_ROOT", tmp_path)
    assert make_patch.main(synthetic_release(tmp_path)) == 0
    patches = tmp_path / "build" / "release"
    return tmp_path / "source", patches / "t.json", patches


def test_zip_is_reproducible_and_documents_the_patch(
    release: tuple[Path, Path, Path], tmp_path: Path
) -> None:
    _, record, patches = release
    first = make_zips.make_zip("0.0.1", record, patches, tmp_path / "build" / "a")
    again = make_zips.make_zip("0.0.1", record, patches, tmp_path / "build" / "b")
    assert first.name == "alpha_2_gold_ultimate_0.0.1_xdelta.zip"
    assert first.read_bytes() == again.read_bytes()
    bundle = zipfile.ZipFile(first)
    assert bundle.namelist() == ["README.txt", "t.Track1.xdelta"]
    assert {i.create_system for i in bundle.infolist()} == {3}
    assert {i.date_time for i in bundle.infolist()} == {(1980, 1, 1, 0, 0, 0)}
    text = bundle.read("README.txt").decode()
    patch = json.loads(record.read_text())["patches"][0]
    for expected in (
        "Street Fighter Alpha 2 Gold Ultimate (Saturn) 0.0.1",
        "keep Track 2 and the CUE sheet",
        f'xdelta3 -d -s "{TRACK}"',
        patch["source_sha256"],
        patch["target_sha256"],
        patch["patch_sha256"],
        "s.cue (4 bytes)",
        "(9,408 bytes)",
    ):
        assert expected in text


def test_a_patch_that_differs_from_its_record_is_refused(
    release: tuple[Path, Path, Path], tmp_path: Path
) -> None:
    _, record, patches = release
    (patches / "t.Track1.xdelta").write_bytes(b"short")
    with pytest.raises(ValueError, match="differs from its record"):
        make_zips.make_zip("0", record, patches, tmp_path / "build" / "z")


def test_make_zips_refuses_output_outside_build(
    release: tuple[Path, Path, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _, record, patches = release
    with pytest.raises(SystemExit):
        make_zips.main(
            [
                "0",
                str(tmp_path / "z"),
                "--record",
                str(record),
                "--patches",
                str(patches),
            ]
        )
    assert "must be under" in capsys.readouterr().err


def check_args(release: tuple[Path, Path, Path], tmp_path: Path) -> list[str]:
    source, record, patches = release
    zips = tmp_path / "build" / "zips"
    make_zips.make_zip("0.0.1", record, patches, zips)
    work = tmp_path / "build" / "check"
    return [
        "0.0.1",
        str(zips),
        str(work),
        "--record",
        str(record),
        "--source-dir",
        str(source),
    ]


def test_check_patches_a_fresh_copy_to_every_recorded_hash(
    release: tuple[Path, Path, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source, record, _ = release
    before = {p.name: p.read_bytes() for p in source.iterdir()}
    assert check_zips.main(check_args(release, tmp_path)) == 0
    results = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    patch = json.loads(record.read_text())["patches"][0]
    assert [(r["component"], r["matches"]) for r in results] == [
        (TRACK, True),
        ("s.cue", True),
    ]
    assert results[0]["sha256"] == patch["target_sha256"]
    disc = tmp_path / "build" / "check" / "disc"
    assert (disc / TRACK).read_bytes() == (tmp_path / "built" / TRACK).read_bytes()
    assert sorted(p.name for p in disc.iterdir()) == [TRACK, "s.cue"]
    assert before == {p.name: p.read_bytes() for p in source.iterdir()}


@pytest.mark.parametrize(
    "scratch",
    [
        "inputs/source",
        "inputs",
        "inputs/source/sub",
        "zips",
        "zips/sub",
        "release",
        "evidence",
        "release/t.json",
    ],
)
def test_check_preserves_existing_and_overlapping_paths(
    release: tuple[Path, Path, Path], tmp_path: Path, scratch: str
) -> None:
    args = check_args(release, tmp_path)
    build = tmp_path / "build"
    source = build / "inputs" / "source"
    shutil.copytree(release[0], source)
    (build / "evidence").mkdir()
    for folder in (source, build / "evidence", build / "zips", release[2]):
        (folder / "sentinel").write_bytes(b"keep")
    args[-1] = str(source)
    args[2] = str(build / scratch)

    def snapshot() -> dict[Path, bytes | None]:
        return {p: p.read_bytes() if p.is_file() else None for p in build.rglob("*")}

    before = snapshot()
    assert check_zips.main(args) == 1
    assert snapshot() == before


@pytest.mark.parametrize("extra", [True, False])
def test_check_rejects_extra_member_or_corrupt_patch(
    release: tuple[Path, Path, Path], tmp_path: Path, extra: bool
) -> None:
    args = check_args(release, tmp_path)
    bundle = next(Path(args[1]).glob("*.zip"))
    with zipfile.ZipFile(bundle) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    if extra:
        files["unwanted.bin"] = b"extra"
    else:
        files["t.Track1.xdelta"] = bytes(len(files["t.Track1.xdelta"]))
    with zipfile.ZipFile(bundle, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    assert check_zips.main(args) == 1
    assert not list((Path(args[2]) / "disc").iterdir())


def test_check_fails_on_a_source_that_is_not_the_recorded_one(
    release: tuple[Path, Path, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = check_args(release, tmp_path)
    track = tmp_path / "source" / TRACK
    track.write_bytes(track.read_bytes()[:-1] + b"\x01")
    assert check_zips.main(args) == 1
    assert "not the recorded source" in capsys.readouterr().out


def test_check_fails_when_the_patched_track_is_not_the_recorded_target(
    release: tuple[Path, Path, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _, record, _ = release
    args = check_args(release, tmp_path)
    data = json.loads(record.read_text())
    data["patches"][0]["target_sha256"] = "0" * 64
    record.write_text(json.dumps(data))
    assert check_zips.main(args) == 1
    results = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [r["matches"] for r in results] == [False, True]


def test_check_refuses_a_work_folder_outside_build_or_local(
    release: tuple[Path, Path, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = check_args(release, tmp_path)
    args[2] = str(tmp_path / "elsewhere")
    with pytest.raises(SystemExit):
        check_zips.main(args)
    assert "work folder must be under" in capsys.readouterr().err

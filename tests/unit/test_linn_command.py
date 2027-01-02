"""The add-on's command from end to end (LIN-023), with a made-up disc and set."""

import errno
import hashlib
import shutil
import signal
import subprocess
import sys
import time
import zipfile
from collections.abc import Callable
from importlib import import_module
from pathlib import Path
from typing import Any, BinaryIO

import pytest

from tests.unit.test_linn_disc import made_up_track
from tools.disc import build_noop
from tools.linn_addon import convert, disc, package, recipe, theme

command = import_module("tools.linn_addon.__main__")
NAMES = "Le disque (été) 1.bin", "Le disque (été) 2.bin"
NEW = b"Linn?" + bytes(2045)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def with_her() -> bytes:
    import io

    track = io.BytesIO(made_up_track())
    disc.replace(track, "SUB/B.DAT", NEW)
    return track.getvalue()


def made_up_recipe() -> recipe.Recipe:
    Step = recipe.Step
    steps = [Step("ours", 1, 4), Step("part:colours", 0, 1), Step("ours", 5, 2045)]
    return recipe.Recipe(
        release="9.9",
        public=sha256(made_up_track()),
        results={"linn": sha256(with_her())},
        pictures={},
        clips={},
        steps={"SUB/B.DAT": steps},
        face="",
        ours=b"-Linn" + bytes(2045),
    )


@pytest.fixture
def args(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Arguments that work"""
    monkeypatch.setattr(command, "own_recipe", made_up_recipe)
    monkeypatch.setattr(command, "TRACK_2", sha256(b"audio"))
    monkeypatch.setattr(convert, "read_set", lambda path: {"avp.01": path.read_bytes()})
    monkeypatch.setattr(convert, "parts", lambda *_: {"colours": b"?!"})
    folder = tmp_path / "mes disques"
    folder.mkdir()
    (folder / NAMES[0]).write_bytes(made_up_track())
    (folder / NAMES[1]).write_bytes(b"audio")
    text = "".join(f'FILE "{name}" BINARY\n' for name in NAMES)
    (folder / "a.cue").write_bytes(text.encode())
    (folder / "avsp.zip").write_bytes(b"set")
    out = tmp_path / "with Linn"
    return [str(folder / "a.cue"), str(folder / "avsp.zip"), "--out", str(out)]


def state(folder: Path) -> dict[str, bytes]:
    return {
        str(p.relative_to(folder)): p.read_bytes()
        for p in folder.rglob("*")
        if p.is_file()
    }


def test_it_makes_the_disc(args: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    source, out = Path(args[0]).parent, Path(args[3])
    before = state(source)
    assert command.main(args) == 0
    assert state(out) == {
        "a.cue": before["a.cue"],
        NAMES[0]: with_her(),
        NAMES[1]: b"audio",
    }
    assert state(source) == before
    printed = capsys.readouterr()
    assert sha256(with_her()) in printed.out and printed.err == ""
    assert sorted(p.name for p in out.parent.iterdir()) == ["mes disques", "with Linn"]


def refused(args: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    """Runs it, and checks that nothing else has changed"""
    top = Path(args[3]).parent
    before = state(top)
    assert command.main(args) == 2
    assert state(top) == before
    error = capsys.readouterr().err
    assert error.count("\n") == 1 and "Traceback" not in error
    return error


def test_another_track_1(
    args: list[str], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    track = Path(args[0]).parent / NAMES[0]
    track.write_bytes(with_her())
    error = refused(args, capsys)
    assert "already has Linn" in error and "start from the patched disc" in error
    track.write_bytes(b"another")
    error = refused(args, capsys)
    assert made_up_recipe().public in error and "9.9" in error
    assert sha256(b"another") in error
    monkeypatch.setattr(command, "UNTOUCHED", sha256(b"another"))
    assert "apply the patch first" in refused(args, capsys)


def test_the_untouched_disc_is_the_pinned_one() -> None:
    found = [component.sha256 for component in build_noop.COMPONENTS[:2]]
    assert found == [command.UNTOUCHED, command.TRACK_2]


@pytest.mark.parametrize("ending", ("", ".part"))
def test_a_folder_that_is_there_is_left_alone(
    args: list[str], capsys: pytest.CaptureFixture[str], ending: str
) -> None:
    folder = Path(args[3] + ending)
    folder.mkdir()
    (folder / "mine.txt").write_text("keep")
    assert str(folder) in refused(args, capsys)


def test_an_empty_folder_is_refused_too(
    args: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    Path(args[3]).mkdir()
    refused(args, capsys)
    assert Path(args[3]).is_dir()


def test_a_wrong_result_is_removed(
    args: list[str], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(convert, "parts", lambda *_: {"colours": b"!?"})
    error = refused(args, capsys)
    assert "please report" in error and made_up_recipe().results["linn"] in error


def test_a_disc_without_its_music_track(
    args: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    cue = Path(args[0])
    text = cue.read_bytes()
    cue.write_bytes(text.splitlines()[0])
    assert "Track 2" in refused(args, capsys)
    cue.write_bytes(text)
    (cue.parent / NAMES[1]).write_bytes(b"a")
    assert "Track 2" in refused(args, capsys)


def test_a_short_lock_on_the_new_folder_is_waited_for(
    args: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """As by a virus scanner on Windows"""
    rename, tries = Path.rename, []

    def locked(self: Path, to: Path) -> Path:
        tries.append(to)
        if len(tries) < 4:
            raise PermissionError(errno.EACCES, "Access is denied")
        return rename(self, to)

    monkeypatch.setattr(Path, "rename", locked)
    monkeypatch.setattr(time, "sleep", lambda _: None)
    assert command.main(args) == 0
    assert (Path(args[3]) / NAMES[0]).read_bytes() == with_her()


@pytest.mark.skipif(sys.platform == "win32", reason="has no such signals")
@pytest.mark.parametrize("name", ("SIGTERM", "SIGHUP"))
def test_a_closed_terminal_leaves_nothing(
    args: list[str], monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    number = getattr(signal, name)
    was = signal.getsignal(number)
    monkeypatch.setattr(shutil, "copyfile", lambda *_: signal.raise_signal(number))
    signal.signal(number, signal.SIG_IGN)  # so that a fault does not end the tests
    try:
        assert command.run(args) == 2
    finally:
        signal.signal(number, was)
    assert not Path(args[3] + ".part").exists()


def fail(error: BaseException) -> Callable[..., Any]:
    def call(*_: object) -> None:
        raise error

    return call


@pytest.mark.parametrize(
    "where", ((disc, "replace"), (shutil, "copyfile"), (convert, "parts"))
)
@pytest.mark.parametrize(
    "error, words",
    (
        (KeyboardInterrupt(), "stopped"),
        (OSError(errno.ENOSPC, "No space left on device"), "No space left"),
        (MemoryError(), "memory"),
    ),
)
def test_an_interrupted_run_leaves_nothing(
    args: list[str],
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    where: tuple[Any, str],
    error: BaseException,
    words: str,
) -> None:
    monkeypatch.setattr(*where, fail(error))
    assert words in refused(args, capsys)
    assert not Path(args[3]).exists() and not Path(args[3] + ".part").exists()


def test_too_little_space_is_said_first(
    args: list[str], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    usage = shutil.disk_usage(args[0])
    monkeypatch.setattr(shutil, "disk_usage", lambda _: usage._replace(free=1000))
    monkeypatch.setattr(convert, "read_set", fail(AssertionError()))
    assert "space" in refused(args, capsys)


def test_a_set_or_a_place_that_is_wrong(
    args: list[str], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(convert, "read_set", fail(convert.SetError("avp.13m")))
    assert "avp.13m" in refused(args, capsys)
    there = Path(args[3]).parent
    assert "nowhere" in refused([*args[:3], str(there / "nowhere/out")], capsys)
    assert "none.cue" in refused([str(there / "none.cue"), *args[1:]], capsys)


def themed(monkeypatch: pytest.MonkeyPatch) -> bytes:
    """Track 1 with a theme in A.BIN, and its byte in the pack. Sets up the command."""
    import io

    track = io.BytesIO(made_up_track())
    disc.replace(track, "SUB/B.DAT", NEW[:0x17] + b"\1" + NEW[0x18:])
    disc.replace(track, "A.BIN", b"theme")
    made = made_up_recipe()
    made.results["theme"] = sha256(track.getvalue())
    made.steps["LINN.Z"] = made.steps.pop("SUB/B.DAT")
    monkeypatch.setattr(command, "own_recipe", lambda: made)
    monkeypatch.setattr(theme, "NAMES", ("A.BIN",))
    replace = disc.replace

    def renamed(file: BinaryIO, name: str, data: bytes) -> None:
        replace(file, "SUB/B.DAT" if name == "LINN.Z" else name, data)

    monkeypatch.setattr(disc, "replace", renamed)
    return track.getvalue()


def test_with_mame_she_has_her_theme(
    args: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    wanted, asked = themed(monkeypatch), []

    def record(mame: str, arcade: Path) -> tuple[bytes]:
        asked.append((mame, str(arcade)))
        return (b"theme",)

    monkeypatch.setattr(theme, "record", record)
    assert command.main([*args, "--mame", "my mame"]) == 0
    assert (Path(args[3]) / NAMES[0]).read_bytes() == wanted
    assert asked == [("my mame", args[1])]


def test_without_a_recording_nothing_is_written(
    args: list[str], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    themed(monkeypatch)
    assert "none" in refused([*args, "--mame", str(Path(args[3]) / "none")], capsys)


def test_the_package_runs_alone_and_is_the_same_twice(tmp_path: Path) -> None:
    source = tmp_path / "linn.recipe"
    source.write_bytes(recipe.save(made_up_recipe()))
    (tmp_path / "themed").write_bytes(b"themed")
    one = package.build(source, tmp_path / "themed", tmp_path / "add_linn.pyz")
    two = package.build(source, tmp_path / "themed", tmp_path / "again.pyz")
    inside = zipfile.ZipFile(one)
    found = recipe.load(inside.read("tools/linn_addon/linn.recipe"))
    assert found.results["theme"] == sha256(b"themed")
    assert inside.read("tools/linn_addon/theme.lua")
    assert one.read_bytes() == two.read_bytes()
    folder = tmp_path / "empty"
    folder.mkdir()
    run = [sys.executable, "-I", "-S", str(one)]
    done = subprocess.run([*run, "--help"], cwd=folder, capture_output=True, text=True)
    assert done.returncode == 0 and "--out" in done.stdout
    done = subprocess.run(
        [*run, "none.cue", "none.zip", "--out", "out"],
        cwd=folder,
        capture_output=True,
        text=True,
    )
    assert done.returncode == 2 and "none.cue" in done.stderr
    assert "Traceback" not in done.stderr and not list(folder.iterdir())


def test_the_package_wants_a_recipe(tmp_path: Path) -> None:
    (tmp_path / "bad").write_bytes(b"bad")
    with pytest.raises(ValueError, match="recipe"):
        package.build(tmp_path / "bad", tmp_path / "bad", tmp_path / "add_linn.pyz")
    assert not (tmp_path / "add_linn.pyz").exists()

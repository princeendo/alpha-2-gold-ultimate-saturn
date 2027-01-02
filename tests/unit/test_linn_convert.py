"""The player's arcade set as it is found and read (LIN-023), with made-up sets."""

import csv
import hashlib
import subprocess
import sys
import zipfile
import zlib
from collections.abc import Callable
from pathlib import Path

import pytest

from tools.linn_addon import convert

ROOT = Path(__file__).resolve().parents[2]
SET = {name: f"made-up {name}".encode() * 9 for name in convert.MEMBERS}


@pytest.fixture(autouse=True)
def made_up_table(monkeypatch: pytest.MonkeyPatch) -> None:
    table = {
        name: (len(data), zlib.crc32(data), hashlib.sha256(data).hexdigest())
        for name, data in SET.items()
    }
    monkeypatch.setattr(convert, "MEMBERS", table)


def zipped(path: Path, files: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    return path


@pytest.mark.parametrize(
    "name", (str, str.upper, "avsp/{}".format, "my sets/é/{}.bin".format)
)
def test_members_are_found_by_content(
    tmp_path: Path, name: Callable[[str], str]
) -> None:
    files = {name(n): data for n, data in SET.items()} | {"readme.txt": b"x"}
    assert convert.read_set(zipped(tmp_path / "a.zip", files)) == SET


def test_a_missing_member_is_named(tmp_path: Path) -> None:
    files = {n: d for n, d in SET.items() if n != "avp.13m"}
    with pytest.raises(convert.SetError, match=r"avp\.13m") as error:
        convert.read_set(zipped(tmp_path / "a.zip", files))
    assert "avp.15m" not in str(error.value)


@pytest.mark.parametrize("folder", ("", "AVSP/"))
def test_another_revision_is_named(tmp_path: Path, folder: str) -> None:
    files = {folder + n: d for n, d in SET.items()} | {folder + "avpe.03d": b"other"}
    with pytest.raises(convert.SetError, match=r"another revision.*avpe\.03d"):
        convert.read_set(zipped(tmp_path / "a.zip", files))


def test_the_same_crc_is_not_enough(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    size, crc, _ = convert.MEMBERS["avp.06"]
    monkeypatch.setitem(convert.MEMBERS, "avp.06", (size, crc, "0" * 64))
    with pytest.raises(convert.SetError, match=r"avp\.06"):
        convert.read_set(zipped(tmp_path / "a.zip", SET))


def test_an_unused_member_may_be_missing() -> None:
    assert "avp.14m" not in convert.MEMBERS and len(convert.MEMBERS) == 11


def test_not_a_readable_zip(tmp_path: Path) -> None:
    good = zipped(tmp_path / "a.zip", SET).read_bytes()
    spoilt = bytearray(good)
    spoilt[42:48] = bytes(6)
    for data in (b"", b"not a zip", good[:-40], bytes(spoilt)):
        path = tmp_path / "b.zip"
        path.write_bytes(data)
        with pytest.raises(convert.SetError, match=r"b\.zip|avp"):
            convert.read_set(path)
    with pytest.raises(convert.SetError):
        convert.read_set(tmp_path / "none.zip")
    with pytest.raises(convert.SetError):
        convert.read_set(tmp_path)


def test_the_table_is_the_catalogues(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.undo()
    with (ROOT / "references/avsp_roms.tsv").open(newline="") as handle:
        rows = {r["member"]: r for r in csv.DictReader(handle, delimiter="\t")}
    for name, (size, crc, sha) in convert.MEMBERS.items():
        row = rows[name]
        assert (row["bytes"], row["crc32"], row["sha256"]) == (
            str(size),
            f"{crc:08x}",
            sha,
        )


def test_no_import_outside_the_standard_library() -> None:
    """-S has no site-packages, and -I nothing of this folder's or the user's"""
    code = (
        f"import sys; sys.path.insert(0, {str(ROOT)!r})\n"
        "import tools.linn_addon.convert\n"
        "print(*(n for n in sys.modules if n.startswith('research')))"
    )
    done = subprocess.run(
        [sys.executable, "-I", "-S", "-c", code], capture_output=True, text=True
    )
    assert (done.returncode, done.stdout.strip(), done.stderr) == (0, "", "")

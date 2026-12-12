"""Synthetic regression tests for the release fault checks."""

import hashlib
import subprocess
from pathlib import Path

import pytest

from tools.release import check_faults, check_inputs


def test_restore_checks_size_digest_and_presence(tmp_path: Path) -> None:
    name = Path("fixture")
    digest = hashlib.sha256(b"abc").hexdigest()
    inputs = {name: (3, digest)}
    assert not check_inputs.verify(tmp_path, inputs)
    (tmp_path / name).write_bytes(b"abc")
    assert check_inputs.verify(tmp_path, inputs)
    assert not check_inputs.verify(tmp_path, {name: (4, digest)})
    (tmp_path / name).write_bytes(b"abd")
    assert not check_inputs.verify(tmp_path, inputs)
    assert (tmp_path / name).read_bytes() == b"abd"


@pytest.mark.parametrize(
    ("code", "message"),
    [(0, ""), (1, "file open failed"), (2, "source file too short")],
)
def test_fault_requires_specific_failure(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, code: int, message: str
) -> None:
    result = subprocess.CompletedProcess(["xdelta3"], code, "", message)
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: result)
    with pytest.raises(ValueError, match="expected exit 1"):
        check_faults.expect_failure(
            tmp_path / "source",
            tmp_path / "patch",
            tmp_path / "out",
            "source file too short",
        )


def test_invert_modifies_only_a_copy(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.write_bytes(b"abc")
    dest = tmp_path / "fixture"
    check_faults.invert(source, dest, 1)
    assert dest.read_bytes() == b"a\x9dc"
    with pytest.raises(ValueError, match="missing byte"):
        check_faults.invert(source, dest, 3)
    assert source.read_bytes() == b"abc"

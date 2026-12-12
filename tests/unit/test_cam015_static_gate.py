"""Synthetic checks for the CAM-015 static gate (EXP-0048)."""

from importlib import import_module

import pytest

gate = import_module("research.experiments.EXP-0048.static_gate")

BASE = 0x06066000  # SELECT.Z
HOOKS = [("H", "SELECT.Z", BASE + 4, b"\x00\x00\x00", b"\x01\x00\x02")]


def files(select: bytes = bytes(16)) -> dict[str, bytes]:
    return {"SELECT.Z": select, "A.Z": b"abc"}


def patched() -> bytes:
    data = bytearray(16)
    data[4:7] = b"\x01\x00\x02"
    return bytes(data)


def test_clean_patch_passes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gate, "DIFFERING", 2)
    assert gate.check(files(), files(patched()), HOOKS) == []


def test_stray_byte_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gate, "DIFFERING", 3)
    data = bytearray(patched())
    data[10] = 9
    problems = gate.check(files(), files(bytes(data)), HOOKS)
    assert any("outside a hook" in p for p in problems)


def test_hook_byte_left_stock_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gate, "DIFFERING", 1)
    data = bytearray(patched())
    data[6] = 0
    problems = gate.check(files(), files(bytes(data)), HOOKS)
    assert any("not the new code" in p for p in problems)


def test_extra_changed_file_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gate, "DIFFERING", 2)
    new = files(patched())
    new["A.Z"] = b"abd"
    problems = gate.check(files(), new, HOOKS)
    assert any("A.Z changes outside the hooks" in p for p in problems)


def test_wrong_count_fails() -> None:
    problems = gate.check(files(), files(patched()), HOOKS)
    assert any("expected 448" in p for p in problems)


def test_grown_file_must_equal_its_expected_bytes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate, "DIFFERING", 2)
    old, new = files(), files(patched())
    new["A.Z"] = b"abcdef"
    assert gate.check(old, new, HOOKS, {"A.Z": b"abcdef"}) == []
    problems = gate.check(old, new, HOOKS, {"A.Z": b"abcdeX"})
    assert any("A.Z is not the grown file" in p for p in problems)

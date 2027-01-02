"""Synthetic checks of the loader for Linn's files (EXP-0129)."""

import struct
from importlib import import_module

import pytest

m = import_module("research.experiments.EXP-0129.install")


def program() -> bytearray:
    out = bytearray(0x40000)
    struct.pack_into(">I", out, m.CALL - m.PROGRAM_BASE, 0x0600DC98)
    return out


@pytest.mark.parametrize("tune", (False, True))
def test_the_pack_holds_what_its_first_part_copies(tune: bool) -> None:
    one, two, voice, art = b"\x01" * 6, b"\x02" * 6, b"\x04" * 8, b"\x03" * 5
    stock = b"\x05" * 12
    sets, mark = b"\x06" * m.SET_SIZE, 0x0600B741
    hers, theirs = m.Voice(voice, 4, 2), m.Voice(stock, 8, 2)
    data = m.pack(one, two, hers, theirs, art, tune, 0x12345678, sets, mark)
    assert struct.unpack_from(">3I", data, 8) == (4, 2, mark)
    assert struct.unpack_from(">I", data, 4)[0] == 0x12345678
    assert data[m.THEME & 0xFF] == tune
    files = one + b"\0\0" + two + b"\0\0"
    assert data[m.HEAD :] == files + sets + voice + stock + art
    head = data[: m.HEAD]
    voices = (m.PACK | m.UNCACHED) + m.HEAD + 16 + m.SET_SIZE
    for value in (
        voices - m.UNCACHED + 20,
        voices - m.SET_SIZE,
        voices - m.SET_SIZE - 8,
        voices,
        m.AFTER_VOICES,
    ):
        assert struct.pack(">I", value) in head
    for value in (m.THEME, m.FILE_NAMES):  # the byte decides, not the code
        assert struct.pack(">I", value) in head


def test_the_hook_keeps_the_call_it_replaces() -> None:
    out = m.patch_program(bytes(program()), 0x12345678, 0x0600B741)
    assert struct.unpack_from(">I", out, m.CALL - m.PROGRAM_BASE)[0] == m.STUB
    code = out[m.STUB - m.PROGRAM_BASE : m.STUB_END - m.PROGRAM_BASE]
    assert struct.pack(">I", 0x0600DC98) in code
    # mova's distance reaches the file's name
    at = next(i for i in range(0, len(code), 2) if code[i] == 0xC7)
    assert code[(at + 4 & ~3) + 4 * code[at + 1] :].startswith(b"LINN.Z\0")


def test_a_taken_place_is_refused() -> None:
    taken = program()
    taken[m.STUB - m.PROGRAM_BASE + 9] = 1
    with pytest.raises(ValueError):
        m.patch_program(bytes(taken), 0, 0)

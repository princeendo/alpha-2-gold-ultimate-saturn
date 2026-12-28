"""Synthetic checks of the fighter file builder (EXP-0128)."""

import struct
from importlib import import_module

import pytest

m = import_module("research.experiments.EXP-0128.linn_overlay")
P1, P2 = m.BASES


def pair() -> tuple[bytes, bytes]:
    """Two pointers at 4 and 8, plain data elsewhere, an odd length."""
    return tuple(  # type: ignore[return-value]
        struct.pack(">4I", 0x12345678, base + 0xC, base, 0x0600C000) + b"\x01\x02\x03"
        for base in (P1, P2)
    )


def test_the_pair_comes_back() -> None:
    one, two = pair()
    o = m.Overlay(one, two)
    assert o.pointers == {4, 8}
    assert (o.image(P1), o.image(P2)) == (one, two)
    third = o.image(0x02480000)
    assert struct.unpack_from(">4I", third) == (
        0x12345678,
        0x0248000C,
        0x02480000,
        0x0600C000,
    )


def test_other_differences_are_refused() -> None:
    one, two = pair()
    with pytest.raises(ValueError):
        m.Overlay(one, two[:-1] + b"\x04")
    with pytest.raises(ValueError):
        m.Overlay(one, two[:-1])


def test_append_aligns_and_moves_its_pointers() -> None:
    o = m.Overlay(*pair())
    at = o.append(struct.pack(">2I", 5, P1 + 4), links=[4])
    assert at == 20 and o.data[19] == 0
    assert struct.unpack_from(">2I", o.image(P2), at) == (5, P2 + 4)


def test_append_stops_at_the_slot() -> None:
    o = m.Overlay(*pair())
    o.append(bytes(m.SLOT - 20))
    assert len(o.data) == m.SLOT
    with pytest.raises(ValueError):
        o.append(b"\0")


def test_writes_are_checked() -> None:
    o = m.Overlay(*pair())
    with pytest.raises(ValueError):
        o.patch(0, b"\0\0", b"\1\1")
    with pytest.raises(ValueError):
        o.write(6, b"\0\0\0\0")  # half of two pointers
    with pytest.raises(ValueError):
        o.write(0, struct.pack(">I", 7), links=[0])
    with pytest.raises(ValueError):
        o.write(16, bytes(8))
    o.write(4, bytes(4))
    assert o.pointers == {8}
    assert o.image(P2)[4:8] == bytes(4)

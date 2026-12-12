"""Golden bytes of the proven H1-H4 hooks (CAM-014, EXP-0047).

The expected hex is ``design_hooks.py``'s output that the Task 5 legs proved.
No image files are needed; the assembler is the Night Warriors Deluxe one.
"""

from importlib import import_module
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(
    not (
        Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
    ).is_file(),
    reason="needs the NWD assembler",
)

dh = import_module("research.experiments.EXP-0047.design_hooks")

H4 = (
    "A0266403881E0629901507EC27690E7427788909906400ECD50820088D01E2027560D006"
    "400B00092F26410B64E362F69002AF390E24011F00D20609F2B206049F6C000900090009"
    "0009000900090009E1023416891C903E00EC20088B1884E6600C88088914903701EC2118"
    "8B10705200EC8802890C903003ED6243720161234200321C420842083323890173010E35"
)


def test_chooser_branches() -> None:
    assert dh.chooser_branches().hex().upper() == "A0020009A0006543"


def test_chooser_join() -> None:
    want = "606C005CD1086112889E02298B00E01E9303313C2120000B6EF6011F0009"
    assert dh.chooser_join().hex().upper() == want


def test_round_init_hook() -> None:
    want = "905303ECD035633C023CD133A0B16033000900090009"
    assert dh.round_init_hook(dh.REFILL + 4).hex().upper() == want


def test_refill_block_and_cave() -> None:
    code, cave_end = dh.refill_block()
    assert code.hex().upper() == H4
    assert dh.REFILL + len(code) == 0x060765B2
    assert cave_end - (dh.REFILL + 4) <= 76


def test_gain_entry() -> None:
    assert dh.gain_entry().hex().upper() == "2FE6D001402B6E430600BBA0"


def test_gain_cave() -> None:
    want = "E07401EC2118D2048B04705E00EC88028900D202422B000906080856060807B8"
    assert dh.gain_cave().hex().upper() == want


def test_h1d_is_not_a_hook() -> None:
    assert "versus" not in dh.STOCK


def test_suit_cave_writes_suit_and_beret() -> None:
    facts = import_module("research.experiments.EXP-0051.facts")
    code = dh.suit_cave()
    assert len(code) <= 64 and facts.CAVES[0][0] == dh.SUIT_CAVE
    body = code.rstrip(b"\0")  # zero padding to the 64-byte cave
    words = [int.from_bytes(body[i : i + 2], "big") for i in range(0, len(body), 2)]
    tail = words[-10:]  # SUIT and BERET interleaved, colours 8-C
    assert tuple(tail[0::2]) == dh.SUIT == (0xC735, 0xB2B1, 0xA22C, 0x9188, 0x8108)
    assert tuple(tail[1::2]) == dh.BERET == (0x801F, 0x801A, 0x8015, 0x8010, 0x800A)
    longs = {int.from_bytes(code[i : i + 4], "big") for i in range(0, len(code) - 3, 4)}
    assert facts.COPY_SOURCE + 0xA20 + 16 in longs
    assert facts.SHADOW + 0xA20 + 16 in longs


def test_round_init_cave_calls_the_suit_cave() -> None:
    code, _end = dh.refill_block()
    assert dh.SUIT_CAVE.to_bytes(4, "big") in code
    assert bytes.fromhex("AB08A286") not in code  # G2 is gone

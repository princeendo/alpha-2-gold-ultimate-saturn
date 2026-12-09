"""Golden bytes of the proven H1-H4 hooks (CAM-014, EXP-0047).

The expected hex is ``design_hooks.py``'s output that the Task 5 legs proved.
No image files are needed; the assembler is the Night Warriors Deluxe one.
"""

from importlib import import_module

dh = import_module("research.experiments.EXP-0047.design_hooks")

H4 = (
    "A0266403881E0629901907EC27690E742778890D906400ECD50A20088D01E2027560C708"
    "E7056605471025618FFB75022F26410B64E362F69002AF350E24011F00D20609F2B2AB08"
    "A2869A0491828900E1023416891C903E00EC20088B1884E6600C88088914903701EC2118"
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

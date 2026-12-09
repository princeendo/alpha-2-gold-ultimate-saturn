"""Synthetic checks of the EXP-0047 (CAM-014 Task 2) meter probe's parsing."""

from importlib import import_module

import pytest

probe = import_module("research.experiments.EXP-0047.meter_probe")


def test_parse_poke() -> None:
    assert probe.parse_poke("0604F656=01") == (0x0604F656, b"\x01")
    with pytest.raises(ValueError):
        probe.parse_poke("0604F656")


def test_parse_args_defaults_and_options() -> None:
    positional, options = probe.parse_args(["run", "0A", "ck", "0"])
    assert positional == ["run", "0A", "ck", "0"]
    assert options["pokes"] == [] and options["onhits"] == []
    assert options["hits"] == 20 and options["custom"] == [probe.CUSTOM]
    _, options = probe.parse_args(
        [
            "run",
            "0A",
            "ck",
            "0",
            "--poke",
            "0604F656=01",
            "--hits",
            "3",
            "--onhit",
            "060763CA:0604F656=01",
            "--custom",
            "x+a",
            "--pc",
            "6080680",
        ]
    )
    assert options["pokes"] == [(0x0604F656, b"\x01")]
    assert options["onhits"] == [(0x060763CA, 0x0604F656, b"\x01")]
    assert options["hits"] == 3 and options["custom"] == ["x+a"]
    assert options["pcs"] == ["06080680"]


def test_parse_args_needs_four_positionals() -> None:
    with pytest.raises(SystemExit):
        probe.parse_args(["run", "0A", "ck"])


@pytest.mark.parametrize(
    ("opcode", "store"),
    [
        (0x0424, True),  # mov.b r2,@(r0,r4): the +0xD2 writer 0x060763C8
        (0x0E35, True),  # mov.w r3,@(r0,r14): the meter writer 0x060807F8
        (0x2311, True),  # mov.w r1,@r3
        (0x2F86, True),  # mov.l r8,@-r15
        (0x1E23, True),  # mov.l r2,@(12,r14)
        (0x80EB, True),  # mov.b r0,@(11,r14)
        (0xC002, True),  # mov.b r0,@(2,gbr)
        (0x011C, False),  # mov.b @(r0,r1),r1: the +0xD2 reader 0x06024E46
        (0x004C, False),  # mov.b @(r0,r4),r0
        (0x6320, False),  # mov.b @r2,r3
        (0x8445, False),  # mov.b @(5,r4),r0
    ],
)
def test_is_store(opcode: int, store: bool) -> None:
    assert probe.is_store(f"0D00{opcode:04X}") is store


def test_parse_move_and_default_super() -> None:
    assert probe.parse_move("spiral=down:4,down+toward:4,toward+b:4") == (
        "spiral",
        [("down", 4), ("down+toward", 4), ("toward+b", 4)],
    )
    with pytest.raises(ValueError):
        probe.parse_move("spiral")
    _, options = probe.parse_args(["run", "0A", "ck", "0"])
    assert options["moves"] == [probe.parse_move(f"super={probe.PSYCHO}")]
    _, options = probe.parse_args(
        ["run", "1E", "ck", "2", "--read", "0604F642-0604F643", "--read", "604F656"]
    )
    assert options["reads"] == ["0604F642-0604F643", "0604F656-0604F656"]


@pytest.mark.parametrize(
    "argv",
    [
        ["run", "0A", "ck", "0", "--poke"],  # missing value
        ["run", "0A", "ck", "0", "--bogus", "1"],  # unknown option
    ],
)
def test_parse_args_usage_errors(argv: list[str]) -> None:
    with pytest.raises(SystemExit):
        probe.parse_args(argv)

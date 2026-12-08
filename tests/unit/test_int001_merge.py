"""Synthetic checks for the INT-001 byte-ownership merge and layout."""

from importlib import import_module
from pathlib import Path

import pytest

build = import_module("research.experiments.EXP-0027.build_combined")

BASE = build.PROGRAM_BASE
# Length of the EXP-0042 cave (build_demo.assemble_cave); the NWD-guarded test
# in test_exp0042_hooks.py checks it against the assembler.
DEMO_CAVE_LENGTH = 214
STOCK = bytes([0xFF]) * 64 + bytes(range(64))


def component(
    name: str, patches: dict[int, bytes], blocks: tuple[tuple[int, int], ...] = ()
) -> object:
    data = bytearray(STOCK)
    for offset, value in patches.items():
        data[offset : offset + len(value)] = value
    return build.Component(name, {build.PROGRAM: bytes(data)}, list(blocks))


def test_disjoint_components_merge() -> None:
    first = component("first", {0: b"\x01\x02"}, ((BASE, 2),))
    second = component("second", {80: b"\xaa"})
    merged = build.merge({build.PROGRAM: STOCK}, [first, second])[build.PROGRAM]
    assert merged[:2] == b"\x01\x02"
    assert merged[80] == 0xAA
    assert merged[2:80] == STOCK[2:80]


def test_shared_bytes_are_refused_with_their_addresses() -> None:
    first = component("first", {0: b"\x01" * 8}, ((BASE, 8),))
    second = component("second", {6: b"\x02" * 4}, ((BASE + 6, 4),))
    with pytest.raises(build.Conflict, match=r"0x06008006\.\.0x06008007"):
        build.merge({build.PROGRAM: STOCK}, [first, second])


def test_code_bytes_that_keep_their_stock_value_still_count() -> None:
    # A literal such as 24FFFFFF leaves FF bytes unchanged inside a block.
    first = component("first", {0: b"\x24\xff\xff\xff"}, ((BASE, 4),))
    second = component("second", {2: b"\xff\xff"}, ((BASE + 2, 2),))
    with pytest.raises(build.Conflict, match="first and second"):
        build.merge({build.PROGRAM: STOCK}, [first, second])


def test_runs_group_consecutive_offsets() -> None:
    assert list(build.runs([1, 2, 3, 7, 9, 10])) == [(1, 3), (7, 7), (9, 10)]
    assert list(build.runs([])) == []


def spans(layout: str) -> list[tuple[str, int, int]]:
    """Program blocks by start and end, with the recorded block lengths."""
    probe, wrapper = build.LAYOUTS[layout]
    return sorted(
        [
            ("cammy demo", 0x0600B990, 52),
            ("cammy credits", 0x0600B9C4, 56),
            ("rose", 0x0600BA00, 416),
            ("animation probe", probe, 56),
            ("animation wrapper", wrapper, 116),
            ("music", 0x0600BD00, 308),
            ("cammy bison demo", 0x0600BE34, DEMO_CAVE_LENGTH),
            ("cammy guard", 0x0600BF10, 44),
            ("cammy victory", 0x0600BF40, 164),
            ("cammy clear", 0x0600BFE4, 28),
        ],
        key=lambda item: item[1],
    )


def overlaps(layout: str) -> list[tuple[str, str]]:
    found = []
    blocks = spans(layout)
    for index, (name, start, length) in enumerate(blocks):
        for other, other_start, _ in blocks[index + 1 :]:
            if other_start < start + length:
                found.append((name, other))
    return found


def test_prototype_layout_reproduces_the_review_collision() -> None:
    assert overlaps("prototype") == [
        ("rose", "animation probe"),
        ("rose", "animation wrapper"),
    ]


def test_combined_layout_is_disjoint_and_inside_the_free_run() -> None:
    assert overlaps("combined") == []
    blocks = spans("combined")
    assert blocks[0][1] >= 0x0600B98C
    assert blocks[-1][1] + blocks[-1][2] <= 0x0600C000
    probe, wrapper = build.LAYOUTS["combined"]
    assert probe % 4 == 0 and wrapper % 4 == 0


def test_cammy_demo_rule_is_checked() -> None:
    assert build.CAMMY_DEMO == ("final", "skip")
    # The rule is checked before any file is read (the stub has no files).
    with pytest.raises(ValueError, match="demo"):
        build.cammy({}, Path("missing.bin"), "default", "stage", demo="bogus")

"""Synthetic checks for the INT-001 byte-ownership merge and layout."""

from importlib import import_module
from itertools import pairwise
from pathlib import Path

import pytest

build = import_module("research.experiments.EXP-0027.build_combined")
# EXP-0030 (Cammy's stage music, "--cammy-music stage"): the builder claims its
# cave and its branch hook (build_combined.cammy), so the layout checks use the
# module's own addresses and lengths.
staged = import_module("research.experiments.EXP-0030.build_music")

BASE = build.PROGRAM_BASE
# Lengths of the two EXP-0042 caves (build_demo.assemble_cave); the NWD-guarded
# tests in test_exp0042_hooks.py check them against the assembler.
DEMO_CAVE_LENGTH = 214
DEMO_CAVE2_LENGTH = 78
# Single-site changes of the demo patch (CAM-009): rival entry byte and two
# literals; CAM-013: the ten course bytes where Rose replaces Dhalsim in
# Cammy's rows (0x0604B2EF + row offset + position). They lie outside the
# free run, so they are not spans.
COURSE_SITES = tuple(
    (0x0604B2EF + offset + position, 1)
    for offset, position in (
        (0x00, 1),
        (0x08, 5),
        (0x18, 3),
        (0x20, 3),
        (0x28, 5),
        (0x38, 1),
        (0x40, 4),
        (0x50, 0),
        (0x58, 5),
        (0x68, 4),
    )
)
DEMO_SITES = ((0x0604B5CE, 1), (0x06024440, 4), (0x0601EABC, 4), *COURSE_SITES)
# Other claimed 0.BIN blocks outside the free run: EXP-0030's branch hook.
# Classic Cammy (CAM-015): V1, V1b and V2, all outside the free run.
CLASSIC_SITES = ((0x06047B8C, 4), (0x06047BD8, 4), (0x060155D2, 32))
OUTSIDE_SITES = (*DEMO_SITES, (staged.BRANCH, len(staged.HOOK)), *CLASSIC_SITES)
NWD_ASM = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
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


def spans(layout: str, classic: bool = False) -> list[tuple[str, int, int]]:
    """Program blocks by start and end, with the recorded block lengths."""
    probe, wrapper = build.LAYOUTS[layout]
    extra = (
        [
            ("cammy classic versus", 0x0600B9A4, 32),
            ("cammy classic gain", 0x0600BBA0, 32),
        ]
        if classic
        else []
    )
    return sorted(
        [
            ("cammy demo", 0x0600B990, 20 if classic else 52),
            *extra,
            ("cammy credits", 0x0600B9C4, 56),
            ("rose", 0x0600BA00, 416),
            ("animation probe", probe, 56),
            ("animation wrapper", wrapper, 116),
            ("cammy stage music", staged.CAVE, len(staged.CODE)),
            ("cammy demo lookups", 0x0600BCAA, DEMO_CAVE2_LENGTH),
            ("music", 0x0600BD00, 308),
            ("cammy bison demo", 0x0600BE34, DEMO_CAVE_LENGTH),
            ("cammy guard", 0x0600BF10, 44),
            ("cammy victory", 0x0600BF40, 164),
            ("cammy clear", 0x0600BFE4, 28),
        ],
        key=lambda item: item[1],
    )


def overlaps(layout: str, classic: bool = False) -> list[tuple[str, str]]:
    found = []
    blocks = spans(layout, classic)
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


def test_classic_layout_is_disjoint_and_inside_the_free_run() -> None:
    assert overlaps("combined", classic=True) == []
    blocks = spans("combined", classic=True)
    assert blocks[0][1] >= 0x0600B98C
    assert blocks[-1][1] + blocks[-1][2] <= 0x0600C000


@pytest.mark.skipif(not NWD_ASM.exists(), reason="needs the NWD assembler")
def test_demo_guard_is_twenty_bytes() -> None:
    build_demo = import_module("research.experiments.EXP-0042.build_demo")
    assert len(build_demo.GUARD_CODE) == 20


def test_single_sites_are_outside_every_span_and_disjoint() -> None:
    for layout in build.LAYOUTS:
        for site, length in OUTSIDE_SITES:
            for name, start, size in spans(layout, classic=True):
                assert site + length <= start or start + size <= site, name
    sites = sorted(OUTSIDE_SITES)
    for (site, length), (other, _) in pairwise(sites):
        assert site + length <= other, hex(site)


@pytest.mark.skipif(not NWD_ASM.exists(), reason="needs the NWD assembler")
def test_skip_program_is_the_clear_patch_alone() -> None:
    catalog = Path("local/evidence/EXP-0003/track1-files.json")
    source = Path("local/disc_images/saturn_gold_us")
    if not (catalog.exists() and source.exists()):
        pytest.skip("needs the pinned source disc under local/")
    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    clear = import_module("research.experiments.EXP-0026.build_clear")
    files = reader.disc_files(catalog, build.WANTED)
    portrait = Path("local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin")
    if not portrait.exists():
        pytest.skip("needs the stock Cammy portrait under local/")
    skipped = build.cammy(files, portrait, "earned", "theme", demo="skip")
    assert skipped.files[build.PROGRAM] == clear.patch_program(files[build.PROGRAM])


def test_cammy_demo_rule_is_checked() -> None:
    assert build.CAMMY_DEMO == ("final", "skip")
    # The rule is checked before any file is read (the stub has no files).
    with pytest.raises(ValueError, match="demo"):
        build.cammy({}, Path("missing.bin"), "default", "stage", demo="bogus")

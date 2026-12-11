"""Synthetic checks of the CAM-023 (EXP-0058) builder pieces."""

from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

combined = import_module("research.experiments.EXP-0027.build_combined")
finder = import_module("research.experiments.EXP-0058.find_streams")
selector = import_module("research.experiments.EXP-0021.build_selector")
NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"


def test_pack_keeps_records_whole_and_in_order() -> None:
    rows = [bytes([44]) + bytes([i]) * 43 for i in range(100)]
    sectors = combined.pack(rows)
    assert len(sectors) == 3  # 46 records of 44 bytes fit in 2,048
    assert all(len(sector) == 2048 for sector in sectors)
    assert b"".join(s[: 46 * 44] for s in sectors[:2]) + sectors[2][: 8 * 44] == (
        b"".join(rows)
    )


def test_best_two_finds_an_excerpt_and_its_repeat() -> None:
    rng = np.random.default_rng(1)
    loop = rng.standard_normal(3 * finder.RATE)
    capture = np.concatenate([rng.standard_normal(finder.RATE), loop, loop])
    hits = finder.best_two(capture, loop[finder.RATE : 2 * finder.RATE])
    assert sorted(round(t, 3) for t, _ in hits) == [2.0, 5.0]
    assert min(v for _, v in hits) > 0.999


@pytest.mark.skipif(not NWD.exists(), reason="needs the NWD assembler")
def test_cammy_selector_keeps_size_and_flag() -> None:
    gen, gen_labels = selector.assemble_selector(bytes(0x2000))
    cammy, cammy_labels = selector.assemble_selector(bytes(0x2000), True)
    assert len(cammy) == len(gen)
    assert cammy_labels["flag"] == gen_labels["flag"] == 0x0600BE30
    draw_value = gen_labels["draw_value"] - selector.CAVE
    assert cammy[draw_value:] == gen[draw_value:]

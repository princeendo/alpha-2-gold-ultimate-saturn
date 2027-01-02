"""The recipe for her packs, and what may be in it (LIN-022), on made-up bytes."""

import random
from importlib import import_module

import pytest

from tools.linn_addon import recipe

marks = import_module("research.experiments.EXP-0169.marks")
Mark = marks.Mark

made = random.Random(2)
CELLS, ROWS, FILE = (made.randbytes(n) for n in (300, 40, 500))
OURS = made.randbytes(64)
PARTS = {"cells": CELLS, "rows": ROWS}
DISC = {"PL040.Z": FILE}
#        0..64  64..164          164..264        264..304  304..320        320..
PACK = OURS + CELLS[50:150] + FILE[200:300] + ROWS + FILE[:16] + bytes(50)
MARKS = [Mark(264, 40, "rows", 0), Mark(64, 100, "cells", 50)]


def test_a_recipe_rebuilds_the_pack() -> None:
    steps, ours = marks.recipe_steps(PACK, MARKS, PARTS, DISC)
    assert recipe.follow(steps, ours, PARTS, DISC.__getitem__) == PACK
    assert recipe.Step("disc:PL040.Z", 200, 100) in steps
    assert FILE[:16] in ours  # too short to look for on the disc


def test_nothing_marked_is_ours() -> None:
    steps, ours = marks.recipe_steps(PACK, MARKS, PARTS, DISC)
    at = 0
    got: set[int] = set()
    for step in steps:
        if step.source == "ours":
            got.update(range(at, at + step.size))
        at += step.size
    marked = {i for m in MARKS for i in range(m.start, m.start + m.size)}
    assert at == len(PACK) and not got & marked
    assert len(ours) == len(got)


def test_steps_start_where_an_earlier_pack_left_off() -> None:
    steps, ours = marks.recipe_steps(PACK, MARKS, PARTS, DISC, b"before")
    assert ours[:6] == b"before"
    assert recipe.follow(steps, ours, PARTS, DISC.__getitem__) == PACK


@pytest.mark.parametrize(
    "wrong",
    (
        Mark(64, 100, "cells", 51),  # other bytes
        Mark(64, 300, "cells", 50),  # outside the part
        Mark(60, 20, "rows", 0),  # other bytes again
    ),
)
def test_a_wrong_mark_is_refused(wrong: object) -> None:
    with pytest.raises(ValueError, match="mark"):
        marks.recipe_steps(PACK, [wrong], PARTS, DISC)


def test_marks_that_overlap_are_refused() -> None:
    both = [*MARKS, Mark(100, 10, "cells", 86)]
    with pytest.raises(ValueError, match="mark"):
        marks.recipe_steps(PACK, both, PARTS, DISC)


def test_an_unmarked_copy_is_a_leak() -> None:
    assert marks.leaks(OURS + CELLS[99:115] + OURS, PARTS) == [64]
    assert marks.leaks(OURS + CELLS[99:114] + OURS, PARTS) == []
    flat = bytes([1, 2, 3, 4, 5] * 8)  # too plain to say where it is from
    assert marks.leaks(flat, {"cells": flat}) == []


def whole() -> recipe.Recipe:
    steps, ours = marks.recipe_steps(PACK, MARKS, PARTS, DISC)
    return recipe.Recipe(
        release="test",
        public="0" * 64,
        results={"linn": "1" * 64},
        pictures={"linn": [(0x16F0F4, "b1"), (0x16F102, "")], "lins": []},
        clips={"win": [6, 1.5, 9, 27]},
        steps={"LINN.Z": steps},
        face="ffffff\n01",
        ours=ours,
    )


def test_save_and_load() -> None:
    assert recipe.load(recipe.save(whole())) == whole()
    assert recipe.save(whole()) == recipe.save(whole())


@pytest.mark.parametrize("data", (b"", b"no recipe", recipe.save(whole())[:-9]))
def test_a_broken_recipe_is_refused(data: bytes) -> None:
    with pytest.raises(ValueError, match="recipe"):
        recipe.load(data)


@pytest.mark.parametrize(
    "step",
    (
        recipe.Step("ours", 60, 5),
        recipe.Step("ours", -1, 1),
        recipe.Step("part:rows", 0, 41),
        recipe.Step("part:none", 0, 1),
        recipe.Step("disc:PL040.Z", 500, 1),
        recipe.Step("elsewhere", 0, 1),
    ),
)
def test_follow_refuses_a_step_outside_its_source(step: recipe.Step) -> None:
    with pytest.raises(ValueError, match="step"):
        recipe.follow([step], OURS, PARTS, DISC.__getitem__)

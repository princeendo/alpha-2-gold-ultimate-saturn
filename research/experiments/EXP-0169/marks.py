"""Which bytes of Linn's packs come from the arcade set (LIN-022, EXP-0169).

The code that builds a pack notes where it put each thing it took from the set.
``recipe_steps`` checks those marks and turns the pack into steps of a recipe
(``tools/linn_addon/recipe.py``), which has the rest. ``leaks`` looks for bytes of the
set that nobody marked.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import NamedTuple

from tools.linn_addon.recipe import Recipe, Step, follow

RUN = 32  # the least that is taken from a file on the disc
WINDOW, VALUES = (
    16,
    6,
)  # a copy of so many bytes, with so many different ones, is a leak


class Mark(NamedTuple):
    start: int  # in the pack
    size: int
    part: str
    offset: int  # in the part


class Taken(NamedTuple):
    """What a pack has of the set"""

    marks: list[Mark]
    parts: dict[str, bytes]
    pictures: list[tuple[int, str]]


def recipe_steps(
    pack: bytes,
    marks: Iterable[Mark],
    parts: Mapping[str, bytes],
    disc: Mapping[str, bytes],
    ours: bytes = b"",
) -> tuple[list[Step], bytes]:
    """(the steps, our bytes). Our bytes go after ``ours``."""
    places: dict[bytes, tuple[str, int]] = {}
    for name, data in disc.items():
        for at in range(len(data) - RUN + 1):
            places.setdefault(data[at : at + RUN], (name, at))
    steps: list[Step] = []
    own = bytearray(ours)

    def keep(start: int, end: int) -> None:
        if end > start:
            steps.append(Step("ours", len(own), end - start))
            own.extend(pack[start:end])

    def unmarked(start: int, end: int) -> None:
        at = kept = start
        while at + RUN <= end:
            found = places.get(pack[at : at + RUN])
            if not found:
                at += 1
                continue
            name, offset = found
            data, size = disc[name], RUN
            while (
                at + size < end
                and offset + size < len(data)
                and data[offset + size] == pack[at + size]
            ):
                size += 1
            keep(kept, at)
            steps.append(Step(f"disc:{name}", offset, size))
            at = kept = at + size
        keep(kept, end)

    at = 0
    for start, size, part, offset in sorted(marks):
        data = parts[part][offset : offset + size]
        if start < at or len(data) != size or data != pack[start : start + size]:
            raise ValueError(f"the mark of {part} at {start:X} is wrong")
        unmarked(at, start)
        steps.append(Step(f"part:{part}", offset, size))
        at = start + size
    unmarked(at, len(pack))
    return steps, bytes(own)


def leaks(ours: bytes, parts: Mapping[str, bytes]) -> list[int]:
    """Where ``ours`` has a run of bytes that a part has too: the start of each"""
    seen = {
        data[at : at + WINDOW]
        for data in parts.values()
        for at in range(len(data) - WINDOW + 1)
    }
    found: list[int] = []
    last = -2
    for at in range(len(ours) - WINDOW + 1):
        window = ours[at : at + WINDOW]
        if window in seen and len(set(window)) >= VALUES:
            if at != last + 1:
                found.append(at)
            last = at
    return found


def recipe(
    release: str,
    packs: Mapping[str, tuple[bytes, Taken]],
    clips: dict[str, list[float]],
    disc: Mapping[str, bytes],
    face: str,
) -> Recipe:
    """All but the hashes of the discs. ``packs`` are her files, in order."""
    parts = {n: data for _, taken in packs.values() for n, data in taken.parts.items()}
    steps, ours = {}, b""
    for name, (pack, taken) in packs.items():
        steps[name], ours = recipe_steps(pack, taken.marks, parts, disc, ours)
        if follow(steps[name], ours, parts, disc.__getitem__) != pack:
            raise ValueError(f"the recipe does not give {name}")
    found = leaks(ours, parts)
    if found:
        raise ValueError(f"bytes of the arcade set at {[hex(at) for at in found[:9]]}")
    pictures = {name[:-2].lower(): taken.pictures for name, (_, taken) in packs.items()}
    return Recipe(release, "", {}, pictures, clips, steps, face, ours)

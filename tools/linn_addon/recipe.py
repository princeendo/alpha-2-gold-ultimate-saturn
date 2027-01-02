"""How Linn's two packs are put together, without what the arcade set has of them.

A pack is a list of steps, each a run of bytes of one source: ``ours`` (this project's,
in the recipe), ``part:NAME`` (made from the player's set) or ``disc:FILE`` (on the
player's disc). A saved recipe is one zlib stream: the size of the JSON in 4 bytes, the
JSON, and then our bytes.
"""

from __future__ import annotations

import json
import zlib
from collections.abc import Callable, Mapping
from typing import NamedTuple


class Step(NamedTuple):
    source: str
    offset: int
    size: int


class Recipe(NamedTuple):
    release: str
    public: str  # SHA-256 of the public disc's Track 1
    results: dict[str, str]  # "linn", "theme": SHA-256 of Track 1 with her
    pictures: dict[str, list[tuple[int, str]]]  # "linn", "lins": [frame, ops] in order
    clips: dict[str, list[float]]  # sample, pitch, seconds, level
    steps: dict[str, list[Step]]  # by file
    face: str  # our drawing for the life bar: its colours, then a line for each row
    ours: bytes


def save(recipe: Recipe) -> bytes:
    fields = recipe._asdict()
    ours = fields.pop("ours")
    text = json.dumps(fields, sort_keys=True, separators=(",", ":")).encode()
    return zlib.compress(len(text).to_bytes(4, "big") + text + ours, 9)


def load(data: bytes) -> Recipe:
    try:
        plain = zlib.decompress(data)
        end = 4 + int.from_bytes(plain[:4], "big")
        fields = json.loads(plain[4:end])
        fields["steps"] = {
            name: [Step(*step) for step in steps]
            for name, steps in fields["steps"].items()
        }
        fields["pictures"] = {
            name: [(frame, ops) for frame, ops in keys]
            for name, keys in fields["pictures"].items()
        }
        return Recipe(**fields, ours=plain[end:])
    except (zlib.error, ValueError, KeyError, TypeError) as error:
        raise ValueError(f"the recipe is damaged ({error})") from error


def follow(
    steps: list[Step],
    ours: bytes,
    parts: Mapping[str, bytes],
    disc: Callable[[str], bytes],
) -> bytes:
    files: dict[str, bytes] = {}
    out = bytearray()
    for source, offset, size in steps:
        kind, _, name = source.partition(":")
        if kind == "disc" and name not in files:
            files[name] = disc(name)
        data = {"ours": ours, "part": parts.get(name), "disc": files.get(name)}.get(
            kind
        )
        if data is None or not 0 <= offset <= offset + size <= len(data):
            raise ValueError(f"a step has no {size} bytes at {offset} of {source}")
        out += data[offset : offset + size]
    return bytes(out)

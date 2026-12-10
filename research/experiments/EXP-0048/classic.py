"""Apply the EXP-0047 classic-Cammy hooks to stock files (CAM-015, EXP-0048).

A hook is ``(title, file, address, stock, new)``. ``apply`` checks every
site's stock bytes and returns only the files it changed; ``program_blocks``
lists the ``0.BIN`` code a builder component must claim. ``classic_hooks``
is EXP-0047's single list: ``design_hooks.code_hooks()`` (H1a x3, H1b, H1c,
H2, H4, H3a, H3b) then ``versus_hooks.all_hooks()`` (V1, V1b, V2, V3), then
the CAM-017 beret hooks B1 and B2 (EXP-0051). ``classic_files`` grows
``PL1E_CHA.BIN``, ``PL1E0.Z`` and ``PL1E1.Z`` with the beret overlay parts;
they no longer fit their stock extents, so the builder relocates them.
"""

from importlib import import_module

Hook = tuple[str, str, int, bytes, bytes]

BASES = {"0.BIN": 0x06008000, "SELECT.Z": 0x06066000, "PLAYER.Z": 0x06075C00}


def apply(files: dict[str, bytes], hooks: list[Hook]) -> dict[str, bytes]:
    out: dict[str, bytearray] = {}
    for title, name, address, stock, new in hooks:
        off = address - BASES[name]
        data = out.setdefault(name, bytearray(files[name]))
        if off < 0 or off + len(new) > len(data):
            raise ValueError(f"{title} at {address:08X} is outside {name}")
        if data[off : off + len(stock)] != stock:
            raise ValueError(f"{title} at {address:08X}: stock bytes differ")
        data[off : off + len(new)] = new
    return {name: bytes(data) for name, data in out.items()}


def program_blocks(hooks: list[Hook]) -> list[tuple[int, int]]:
    return [
        (address, len(new)) for _t, name, address, _s, new in hooks if name == "0.BIN"
    ]


def classic_hooks() -> list[Hook]:
    design = import_module("research.experiments.EXP-0047.design_hooks")
    versus = import_module("research.experiments.EXP-0047.versus_hooks")
    beret = import_module("research.experiments.EXP-0051.beret_hooks")
    return design.code_hooks() + versus.all_hooks() + beret.hooks()


GROWN = ("PL1E_CHA.BIN", "PL1E0.Z", "PL1E1.Z")


def classic_files(files: dict[str, bytes]) -> dict[str, bytes]:
    """The three grown files, from these (the census reads ``PL1E0.Z``)."""
    bh = import_module("research.experiments.EXP-0051.beret_hooks")
    bm = import_module("research.experiments.EXP-0051.beret_masks")
    sc = import_module("research.experiments.EXP-0049.set_census")
    rc = import_module("research.experiments.EXP-0049.repaint_cost")
    z0, z1, cha = files["PL1E0.Z"], files["PL1E1.Z"], files["PL1E_CHA.BIN"]
    _, _, tiles, frames = sc.from_bytes(z0, cha)
    masks = bm.masks(rc.census_rows(z0, tiles, frames, bm.top_beret))
    zs = list(zip([z0, z1], bh.Z_BASES, strict=True))
    new_cha, (n0, n1) = bh.grow(cha, zs, dict(enumerate(tiles)), masks)
    return {"PL1E_CHA.BIN": new_cha, "PL1E0.Z": n0, "PL1E1.Z": n1}

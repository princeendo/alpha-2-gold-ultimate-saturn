"""The player's arcade set to the parts of Linn's packs (LIN-023)."""

from __future__ import annotations

import hashlib
import lzma
import zipfile
import zlib
from collections.abc import Mapping
from pathlib import Path

from tools.linn_addon import arcade, clips, pictures
from tools.linn_addon.recipe import Recipe

# What is used of the set (references/avsp_roms.tsv): size, CRC-32, SHA-256
MEMBERS = {
    "avp.01": (
        0x20000,
        0x2D3B4220,
        "88f7f38e64c5d5c16264768230fc599a4f8de5904633a814789a192a8baa19b3",
    ),
    "avp.05d": (
        0x80000,
        0xFBFB5D7A,
        "8b3d64528df3e771317d5f0b5d7a4a097eaf5ef0021e060c82352966c2dddd60",
    ),
    "avp.06": (
        0x80000,
        0x190B817F,
        "d681d2dd66068c979e5c272d0c5d7d98f5809fb9e2a00c3f84806dc2026c8784",
    ),
    "avp.11m": (
        0x200000,
        0x83499817,
        "4b25c0c1517e6b3951997779928da95d03f5b431c672491254bbce2c017af9a4",
    ),
    "avp.12m": (
        0x200000,
        0xF4110D49,
        "986821590c13ba2b27eee43cc44c68cb61f225fb6a354b818c7ada5451fc7d9e",
    ),
    "avp.13m": (
        0x200000,
        0x8F8B5AE4,
        "a25a1ebba42045476e98c9994a12bb70031eb80accdcd8ba4d4fd9a45c03405c",
    ),
    "avp.15m": (
        0x200000,
        0xB00280DF,
        "f3f962d18331cb15db5eb495ab6bc623b992c2a495a8ccb249780854a8b547da",
    ),
    "avp.17m": (
        0x200000,
        0x94403195,
        "3b6c31d3cc08567a2b6e35f7e7e520589363f788cebcf127eadd1878829d8a3d",
    ),
    "avp.19m": (
        0x200000,
        0xE1981245,
        "8783f64c3f4620b907a4716e785ba4d1b4547f52a94d6f0458b8964142509614",
    ),
    "avpe.03d": (
        0x80000,
        0x774334A9,
        "961d0f9d435c218c9ab621689e2f62f0b6779ab63b861b9a89f5dce8fe294750",
    ),
    "avpe.04d": (
        0x80000,
        0x7FA83769,
        "eb01d7b5bcc57382c566feeac4cd0b6ebd7553d45744b9382d686e0d6df26c79",
    ),
}


class SetError(ValueError):
    """The arcade set is not the one that is needed."""


def read_set(path: Path) -> dict[str, bytes]:
    """The members in use, by their names in MAME. They are found by what is in them, so
    a folder or other names in the ZIP do not matter."""
    out: dict[str, bytes] = {}
    missing: list[str] = []
    other: list[str] = []
    try:
        with zipfile.ZipFile(path) as archive:
            there = [info for info in archive.infolist() if not info.is_dir()]
            by_content = {(info.file_size, info.CRC): info for info in there}
            names = {info.filename.rsplit("/", 1)[-1].lower() for info in there}
            for name, (size, crc, sha256) in MEMBERS.items():
                info = by_content.get((size, crc))
                data = archive.read(info) if info else b""
                if hashlib.sha256(data).hexdigest() == sha256:
                    out[name] = data
                else:
                    (other if name in names else missing).append(name)
    except (
        OSError,
        EOFError,
        RuntimeError,  # a password, or (NotImplementedError) an unknown compression
        zipfile.BadZipFile,
        zlib.error,
        lzma.LZMAError,
    ) as error:
        raise SetError(f"{path} cannot be read as a ZIP file ({error})") from error
    if missing or other:
        text = f"{path} is not the set that is needed (avsp, Europe 940520)."
        if missing:
            text += f" Not in it: {', '.join(missing)}."
        if other:
            text += f" From another revision, or damaged: {', '.join(other)}."
        raise SetError(text)
    return out


def parts(members: Mapping[str, bytes], recipe: Recipe) -> dict[str, bytes]:
    """All that the recipe takes from the set"""
    rom, gfx = arcade.images(members)
    rows = pictures.colours(rom)
    body = rows[: 32 * len(pictures.COSTUMES)]
    out = {"colours": rows, "dimmed": pictures.dimmed(body)}
    if recipe.face:
        out["face"] = pictures.face(recipe.face, rows)
    for name, keys in recipe.pictures.items():
        art = pictures.Art(rom, gfx)
        for frame, ops in keys:
            art.picture(frame, ops)
        out |= art.parts(name)
    pcm = members["avp.11m"] + members["avp.12m"]
    samples = {
        name: clips.Clip(int(sample), *rest)
        for name, (sample, *rest) in recipe.clips.items()
    }
    sound = clips.convert(members["avp.01"], pcm, samples)
    return out | {f"clip.{name}": data for name, (data, _) in sound.items()}

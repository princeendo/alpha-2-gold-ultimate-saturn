"""Build the private 4 MiB fighter staging probe from the pinned Gold disc."""

import argparse
import hashlib
import shutil
import sys
from importlib import import_module
from pathlib import Path

from tools.disc import build_noop

ROOT = Path(__file__).resolve().parents[3]
BASE = 0x06008000
CAVE = 0x0600BA00
CALL = 0x0600DAE6
OFFSET_LITERAL = 0x0600DB34
STOCK_OFFSET = 0x00090B10
WORK_RAM = 0x00200000
CART_START = 0x22401000
CART_END = 0x22468000
ROSE = "PL09_CHA.BIN"
STOCK_PROGRAM = "01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d"
USER = 2048
RAW = 2352
PROGRAM_LBA = 30


def assemble_hook() -> bytes:
    sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
    asm = import_module("asm")
    a = asm.Assembler(CAVE)
    a.mov_l_label("stock_offset", 5)
    a.mov_imm(0x10, 1)
    a.cmp_eq(12, 1)
    a.branch("bf", "return_offset")
    a.mov_imm(0x09, 1)
    a.cmp_eq(11, 1)
    a.branch("bf", "return_offset")
    a.op(0x50F3)  # mov.l @(12,r15),r0: saved parent PR
    a.mov_l_label("stage_return", 1)
    a.cmp_eq(1, 0)
    a.branch("bf", "return_offset")
    a.mov_l_label("cart_id", 1)
    a.mov_b_load(1, 0)
    a.op(0x885C)  # cmp/eq #0x5c,r0
    a.branch("bf", "return_offset")
    a.mov_l_label("cart_offset", 5)
    a.label("return_offset")
    a.add(4, 2)
    a.rts()
    a.mov_l_load(2, 2)  # Displaced stock table lookup.
    a.align4()
    for name, value in (
        ("stock_offset", STOCK_OFFSET),
        ("stage_return", 0x0601EA30),
        ("cart_id", 0x24FFFFFF),
        ("cart_offset", CART_START - WORK_RAM),
    ):
        a.label(name)
        a.long(value)
    return a.assemble()


def patch_program(program: bytes) -> bytes:
    if hashlib.sha256(program).hexdigest() != STOCK_PROGRAM:
        raise ValueError("0.BIN does not match the pinned program")
    hook = assemble_hook()
    patched = bytearray(program)
    for address, expected, replacement in (
        (
            CALL,
            bytes.fromhex("D513 D413 324C 6222"),
            bytes.fromhex("D414 D512 450B 0009"),
        ),
        (OFFSET_LITERAL, STOCK_OFFSET.to_bytes(4, "big"), CAVE.to_bytes(4, "big")),
        (CAVE, b"\xff" * len(hook), hook),
    ):
        offset = address - BASE
        if patched[offset : offset + len(expected)] != expected:
            raise ValueError(f"unexpected original bytes at {address:#x}")
        patched[offset : offset + len(expected)] = replacement
    return bytes(patched)


def build_image(source: Path, output: Path, program: bytes, patched: bytes) -> Path:
    if len(program) != len(patched):
        raise ValueError("patched program must preserve the stock extent")
    sys.path.insert(0, str(ROOT.parent / "sor_collection_saturn/tools/disc"))
    sector = import_module("iso_to_bin")
    cue = build_noop.build_noop(source, output)
    try:
        with (output / build_noop.COMPONENTS[0].filename).open("r+b") as track:
            for offset in range(0, len(program), USER):
                original = program[offset : offset + USER]
                payload = patched[offset : offset + USER]
                if payload == original:
                    continue
                lba = PROGRAM_LBA + offset // USER
                track.seek(lba * RAW)
                raw = track.read(RAW)
                sector.verify_mode1_sector(raw, lba)
                if raw[16 : 16 + len(original)] != original:
                    raise ValueError(
                        f"stock track differs from the catalog at LBA {lba}"
                    )
                raw = sector.encode_mode1_sector(
                    payload + raw[16 + len(payload) : 16 + USER], lba
                )
                sector.verify_mode1_sector(raw, lba)
                track.seek(lba * RAW)
                track.write(raw)
    except BaseException:
        shutil.rmtree(output)
        raise
    return cue


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("catalog", type=Path)
    args = parser.parse_args()

    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    files = reader.disc_files(args.catalog, {ROSE, "0.BIN"})
    program = files["0.BIN"]
    rounded_size = (len(files[ROSE]) + USER - 1) // USER * USER
    if len(files[ROSE]) != 419803 or CART_START + rounded_size > CART_END:
        raise ValueError("Rose archive does not fit the staged reservation")
    patched = patch_program(program)
    cue = build_image(args.source, args.output, program, patched)
    print(f"0.BIN {hashlib.sha256(patched).hexdigest()}")
    print(cue)


if __name__ == "__main__":
    main()

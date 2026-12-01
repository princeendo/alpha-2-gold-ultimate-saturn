"""Build the private 4 MiB Zangief mirror animation image."""

import argparse
import hashlib
from importlib import import_module
from pathlib import Path

staging = import_module("research.experiments.EXP-0017.build_probe")
reader = import_module("research.experiments.EXP-0009.analyze_residency")

CART_ALIAS = staging.CART_START - 0x20000000
OFFSET_LITERAL = 0x0600BA34
LOADER = 0x060169FE
WRAPPER = 0x0600BA40
P1_ARCHIVE = "PP10_CHA.BIN"
P1_OVERLAY = "PL1F0.Z"
P1_OVERLAY_BASE = 0x060A2C00
P2_OVERLAY_BASE = 0x060BFC00


def assemble_wrapper() -> bytes:
    asm = import_module("asm")
    a = asm.Assembler(WRAPPER)

    # Identify the P1 archive or P1 overlay call before inspecting live slots.
    a.op(0x002A)  # sts pr,r0
    a.mov_l_label("archive_return", 1)
    a.cmp_eq(1, 0)
    a.branch("bt", "archive")
    a.mov_l_label("overlay_return", 1)
    a.cmp_eq(1, 0)
    a.branch("bf", "load")
    a.mov_l_label("stock_overlay", 0)
    a.mov_l_label("mirror_overlay", 2)
    a.mov_l_label("published_p2", 3)
    a.branch("bra", "check")
    a.nop()
    a.label("archive")
    a.mov_l_label("stock_archive", 0)
    a.mov_l_label("mirror_archive", 2)
    a.mov_l_label("current_p2", 3)

    a.label("check")
    a.cmp_eq(0, 4)
    a.branch("bf", "load")
    a.mov_imm(0x10, 0)
    a.cmp_eq(0, 12)
    a.branch("bf", "load")
    a.mov_imm(0x09, 0)
    a.cmp_eq(0, 11)
    a.branch("bf", "load")
    a.mov_l_load(3, 1)
    a.mov_l_label("cart_alias", 0)
    a.cmp_eq(0, 1)
    a.branch("bf", "load")
    a.mov_l_label("cart_id", 3)
    a.mov_b_load(3, 0)
    a.op(0x885C)  # cmp/eq #0x5c,r0
    a.branch("bf", "load")
    a.mov(2, 4)

    a.label("load")
    a.mov_l_label("loader", 0)
    a.op(0x402B)  # jmp @r0, with the original PR and destination
    a.nop()
    a.align4()
    for name, value in (
        ("archive_return", 0x0600DC48),
        ("overlay_return", 0x0600DED4),
        ("stock_archive", 0x060419EC),
        ("mirror_archive", 0x06041A4C),
        ("stock_overlay", 0x06041C8C),
        ("mirror_overlay", 0x06041CFC),
        ("current_p2", 0x06053718),
        ("published_p2", 0x0604F360),
        ("cart_alias", CART_ALIAS),
        ("cart_id", 0x24FFFFFF),
        ("loader", LOADER),
    ):
        a.label(name)
        a.long(value)
    return a.assemble()


def patch_program(program: bytes) -> bytes:
    patched = bytearray(staging.patch_program(program))
    wrapper = assemble_wrapper()
    stock_offset = staging.CART_START - staging.WORK_RAM
    cached_offset = CART_ALIAS - staging.WORK_RAM
    for address, expected, replacement in (
        (
            OFFSET_LITERAL,
            stock_offset.to_bytes(4, "big"),
            cached_offset.to_bytes(4, "big"),
        ),
        (0x0600DC90, LOADER.to_bytes(4, "big"), WRAPPER.to_bytes(4, "big")),
        (0x0600DF80, LOADER.to_bytes(4, "big"), WRAPPER.to_bytes(4, "big")),
        (WRAPPER, b"\xff" * len(wrapper), wrapper),
    ):
        offset = address - staging.BASE
        if patched[offset : offset + len(expected)] != expected:
            raise ValueError(f"unexpected original bytes at {address:#x}")
        patched[offset : offset + len(expected)] = replacement
    return bytes(patched)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("catalog", type=Path)
    args = parser.parse_args()

    files = reader.disc_files(
        args.catalog, {"0.BIN", P1_ARCHIVE, P1_OVERLAY, staging.ROSE}
    )
    if (
        len(files[P1_ARCHIVE]) != 683076
        or len(files[P1_ARCHIVE]) > 0x100000
        or len(files[P1_OVERLAY]) != 115935
        or P1_OVERLAY_BASE + len(files[P1_OVERLAY]) > P2_OVERLAY_BASE
    ):
        raise ValueError("mirror archive or overlay exceeds its assigned region")
    rose_sectors = (len(files[staging.ROSE]) + staging.USER - 1) // staging.USER
    if staging.CART_START + rose_sectors * staging.USER > staging.CART_END:
        raise ValueError("Rose archive exceeds its cartridge reservation")

    program = files["0.BIN"]
    patched = patch_program(program)
    cue = staging.build_image(args.source, args.output, program, patched)
    print(f"0.BIN {hashlib.sha256(patched).hexdigest()}")
    print(cue)


if __name__ == "__main__":
    main()

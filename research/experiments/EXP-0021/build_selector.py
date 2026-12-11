"""Build the private Gold image with the native Gen Music option."""

import argparse
import hashlib
import shutil
import struct
import sys
from importlib import import_module
from pathlib import Path

from tools.disc import build_noop

ROOT = Path(__file__).resolve().parents[3]
reader = import_module("research.experiments.EXP-0009.analyze_residency")
PAIR = import_module("research.experiments.EXP-0007.build_pair")
PROGRAM_BASE = 0x06008000
OPTION_BASE = 0x06066000
CAVE = 0x0600BD00
CAVE_END = 0x0600BF10
GEN_ROW = 12
CAMMY_CUE, CAMMY_ARCADE = 0x3C, 0x3E  # CAM-023: S3C0/S3C1 -> S3E0/S3E1


def stock_rows(option: bytes, table: int) -> tuple[int, ...]:
    return struct.unpack_from(">13I", option, table - OPTION_BASE)


def assemble_selector(option: bytes, cammy: bool = False):
    sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
    asm = import_module("asm")
    a = asm.Assembler(CAVE)

    a.label("names")
    if cammy:
        # Same size as the Gen-only code: the extra test is paid for by
        # delay-slot fills here and in the draw path, so "flag" stays put.
        a.mov(4, 0)
        a.mov_l_label("flag_pointer", 1)
        a.mov_b_load(1, 1)
        a.op(0x2118)  # tst r1,r1
        a.branch("bt", "stock_names")
        a.op(0x8812)  # cmp/eq #0x12,r0
        a.branch("bf", "cammy_names")
        a.mov_imm(0x3D, 4)
        a.label("cammy_names")
        a.op(0x8800 | CAMMY_CUE)  # cmp/eq #0x3C,r0
        a.branch("bf", "stock_names")
        a.mov_imm(CAMMY_ARCADE, 4)
        a.label("stock_names")
        a.push_pr()
        a.mov_l_label("hex_digits", 7)
        a.mov_l_label("name_resume", 0)
        a.op(0x402B)  # jmp @r0
        a.add_imm(4, 6)
    else:
        a.mov(4, 0)
        a.op(0x8812)  # cmp/eq #0x12,r0
        a.branch("bf", "stock_names")
        a.mov_l_label("flag_pointer", 1)
        a.mov_b_load(1, 0)
        a.op(0x8801)  # cmp/eq #1,r0
        a.branch("bf", "stock_names")
        a.mov_imm(0x3D, 4)
        a.label("stock_names")
        a.push_pr()
        a.add_imm(4, 6)
        a.mov_l_label("hex_digits", 7)
        a.mov_l_label("name_resume", 0)
        a.op(0x402B)  # jmp @r0
        a.nop()

    a.label("draw")
    a.push_pr()
    a.mov_l_label("stock_bgm_number", 0)
    a.jsr(0)
    a.nop()
    a.mov_l_label("cursor", 1)
    a.mov_w_load(1, 0)
    a.op(0x8800 | GEN_ROW)  # cmp/eq #12,r0
    a.branch("bt", "choice")
    a.mov_l_label("gen_label_pointer", 4)
    a.mov_l_label("renderer", 0)
    a.jsr(0)
    a.nop()
    a.label("choice")
    a.mov_l_label("flag_pointer", 1)
    a.mov_b_load(1, 0)
    if cammy:
        a.mov_l_label("saturn_value_pointer", 4)
        a.op(0x8801)
        a.branch("bf", "draw_value")
        a.mov_l_label("arcade_value_pointer", 4)
    else:
        a.op(0x8801)
        a.branch("bt", "arcade")
        a.mov_l_label("saturn_value_pointer", 4)
        a.branch("bra", "draw_value")
        a.nop()
        a.label("arcade")
        a.mov_l_label("arcade_value_pointer", 4)
    a.label("draw_value")
    a.mov_l_label("renderer", 0)
    a.pop_pr()
    a.op(0x402B)  # Tail-call original text renderer.
    a.nop()

    a.label("input")
    a.push_pr()
    a.mov_l_label("flag_pointer", 1)
    a.mov_b_load(1, 0)
    a.op(0xCA01)  # Stock toggle orders true on the left, so invert for its call.
    a.mov_l_label("stock_toggle", 1)
    a.jsr(1)
    a.mov(0, 4)
    a.op(0xCA01)
    a.mov_l_label("flag_pointer", 1)
    a.mov_b_store(0, 1)
    a.pop_pr()
    a.rts()
    a.nop()

    a.align4()
    for label, target in (
        ("hex_digits", 0x06042560),
        ("name_resume", 0x0601A7A2),
        ("stock_bgm_number", 0x0601DBE4),
        ("cursor", 0x0604F366),
        ("renderer", 0x0601DD6A),
        ("stock_toggle", 0x060669C4),
        ("flag_pointer", "flag"),
        ("gen_label_pointer", "gen_label"),
        ("saturn_value_pointer", "saturn_value"),
        ("arcade_value_pointer", "arcade_value"),
    ):
        a.label(label)
        a.long(target)

    a.label("handlers")
    handlers = stock_rows(option, 0x06067304)
    for target in (*handlers[:GEN_ROW], "input", *handlers[GEN_ROW:]):
        a.long(target)
    a.label("highlights")
    highlights = stock_rows(option, 0x060670B0)
    for target in (*highlights[:GEN_ROW], "gen_label", *highlights[GEN_ROW:]):
        a.long(target)

    for label, x, attribute, text in (
        ("gen_label", 25, 10, "gen_text"),
        ("saturn_value", 35, 6, 0x06066DAF),
        ("arcade_value", 35, 6, 0x06066DA7),
    ):
        a.label(label)
        a.data(struct.pack(">4H", x, 20, attribute, 2))
        a.long(text)
    a.label("gen_text")
    a.data(b"GEN MUSIC@\x00\x00")
    a.label("flag")
    a.long(0)
    return a.assemble(), a.labels


def replace(image: bytearray, base: int, address: int, before, after) -> None:
    if isinstance(before, int):
        before, after = struct.pack(">I", before), struct.pack(">I", after)
    offset = address - base
    if len(before) != len(after) or image[offset : offset + len(before)] != before:
        raise ValueError(f"unexpected stock bytes at {address:#010x}")
    image[offset : offset + len(before)] = after


def patch_program(program: bytes, option: bytes, cammy: bool = False):
    code, locations = assemble_selector(option, cammy)
    if CAVE + len(code) > CAVE_END:
        raise ValueError("the sound option exceeds the verified program cave")
    edited = bytearray(program)
    patched_option = bytearray(option)
    for address, before, after in (
        (CAVE, b"\xff" * len(code), code),
        (0x0601A79C, bytes.fromhex("4F22 7604 D731"), bytes.fromhex("D032 402B 0009")),
        (0x0601A868, 0x06042560, locations["names"]),
    ):
        replace(edited, PROGRAM_BASE, address, before, after)
    for address, before, after in (
        (0x06066192, bytes.fromhex("E60C"), bytes.fromhex("E60D")),
        (0x06066230, 0x06067304, locations["handlers"]),
        (0x0606697C, 0x060670B0, locations["highlights"]),
        (0x060669BC, 0x0601DBE4, locations["draw"]),
    ):
        replace(patched_option, OPTION_BASE, address, before, after)
    return bytes(edited), bytes(patched_option), locations


def write_file(track, sector, lba: int, before: bytes, after: bytes) -> None:
    for offset in range(0, len(before), PAIR.USER):
        original = before[offset : offset + PAIR.USER]
        edited = after[offset : offset + PAIR.USER]
        if original == edited:
            continue
        number = lba + offset // PAIR.USER
        track.seek(number * PAIR.RAW)
        raw = track.read(PAIR.RAW)
        sector.verify_mode1_sector(raw, number)
        if raw[16 : 16 + len(original)] != original:
            raise ValueError(f"unexpected original file contents at LBA {number}")
        payload = edited + raw[16 + len(edited) : 16 + PAIR.USER]
        raw = sector.encode_mode1_sector(payload, number)
        sector.verify_mode1_sector(raw, number)
        track.seek(number * PAIR.RAW)
        track.write(raw)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("catalog", type=Path)
    p.add_argument("wav", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    files = reader.disc_files(args.catalog, {"0.BIN", "OPTION.Z"})
    program, option, locations = patch_program(files["0.BIN"], files["OPTION.Z"])

    sys.path.insert(0, str(ROOT.parent / "sor_collection_saturn/tools/disc"))
    sector = import_module("iso_to_bin")
    pcm = PAIR.arcade.render(args.wav)
    cue = build_noop.build_noop(args.source, args.output)
    try:
        with (args.output / build_noop.COMPONENTS[0].filename).open("r+b") as track:
            PAIR.with_payloads(
                track, pcm, sector.encode_mode1_sector, sector.verify_mode1_sector
            )
            write_file(track, sector, 30, files["0.BIN"], program)
            write_file(track, sector, 3235, files["OPTION.Z"], option)
    except BaseException:
        shutil.rmtree(args.output)
        raise
    for name, data in (("0.BIN", program), ("OPTION.Z", option)):
        print(name, hashlib.sha256(data).hexdigest())
    for name in ("names", "draw", "input", "handlers", "highlights", "flag"):
        print(name, f"{locations[name]:#010x}")
    print(cue)


if __name__ == "__main__":
    main()

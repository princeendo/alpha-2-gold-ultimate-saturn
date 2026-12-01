"""Assemble the gated stage-load hook for the packed Rose and Zangief SETs."""

import hashlib
import sys
from importlib import import_module
from pathlib import Path

LOAD_BASE = 0x06008000
CAVE = 0x0600BA00
CAVE_LIMIT = 0x0600BF10
HOOK_LITERAL = 0x060179A0
STOCK_TAIL = 0x0601922C
STOCK_PROGRAM = "01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d"


def assemble_hook(orders) -> bytes:
    root = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(root.parent / "night_warriors_deluxe/tools/sh2"))
    a = import_module("asm").Assembler(CAVE)

    # The parent's saved PR identifies the stage initialization call at 0x0601EA5E.
    a.op(0x50F7)  # mov.l @(28,r15),r0
    a.mov_l_label("stage_return", 1)
    a.cmp_eq(1, 0)
    a.branch("bf", "stock_tail")
    a.mov_imm(3, 1)
    a.cmp_eq(1, 4)
    a.branch("bf", "stock_tail")
    a.mov_w_load(12, 0)
    a.mov_w_label("rose_p1", 1)
    a.cmp_eq(1, 0)
    a.branch("bt", "order_one")
    a.mov_w_label("rose_p2", 1)
    a.cmp_eq(1, 0)
    a.branch("bf", "stock_tail")
    a.mov_l_label("order_2_ptr", 0)
    a.branch("bra", "install")
    a.nop()
    a.label("order_one")
    a.mov_l_label("order_1_ptr", 0)

    a.label("install")
    a.op(0x2F86)  # mov.l r8,@-r15
    a.op(0x2F96)  # mov.l r9,@-r15
    a.push_pr()
    a.mov(0, 8)
    a.mov_imm(2, 9)
    a.label("load")
    a.mov_l_load(8, 4, post=True)
    a.mov_l_load(8, 5, post=True)
    a.mov_l_label("file_reader", 3)
    a.jsr(3)
    a.nop()
    a.mov_l_load(8, 1, post=True)
    a.cmp_eq(1, 0)
    a.branch("bf", "restore_stock")
    a.dt(9)
    a.branch("bf", "load")

    a.mov_l_label("sound_map", 1)
    a.mov_imm(8, 9)
    a.label("copy_map")
    a.mov_l_load(8, 0, post=True)
    a.mov_l_store(0, 1)
    a.add_imm(4, 1)
    a.dt(9)
    a.branch("bf", "copy_map")
    a.branch("bra", "invalidate")
    a.nop()

    # A short or missing file can leave either bank partially overwritten.
    a.label("restore_stock")
    a.mov(12, 8)
    a.mov_imm(0, 9)
    a.label("restore_slot")
    a.mov_b_load(8, 4, post=True)
    a.extu_b(4, 4)
    a.mov_w_label("fighter_bank", 5)
    a.or_(4, 5)
    a.mov_l_label("stock_reader", 3)
    a.jsr(3)
    a.mov(9, 6)
    a.tst(9, 9)
    a.branch("bt/s", "restore_slot")
    a.add_imm(1, 9)

    a.label("invalidate")
    # Force the next stock preparation to reload both slots.
    a.mov_imm(-1, 0)
    a.mov_w_store(0, 12)
    a.pop_pr()
    a.mov_l_load(15, 9, post=True)
    a.mov_l_load(15, 8, post=True)
    a.mov_imm(3, 4)
    a.label("stock_tail")
    a.mov_l_label("tail", 3)
    a.op(0x432B)  # jmp @r3
    a.nop()

    for label, value in (
        ("rose_p1", 0x0A11),
        ("rose_p2", 0x110A),
        ("fighter_bank", 0x2000),
    ):
        a.label(label)
        a.word(value)
    a.align4()
    for label, value in (
        ("stage_return", 0x0601EA62),
        ("order_1_ptr", "order_1"),
        ("order_2_ptr", "order_2"),
        ("file_reader", 0x06016BF0),
        ("stock_reader", 0x0601830C),
        ("sound_map", 0x25A00510),
        ("tail", STOCK_TAIL),
    ):
        a.label(label)
        a.long(value)
    for side, pair in enumerate(orders, 1):
        a.label(f"order_{side}")
        for slot, bank in enumerate(pair, 1):
            prefix = f"p{side}_slot{slot}"
            a.long(f"{prefix}_name")
            a.long(f"{prefix}_list")
            a.long(len(bank.payload))
        for slot, bank in enumerate(pair, 1):
            a.long(slot << 24 | bank.base)
            a.long(0x80000000 | bank.tone)
            a.long((0x10 + slot) << 24 | (bank.base + bank.tone))
            a.long(0x80000000 | (bank.size - bank.tone))
        for slot, bank in enumerate(pair, 1):
            prefix = f"p{side}_slot{slot}"
            a.label(f"{prefix}_list")
            for index, (length, destination) in enumerate(bank.records, 1):
                a.long(length)
                a.long(destination | (0x80000000 if index == len(bank.records) else 0))
            a.label(f"{prefix}_name")
            a.data(bank.name.encode() + b"\0\0\0")
            a.align4()
    return a.assemble()


def patch_program(stock: bytes, orders) -> bytes:
    if hashlib.sha256(stock).hexdigest() != STOCK_PROGRAM:
        raise ValueError("unexpected 0.BIN image")
    hook = assemble_hook(orders)
    if CAVE + len(hook) > CAVE_LIMIT:
        raise ValueError("hook overflows the verified FF span")
    code = bytearray(stock)
    cave = CAVE - LOAD_BASE
    literal = HOOK_LITERAL - LOAD_BASE
    if code[cave : cave + len(hook)] != b"\xff" * len(hook):
        raise ValueError("the stock hook span contains data")
    if int.from_bytes(code[literal : literal + 4], "big") != STOCK_TAIL:
        raise ValueError("the stock call literal differs")
    code[cave : cave + len(hook)] = hook
    code[literal : literal + 4] = CAVE.to_bytes(4, "big")
    print(
        f"0.BIN {len(hook)} byte hook at {CAVE:#010x}, literal at {HOOK_LITERAL:#010x}"
    )
    return bytes(code)

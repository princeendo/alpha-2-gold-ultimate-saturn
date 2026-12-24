"""Dramatic Battle as a disc mode: menu row, loading and fallback (DRA-006).

``build`` patches a release's 0.BIN and SELECT.Z and makes the new file DRAMA.Z.

The mode is Akuma Mode with another opponent: that mode already is one choice of
fighter, one fight, then "all clear" or "game over". Its flag, G + 0x34, is only
ever tested for zero, so 2 there means Dramatic Battle.

DRAMA.Z holds stages 2 to 4's code (EXP-0090 to EXP-0092) for work RAM and the
code below for the cartridge. It is loaded in a Dramatic fight only. Its hooks
go in after the fight's files have loaded and come out when the fight ends.
"""

import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "EXP-0092"))
import rules  # noqa: E402

contact = rules.contact
drawing, base = contact.drawing, contact.base
P1, P2, THIRD, G = contact.P1, contact.P2, contact.THIRD, contact.G

PROGRAM, SELECT, PAYLOAD = "0.BIN", "SELECT.Z", "DRAMA.Z"
PROGRAM_BASE, SELECT_BASE = 0x06008000, 0x06066000
FLAG, DRAMATIC = 52, 2  # G + FLAG: 1 in Akuma Mode
HUMANS, STAGE, DEMO, FIGHTER = 23, 0x40, 0x84, 0xA2  # G's first three; a slot's
BISON, BISON_STAGE = 0x0A, 0x0A
CARTRIDGE, FOUR_MIB = 0x24FFFFFF, 0x5C  # the cartridge's own number
MAJOR, STEP = 0x0604F364, 0x0604F366  # 1 and 2 in a fight
CLEAR_STEP, CLEAR_KIND = 0x0604F368, 0x0604F412

# After EXP-0086's 768 bytes and before its buffer; zero in every build.
CAVE, CAVE_END = 0x0600B310, 0x0600B768
LOADER = 0x060169FE  # r4 name, r5 destination
LOAD_FIGHTERS, LOAD_STAGE = 0x0600DE04, 0x0600DC98
FORGET, P2_FILES = 0x0600D0D0, 34  # mark a fighter's files as not loaded
NAMES_P2 = 0x060447F8
AREA = base.P2_CODE - base.P1_CODE  # work RAM for one fighter's code
EXTRA = base.CART + AREA  # this module's own cartridge code
SLOTS = {"prepare": EXTRA, "install": EXTRA + 4}
SLOTS |= {"uninstall": EXTRA + 8, "restart": EXTRA + 12}

# Variables, in the gap after EXP-0091's INPUT.
RAW, JOINED = 0x060A00D4, 0x060A00D6  # the partner's pad; pad 2 has been used
PAD1 = 0x0605392C
NO_SCRIPTS = 0x15  # fighters from here on, and 13, have no CPU scripts
CAMMY = 0x1E

TITLES, ACTIONS = 0x0604CD4C, 0x0604CC64  # Mode Select's rows and what they start
TITLE_RECORDS = 0x0604CCEC
ROW = 6
AKUMA_ACTION, AKUMA_START = 0x0602779C, 0x060277C8
PRINT, MOVE, PAINT = 0x0601DD6A, 0x06027EDC, 0x06028020
FADE = 0x0602F9C2  # third step of "all clear"; the ending scene follows


class Code(contact.Code):  # type: ignore[misc, name-defined]
    pools = 0

    def const(self, value: int | str, n: int) -> None:
        self.mov_l_label(self.pool.setdefault(value, f"k{self.pools}-{value}"), n)

    def flush(self) -> None:
        """Put the constants here, since a routine can only reach 1 KiB on."""
        self.align4()
        for value, label in self.pool.items():
            self.label(label)
            self.long(value)
        self.pool = {}
        self.pools += 1


def dramatic(a: Code, other: str) -> None:
    """Go to ``other`` unless this is Dramatic Battle. Uses r0, r1."""
    a.const(G + FLAG, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | DRAMATIC)  # cmp/eq #2,r0
    a.branch("bf", other)


def jump(a: Code, target: int | str) -> None:
    a.const(target, 3)
    a.op(0x432B)  # jmp @r3
    a.nop()


def purge(a: Code) -> None:
    """Empty this CPU's cache, since code has changed. Uses r0, r1."""
    a.const(0xFFFFFE92, 1)
    a.mov_b_load(1, 0)
    a.op(0xCB10)  # or #16,r0
    a.mov_b_store(0, 1)
    for _ in range(4):
        a.nop()


def set_byte(a: Code, address: int, n: int) -> None:
    a.const(address, 1)
    a.mov_b_store(n, 1)


def text(value: str, size: int) -> bytes:
    data = value.encode() + b"\0"
    assert len(data) <= size, value
    return data.ljust(size, b"\0")


def resident() -> tuple[bytes, dict[str, int]]:
    """The code that stays in memory. Labels are the hooks and the tables."""
    a = Code(CAVE)
    # Mode Select.
    a.label("akuma")
    a.const("akuma_names", 4)
    a.push_pr()
    a.call("name")
    a.pop_pr()
    jump(a, AKUMA_ACTION)
    a.label("drama")  # as Akuma Mode's, but for the flag; pad 1 always leads
    a.const("drama_names", 4)
    a.push_pr()
    a.call("name")
    a.mov_imm(0, 4)
    a.mov_imm(1, 5)
    a.mov_imm(DRAMATIC, 6)
    for address in (0x06053922, 0x0605393C, G + 1, G + 47, G + 48, G + 51):
        set_byte(a, address, 4)
    set_byte(a, G + HUMANS, 5)
    set_byte(a, G + FLAG, 6)
    a.const(0x060539D8, 1)
    a.mov_imm(-1, 0)
    a.op(0x2101)  # mov.w r0,@r1
    a.mov(5, 4)
    jump(a, AKUMA_START)
    a.label("name")
    a.const("names", 5)
    a.mov_imm(7, 6)
    a.label("letters")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "letters")
    a.add_imm(4, 5)
    a.rts()
    a.nop()
    a.label("print")  # with 4 MiB, the row reads as any other
    a.const(CARTRIDGE, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | FOUR_MIB)
    a.branch("bf", "printing")
    a.const("open", 1)
    a.const("row", 2)
    for i in range(3):
        a.op(0x5010 | i)  # mov.l @(i*4,r1),r0
        a.op(0x1200 | i)  # mov.l r0,@(i*4,r2)
    a.label("printing")
    jump(a, PRINT)
    a.label("move")  # without 4 MiB, the cursor passes over the row
    a.const(CARTRIDGE, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | FOUR_MIB)
    a.branch("bt", "stock_move")
    a.op(0x8541)  # mov.w @(2,r4),r0: buttons just pressed
    a.mov(0, 2)
    a.mov_b_load(4, 0)
    for old, button in ((ROW - 1, 0x2000), (ROW + 1, 0x1000)):
        a.const(button, 1)
        a.op(0x8800 | old)
        a.branch("bf", f"not{old}")
        a.tst(1, 2)
        a.branch("bf", "over")
        a.label(f"not{old}")
    a.label("stock_move")
    jump(a, MOVE)
    a.label("over")  # start from the row itself, then clear the old one
    a.push_pr()
    a.push(4, 0)
    a.mov_imm(ROW, 1)
    a.mov_b_store(1, 4)
    a.call(MOVE)
    a.pull(4, 5)
    a.pop_pr()
    a.mov_b_load(5, 5)
    a.mov_imm(0, 6)
    jump(a, PAINT)
    # Loading a fight.
    a.label("opponent")  # instead of the talk before an Akuma Mode or last fight
    dramatic(a, "stock_opponent")
    a.mov_imm(BISON, 2)
    set_byte(a, P2 + FIGHTER, 2)
    a.mov_imm(BISON_STAGE, 2)
    a.const(G + STAGE, 1)
    a.op(0x2121)  # mov.w r2,@r1
    a.mov_imm(0, 2)
    set_byte(a, G + DEMO, 2)
    a.rts()
    a.nop()
    a.label("stock_opponent")  # EXP-0066's guard needs the caller's r3
    a.const(0x0600BCBC, 0)
    a.op(0x402B)  # jmp @r0
    a.nop()
    a.label("fighters")
    dramatic(a, "stock_fighters")
    a.push_pr()
    a.const("file", 4)
    a.const(base.P2_CODE, 5)
    a.call(LOADER)
    purge(a)
    a.call(base.P2_CODE)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("stock_fighters")
    jump(a, LOAD_FIGHTERS)
    a.label("stage")
    dramatic(a, "stock_stage")
    a.push_pr()
    a.push(4)
    a.call(SLOTS["install"])
    a.pull(4)
    a.pop_pr()
    a.label("stock_stage")
    jump(a, LOAD_STAGE)
    # After "all clear": fade out, then end the game, without Akuma's scene.
    a.label("clear")
    a.push_pr()
    a.call(FADE)
    a.pop_pr()
    dramatic(a, "ending")
    a.const(CLEAR_KIND, 1)
    a.mov_b_load(1, 0)
    a.op(0x8801)  # cmp/eq #1,r0
    a.op(0x0029)  # movt r0
    a.add_imm(5, 0)  # the last step: 6 of one kind, 5 of the others
    a.const(CLEAR_STEP, 1)
    a.op(0x2101)  # mov.w r0,@r1
    a.label("ending")
    a.rts()
    a.nop()

    a.align4()
    a.label("row")
    a.data(struct.pack(">4H", 4, 19, 11, 1))
    a.long("refusal")
    a.label("open")
    a.data(struct.pack(">4H", 7, 19, 10, 1))
    a.long("title")
    a.label("rows")
    for i in (0, 1, 2, 3, 4, 5):
        a.long(TITLE_RECORDS + 12 * i)
    a.long("row")
    a.long(TITLE_RECORDS + 12 * 6)
    a.long(TITLE_RECORDS + 12 * 7)
    a.long(TITLE_RECORDS)  # the loop draws two at a time
    a.label("starts")
    a.data(struct.pack(">4I", 0x0602756A, 0x06027630, 0x06027682, 0x060276D2))
    a.long("akuma")
    a.long("drama")
    a.data(struct.pack(">2I", 0x06027724, 0x06027734))
    a.label("refusal")
    a.data(text("DRAMATIC NEEDS 4MB@", 20))  # @ ends or pads, as in the stock rows
    a.label("title")
    a.data(text("DRAMATIC BATTLE@", 20))
    a.label("file")
    a.data(text(PAYLOAD, 8))
    a.label("akuma_names")
    a.data(text("  AKUMA MODE ", 16) + text("AKUMA MODE", 12))
    a.label("drama_names")
    a.data(text("DRAMATIC MODE", 16) + text(" DRAMATIC ", 12))
    a.label("names")
    a.label("select_name")
    a.data(text("  AKUMA MODE ", 16))
    a.label("fight_name")
    a.data(text("AKUMA MODE", 12))
    code = a.finish()
    assert CAVE + len(code) <= CAVE_END, hex(CAVE + len(code))
    return code, a.labels


def patch_program(program: bytes, code: bytes, at: dict[str, int]) -> bytes:
    data = bytearray(program)

    def put(address: int, old: bytes, new: bytes) -> None:
        start = address - PROGRAM_BASE
        if len(old) != len(new) or data[start : start + len(old)] != old:
            raise ValueError(f"unexpected bytes at {address:#010x}")
        data[start : start + len(new)] = new

    put(CAVE, bytes(len(code)), code)
    for address, old, new in (
        (0x060275F8, ACTIONS, "starts"),
        (0x06027EB4, TITLES, "rows"),
        (0x06028060, TITLES, "rows"),
        (0x06027EB8, PRINT, "print"),
        (0x0604CD8C, MOVE, "move"),
        (0x0602EED8, 0x060430DC, "fight_name"),
        (0x0601EABC, 0x0600BCBC, "opponent"),
        (0x0601EAD0, LOAD_FIGHTERS, "fighters"),
        (0x0601EAD8, LOAD_STAGE, "stage"),
        (0x0604EB90, FADE, "clear"),
        (0x0604EBA8, FADE, "clear"),
        (0x0604EBC4, FADE, "clear"),
        (0x0604EBDC, FADE, "clear"),
    ):
        put(address, struct.pack(">I", old), struct.pack(">I", at[new]))
    put(0x06027E0A, b"\x7c\x1c", b"\x7c\x20")  # add #28,r12: two more rows drawn
    put(0x06027F2E, b"\xe5\x07", b"\xe5\x08")  # mov #7,r5: the last row
    # Eight rows need the screen from line 1 to 26: stock lines, then new ones.
    lines = ((2, 1), (6, 4), (9, 7), (12, 10), (15, 13), (18, 16), (21, 22), (24, 25))
    for i, (old, new) in enumerate(lines):
        address = TITLE_RECORDS + 12 * i + 2
        put(address, struct.pack(">H", old), struct.pack(">H", new))
    return bytes(data)


def patch_select(data: bytes, name: int) -> bytes:
    out = bytearray(data)
    for address, old, new in (
        (0x060663BC, struct.pack(">I", 0x0606C2F4), struct.pack(">I", name)),
        # Akuma Mode's roster leaves out Cammy; only flag 1 may choose it now:
        # tst r7,r7 / bf becomes shlr r7 / bt.
        (0x06068FDA, bytes.fromhex("27788B06"), bytes.fromhex("47018906")),
        # Akuma Mode goes one step on, to a picture of him. Go on by the flag's
        # value instead, so Dramatic Battle goes straight to the closing wipe.
        (0x06066A6C, bytes.fromhex("60302008"), bytes.fromhex("63302338")),
        (0x06066A74, bytes.fromhex("85427001"), bytes.fromhex("8542303C")),
        # The wipe counts 0604F374 down from there, so the step number goes in
        # it too; the six clears after it move along by one instruction.
        (0x06066A7A, bytes.fromhex("60538143"), bytes.fromhex("81486053")),
        (0x06066A7E, bytes.fromhex("81448145"), bytes.fromhex("81438144")),
        (0x06066A82, bytes.fromhex("8149814A"), bytes.fromhex("81458149")),
        (0x06066A86, bytes.fromhex("A016814B"), bytes.fromhex("A016814A")),
        (0x06066AB6, bytes.fromhex("000B0009"), bytes.fromhex("000B814B")),
    ):
        at = address - SELECT_BASE
        if out[at : at + 4] != old:
            raise ValueError(f"unexpected bytes at {address:#010x}")
        out[at : at + 4] = new
    return bytes(out)


def small(update: int) -> tuple[bytes, dict[str, int]]:
    """Work RAM code in place of EXP-0089's timing hooks."""
    a = Code(base.STUB)
    a.label("leave")  # each main loop: take the hooks out once the fight is over
    a.const(MAJOR, 1)
    a.mov_l_load(1, 0)
    a.const(1 << 16 | 2, 2)
    a.cmp_eq(2, 0)
    a.branch("bf", "over")
    jump(a, drawing.FINISH)
    a.label("over")
    a.push_pr()
    a.push(4, 5, 6, 7)
    a.call(SLOTS["uninstall"])
    a.pull(7, 6, 5, 4)
    a.pop_pr()
    jump(a, base.AFTER_A[1])
    a.label("active")  # no third fighter until P1's first round setup
    a.const(THIRD, 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "third")
    jump(a, base.UPDATE)
    a.label("third")
    jump(a, base.STUB + 0x200)
    # Who plays the partner: pad 2 once used, before that the CPU, or for a
    # fighter without CPU scripts pad 1.
    a.label("who")
    a.const(contact.PAD2, 1)
    a.op(0x6211)  # mov.w @r1,r2
    a.const(JOINED, 4)
    a.mov_b_load(4, 0)
    a.tst(2, 2)
    a.branch("bt", "idle")
    a.mov_imm(1, 0)
    a.mov_b_store(0, 4)
    a.label("idle")
    a.mov_imm(0, 5)
    a.tst(0, 0)
    a.branch("bf", "known")
    a.const(THIRD + FIGHTER, 1)
    a.mov_b_load(1, 0)
    a.op(0x8813)  # cmp/eq #0x13,r0
    a.branch("bt", "copy")
    a.mov_imm(NO_SCRIPTS, 1)
    a.op(0x3013)  # cmp/ge r1,r0
    a.branch("bt", "copy")
    a.branch("bra", "known")
    a.mov_imm(1, 5)
    a.label("copy")
    a.const(PAD1, 1)
    a.op(0x6211)
    a.label("known")
    a.const(RAW, 1)
    a.op(0x2121)  # mov.w r2,@r1
    set_byte(a, THIRD + rules.CPU, 5)
    jump(a, update)
    code = a.finish()
    assert len(code) <= 0x200, len(code)
    return code, a.labels


def area() -> tuple[bytes, dict[int, int]]:
    """Work RAM from base.FREE[0] on, and the hooks into it by address."""
    ram = bytearray(base.FREE[1] - base.FREE[0])

    def put(at: int, blob: bytes, end: int) -> None:
        start = at - base.FREE[0]
        assert at + len(blob) <= end and not any(ram[start : start + len(blob)])
        ram[start : start + len(blob)] = blob

    put(contact.DUMMY, b"\1", contact.DUMMY + 1)
    put(drawing.CACHE, drawing.cache(), drawing.JOBS)
    put(drawing.STUB, drawing.draw_late(), drawing.FINISH)
    put(drawing.FINISH, drawing.finish(base.AFTER_A[1], late=True), drawing.PENDING)
    hits = contact.even(contact.hits(struck=True))
    put(contact.HITS, hits, contact.HITS_END)
    push = contact.HITS + len(hits)
    put(push, contact.pushing(push), contact.HITS_END)

    raw, contact.PAD2 = contact.PAD2, RAW
    try:
        labels: dict[str, int] = small(0)[1]
        code, entry = contact.frame(True, labels["active"], AREA, SLOTS["restart"])
    finally:
        contact.PAD2 = raw
    put(contact.FRAME, code, contact.LEND)
    put(contact.LEND, contact.lending(), contact.END)
    code, rule = rules.rules(1, entry["update"], contact.HITS)
    put(rules.RULES, code, base.STUB)
    code, labels = small(rule["update"])
    put(base.STUB, code, base.STUB + 0x200)
    stub = base.stubs(True)[0][0x200:]
    for old, new in ((P1, contact.INPUT - 0x126), (base.ONE, entry["one"])):
        assert stub.count(base.pack([old])) == 1
        stub = stub.replace(base.pack([old]), base.pack([new]))
    put(base.STUB + 0x200, stub, contact.FRAME)

    hooks = {
        base.AFTER_A[0]: labels["leave"],
        base.UPDATE_LITERAL: labels["who"],
        contact.HITS_LITERAL: rule["hits"],
        contact.PUSH_LITERAL: push,
        rules.METER_LITERAL: rule["meter"],
        contact.LEND_LITERAL: contact.LEND,
        drawing.HOOK: drawing.STUB,
    }
    hooks |= {at: entry["special"] for at in contact.SPECIALS}
    hooks |= {at: rule[f"camera{i}"] for i, (at, _, _) in enumerate(rules.CAMERA)}
    return bytes(ram), hooks


STOCK = {
    base.AFTER_A[0]: base.AFTER_A[1],
    base.UPDATE_LITERAL: base.UPDATE,
    contact.HITS_LITERAL: contact.ALL_HITS,
    contact.PUSH_LITERAL: contact.PUSH,
    rules.METER_LITERAL: rules.METER_NEXT,
    contact.LEND_LITERAL: contact.LEND_LONG,
    drawing.HOOK: drawing.NEXT,
    **{at: contact.SPECIAL for at in contact.SPECIALS},
    **{at: stock for at, stock, _ in rules.CAMERA},
}


def longs(a: Code, count: int) -> None:
    """Copy ``count`` longs from r4 to r5. Uses r0, r6."""
    label = f"copy{a.pc:x}"
    a.const(count, 6)
    a.label(label)
    a.mov_l_load(4, 0, post=True)
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", label)
    a.add_imm(4, 5)


def extra(hooks: dict[int, tuple[int, int]], colours: bytes) -> bytes:
    """The cartridge code. ``hooks`` maps an address to its stock and new long."""
    a = Code(EXTRA)
    for name in SLOTS:
        a.branch("bra", name)
        a.nop()

    # In place of the fighters' loading: also put a copy of P1's code here. A
    # fighter's file for side 2 differs from the one for side 1 in its own
    # addresses only, by AREA, which shows what to move.
    a.label("prepare")
    a.push_pr()
    a.push(8)
    a.const(P1 + FIGHTER, 1)
    a.mov_b_load(1, 0)
    a.extu_b(0, 8)
    a.mov(8, 0)
    a.op(0x8813)  # cmp/eq #0x13,r0: it shares fighter 11's files, as at 0x0600DE22
    a.branch("bf", "itself")
    a.mov_imm(0x11, 8)
    a.label("itself")
    a.mov(8, 0)
    a.op(0x4008)  # shll2 r0
    a.const(NAMES_P2, 4)
    a.op(0x044E)  # mov.l @(r0,r4),r4
    a.const(base.P2_CODE, 5)
    a.call(LOADER)
    a.const(base.P2_CODE, 4)
    a.const(base.CART, 5)
    longs(a, AREA // 4)
    a.const(FORGET, 3)
    a.jsr(3)
    a.mov(8, 4)
    a.const(P2 + FIGHTER, 1)
    a.mov_b_load(1, 4)
    a.extu_b(4, 4)
    a.const(FORGET, 3)
    a.jsr(3)
    a.add_imm(P2_FILES, 4)
    a.call(LOAD_FIGHTERS)
    a.const(base.P1_CODE, 4)
    a.const(base.CART, 5)
    a.const(AREA // 4, 6)
    a.const(AREA, 7)
    a.const(base.CART - base.P1_CODE, 8)
    a.label("move")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_load(5, 1)
    a.mov(1, 2)
    a.op(0x3208)  # sub r0,r2
    a.cmp_eq(7, 2)
    a.branch("bf", "same")
    a.add(8, 0)
    a.mov_l_store(0, 5)
    a.label("same")
    a.dt(6)
    a.branch("bf/s", "move")
    a.add_imm(4, 5)
    a.pull(8)
    a.pop_pr()
    a.rts()
    a.nop()

    for name, field in (("install", 8), ("uninstall", 4)):
        a.label(name)
        a.const("hooks", 4)
        a.const(len(hooks), 6)
        a.label(name + "_more")
        a.mov_l_load(4, 5)
        a.op(0x5040 | field // 4)  # mov.l @(field,r4),r0
        a.mov_l_store(0, 5)
        a.dt(6)
        a.branch("bf/s", name + "_more")
        a.add_imm(12, 4)
        purge(a)
        a.rts()
        a.nop()
    a.flush()

    # Each round, once P1 is set up. The caller has THIRD in r9.
    a.label("restart")
    a.push_pr()
    a.const(base.TABLE, 4)
    a.const(base.OWN, 5)
    longs(a, base.TABLE_LONGS)
    a.const(base.TABLE, 4)
    a.const(base.OTHER, 5)
    a.const(base.TABLE_LONGS, 6)
    a.call("mine")
    contact.restart(a, AREA)
    a.call("paint")
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("mine")  # copy r6 longs from r4 to r5, P1's code becoming the third's
    a.const(base.P1_CODE, 7)
    a.label("mine_more")
    a.mov_l_load(4, 0, post=True)
    a.mov(0, 1)
    a.op(0x3178)  # sub r7,r1
    a.const(AREA, 2)
    a.cmp_hs(2, 1)
    a.branch("bt", "mine_plain")
    a.const(base.CART - base.P1_CODE, 2)
    a.add(2, 0)
    a.label("mine_plain")
    a.mov_l_store(0, 5)
    a.dt(6)
    a.branch("bf/s", "mine_more")
    a.add_imm(4, 5)
    a.rts()
    a.nop()

    # The partner's colours: the fighter's other set, or for Cammy pink.
    a.label("paint")
    a.push_pr()
    a.const(P1 + FIGHTER, 1)
    a.mov_b_load(1, 0)
    a.extu_b(0, 0)
    a.op(0x8800 | CAMMY)
    a.branch("bt", "cammy")
    a.op(0x4008)  # shll2 r0, three times: 64 bytes a fighter
    a.op(0x4008)
    a.op(0x4008)
    a.const("colours", 4)
    a.add(0, 4)
    a.push(4)
    a.add_imm(4, 4)  # not the first colour, which is never seen
    a.const(contact.P1_ROW + 4, 5)
    a.mov_imm(7, 6)
    a.label("compare")
    a.mov_l_load(4, 0, post=True)
    a.mov_l_load(5, 1, post=True)
    a.cmp_eq(0, 1)
    a.branch("bf", "differs")
    a.dt(6)
    a.branch("bf", "compare")
    a.label("differs")
    a.pull(4)
    a.branch("bf", "chosen")
    a.add_imm(32, 4)
    a.label("chosen")
    a.const(contact.ROW, 5)
    longs(a, 8)
    a.branch("bra", "painted")
    a.nop()
    a.label("cammy")
    a.const(contact.P1_ROW, 4)
    a.const(contact.ROW, 5)
    longs(a, 8)
    a.const("pink", 4)
    a.const(contact.P1_ROW + 16, 5)
    a.mov_l_load(4, 0)
    a.mov_l_load(5, 1)
    a.cmp_eq(0, 1)
    a.branch("bf", "pink_free")
    a.const("green", 4)
    a.label("pink_free")
    a.const(contact.ROW + 16, 5)
    longs(a, 3)
    a.label("painted")
    a.const(contact.ROW, 4)
    a.const(contact.PLAIN, 5)
    longs(a, 8)
    a.const(0x06053C06, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)  # colours have changed
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()

    a.label("hooks")
    for address, (stock, new) in hooks.items():
        a.data(base.pack([address, stock, new]))
    a.label("pink")
    a.data(drawing.PINK)
    a.label("green")
    a.data(colours[CAMMY * 64 + 16 : CAMMY * 64 + 28])
    a.label("colours")
    a.data(colours)
    return a.finish()


def both_colours(program: bytes, table: bytes) -> bytes:
    """Each fighter's two colour sets, 32 bytes each, from PLAYER.COL."""
    at = 0x0604EFEC - PROGRAM_BASE
    offsets = struct.unpack_from(f">{CAMMY + 1}H", program, at)
    return b"".join(
        table[start + n : start + n + 32] for start in offsets for n in (0, 0xA0)
    )


def payload(program: bytes, player: bytes, table: bytes) -> bytes:
    ram, new = area()
    assert set(new) == set(STOCK)
    hooks = {at: (STOCK[at], new[at]) for at in new}
    # EXP-0091's call after the tile caches fill is code, two longs here.
    start = contact.FILLED - PROGRAM_BASE
    old = program[start : start + 8]
    if old[:6] != bytes.fromhex("B17D0009D70F"):
        raise ValueError("unexpected tile cache code")
    changed = contact.FILLED_CODE + old[6:]
    for i in (0, 4):
        pair = (old[i : i + 4], changed[i : i + 4])
        hooks[contact.FILLED + i] = tuple(int.from_bytes(v) for v in pair)
    for at, (stock, _) in hooks.items():
        source, origin = (
            (program, PROGRAM_BASE) if at < 0x06060000 else (player, 0x06075C00)
        )
        if source[at - origin : at - origin + 4] != base.pack([stock]):
            raise ValueError(f"unexpected bytes at {at:#010x}")

    cart = extra(hooks, both_colours(program, table))
    a = Code(base.P2_CODE)
    for label, target, blob in (("ram", base.FREE[0], ram), ("cart", EXTRA, cart)):
        a.const(label, 4)
        a.const(target, 5)
        longs(a, -(-len(blob) // 4))
    a.push_pr()
    purge(a)
    a.pop_pr()
    jump(a, SLOTS["prepare"])
    a.flush()
    a.label("ram")
    a.data(contact.even(ram))
    a.label("cart")
    a.data(contact.even(cart))
    code = a.finish()
    assert len(code) <= AREA
    return code


def build(files: dict[str, bytes]) -> dict[str, bytes]:
    code, labels = resident()
    return {
        PROGRAM: patch_program(files[PROGRAM], code, labels),
        SELECT: patch_select(files[SELECT], labels["select_name"]),
        PAYLOAD: payload(files[PROGRAM], files["PLAYER.Z"], files["PLAYER.COL"]),
    }

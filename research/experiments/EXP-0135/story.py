"""Linn's Arcade course, her talks with Charlie and Bison, and her ending (LIN-009).

All of it is looked up by the fighter's ID, and hers is Chun-Li's. So the parts here
run as the game gets to each of them, and put her entries, or Chun-Li's own, into the
game's tables for ID ``04``:

- ``course`` as the opponents are chosen: her rows, with Charlie replaced by Gen so
  Charlie only appears as the inserted rival.
- ``rival`` as a fight's rival is decided: sets the rival entry to Charlie for Linn
  and leaves the stock rival check (five super finishes, no lost round, no continue)
  unmodified.
- ``talk`` as the pictures of a talk load: her dialogue portrait cropped from roster D,
  and Charlie's as a rival, from the cartridge. The pack is made from Charlie's, which
  has Bison's and Shin Akuma's.
- ``scene`` as a talk's text is looked up.
- ``message`` as an ending shows one: three lines start a row higher than two.
- ``ending`` as the pictures of the ending load: Cammy's load, as they share a routine
  with four pictures (EXP-0083), and then hers go over them.
"""

from __future__ import annotations

import json
import struct
from importlib import import_module
from pathlib import Path
from typing import Any

install = import_module("research.experiments.EXP-0129.install")
c = import_module("research.experiments.EXP-0042.constants")
dd = import_module("research.experiments.EXP-0042.demo_data")
dp = import_module("research.experiments.EXP-0042.demo_pack")
credits = import_module("research.experiments.EXP-0054.ending")
four = import_module("research.experiments.EXP-0083.four")
tune = import_module("research.experiments.EXP-0147.ending_tune")

ART = Path(__file__).resolve().parents[3] / "assets/linn_ending"
BASE = 0x06008000
CHUN_LI, CHARLIE, BISON, CAMMY, RYU, KEN, GEN = 4, 3, 0xA, 0x1E, 0, 1, 0x11
DIALOGUE_CROP = (5, 1)  # 5x6 cells in roster/D.txt's 12x10 grid (cols 5..9, rows 1..6)
G, P1, P2 = 0x0604F384, 0x0604F584, 0x0604F984
PLAYING = 0x1B
HUMAN = 0x78
COSTUME = 0xCC
# Literals of calls that are sent here
COURSE_CALL, RIVAL_CALL, TALK_CALL = 0x060204B4, 0x0601EABC, 0x0601EADC
FIRST_COURSE_CALL = 0x06014B44
SELECT_COURSE_CALL = 0x060669F0
FIRST_COURSE_TARGET = 0x060231C6
SCENE_CALL, ENDING_CALL = c.SCENE_LITERAL, credits.LOADER_LITERAL
CALLS = {
    "course": COURSE_CALL,
    "first course": FIRST_COURSE_CALL,
    "rival": RIVAL_CALL,
    "talk": TALK_CALL,
    "scene": SCENE_CALL,
    "ending": ENDING_CALL,
    "message": 0x06030274,
    "waiting": 0x060226F8,
}
# The figure at the continue screen and name entry (EXP-0068): where its dim colours go,
# and how much of red, green and blue is left in them. By eye, from Chun-Li's.
WAITING, DIM = 0x060548EC, (0.6, 0.5, 0.65)
ROWS = c.COURSES + 0x80 * CHUN_LI
RIVAL_ENTRY = dp.RIVAL_TABLE + CHUN_LI
# Where a talk's cells, colours and layouts load
CELLS, COLOURS, BLOCK = 0x0606D000, 0x06073100, c.LAYOUT_BASE
# An ending's text: a wipe of (first cell, columns, rows), and the row above the box's
# first, where a message of three lines starts. No stock message has three.
WIPE, ROW_ABOVE, COLUMNS, TOP = 0x0601B16A, 0x060FE600, 44, 20
# The game's copy of colour memory, the copy fades make of it, and "send it"
SHADOW, SHADOW_GAP, UPLOAD = 0x06053C0C, 0x1000, 0x06053C07
SUBSTEP = 0x0604F36C  # of the ending. The second picture is shown in the fourth.
# In Charlie's pack: his rival's cells and layout, which Charlie's as Bison's rival fit
RIVAL_CELL, RIVAL_CELLS = 60, 30


def u32(data: bytes, address: int) -> int:
    return int.from_bytes(data[address - BASE : address - BASE + 4], "big")


def pad(data: bytes) -> bytes:
    return data + bytes(-len(data) % 4)


def script(part: str, other: str) -> tuple[tuple[int, tuple[str, ...]], ...]:
    story = json.loads((ART / "story.json").read_text())
    speakers = {"Linn": 0, other: 1}
    return tuple((speakers[t["speaker"]], tuple(t["lines"])) for t in story[part])


# --- the talks


def layouts(program: bytes, pack: bytes, fighter: int) -> tuple[list[Any], Any]:
    """(the four portraits' layouts, the box) in a fighter's own pack"""
    memory = pack[0x7000:]
    at = u32(program, c.LAYOUTS + 4 * fighter)
    offsets = struct.unpack_from(">4h", program, c.FRAMES + 8 * fighter - BASE)
    box = struct.unpack_from(">h", program, c.OFFSETS + 2 * fighter - BASE)[0]
    records = [dd.decode_layout(memory, BLOCK, at + offset) for offset in offsets]
    return records, dd.decode_block(memory, BLOCK, at + box)


def portrait() -> tuple[bytes, list[tuple[int, int, int, bytes]]]:
    """Dialogue portrait cropped from roster D: (three rows of colours, 5 by 6 cells)"""
    lines = (ART / "roster/D.txt").read_text().splitlines()
    rows = b"".join(
        struct.pack(">16H", 0, *(int(w, 16) for w in line.split()))
        for line in lines[:3]
    )
    grid = [line.split() for line in lines[3:123]]
    cx, cy = DIALOGUE_CROP
    cells = []
    for y in range(6):
        for x in range(5):
            bank, pixels = grid[12 * (cy + y) + (cx + x)]
            cells.append((x * 16, y * 16, int(bank), bytes.fromhex(pixels)))
    return rows, cells


def talk(files: dict[str, bytes], colours: Any) -> tuple[bytes, bytes, bytes, Any]:
    """(cells, colours, layouts and text, their addresses). ``colours`` turns three
    rows into those of the six costumes."""
    program = files["0.BIN"]
    charlie, bison = files["BDMUS03.PAK"], files["BDMUS0A.PAK"]
    (_, final, stock_rival, shin), box = layouts(program, charlie, CHARLIE)
    rival = layouts(program, bison, BISON)[0][2]
    first = rival.runs[0][0]
    if (rival.count, stock_rival.count) != (RIVAL_CELLS, RIVAL_CELLS) or (
        stock_rival.runs[0][0] != RIVAL_CELL
    ):
        raise ValueError("unexpected portraits of rivals")
    rows, own = portrait()
    cells = bytearray(charlie[0x2000:0x6000])
    cells[128 : 128 * 31] = b"".join(data for *_, data in own)
    cells[128 * RIVAL_CELL : 128 * (RIVAL_CELL + RIVAL_CELLS)] = bison[
        0x2000 + 128 * first : 0x2000 + 128 * (first + RIVAL_CELLS)
    ]
    moved = tuple((n - first + RIVAL_CELL, bank, more) for n, bank, more in rival.runs)
    block = dp.HUMAN_BLOCK
    palettes = (
        colours(rows)
        + charlie[0x6000 + block : 0x6000 + 2 * block]
        + bison[0x6000 + 2 * block : 0x6000 + 3 * block]
        + charlie[0x6000 + 3 * block : 0x6000 + 4 * block]
    )
    text, where = dp.layout_block(
        BLOCK,
        dp.own_layout(own),
        final,
        dd.Layout(rival.count, moved, rival.first, rival.rows),
        shin,
        box,
        script("final", "Bison"),
        script("rival", "Charlie"),
    )
    return bytes(cells), palettes, pad(text), where


def tables(program: bytes, text: bytes, where: Any) -> list[tuple[int, int, int]]:
    """Halfwords for ID 04: (address, Chun-Li's, hers)"""
    frames = where.frames - BLOCK
    hers = [
        (c.LAYOUTS + 4 * CHUN_LI, struct.pack(">I", where.layout)),
        (c.OFFSETS + 2 * CHUN_LI, struct.pack(">h", where.box_offset)),
        (c.FRAMES + 8 * CHUN_LI, text[frames : frames + 8]),
    ]
    out = []
    for address, data in hers:
        for i in range(0, len(data), 2):
            at = address + i - BASE
            stock, new = program[at : at + 2], data[i : i + 2]
            out.append(
                (address + i, int.from_bytes(stock, "big"), int.from_bytes(new, "big"))
            )
    return out


def rows(program: bytes) -> tuple[bytes, bytes]:
    """(Chun-Li's course rows, hers): Chun-Li's rows with Gen in place of Charlie, so
    Charlie appears only as the inserted rival under stock rules."""
    stock = program[ROWS - BASE : ROWS - BASE + 0x80]
    out = b""
    for i in range(0, len(stock), 8):
        row = stock[i : i + 8]
        if row[6:] != bytes([RYU, BISON]) or GEN in row:
            raise ValueError("unexpected course of Chun-Li's")
        out += row.replace(bytes([CHARLIE]), bytes([GEN]))
    return stock, out


# --- the ending


def pictures() -> list[Any]:
    names = json.loads((ART / "story.json").read_text())["ending"]
    order = list(dict.fromkeys(m["panel"] for m in names))
    return [four.read(ART / f"four/{name}.txt") for name in order]


def flash(colours: bytes) -> tuple[int, bytes, list[int]]:
    """(the first frame of its cue, the picture's colours for each frame of its two
    flashes and for the one after, where in colour memory each row goes)"""
    story = json.loads((ART / "story.json").read_text())
    cue = next(m for m in story["ending"] if m["id"] == story["flash"]["cue"])
    names = list(dict.fromkeys(m["panel"] for m in story["ending"]))
    scene = names.index(cue["panel"])
    if (scene, cue["id"]) != (1, "E03"):
        raise ValueError("the flash is not in the second picture's first message")
    count = len(credits.FREE_BANKS) // 4
    banks = credits.FREE_BANKS[scene * count :][: len(pictures()[scene][0])]
    base = b"".join(colours[32 * bank : 32 * bank + 32] for bank in banks)
    words = struct.unpack(f">{len(base) // 2}H", base)
    peaks = story["flash"]["peaks"]
    reach = [max(peak["rgb"]) // peak["falloff"] for peak in peaks]
    first = min(p["frame"] - r for p, r in zip(peaks, reach, strict=True))
    last = max(p["frame"] + r for p, r in zip(peaks, reach, strict=True)) + 1
    out = b""
    for frame in range(first, last + 1):
        more = [
            sum(
                max(0, p["rgb"][i] - p["falloff"] * abs(frame - p["frame"]))
                for p in peaks
            )
            for i in range(3)
        ]
        for word in words:
            parts = [
                min(31, (word >> 5 * i & 31) + round(more[i] * 31 / 255))
                for i in range(3)
            ]
            lit = word & 0x8000 | parts[2] << 10 | parts[1] << 5 | parts[0]
            out += struct.pack(">H", lit if word & 0x7FFF else word)
    return first, out, [SHADOW + 32 * bank for bank in banks]


def ending_text(address: int, change: int = 0) -> tuple[bytes, int, int]:
    """(lines, records and times to go to ``address``, where the list of messages is,
    where the list of times is). ``change`` frames less for the last message of each
    picture but the last: what the game takes for the next picture."""
    messages = json.loads((ART / "story.json").read_text())["ending"]
    out = bytearray()

    def add(data: bytes) -> int:
        at = address + len(out)
        out.extend(pad(data))
        return at

    records, scenes = [], {}
    for message in messages:
        lines = [add(credits.line_bytes(line)) for line in message["lines"]]
        lines += [credits.BLANK_LINE] * (3 - len(lines))
        head = struct.pack(">B3xI", len(message["lines"]), 0)
        records.append(add(head + struct.pack(">3I", *lines)))
        scenes.setdefault(message["panel"], []).append(message["frames"])
    times = []
    for n, waits in enumerate(scenes.values(), 1):
        last = n == len(scenes)
        if last:
            waits[-1] -= credits.HOLD  # which the routine adds
        else:
            waits[-1] -= change
        end = 0x8000 if last else 0xFFFF
        times.append(add(struct.pack(f">{len(waits) + 1}H", *waits, end)))
    return (
        out,
        add(struct.pack(f">{len(records)}I", *records)),
        add(struct.pack(f">{len(times)}I", *times)),
    )


def ending_routine(ending: bytes, address: int, change: int) -> tuple[bytes, int]:
    """(her text and her copy of the routine to go to ``address``, the routine)"""
    text, messages, times = ending_text(address, change)
    routine = address + len(text)
    size = credits.ROUTINE_END - credits.ROUTINE
    if (routine - credits.ROUTINE) % 4:
        raise ValueError("the routine reads longs from where it is")
    steps = routine + size
    substeps = steps + 4 * credits.STEP_COUNT
    stock = ending[credits.ROUTINE - credits.ENDING_BASE :][:size]
    four.check_routine(stock)
    changed = {
        credits.MESSAGE_LIST: messages,
        credits.TIMING_LIST: times,
        credits.STEPS: steps,
        credits.SUBSTEPS: substeps,
        credits.SCENE3_SCROLL: credits.CAMMY_SCENE3_SCROLL,
    }
    code = four.transition(credits.routine_copy(ending, changed))
    delta = routine - credits.ROUTINE
    parts = credits.step_table(ending, credits.SUBSTEPS, credits.SUBSTEP_COUNT, delta)
    return (
        bytes(text)
        + code
        + credits.step_table(ending, credits.STEPS, credits.STEP_COUNT, delta)
        + b"".join(parts[4 * i : 4 * i + 4] for i in four.SUBSTEPS),
        routine,
    )


# --- code


def copy(a: Any, name: str, source: str | int, target: int, size: int) -> None:
    a.const(source, 1)
    a.const(target, 2)
    a.const(size // 4, 3)
    a.label(name)
    a.mov_l_load(1, 0, post=True)
    a.mov_l_store(0, 2)
    a.dt(3)
    a.branch("bf/s", name)
    a.add_imm(4, 2)


def choose(a: Any, name: str, hers: Any, slot: int, stock: str, her: str) -> None:
    """r1 is ``her`` if ``slot`` has her, or ``stock``. Uses r0."""
    a.const(stock, 1)
    hers(a, slot, f"{name} chosen")
    a.const(her, 1)
    a.label(f"{name} chosen")


def human(a: Any, name: str) -> None:
    """r3 the slot of who plays, from the game's state in r4. Uses r0."""
    a.get("b", PLAYING, 4, 0)
    a.op(0xC801)  # tst #1,r0
    a.const(P1, 3)
    a.branch("bf", name)
    a.const(P2, 3)
    a.label(name)


def stock(a: Any, name: str) -> None:
    """Call what ``name`` replaced. Uses r3."""
    a.const(f"{name} was", 3)
    a.mov_l_load(3, 3)
    a.jsr(3)
    a.nop()


def was(a: Any, name: str) -> None:
    a.flush()
    a.label(f"{name} was")
    a.long(0)


def choose_course(a: Any, hers: Any) -> None:
    """r5 who plays"""
    a.label("course")
    choose(a, "course", hers, 5, "stock rows", "her rows")
    a.const(ROWS, 2)
    a.const(0x80, 3)
    a.label("rows")
    a.mov_b_load(1, 0)
    a.mov_b_store(0, 2)
    a.add_imm(1, 1)
    a.dt(3)
    a.branch("bf/s", "rows")
    a.add_imm(1, 2)
    install.go_on(a, "course")


def choose_first_course(a: Any, hers: Any) -> None:
    """r4 the game's state (0x060231C6, called before fight 1)."""
    a.label("first course")
    human(a, "first course human")
    choose(a, "first course", hers, 3, "stock rows", "her rows")
    a.const(ROWS, 2)
    a.const(0x80, 3)
    a.label("first rows")
    a.mov_b_load(1, 0)
    a.mov_b_store(0, 2)
    a.add_imm(1, 1)
    a.dt(3)
    a.branch("bf/s", "first rows")
    a.add_imm(1, 2)
    install.go_on(a, "first course")


def decide_rival(a: Any, hers: Any) -> None:
    """r3 a routine the game passes, r4 the game's state. Sets Chun-Li's rival entry to
    Charlie for Linn (or Gen for stock Chun-Li) and runs the stock rival check."""
    a.label("rival")
    a.mov(3, 7)
    a.const(RIVAL_ENTRY, 2)
    a.mov_imm(GEN, 0)  # Chun-Li's stock rival
    a.mov_b_store(0, 2)
    human(a, "rival's human")
    hers(a, 3, "no change")
    a.mov_imm(CHARLIE, 0)
    a.mov_b_store(0, 2)
    a.label("no change")
    a.const("rival was", 2)
    a.mov_l_load(2, 2)
    a.mov(7, 3)
    a.op(0x422B)  # jmp @r2
    a.nop()
    was(a, "rival")


def load_talk(a: Any, hers: Any, sizes: tuple[int, int, int], entries: int) -> None:
    """r4 the game's state"""
    a.label("talk")
    a.push(8)
    a.push_pr()
    human(a, "talk's human")
    a.mov(3, 8)
    stock(a, "talk")
    a.mov_imm(4, 5)  # each entry is where, Chun-Li's and hers
    hers(a, 8, "entries")
    for name, at, size in zip(
        ("cells", "colours", "text"), (CELLS, COLOURS, BLOCK), sizes, strict=True
    ):
        copy(a, f"talk {name}", f"talk's {name}", at, size)
    a.mov_imm(6, 5)
    a.label("entries")
    a.const("talk's tables", 1)
    a.mov_imm(entries, 3)
    a.label("entry")
    a.mov_l_load(1, 2)
    a.add(1, 5)
    a.op(0x6051)  # mov.w @r5,r0
    a.op(0x2201)  # mov.w r0,@r2
    a.op(0x3518)  # sub r1,r5
    a.dt(3)
    a.branch("bf/s", "entry")
    a.add_imm(8, 1)
    a.pop_pr()
    a.pull(8)
    a.rts()
    a.nop()
    was(a, "talk")


def find_scene(a: Any, hers: Any, where: Any) -> None:
    """r4 the fighter, and its slot is on the stack. Two calls come here, told apart by
    where they return to, and both go on at one place."""
    a.label("scene")
    a.mov_l_load(15, 3)
    a.op(0x052A)  # sts pr,r5
    hers(a, 3, "stock scene")
    for name, back, records, speakers in (
        ("final", c.FINAL_RETURN, where.records, where.speakers),
        ("rival", c.RIVAL_RETURN, where.rival_records, where.rival_speakers),
    ):
        a.const(back, 1)
        a.cmp_eq(1, 5)
        a.branch("bf", f"not the {name}")
        a.const(records, 2)
        a.const(speakers, 0)
        a.branch("bra", "found scene")
        a.nop()
        a.label(f"not the {name}")
    a.label("stock scene")
    install.go_on(a, "scene")
    a.label("found scene")
    a.const(c.RECORD_PTR, 1)
    a.mov_l_store(2, 1)
    a.op(0x1101)  # mov.l r0,@(4,r1): the speakers
    a.const(c.FINAL_RESUME, 0)
    a.op(0x402B)  # jmp @r0
    a.nop()
    a.flush()


def load_ending(
    a: Any, hers: Any, parts: list[tuple[int, bytes]], sound: int, own: bool
) -> None:
    """r4 the fighter, r14 the game's state. ``own``: the tune's file is hers."""
    a.label("ending")
    a.get("l", HUMAN, 14, 3)
    hers(a, 3, "stock ending")
    a.push_pr()
    a.mov_imm(CAMMY, 4)
    stock(a, "ending")
    for n, (at, data) in enumerate(parts):
        copy(a, f"ending {n}", f"ending's {n}", at, len(data))
    # The tables came with ENDING.Z, so they are Chun-Li's again for the next ending.
    a.const(credits.TABLES[3][2][0], 1)
    a.mov_l_load(1, 1)
    a.const("ending frame", 0)
    a.op(0x1100 | CHUN_LI)  # mov.l r0,@(16,r1)
    a.const(credits.TABLES[4][2][0], 1)
    a.mov_l_load(1, 1)
    a.const(sound, 0)
    a.op(0x8100 | 1 << 4 | CHUN_LI)  # mov.w r0,@(8,r1)
    if own:
        install.send(a, install.FILE_NAMES, "tune")
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("stock ending")
    install.go_on(a, "ending")


def name_tune(a: Any) -> None:
    """r4 the cue whose file is to be named. The first other one, the staff roll's, ends
    this. It changes r0 to r3, as the game's own code does."""
    a.label("tune")
    a.mov(4, 0)
    a.op(0x8800 | tune.ASKED)
    a.branch("bf", "other tune")
    a.mov_imm(tune.CUE, 4)
    a.branch("bra", "tune named")
    a.nop()
    a.label("other tune")
    install.back(a, install.FILE_NAMES, "tune")
    a.label("tune named")
    install.go_on(a, "tune")


def place_message(a: Any) -> None:
    """r4 a message about to be shown: lines, then its column and row as words"""
    a.label("message")
    a.push(4)
    a.push_pr()
    a.const(ROW_ABOVE, 4)
    a.mov_imm(COLUMNS, 5)
    a.mov_imm(1, 6)
    a.const(WIPE, 3)
    a.jsr(3)
    a.nop()
    a.pop_pr()
    a.pull(4)
    a.mov_b_load(4, 0)
    a.op(0x8803)  # cmp/eq #3,r0
    a.branch("bf", "two lines")
    a.mov_imm(TOP, 0)
    a.op(0x8142)  # mov.w r0,@(4,r4)
    a.label("two lines")
    install.go_on(a, "message")


def show_ending(a: Any, first: int, frames: int, banks: int) -> None:
    """Runs every frame of her ending, before the routine. The machine over Bison goes
    off in the second picture. Only the picture's own rows of colours change."""
    a.label("ending frame")
    a.const(SUBSTEP, 1)
    a.op(0x6011)  # mov.w @r1,r0
    a.const("flash frame", 2)
    a.mov_l_load(2, 1)
    a.op(0x8803)  # cmp/eq #3,r0
    a.branch("bt/s", "second picture")
    a.add_imm(1, 1)
    a.mov_imm(0, 1)
    a.label("second picture")
    a.mov_l_store(1, 2)
    a.add_imm(-first, 1)
    a.const(frames, 0)
    a.cmp_hs(0, 1)
    a.branch("bt", "no flash")
    a.const(32 * banks, 0)
    a.op(0x0017)  # mul.l r1,r0
    a.op(0x001A)  # sts macl,r0
    a.const("flash", 5)
    a.add(0, 5)
    a.const("flash rows", 6)
    a.mov_imm(banks, 7)
    a.label("flash row")
    a.mov_l_load(6, 2, post=True)
    a.const(SHADOW_GAP, 3)
    a.add(2, 3)
    a.mov_imm(8, 1)
    a.label("flash colours")
    a.mov_l_load(5, 0, post=True)
    a.mov_l_store(0, 2)
    a.mov_l_store(0, 3)
    a.add_imm(4, 2)
    a.dt(1)
    a.branch("bf/s", "flash colours")
    a.add_imm(4, 3)
    a.dt(7)
    a.branch("bf", "flash row")
    a.const(UPLOAD, 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    a.label("no flash")
    a.const("ending routine", 3)
    a.op(0x432B)  # jmp @r3
    a.nop()
    a.flush()
    a.label("flash frame")
    a.long(0)


def dimmed(rows: bytes) -> bytes:
    out = [
        sum(
            int((w >> s & 31) * part) << s
            for s, part in zip((0, 5, 10), DIM, strict=True)
        )
        | w & 0x8000
        for (w,) in struct.iter_unpack(">H", rows)
    ]
    return struct.pack(f">{len(out)}H", *out)


def wait_figure(a: Any, hers: Any) -> None:
    """A copy of 32 bytes, r4 to r5. The routine has the human's slot in r13."""
    a.label("waiting")
    a.const(WAITING, 0)
    a.cmp_eq(5, 0)
    a.branch("bf", "not waiting")
    hers(a, 13, "not waiting")
    a.get("b", COSTUME, 13, 0)
    a.const("waiting rows", 4)
    for _ in range(5):
        a.shll(0)
    a.add(0, 4)
    a.label("not waiting")
    install.go_on(a, "waiting")
    a.flush()


class Story:
    """Her code and data, for ``LINS.Z``."""

    def __init__(
        self, files: dict[str, bytes], colours: Any, fighting: bytes, own: bool
    ) -> None:
        """``files`` are the disc's own, ``colours`` as in ``talk``, ``own`` as in
        ``load_ending``."""
        self.waiting, self.own = dimmed(fighting), own
        self.files, program = files, files["0.BIN"]
        *self.talk, self.where = talk(files, colours)
        self.tables = tables(program, self.talk[2], self.where)
        self.rows = rows(program)
        split = credits.split_pack(program, files[credits.PACK], BISON)
        self.ending = [
            (at, pad(data))
            for at, data in credits.panel_chunks(split, pictures(), True)
        ]
        self.flash = flash(self.ending[2][1])
        # Without her own, Ken's, which is bright; Bison's was grim (EXP-0146)
        at = credits.SOUNDS + 2 * KEN - BASE
        kens = int.from_bytes(program[at : at + 2], "big")
        self.sound = tune.ASKED if own else kens

    def install(self, a: Any) -> None:
        """Only once, as ``send`` finds a call that is sent already."""
        for name, literal in CALLS.items():
            install.send(a, literal, name)
        # SELECT.Z reloads from disc on every select screen and is absent in Versus.
        a.const(SELECT_COURSE_CALL, 1)
        a.mov_l_load(1, 0)
        a.const(FIRST_COURSE_TARGET, 2)
        a.cmp_eq(2, 0)
        a.branch("bf", "no select course")
        a.const("first course", 2)
        a.mov_l_store(2, 1)
        a.label("no select course")

    def code(self, a: Any, hers: Any) -> None:
        choose_course(a, hers)
        a.flush()
        choose_first_course(a, hers)
        a.flush()
        decide_rival(a, hers)
        cells, colours, text = self.talk
        load_talk(a, hers, (len(cells), len(colours), len(text)), len(self.tables))
        find_scene(a, hers, self.where)
        load_ending(a, hers, self.ending, self.sound, self.own)
        a.flush()
        if self.own:
            name_tune(a)
            a.flush()
        place_message(a)
        a.flush()
        wait_figure(a, hers)
        first, data, at = self.flash
        show_ending(a, first, len(data) // 32 // len(at), len(at))

    def data(self, a: Any) -> None:
        a.align4()
        a.label("waiting rows")
        a.data(self.waiting)
        a.label("talk's tables")
        for address, stock, hers in self.tables:
            a.long(address)
            a.long(stock << 16 | hers)
        names = "talk's cells", "talk's colours", "talk's text"
        for name, data in zip(names, self.talk, strict=True):
            a.label(name)
            a.data(data)
        for name, data in zip(("stock rows", "her rows"), self.rows, strict=True):
            a.label(name)
            a.data(data)
        for n, (_, data) in enumerate(self.ending):
            a.label(f"ending's {n}")
            a.data(data)
        a.label("flash")
        a.data(self.flash[1])
        a.label("flash rows")
        for at in self.flash[2]:
            a.long(at)
        data, routine = ending_routine(
            self.files["ENDING.Z"], a.pc, tune.CHANGE if self.own else 0
        )
        at = routine - a.pc
        a.data(data[:at])
        a.label("ending routine")
        a.data(data[at:])

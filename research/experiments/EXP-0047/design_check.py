"""Emulator checks behind the classic-Cammy design (EXP-0047 Part 4).

usage: design_check.py palette RUN-DIR LABEL CHECKPOINT [--green | --buffer]
       design_check.py arcade RUN-DIR LABEL MODESELECT [--green] [--mark]

RUN-DIR is an EXP-0028 ``launch.sh`` run of the default image (no cart).
CHECKPOINT.mc0 / MODESELECT.mc0 must be in RUN-DIR.

``palette``: the Training leg of ``palette_live.py`` (2 Start presses on the
M. Bison cell, X confirm, 5 X, NORMAL MODE, live round + 30 frames). It
logs, by frame and main state, the round-init routine and its palette
calls, the palette loader and DMA copy, CPU writes to P1's colour 8 in the
CRAM shadow (``0x06054A1C``) and in the per-side save buffer
(``0x0609F2B2``), and reads of colour 8 in P1's two palette sets in the
overlay (``0x060A873C``, ``0x060A889C``). With ``--green`` an onhit at
``0x060763CA`` (right after the stock ``+0xD2`` writer; both slots' round
init pass there) writes GREEN (Colin's G2) to P1's colours 8-C in the
shadow and in the buffer and sets the upload flag ``0x06053C06``. The leg
saves LABEL-live.png / .mc0 and LABEL-f300.png / .mc0 (300 frames later)
and prints colour RAM bank 0x700 from both states. ``--buffer`` instead
writes GREEN only to the save buffer, at ``0x060763B4`` (before the round
init calls the buffer-to-shadow copy ``0x0607CFB4``), with no shadow or
flag write: the Part 4 hook's form.

``arcade``: from Mode Select (cursor on ARCADE), logs every CPU write to
the mark candidates (both slots' ``+0x340``-``+0x3FF``) and the PCs of the
chooser, the round init and its ``+0xD2`` writer, the game init
``0x0601BB58`` and the slot clears ``0x0601BF2E`` / ``0x0601BF72``,
through: Arcade, Cammy
(2 presses on the M. Bison cell), match 1 won on time (CPU life and timer
set to 1), match 2 lost (P1 life set to 1), Continue (Start until the
roster), M. Bison form 18 (1 press), and the next round live. Writes are
grouped by PC, address and value; the first 40 are printed in full. Each
round saves LABEL-roundN.mc0/.png 20 frames after it goes live and prints
colour RAM bank 0x700; ``--green`` adds the ``palette`` leg's onhit.
``--mark`` watches the slot bytes ``+0x108``-``+0x10B`` and
``+0x11C``-``+0x11F`` (the Part 4 mark candidates) in place of the tails.
"""

import collections
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
import pads  # noqa: E402

sys.path.insert(0, str(ROOT / "research/experiments/EXP-0047"))
from palette_live import cram  # noqa: E402

fight = pads.fight
P1, P2 = 0x0604F584, 0x0604F984
GREEN = (0xAB08, 0xA286, 0x9A04, 0x9182, 0x8900)  # G2, colours 8-C.
SHADOW8 = 0x06054A1C  # P1 colour 8 in the CRAM shadow (0x06053C0C + 0xE00 + 0x10).
BUFFER8 = 0x0609F2B2  # P1 colour 8 in the round-init save buffer (0x0609F2A2 + 0x10).
FLAG = 0x06053C06
ROSTER = (1, 1, 2, 0)
ACTIVE = (1, 2, 2, 1)
TRAINING_MENU = (1, 2, 2, 0)
# --mark: the mark candidates +0x109, +0x11E and +0x11F with their neighbours
# (+0x108 and +0x11C may be word or long fields).
MARK_SPANS = ((0x108, 0x10B), (0x11C, 0x11F))
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
NAMES = {
    "0607616E": "round-init",
    "060762FA": "overlay-entry-p1",
    "06076340": "overlay-entry-p2",
    "06076372": "save-shadow-to-buffer",
    "060763B4": "before-0607CFB4",
    "060763B6": "call-0607CFB4",
    "0607CFB4": "buffer-to-shadow",
    "060763CA": "after-D2-writer",
    "0608168E": "palette-loader",
    "06068F9A": "chooser",
    "0606B402": "chooser-return-training",
    "060683F4": "chooser-return-first",
    "0601BB58": "game-init",
    "0601BF2E": "slot-clear-all",
    "0601BF72": "slot-clear-120",
}


def fields(line: str) -> dict[str, str]:
    return dict(item.split("=", 1) for item in line.split() if "=" in item)


class Leg:
    def __init__(self, run: Path, label: str):
        self.run, self.label = run, label
        self.pad = pads.Pad(run)
        self.agent = self.pad.agent
        self.writes: collections.Counter = collections.Counter()
        self.printed = 0

    def main(self) -> tuple[int, ...]:
        return fight.snapshot(self.agent)["main"]

    def tap(self, name: str, rest: int) -> None:
        self.pad.hold(name, 6)
        self.pad.advance(rest)

    def until(self, want: tuple[int, ...], limit: int) -> bool:
        for _ in range(0, limit, 15):
            self.drain()
            if self.main() == want:
                return True
            self.pad.advance(15)
        return self.main() == want

    def drain(self) -> None:
        main = ".".join(str(v) for v in self.main())
        for line in self.agent.events():
            f = fields(line)
            pc = f.get("PC", "")
            if not pc:  # An onhit action record ("action frame=... pc=...").
                print(f"{self.label} {line[:120]}", flush=True)
                continue
            if pc in EXCEPTIONS:
                self.agent.screenshot(self.run / f"{self.label}-exception.png")
                raise SystemExit(f"exception {line[:200]}")
            if pc in NAMES:
                extra = ""
                if pc in ("06068F9A", "0606B402", "060683F4"):
                    # Read when the events are drained, not at the hit.
                    cell = self.agent.bus_read(0x06053974, 4)
                    slot = struct.unpack(">I", cell)[0]
                    regs = " ".join(f"R{i}={f.get(f'R{i}')}" for i in (0, 13, 11))
                    extra = f" {regs} [06053974]@drain={slot:08X}"
                print(
                    f"{self.label} pc {f.get('frame')} main {main} {pc} {NAMES[pc]}"
                    f" R4={f.get('R4')} R5={f.get('R5')} PR={f.get('PR')}{extra}",
                    flush=True,
                )
                continue
            address, value = self.store(f)
            self.writes[(pc, address, value)] += 1
            if self.printed < 40:
                self.printed += 1
                print(f"{self.label} data main {main} {line[:220]}", flush=True)
        self.agent.clear_events()

    def store(self, f: dict[str, str]) -> tuple[str, str]:
        """(address, value) of the store at PC, decoded from its opcode and registers.

        The agent logs a data hit before the instruction runs, with the
        registers but not the address, so the common SH-2 store forms are
        decoded here; anything else prints as ``?``.
        """
        pc = int(f.get("PC", "0"), 16)
        op = struct.unpack(">H", self.agent.bus_read(pc, 2))[0]
        n, m, low = (op >> 8) & 15, (op >> 4) & 15, op & 15
        reg = lambda i: int(f.get(f"R{i}", "0"), 16)  # noqa: E731
        size = {0: 1, 1: 2, 2: 4}
        address, value, width = None, None, 1
        if op >> 12 == 2 and low in (0, 1, 2):
            address, value, width = reg(n), reg(m), size[low]
        elif op >> 12 == 2 and low in (4, 5, 6):
            width = size[low - 4]
            address, value = reg(n) - width, reg(m)
        elif op >> 12 == 0 and low in (4, 5, 6):
            width = size[low - 4]
            address, value = reg(0) + reg(n), reg(m)
        elif op >> 8 in (0x80, 0x81):
            width = 1 if op >> 8 == 0x80 else 2
            address, value = reg(m) + (op & 15) * width, reg(0)
        elif op >> 12 == 1:
            address, value, width = reg(n) + low * 4, reg(m), 4
        if address is None:
            return f"?op{op:04X}", "?"
        mask = (1 << (8 * width)) - 1
        return f"{address & 0xFFFFFFFF:08X}/{width}", f"{value & mask:0{2 * width}X}"

    def save(self, name: str) -> Path:
        path = self.run / f"{name}.mc0"
        self.agent.run()
        self.agent.savestate(path)
        self.agent.pause()
        self.agent.screenshot(self.run / f"{name}.png")
        return path

    def summary(self) -> None:
        for (pc, address, value), count in sorted(self.writes.items()):
            print(
                f"{self.label} writes PC={pc} addr={address} val={value} x{count}",
                flush=True,
            )
        print(f"{self.label} write events {sum(self.writes.values())}", flush=True)


def bank(path: Path) -> str:
    data = cram(path)
    return " ".join(f"{w:04X}" for w in struct.unpack(">16H", data[0xE00:0xE20]))


def palette(run: Path, label: str, checkpoint: str, green: bool, buffer: bool) -> None:
    leg = Leg(run, label)
    agent = leg.agent
    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    leg.pad.advance(2)
    pcs = [p for p in NAMES if p not in ("06068F9A", "0606B402", "060683F4")]
    agent.command(
        "bpmode log",
        "bp pc " + " ".join(f"{p}-{p}" for p in (*pcs, *EXCEPTIONS)),
        f"bp write {SHADOW8:08X}-{SHADOW8 + 1:08X} {BUFFER8:08X}-{BUFFER8 + 1:08X}",
        "bp read 060A873C-060A873D 060A889C-060A889D",
    )
    if green:
        words = struct.pack(">5H", *GREEN)
        for address, data in ((SHADOW8, words), (BUFFER8, words), (FLAG, b"\x01")):
            agent.onhit_write(0x060763CA, address, data)
            print(
                f"{label} onhit 060763CA writes {address:08X} = {data.hex()}",
                flush=True,
            )
    if buffer:
        words = struct.pack(">5H", *GREEN)
        agent.onhit_write(0x060763B4, BUFFER8, words)
        print(f"{label} onhit 060763B4 writes {BUFFER8:08X} = {words.hex()}")
    agent.clear_events()
    for _ in range(2):
        leg.tap("start", 45)
    fighter = agent.read("workramh", P1 + 0xA2 - 0x06000000, 1)[0]
    print(f"{label} fighter {fighter:02x}", flush=True)
    if fighter != 0x1E:
        raise SystemExit("not Cammy")
    leg.tap("x", 70)
    for _ in range(5):
        leg.tap("x", 70)
    leg.until(TRAINING_MENU, 3000)
    leg.pad.advance(120)
    leg.tap("a", 120)
    for _ in range(0, 1200, 5):
        leg.drain()
        if leg.main() == ACTIVE:
            break
        leg.pad.advance(5)
    leg.pad.advance(30)
    leg.drain()
    live = leg.save(f"{label}-live")
    d2 = agent.bus_read(P1 + 0xD2, 1).hex()
    print(f"{label} live {fight.snapshot(agent)} slot+D2 {d2}")
    print(f"{label} live cram E00 {bank(live)}", flush=True)
    print(
        f"{label} live shadow {agent.bus_read(SHADOW8 - 0x10, 32).hex(' ')}", flush=True
    )
    print(
        f"{label} live buffer {agent.bus_read(BUFFER8 - 0x10, 32).hex(' ')}", flush=True
    )
    leg.pad.advance(300)
    leg.drain()
    late = leg.save(f"{label}-f300")
    print(f"{label} f300 cram E00 {bank(late)}", flush=True)
    agent.command("bp pc", "bp write", "bp read")
    agent.onhit_clear()  # Every leg ends with no onhit left, poked or not.
    leg.summary()


def arcade(run: Path, label: str, modeselect: str, green: bool, mark: bool) -> None:
    leg = Leg(run, label)
    agent = leg.agent
    agent.run()
    agent.command(f"loadstate {run / (modeselect + '.mc0')}", "pause")
    leg.pad.advance(2)
    spans = MARK_SPANS if mark else ((0x340, 0x3FF),)
    tails = " ".join(f"{s + a:08X}-{s + b:08X}" for s in (P1, P2) for a, b in spans)
    pcs = ("06068F9A", "0606B402", "060683F4", "0607616E", "060763CA")
    pcs += ("0601BB58", "0601BF2E", "0601BF72", *EXCEPTIONS)
    agent.command(
        "bpmode log",
        "bp pc " + " ".join(f"{p}-{p}" for p in pcs),
        f"bp write {tails}",
    )
    if green:
        words = struct.pack(">5H", *GREEN)
        for address, data in ((SHADOW8, words), (BUFFER8, words), (FLAG, b"\x01")):
            agent.onhit_write(0x060763CA, address, data)
    agent.clear_events()
    for s in (P1, P2):
        for a, b in spans:
            print(f"{label} start {s + a:08X} {agent.bus_read(s + a, b - a + 1).hex()}")
    leg.pad.hold("a", 6)  # ARCADE.
    if not leg.until(ROSTER, 2400):
        raise SystemExit("no roster")
    leg.pad.advance(60)
    pick(leg, 0x0A, 2)
    for rest in (70, 70, 6):  # Fighter, Manual, Normal speed.
        leg.tap("x", rest)
    plan = ["timeover", "timeover", "lose", "lose"]
    done: set = set()
    frame0 = fight.snapshot(agent)["frame"]
    while True:
        leg.drain()
        state = fight.snapshot(agent)
        if state["frame"] - frame0 > 60000:
            raise SystemExit("budget")
        if state["main"] == ACTIVE:
            key = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if key not in done:
                done.add(key)
                if len(done) > len(plan):
                    break
                finish = plan[len(done) - 1]
                ids = " ".join(f"{i:02x}" for i in state["ids"])
                frame = state["frame"]
                print(f"{label} round {len(done)} ids {ids} {finish} frame {frame}")
                leg.pad.advance(20)
                shot = leg.save(f"{label}-round{len(done)}")
                print(f"{label} round {len(done)} cram E00 {bank(shot)}", flush=True)
                if finish == "timeover":
                    agent.write("workramh", 0x4F9E0, b"\x00\x01\x00\x01")
                    agent.write("workramh", 0x4F3CD, b"\x01")
                else:
                    agent.write("workramh", 0x4F5E0, b"\x00\x01\x00\x01")
        if len(done) == len(plan) and state["main"] != ACTIVE:
            # After the second loss: Start until the roster (Continue).
            if state["main"] == ROSTER and agent.read(
                "workramh", 0x66000, 4
            ) == bytes.fromhex("D03DD23E"):
                print(f"{label} continue roster frame {state['frame']}", flush=True)
                leg.pad.advance(60)
                pick(leg, 0x0A, 1)
                for rest in (70, 70, 6):
                    leg.tap("x", rest)
                if not leg.until(ACTIVE, 6000):
                    raise SystemExit("no live round after the continue")
                leg.pad.advance(30)
                leg.drain()
                ids = " ".join(f"{i:02x}" for i in fight.snapshot(agent)["ids"])
                print(f"{label} after continue live ids {ids}", flush=True)
                shot = leg.save(f"{label}-continue-live")
                print(f"{label} continue cram E00 {bank(shot)}", flush=True)
                break
            leg.tap("start", 24)
            continue
        leg.pad.advance(15)
    for s in (P1, P2):
        for a, b in spans:
            print(f"{label} end {s + a:08X} {agent.bus_read(s + a, b - a + 1).hex()}")
        head = agent.bus_read(s + 0xA0, 4).hex()
        d2 = agent.bus_read(s + 0xD2, 1).hex()
        print(f"{label} end +A0..+A3 {s:08X} {head} +D2 {d2}")
    agent.command("bp pc", "bp write")
    agent.onhit_clear()
    leg.summary()


def pick(leg: Leg, cell: int, presses: int) -> None:
    agent = leg.agent
    for move in range(48):
        if agent.read("workramh", P1 + 0xA2 - 0x06000000, 1)[0] == cell:
            leg.pad.advance(30)
            if agent.read("workramh", P1 + 0xA2 - 0x06000000, 1)[0] == cell:
                break
        leg.tap("down" if move % 8 == 7 else "right", 14)
    seen = [agent.read("workramh", P1 + 0xA2 - 0x06000000, 1)[0]]
    for _ in range(presses):
        leg.tap("start", 45)
        seen.append(agent.read("workramh", P1 + 0xA2 - 0x06000000, 1)[0])
    leg.drain()
    print(f"{leg.label} pick {' '.join(f'{i:02x}' for i in seen)}", flush=True)


def main() -> None:
    args = sys.argv[1:]
    if len(args) >= 4 and args[0] == "palette":
        flags = args[4:]
        palette(
            Path(args[1]).resolve(),
            args[2],
            args[3],
            "--green" in flags,
            "--buffer" in flags,
        )
    elif len(args) >= 4 and args[0] == "arcade":
        flags = args[4:]
        arcade(
            Path(args[1]).resolve(),
            args[2],
            args[3],
            "--green" in flags,
            "--mark" in flags,
        )
    else:
        raise SystemExit(__doc__.split("\n\n")[0])


if __name__ == "__main__":
    main()

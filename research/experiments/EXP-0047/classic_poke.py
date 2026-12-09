"""Run the classic-Cammy design (EXP-0047 Part 4) as RAM pokes (Part 5).

usage: classic_poke.py RUN-DIR LABEL CHAIN [--control] [--from STATE]

RUN-DIR is an EXP-0028 ``launch.sh`` run of the default image. CHAIN is
one of:

``main``      cold boot; ARCADE (leg E: classic Cammy, two fights, a
              continue confirmed with no press (E+), game over); title;
              TRAINING (leg A; leg D: Alpha Cammy after CHARACTER CHANGE;
              A2: classic again); Quit; VERSUS (leg C: both sides take the
              CAMMY row, P2's mark is set to 01 in RAM before the confirm,
              mirror, Alpha Counter check; Quit); TRAINING (classic,
              short); Quit; SURVIVAL (one live round); Quit; TRAINING
              (classic, short); Quit; AKUMA (a live round). Legs A and D
              set the Training menu GAUGE row to LEVEL2, LEVEL3 and LEVEL1
              and check the refill (P1 meter to 0 by a route poke, then 240
              frames). Saves ``LABEL-E-fight1-live.mc0``.
``training``  cold boot; TRAINING legs A and D (leg B runs this with
              ``GOLD_CART=extram4``).
``versus``    leg C+ re-run with the Versus hook: Task 4b's V1, V1b, V2 and
              V3 (``versus_hooks.py``) are poked into 0.BIN at the title
              with H3b. P2 presses Start four times on the Bison row; both
              sides take the CAMMY row, P2 presses Start once (classic);
              a two-round match; back on the list P2 moves off the CAMMY
              row and back with no press (Alpha); a live round; Quit.
``attract``   restore STATE (``E-fight1-live``: P1 classic Cammy, first
              Arcade round); lose both rounds, no continue, game over; the
              title and attract until the first attract round init or
              20,000 frames (leg F).
``challenger`` cold boot; ARCADE with P1 Alpha Cammy; P2 joins and picks
              classic Cammy (control: Alpha), mirror, P2 loses both rounds;
              the next round against the CPU is checked (leg G).

Without ``--control`` the run applies the design as Form B code pokes: the
``new`` bytes of every hook from ``design_hooks.py``. H3b (``0.BIN``) is
written once at the title or after a restore; H1a, H1b and H1c
(``SELECT.Z``) at every roster before its first press or cursor move (after
checking the ``SELECT.Z`` signature and the stock bytes); H2, H4 and H3a
(``PLAYER.Z``) by the agent's ``onhit`` at the round-init entry
``0x0607616E``. H1d is not used (dropped by Colin, 2026-12-08). Classic
picks are three Start presses on the M. Bison cell. Versus has no
``SELECT.Z`` (its list is ``0.BIN`` code): leg C sets P2's mark in RAM
(Form A selection); the ``versus`` chain uses Task 4b's V1-V3 instead.
``--control`` is the matched unpoked run: no pokes, and two presses (Alpha
Cammy) where the poked run picks classic.

Logs (stdout): every poke (address, old, new, frame, main state, purpose);
the PCs of the slot clear ``0x0601BF2E`` and the round init, with
registers, and (poked) counts of the gain gate; in the Alpha Counter phase
also ``0x06080680``/``0x06080704`` and each meter write with its PR; in
the refill phases the gauge setting the refill reads (R0 at ``0x06076522``)
per side; every
write to both sides' mark ``+0x11F``; writes to both meter words
``+0xBE`` grouped by PC; file
loads; per-phase meter summaries (both sides' ``+0xBE`` sampled every 10
frames, also written to ``LABEL-meter.tsv``) and ``CHECK`` lines. Route
pokes (life, timer, a meter word set to 0) are logged as ``route``.
"""

from __future__ import annotations

import struct
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Poke:
    title: str
    file: str
    address: int
    stock: bytes
    new: bytes


def group_pokes(hooks: Iterable[tuple]) -> dict[str, list[Poke]]:
    """(title, file, address, stock, new) hooks -> pokes per file, in order.

    H1d (the optional Versus hook in ``design_hooks.py``) is always left out:
    Colin dropped it (2026-12-08).
    """
    groups: dict[str, list[Poke]] = {}
    for title, file, address, stock, new in hooks:
        if title.startswith("H1d"):
            continue
        groups.setdefault(file, []).append(Poke(title, file, address, stock, new))
    return groups


def states(pokes: Iterable[Poke], read: Callable[[int, int], bytes]) -> list[str]:
    """For each poke: ``stock``, ``new`` (already poked) or ``other``."""
    result = []
    for poke in pokes:
        have = read(poke.address, len(poke.new))
        result.append(
            "new" if have == poke.new else "stock" if have == poke.stock else "other"
        )
    return result


def store_target(op: int, reg: Callable[[int], int]) -> tuple[int, int, int] | None:
    """(address, width, value) of the SH-2 store ``op`` before it runs, or None.

    Forms: mov.x Rm,@Rn; mov.x Rm,@-Rn; mov.x Rm,@(R0,Rn); mov.b/w
    R0,@(disp,Rn); mov.l Rm,@(disp,Rn).
    """
    n, m, low = (op >> 8) & 15, (op >> 4) & 15, op & 15
    width = {0: 1, 1: 2, 2: 4}
    if op >> 12 == 2 and low in (0, 1, 2):
        address, value, size = reg(n), reg(m), width[low]
    elif op >> 12 == 2 and low in (4, 5, 6):
        size = width[low - 4]
        address, value = reg(n) - size, reg(m)
    elif op >> 12 == 0 and low in (4, 5, 6):
        size = width[low - 4]
        address, value = reg(0) + reg(n), reg(m)
    elif op >> 8 in (0x80, 0x81):
        size = 1 if op >> 8 == 0x80 else 2
        address, value = reg(m) + low * size, reg(0)
    elif op >> 12 == 1:
        address, value, size = reg(n) + low * 4, reg(m), 4
    else:
        return None
    return address & 0xFFFFFFFF, size, value & ((1 << (8 * size)) - 1)


def refill_cap(setting: int) -> int:
    """Training GAUGE setting (0, 1, 2 = LEVEL1-3) -> the meter the refill stops at."""
    return 0x30 * (setting + 1)


def counter_fired(meter0: int, meter1: int, life0: int, life1: int) -> bool:
    """An Alpha Counter: the defender (P2) spends meter and the attacker (P1)
    loses life over the same attempt. Life words are signed (a KO goes below 0)."""

    def signed(word: int) -> int:
        return word - 0x10000 if word & 0x8000 else word

    return meter1 < meter0 and signed(life1) < signed(life0)


class MeterLog:
    """Both sides' meter word ``+0xBE``, sampled every 10 frames."""

    def __init__(self) -> None:
        self.rows: list[tuple[int, str, int, int]] = []

    def add(self, frame: int, main: str, p1: int, p2: int) -> None:
        self.rows.append((frame, main, p1, p2))

    def summary(self) -> dict[str, int]:
        p1 = [r[2] for r in self.rows]
        p2 = [r[3] for r in self.rows]
        return {
            "samples": len(self.rows),
            "p1_nonzero": sum(1 for v in p1 if v),
            "p2_nonzero": sum(1 for v in p2 if v),
            "p1_max": max(p1, default=0),
            "p2_max": max(p2, default=0),
        }


def hooks(files: Path | None = None) -> list[tuple[str, str, int, bytes, bytes]]:
    """Every hook as (title, file, address, stock, new), from ``design_hooks.py``.

    The stock bytes come from the default image's extracted files, which
    ``design_hooks.load`` checks by SHA-256.
    """
    sys.path.insert(0, str(HERE))
    import design_hooks as dh

    data = dh.load(files or ROOT / "build/EXP-0045/image-files")
    out = [
        ("H1a grid bytes", "SELECT.Z", address, bytes([old]), bytes([new]))
        for address, old, new in dh.GRID_BYTES
    ]
    refill, _cave_end = dh.refill_block()
    for title, file, address, code in (
        ("H1b chooser branches", "SELECT.Z", 0x06068FE8, dh.chooser_branches()),
        ("H1d Versus (optional)", "SELECT.Z", 0x06068FE4, bytes.fromhex("0009")),
        ("H1c chooser join", "SELECT.Z", dh.CHOOSER_JOIN, dh.chooser_join()),
        (
            "H2 round-init hook",
            "PLAYER.Z",
            dh.ROUND_INIT_HOOK,
            dh.round_init_hook(dh.REFILL + 4),
        ),
        ("H4 refill + round-init cave", "PLAYER.Z", dh.REFILL, refill),
        ("H3a gain entry", "PLAYER.Z", dh.GAIN, dh.gain_entry()),
        ("H3b gain cave", "0.BIN", dh.GAIN_CAVE, dh.gain_cave()),
    ):
        off = address - dh.BASES[file]
        out.append((title, file, address, data[file][off : off + len(code)], code))
    return out


def versus_pokes() -> list[tuple[str, str, int, bytes, bytes]]:
    """Task 4b's Versus hooks V1, V1b, V2 and V3 (``versus_hooks.py``) as
    (title, "0.BIN", address, stock, new). V3's cave is a free FF run."""
    vh = import_module("research.experiments.EXP-0047.versus_hooks")
    out = [(title, "0.BIN", a, old, new) for title, a, old, new in vh.data_hooks()]
    join, cave = vh.join_code(), vh.cave_code()
    out.append(("V2 Versus join", "0.BIN", vh.JOIN, vh.JOIN_STOCK[: len(join)], join))
    out.append(("V3 Versus cave", "0.BIN", vh.CAVE, b"\xff" * len(cave), cave))
    return out


# ---------------------------------------------------------------- emulator

P1, P2 = 0x0604F584, 0x0604F984
SLOTS = (P1, P2)
ID, METER, D2, MARK, VARIANT = 0xA2, 0xBE, 0xD2, 0x11F, 0xCC
SELECT_SIG = bytes.fromhex("D03DD23E")
ROSTER = (1, 1, 2, 0)
ACTIVE = (1, 2, 2, 1)
TRAINING_MENU = (1, 2, 2, 0)
MODESELECT = (0, 1, 0, 0)
MODES = {"arcade": 0, "versus": 1, "training": 2, "survival": 3, "akuma": 4}
ROUND_INIT = 0x0607616E
SHADOW = 0x06053C0C  # CRAM shadow; byte offsets equal colour RAM offsets.
# Training menu: cursor row byte and the GAUGE setting (0, 1, 2 = LEVEL1-3)
# the refill reads (0x060764F8: base 0x060536B8, byte +9; +0x0C when +4 is set).
GAUGE_CURSOR, GAUGE_ROW, GAUGE_SETTING = 0x060536BA, 6, 0x060536C1
TIMER, ROUND = 0x0604F3CD, 0x0604F3C7
LIFE, ACTION = 0x5C, 4  # +4: the action words (as hits() and moves() read)
BLOCK = (0x0604F364, 0x0604FAB0)  # main state .. both slots' marks.
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
LOADERS = ("060169FE", "06016BF0")
# Logged PCs. Every PC breakpoint costs emulation time on every instruction,
# so the list is short; the mark and meter write watches carry the rest
# (the chooser's mark store 0x06069004, the cave's 0x06076530, the clears).
NAMED = {
    "0601BF2E": "slot-clear-all",
    "0607616E": "round-init",
}
NEW_COUNTED = {"0600BBB4": "gain-gate(R2=exit)"}
# Armed only in the refill phases: R0 = the gauge setting the refill reads
# (stock ``mov r0,r4``; H4 ``bra`` with that move in its delay slot), R14 = slot.
REFILL_ENTRY = "06076522"
# Armed only in the Alpha Counter phase (the meter gate calls named in Part 2).
COUNTER_NAMED = {"06080680": "meter-gate-0680", "06080704": "meter-gate-0704"}
# Alpha Counter input (found on the stock run task5-acexplore, P2 Alpha Cammy
# blocking P1's standing Z): back, down-back, down + kick, 2 frames each.
CLOSE = 0x50
MOVES = {  # Part 2 runs K/L (Cammy faces right; toward/away resolved per move).
    "spiral": "down:4,down+toward:4,toward:4,toward+b:4",
    "spike": "toward:4,down:4,down+toward:4,down+toward+b:4",
    "sds": "down:4,down+toward:4,toward:4,down:4,down+toward:4,toward+b:4",
}
CUSTOM = "y+z+c"
GREEN = (0xAB08, 0xA286, 0x9A04, 0x9182, 0x8900)
BLUE = (0xFB0C, 0xE28C, 0xCA08, 0xB184, 0xA100)


def fields(line: str) -> dict[str, str]:
    return dict(item.split("=", 1) for item in line.split() if "=" in item)


def side_of(slot: int) -> str:
    return {P1: "P1", P2: "P2"}.get(slot, f"{slot:08X}")


class Session:
    def __init__(self, run: Path, label: str, poke: bool, vhooks: bool = False):
        sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
        import pads

        self.pads = pads
        self.run, self.label, self.poke = run, label, poke
        self.pad = pads.Pad(run)
        self.agent = self.pad.agent
        # VHOOKS: Task 4b's V1-V3 join H3b in the 0.BIN group (poked at the title).
        self.groups = group_pokes(hooks() + (versus_pokes() if vhooks else []))
        self.phase, self.classic = "boot", None
        self.frame = int(self.agent.status()["frame"])
        self.meter: dict[str, MeterLog] = defaultdict(MeterLog)
        self.counts: Counter = Counter()
        self.writes: dict[tuple, list] = {}
        self.files: dict[str, list[str]] = defaultdict(list)
        self.tsv = (run / f"{label}-meter.tsv").open("a")
        self.failures: list[str] = []
        self.shots = 0
        self.last_main = (0, 0, 0, 0)

    # -- output
    def out(self, text: str) -> None:
        print(f"{self.label} {text}", flush=True)

    def check(self, what: str, passed: bool, detail: str = "") -> None:
        self.out(f"CHECK {self.phase} {what}: {'pass' if passed else 'FAIL'} {detail}")
        if not passed:
            self.failures.append(f"{self.phase} {what}")

    # -- memory
    def bus(self, address: int, size: int) -> bytes:
        return self.agent.bus_read(address, size)

    def byte(self, address: int) -> int:
        return self.bus(address, 1)[0]

    def word(self, address: int) -> int:
        return struct.unpack(">H", self.bus(address, 2))[0]

    def block(self) -> bytes:
        return self.bus(BLOCK[0], BLOCK[1] - BLOCK[0])

    def main(self) -> tuple[int, ...]:
        return struct.unpack(">4H", self.bus(BLOCK[0], 8))

    def slots(self) -> str:
        """ID, mark, +0xD2, meter and variant of both slots, read now."""
        data = self.block()
        parts = []
        for slot in SLOTS:
            at = slot - BLOCK[0]
            meter = struct.unpack_from(">H", data, at + METER)[0]
            parts.append(
                f"{side_of(slot)} id {data[at + ID]:02x} mark {data[at + MARK]:02x} "
                f"d2 {data[at + D2]:02x} meter {meter:04x} var {data[at + VARIANT]:02x}"
            )
        return " | ".join(parts)

    def route_write(self, address: int, data: bytes, why: str) -> None:
        old = self.bus(address, len(data))
        self.agent.bus_write(address, data)
        self.out(
            f"route poke {address:08X} old {old.hex()} new {data.hex()} "
            f"frame {self.frame} ({why})"
        )

    # -- time
    def advance(self, frames: int) -> None:
        while frames > 0:
            chunk = min(frames, 10 - self.frame % 10 or 10)
            self.agent.frames(chunk)
            self.frame = int(self.agent.wait_halted(timeout=60)["frame"])
            frames -= chunk
            if self.frame % 10 == 0:
                self.sample()
            self.drain()

    def sample(self) -> None:
        data = self.block()
        main = ".".join(str(v) for v in struct.unpack_from(">4H", data))
        self.last_main = struct.unpack_from(">4H", data)
        row = [str(self.frame), self.phase, main]
        meters = []
        for slot in SLOTS:
            at = slot - BLOCK[0]
            meter = struct.unpack_from(">H", data, at + METER)[0]
            meters.append(meter)
            row += [f"{data[at + ID]:02x}", f"{data[at + MARK]:02x}"]
            row += [f"{data[at + D2]:02x}", f"{meter:04x}"]
        self.meter[self.phase].add(self.frame, main, *meters)
        self.tsv.write("\t".join(row) + "\n")
        self.tsv.flush()

    def keys(self, names: str, pressed: int) -> None:
        self.pad.keys(names, pressed)

    def tap(self, names: str, rest: int = 15, hold: int = 6) -> None:
        self.keys(names, 1)
        self.advance(hold)
        self.keys(names, 0)
        self.advance(1 + rest)

    def until(self, want, limit: int, step: int = 15) -> bool:
        test = want if callable(want) else (lambda m: m == want)
        for _ in range(0, limit, step):
            if test(self.main()):
                return True
            self.advance(step)
        return test(self.main())

    def snap(self, name: str) -> Path:
        path = self.run / f"{self.label}-{name}.png"
        while path.exists():
            self.shots += 1
            path = self.run / f"{self.label}-{name}-{self.shots}.png"
        self.agent.screenshot(path)
        return path

    def save(self, name: str) -> Path:
        path = self.run / f"{self.label}-{name}.mc0"
        self.agent.run()
        self.agent.savestate(path)
        self.agent.pause()
        self.frame = int(self.agent.status()["frame"])
        return path

    def load(self, path: Path) -> None:
        self.agent.run()
        self.agent.command(f"loadstate {path}", "pause")
        self.frame = int(self.agent.status()["frame"])
        self.advance(2)

    # -- events
    def set_pcs(self, extra: dict[str, str]) -> None:
        pcs = [*LOADERS, *NAMED, *extra]
        if self.poke:
            pcs += [*NEW_COUNTED]
        self.agent.command("bp pc " + " ".join(f"{p}-{p}" for p in pcs))

    def arm(self) -> None:
        marks = " ".join(f"{s + MARK:08X}-{s + MARK:08X}" for s in SLOTS)
        meters = " ".join(f"{s + METER:08X}-{s + METER + 1:08X}" for s in SLOTS)
        self.agent.command("bpmode log", f"bp write {marks} {meters}")
        self.set_pcs({})
        self.agent.onhit_clear()
        if self.poke:
            for poke in self.groups["PLAYER.Z"]:
                self.agent.onhit_write(ROUND_INIT, poke.address, poke.new)
                self.out(
                    f"poke armed {poke.title} {poke.address:08X} stock "
                    f"{poke.stock.hex().upper()} new {poke.new.hex().upper()} "
                    f"(onhit PC {ROUND_INIT:08X}, every round-init pass)"
                )
        self.agent.clear_events()

    def drain(self) -> None:
        lines = self.agent.events()
        if not lines:
            return
        self.agent.clear_events()
        main = ".".join(str(v) for v in self.last_main)
        for line in lines:
            f = fields(line)
            pc = f.get("PC", "")
            if not pc:
                self.counts[(self.phase, "onhit-write")] += 1
                continue
            if pc in EXCEPTIONS:
                self.snap("exception")
                raise SystemExit(f"exception {line[:200]}")
            if pc in LOADERS:
                raw = self.bus(int(f["R4"], 16), 16)
                self.files[self.phase].append(
                    raw.split(b"\0")[0].decode("ascii", "replace")
                )
                continue
            if pc == REFILL_ENTRY:
                slot = int(f.get("R14", "0"), 16)
                key = (self.phase, "refill-setting", side_of(slot), f"R0={f.get('R0')}")
                self.counts[key] += 1
                continue
            names = dict(NAMED)
            if self.phase.endswith("-counter"):
                names.update(COUNTER_NAMED)
            counted = NEW_COUNTED if self.poke else {}
            if pc in names:
                if pc == "0607616E":
                    self.counts[(self.phase, "round-init-seen")] += 1
                regs = " ".join(f"R{i}={f.get(f'R{i}')}" for i in (0, 2, 4, 7, 14))
                self.out(
                    f"pc {f.get('frame')} {self.phase} main~{main} {pc} {names[pc]} "
                    f"{regs} PR={f.get('PR')}"
                )
                continue
            if pc in counted:
                slot = int(f.get("R14", "0"), 16)
                extra = f" R2={f.get('R2')}" if pc == "0600BBB4" else ""
                self.counts[(self.phase, counted[pc], side_of(slot) + extra)] += 1
                continue
            op = int(f.get("PID", "0"), 16) & 0xFFFF
            regs = {i: int(f.get(f"R{i}", "0"), 16) for i in range(16)}
            target = store_target(op, regs.__getitem__)
            if target is None:
                self.counts[(self.phase, "other-event", pc)] += 1
                continue
            address, size, value = target
            marks = {s + MARK for s in SLOTS}
            if any(a in marks for a in range(address, address + size)):
                self.out(
                    f"mark-write {f.get('frame')} {self.phase} main~{main} PC={pc} "
                    f"PR={f.get('PR')} {address:08X}/{size} = {value:0{2 * size}X}"
                )
                continue
            if self.phase.endswith("-counter"):
                self.out(
                    f"meter-write {f.get('frame')} {self.phase} PC={pc} "
                    f"PR={f.get('PR')} {address:08X}/{size} = {value:0{2 * size}X}"
                )
            key = (self.phase, pc, f"{address:08X}/{size}")
            entry = self.writes.setdefault(key, [0, value, value])
            entry[0] += 1
            entry[1], entry[2] = min(entry[1], value), max(entry[2], value)

    def end_phase(self) -> None:
        self.drain()
        phase = self.phase
        for (p, *rest), n in sorted(self.counts.items()):
            if p == phase:
                self.out(f"count {phase} {' '.join(rest)} n={n}")
        for (p, pc, address), (n, low, high) in sorted(self.writes.items()):
            if p == phase:
                self.out(
                    f"meter-writes {phase} PC={pc} {address} n={n} {low:X}..{high:X}"
                )
        if self.files[phase]:
            self.out(f"files {phase} {' '.join(self.files[phase])}")
        s = self.meter[phase].summary()
        self.out(
            f"meter {phase} samples {s['samples']} P1 nonzero {s['p1_nonzero']} "
            f"max {s['p1_max']:04x} P2 nonzero {s['p2_nonzero']} max {s['p2_max']:04x}"
        )
        if self.classic and self.poke:
            key = f"p{self.classic}_nonzero"
            self.check(
                f"P{self.classic} meter 0000 in every sample",
                s[key] == 0,
                f"({s['samples']} samples, {s[key]} non-zero)",
            )

    def begin(self, phase: str, classic: int | None = None) -> None:
        self.end_phase()
        self.phase, self.classic = phase, classic
        self.out(f"phase {phase} frame {self.frame} classic side {classic}")

    # -- pokes
    def poke_group(self, file: str, why: str) -> None:
        if not self.poke:
            return
        pokes = self.groups[file]
        found = states(pokes, self.bus)
        if "other" in found:
            raise SystemExit(f"{file}: unexpected bytes {found}")
        main = ".".join(str(v) for v in self.main())
        for poke, state in zip(pokes, found, strict=True):
            if state == "new":
                self.out(f"poke {poke.title} {poke.address:08X} already new")
                continue
            self.agent.bus_write(poke.address, poke.new)
            got = self.bus(poke.address, len(poke.new))
            self.out(
                f"poke {poke.title} {poke.address:08X} old {poke.stock.hex().upper()} "
                f"new {got.hex().upper()} frame {self.frame} main {main} ({why})"
            )
            if got != poke.new:
                raise SystemExit("poke did not stick")

    def verify_player(self) -> None:
        if self.poke:
            found = states(self.groups["PLAYER.Z"], self.bus)
            self.check(
                "PLAYER.Z hooks in RAM", found == ["new"] * len(found), str(found)
            )

    def select_ready(self) -> bool:
        """SELECT.Z resident: its first words and every hook target stock (or new)."""
        if self.bus(0x06066000, 4) != SELECT_SIG:
            return False
        return "other" not in states(self.groups["SELECT.Z"], self.bus)

    def roster(self, limit: int = 3000, want=ROSTER) -> bool:
        """Wait for a roster with SELECT.Z resident, then poke it (before any press)."""
        test = want if callable(want) else (lambda m: m == want)
        ok = self.until(lambda m: test(m) and self.select_ready(), limit)
        if ok:
            modes = self.bus(0x0604F3B3, 6).hex()
            self.out(
                f"roster ready frame {self.frame} main {self.main()} mode bytes "
                f"0604F3B3..B8 {modes}: {self.slots()}"
            )
            self.poke_group("SELECT.Z", "roster up, before its first press")
        return ok

    # -- palette
    def g2_offsets(self, data: bytes | None = None) -> list[int]:
        """Byte offsets of the 10-byte G2 run (colours 8-C) in the CRAM shadow."""
        data = data if data is not None else self.bus(SHADOW, 0x1000)
        run = struct.pack(">5H", *GREEN)
        return [i for i in range(0, len(data) - 9, 2) if data[i : i + 10] == run]

    def palette(self, tag: str) -> None:
        """Shadow colours 8-C of banks 0x700-0x7F0 and where G2 sits."""
        data = self.bus(SHADOW + 0xE00, 0x200)
        rows = []
        for bank in range(16):
            words = struct.unpack_from(">5H", data, bank * 0x20 + 0x10)
            name = "=G2" if words == GREEN else "=blue" if words == BLUE else ""
            text = "".join(f"{w:04X}" for w in words)
            rows.append(f"{0x700 + bank * 16:03X}:{text}{name}")
        offs = " ".join(f"{o:03X}" for o in self.g2_offsets())
        self.out(f"palette {tag} G2 at shadow offsets [{offs}] " + " ".join(rows))

    def cram_check(self, tag: str) -> None:
        """Save a state; G2 offsets in its colour RAM must equal the shadow's."""
        sys.path.insert(0, str(HERE))
        from palette_live import cram

        path = self.save(tag)
        shadow = self.g2_offsets()
        found = self.g2_offsets(cram(path)[:0x1000])
        self.check(
            f"{tag} CRAM G2 offsets equal the shadow's",
            found == shadow,
            f"(CRAM {[hex(o) for o in found]} shadow {[hex(o) for o in shadow]})",
        )

    def green_check(self, side: int, want_green: bool) -> None:
        """P1's body colours 8-C are shadow offset 0xE10; any other G2 run is P2's."""
        offs = self.g2_offsets()
        has = 0xE10 in offs if side == 1 else any(o != 0xE10 for o in offs)
        what = "G2" if want_green else "not G2"
        self.check(
            f"P{side} colours 8-C {what}",
            has == want_green,
            f"(G2 at {[hex(o) for o in offs]})",
        )

    # -- menus
    def to_modeselect(self, limit: int = 6000) -> bool:
        for _ in range(0, limit, 60):
            if self.main() == MODESELECT:
                return True
            if self.main()[0] in (2, 3, 4, 5, 6, 9, 11, 12):  # title and attract
                self.tap("start", 6)
                if self.until(MODESELECT, 90):
                    return True
            else:
                self.advance(60)
        return self.main() == MODESELECT

    def enter(self, mode: str) -> None:
        self.check("at Mode Select", self.main() == MODESELECT)
        self.advance(30)
        self.out(f"mode entry {mode} before: {self.slots()}")
        for _ in range(MODES[mode]):
            self.tap("down", 15)
        self.tap("a", 6)
        self.out(f"mode entry {mode} pressed A frame {self.frame}")

    def entered(self, mode: str) -> None:
        self.out(f"mode entry {mode} after: {self.slots()}")
        for side, slot in (("P1", P1), ("P2", P2)):
            self.check(
                f"{side} mark 00 after {mode} entry", self.byte(slot + MARK) == 0
            )

    def quit(self, training: bool) -> None:
        if training:
            self.tap("start", 30)
            for _ in range(3):
                self.tap("down", 15)
        else:
            self.tap("start", 30)
            self.tap("b", 20)
            for _ in range(2):
                self.tap("down", 20)
        self.out(f"quit at frame {self.frame}: {self.slots()}")
        self.tap("a", 6)
        self.check("back at the title", self.to_modeselect())

    # -- picks
    def cell(self, want: int, side: int = 1) -> None:
        """Walk the grid column by column (down through each column, then left)."""
        slot, prefix = (P1, "") if side == 1 else (P2, "2")
        path = []
        for move in range(36):
            path.append(f"{self.byte(slot + ID):02x}")
            if self.byte(slot + ID) == want:
                self.advance(30)
                if self.byte(slot + ID) == want:
                    self.out(f"P{side} cursor walk {' '.join(path)}")
                    return
            self.tap(prefix + ("left" if move % 5 == 4 else "down"), 14)
        raise SystemExit(f"cursor never reached {want:02x}: {' '.join(path)}")

    def presses(self, count: int, side: int = 1) -> list[int]:
        slot, prefix = (P1, "") if side == 1 else (P2, "2")
        seen = [self.byte(slot + ID)]
        for _ in range(count):
            self.tap(prefix + "start", 45)
            seen.append(self.byte(slot + ID))
        self.out(
            f"P{side} presses {' '.join(f'{i:02x}' for i in seen)}: {self.slots()}"
        )
        return seen

    def pick(self, classic: bool, side: int = 1) -> None:
        """Bison cell; classic = 3 presses when poked (2 in the control)."""
        self.cell(0x0A, side)
        count = 3 if classic and self.poke else 2
        seen = self.presses(count, side)
        if classic and not self.poke:
            self.advance(52)  # The poked run's third press: keep the frames matched.
        mark = self.byte((P1, P2)[side - 1] + MARK)
        want_mark = 1 if classic and self.poke else 0
        self.check(
            f"P{side} pick 1E mark {want_mark:02x}",
            seen[-1] == 0x1E and mark == want_mark,
            f"(id {seen[-1]:02x} mark {mark:02x})",
        )

    # -- fights
    def live(self, tag: str, classic: int | None) -> None:
        """At a live round: hooks, slots, palette, screenshot."""
        self.verify_player()
        self.out(f"live {tag} frame {self.frame} main {self.main()} {self.slots()}")
        self.palette(tag)
        self.snap(tag)
        for side, slot in ((1, P1), (2, P2)):
            if self.byte(slot + ID) != 0x1E:
                continue
            d2 = self.byte(slot + D2)
            mark = self.byte(slot + MARK)
            if classic == side and self.poke:
                self.check(
                    f"P{side} classic: mark 01, +0xD2 02",
                    (mark, d2) == (1, 2),
                    f"(mark {mark:02x} d2 {d2:02x})",
                )
            else:
                self.check(
                    f"P{side} Alpha: mark 00, +0xD2 00",
                    (mark, d2) == (0, 0),
                    f"(mark {mark:02x} d2 {d2:02x})",
                )

    def to_live(self, limit: int = 4000) -> bool:
        ok = self.until(ACTIVE, limit, 5)
        self.advance(30)
        return ok

    def confirm_training(self) -> bool:
        for _ in range(6):
            self.tap("x", 70)
        ok = self.until(TRAINING_MENU, 3000)
        self.advance(120)
        self.tap("a", 120)  # NORMAL MODE.
        return ok and self.to_live()

    def x_of(self, slot: int) -> int:
        return struct.unpack(">h", self.bus(slot + 0x10, 2))[0]

    def press(self, names: str, frames: int) -> None:
        self.keys(names, 1)
        self.advance(frames)
        self.keys(names, 0)
        self.advance(1)

    def hits(self, count: int, side: int = 1) -> int:
        """Walk to the other fighter and hit it COUNT times (P1 Z, P2 C)."""
        me, them = (P1, P2) if side == 1 else (P2, P1)
        prefix, button = ("", "z") if side == 1 else ("2", "2c")
        landed = 0
        for _ in range(count):
            for _ in range(40):
                x1, x2 = self.x_of(me), self.x_of(them)
                if abs(x2 - x1) <= CLOSE:
                    break
                self.press(prefix + ("right" if x2 > x1 else "left"), 4)
            before = self.bus(them + 4, 4)
            self.press(button, 4)
            self.advance(6)
            landed += self.bus(them + 4, 4) != before
            self.advance(34)
        self.out(
            f"P{side} hits {count}, other side's action changed {landed}: "
            f"{self.slots()}"
        )
        return landed

    def moves(self, tag: str) -> dict[str, list]:
        sys.path.insert(0, str(HERE))
        sys.path.insert(0, str(ROOT / "research/experiments/EXP-0041"))
        from meter_probe import brightness

        result: dict[str, list] = {}
        for name, seq in (*MOVES.items(), ("cc", None)):
            x1, x2 = self.x_of(P1), self.x_of(P2)
            toward = "right" if x2 > x1 else "left"
            away = "left" if toward == "right" else "right"
            self.out(f"move {name} start x {x1} {x2}: {self.slots()}")
            if seq is None:
                self.advance(30)
                self.press(CUSTOM, 4)
            else:
                self.advance(2)
                for item in seq.split(","):
                    keys, _, frames = item.partition(":")
                    keys = "+".join(
                        {"toward": toward, "away": away}.get(k, k)
                        for k in keys.split("+")
                    )
                    self.press(keys, int(frames))
            rows, shades = [], []
            for f in range(61):
                if f % 6 == 0:
                    shades.append(brightness(self.snap(f"{tag}-{name}-f{f:02d}")))
                if f in (6, 20, 40):
                    rows.append(
                        (
                            f,
                            self.x_of(P1),
                            self.bus(P1 + 4, 4).hex(),
                            self.word(P1 + METER),
                        )
                    )
                self.advance(1)
            for f, x, action, meter in rows:
                self.out(
                    f"move {name} f{f:02d} x {x} action {action} meter {meter:04x}"
                )
            self.out(f"move {name} brightness {shades}")
            result[name] = [rows, shades]
            self.advance(120 if seq else 180)
        return result

    def gauge_menu(self, setting: int) -> None:
        """Pause, MENU, GAUGE row to ``setting`` with left/right, NORMAL MODE."""
        self.tap("start", 30)
        for _ in range(2):
            self.tap("down", 15)
        self.tap("a", 60)
        self.check("training menu", self.until(TRAINING_MENU, 600))
        self.advance(60)
        for _ in range(10):
            if self.byte(GAUGE_CURSOR) == GAUGE_ROW:
                break
            self.tap("down", 20)
        taps = []
        for _ in range(4):
            have = self.byte(GAUGE_SETTING)
            if have == setting:
                break
            taps.append("right" if have < setting else "left")
            self.tap(taps[-1], 20)
        got = self.byte(GAUGE_SETTING)
        self.out(
            f"gauge menu: cursor {self.byte(GAUGE_CURSOR)} taps {' '.join(taps) or '-'}"
            f" setting {got} (LEVEL{got + 1}) frame {self.frame}"
        )
        self.check(f"menu GAUGE LEVEL{setting + 1}", got == setting, f"({got})")
        self.snap(f"{self.phase}-menu")
        for _ in range(10):
            if self.byte(GAUGE_CURSOR) == 0:
                break
            self.tap("up", 20)
        self.tap("a", 120)  # NORMAL MODE.
        self.check("live round", self.to_live())

    def refill(self, alpha: bool, tag: str) -> None:
        """Training refill at GAUGE LEVEL2, LEVEL3, then LEVEL1 (the menu default),
        set in the Training menu. P1's meter is set to 0 by a route poke, then
        240 frames (0x90 at +1 a frame takes 144). Alpha must stop at
        refill_cap(setting); classic must stay 0000."""
        for setting in (1, 2, 0):
            self.begin(f"{tag}-refill{setting + 1}", classic=self.classic)
            self.gauge_menu(setting)
            self.set_pcs({REFILL_ENTRY: "refill-entry"})
            self.route_write(P1 + METER, b"\0\0", "P1 meter 0 before the refill")
            seen = []
            for _ in range(8):
                self.advance(30)
                seen.append(self.word(P1 + METER))
            self.drain()
            self.set_pcs({})
            p1, p2 = seen[-1], self.word(P2 + METER)
            self.out(
                f"refill LEVEL{setting + 1}: P1 meter every 30 frames "
                f"{' '.join(f'{v:x}' for v in seen)}; P2 meter {p2:04x}"
            )
            self.snap(f"{self.phase}")
            if alpha:
                cap = refill_cap(setting)
                self.check(
                    f"Alpha refills to {cap:02X} at LEVEL{setting + 1}",
                    p1 == cap and max(seen) == cap,
                    f"({p1:04x})",
                )
            else:
                self.check(f"classic stays 0000 at LEVEL{setting + 1}", max(seen) == 0)

    def arcade_rounds(
        self, plan: list[str], classic: int | None, tag: str, current: bool = False
    ) -> list[tuple]:
        """Play rounds by plan ('win' = P2 life and timer to 1, 'lose' = P1 life 1).
        CURRENT: the first plan item ends the round already live."""
        done: list[tuple] = []
        start = self.frame
        while len(done) < len(plan):
            if self.frame - start > 40000:
                raise SystemExit("arcade budget")
            main = self.main()
            if main == ACTIVE:
                ids = (self.byte(P1 + ID), self.byte(P2 + ID), self.byte(ROUND))
                fresh = self.word(P1 + LIFE) == 0x90 and self.word(P2 + LIFE) == 0x90
                fresh = fresh or (current and not done)
                if fresh and (not done or done[-1][3] < self.frame - 200):
                    n = len(done) + 1
                    self.advance(20)
                    self.live(f"{tag}-round{n}", classic)
                    side_id = self.byte((P1, P2)[classic - 1] + ID) if classic else 0
                    if classic and self.poke and side_id == 0x1E:
                        self.green_check(classic, True)
                    elif classic and self.poke:
                        self.out(f"round {n}: P{classic} is {side_id:02x}, not 1E")
                    finish = plan[n - 1]
                    self.out(
                        f"round {n} ids {ids[0]:02x} {ids[1]:02x} "
                        f"round byte {ids[2]} {finish}"
                    )
                    if finish == "win":
                        self.route_write(P2 + LIFE, b"\0\x01\0\x01", "CPU life 1")
                        self.route_write(TIMER, b"\x01", "timer 1: time over")
                    else:
                        self.route_write(P1 + LIFE, b"\0\x01\0\x01", "P1 life 1")
                        self.route_write(TIMER, b"\x01", "timer 1: time over")
                    done.append((ids, finish, n, self.frame))
                    self.advance(60)
                    continue
            self.advance(15)
        return done


# ---------------------------------------------------------------- chains


def boot(s: Session) -> None:
    """Cold boot to Mode Select. No input before the title; Start is pressed on
    the first title frame seen at a 5-frame poll from frame 1200, so a poked
    run and its control press at the same frames."""
    s.begin("boot")
    s.check("attached before frame 1200", s.frame < 1200, f"(frame {s.frame})")
    s.advance(max(0, 1200 - s.frame))
    s.check("title", s.until((2, 1, 0, 0), 2000, 5), f"(frame {s.frame} {s.main()})")
    s.poke_group("0.BIN", "title: 0.BIN resident")
    s.tap("start", 120)
    s.tap("start", 6)
    s.check("mode select", s.until(MODESELECT, 600))


def leg_e(s: Session) -> None:
    """Arcade P1: fight 1 won, fight 2 lost, continue with no press (E+), game over."""
    s.begin("E-entry")
    s.enter("arcade")
    s.check("roster", s.roster())
    s.entered("arcade")
    s.begin("E-pick")
    s.advance(60)
    s.pick(classic=True)
    s.snap("E-pick")
    for rest in (70, 70, 6):
        s.tap("x", rest)
    s.out(f"E confirmed: {s.slots()}")
    s.begin("E-fight1", classic=1)
    s.until(ACTIVE, 4000, 5)
    s.advance(20)
    s.cram_check("E-fight1-live")
    s.arcade_rounds(["win", "win"], 1, "E-fight1")
    s.begin("E-fight2", classic=1)
    s.arcade_rounds(["lose", "lose"], 1, "E-fight2")
    s.begin("E-continue", classic=1)
    # Start once on the continue screen, then wait for the roster with no press.
    s.check("continue screen", s.until(lambda m: m[:2] == (1, 3), 3000))
    s.advance(30)
    for _ in range(40):  # Start until the continue screen takes it (once).
        s.tap("start", 24)
        if s.main()[:2] != (1, 3):
            break
    s.out(f"continue taken frame {s.frame} main {s.main()}")
    s.check("continue roster", s.roster(4000))
    s.advance(60)
    s.out(f"E+ continue roster, no press: {s.slots()}")
    s.snap("Eplus-roster")
    for rest in (70, 70, 6):
        s.tap("x", rest)
    s.out(f"E+ confirmed with no press: {s.slots()}")
    again = s.byte(P1 + ID) == 0x1E and s.byte(P1 + MARK) == 1
    s.out(f"E+ picked id {s.byte(P1 + ID):02x} mark {s.byte(P1 + MARK):02x}")
    s.begin("E-fight3", classic=1 if again else None)
    s.arcade_rounds(["lose", "lose"], 1 if again else None, "E-fight3")
    s.begin("E-gameover", classic=1 if again else None)
    s.check("continue screen", s.until(lambda m: m[:2] == (1, 3), 3000))
    s.out(f"game over countdown, no input: {s.slots()}")
    s.until(lambda m: m[:2] == (1, 7), 6000)
    s.out(f"game over screen: {s.slots()}")
    s.save("gameover")
    s.check("title", s.until(lambda m: m[0] == 2, 3000))
    s.out(f"title after the classic game: {s.slots()}")
    s.check("mode select", s.to_modeselect())


def leg_a(s: Session, tag: str, refill: bool = True, hits: int = 20) -> None:
    """Training P1 classic Cammy (control: Alpha), from a roster already poked."""
    s.begin(f"{tag}-pick")
    s.advance(60)
    s.pick(classic=True)
    s.snap(f"{tag}-pick")
    s.begin(f"{tag}-fight", classic=1)
    s.check("live round", s.confirm_training())
    s.live(f"{tag}-live", 1)
    s.green_check(1, s.poke)
    s.cram_check(f"{tag}-live")
    s.hits(hits)
    s.snap(f"{tag}-hits")
    if refill:
        s.moves(tag)
        s.refill(not s.poke, tag)
    s.palette(f"{tag}-end")
    s.save(f"{tag}-end")


def leg_d(s: Session) -> None:
    """After A: CHARACTER CHANGE, two presses (Alpha): blue, gauge, meter."""
    s.begin("D-roster")
    s.tap("start", 30)
    for _ in range(2):
        s.tap("down", 15)
    s.tap("a", 60)  # MENU
    s.check("training menu", s.until(TRAINING_MENU, 600))
    s.advance(60)
    for _ in range(2):
        s.tap("down", 15)
    s.out(f"D CHARACTER CHANGE: {s.slots()}")
    s.tap("a", 6)
    s.check("roster", s.roster())
    s.out(f"D roster: {s.slots()}")
    s.advance(60)
    s.cell(0x0A)
    seen = s.presses(2)
    mark = s.byte(P1 + MARK)
    s.check("D pick 1E mark 00", seen[-1] == 0x1E and mark == 0, f"(mark {mark:02x})")
    s.snap("D-pick")
    s.begin("D-fight")
    s.check("live round", s.confirm_training())
    s.live("D-live", None)
    s.green_check(1, False)
    before = s.word(P1 + METER)
    s.hits(10)
    after = s.word(P1 + METER)
    s.check("D meter gain works", after > before, f"({before:04x} -> {after:04x})")
    s.snap("D-hits")
    s.refill(True, "D")
    s.save("D-end")


def training_roster(s: Session) -> None:
    """Pause, MENU, CHARACTER CHANGE: back to the Training roster (poked)."""
    s.tap("start", 30)
    for _ in range(2):
        s.tap("down", 15)
    s.tap("a", 60)
    s.check("training menu", s.until(TRAINING_MENU, 600))
    s.advance(60)
    for _ in range(2):
        s.tap("down", 15)
    s.out(f"CHARACTER CHANGE: {s.slots()}")
    s.tap("a", 6)
    s.check("roster", s.roster())


def training_entry(s: Session, tag: str) -> None:
    s.begin(f"{tag}-entry")
    s.enter("training")
    s.check("roster", s.roster())
    s.entered("training")


def versus_pick(s: Session, p2_classic: bool, bison: bool = False) -> None:
    """Both sides on the CAMMY row. P2 classic: Form A mark poke before the confirm.

    The Versus list is not SELECT.Z (OPENING.Z is resident at 0x06068000 and
    0.BIN writes +0xA2), so no Form B selection hook runs there; the Versus
    selection route waits on the CAMMY-row design. BISON: P2 first presses
    Start four times on the Bison row (stock: 0A 18 0A 18 0A, no 1E).
    """
    if bison:
        for _ in range(30):
            if s.byte(P2 + ID) == 0x0A:
                break
            s.tap("2down", 12)
        seen = s.presses(4, side=2)
        s.snap("Cplus-bison-row")
        s.check(
            "Versus Bison row stock, no 1E",
            seen == [0x0A, 0x18, 0x0A, 0x18, 0x0A],
            " ".join(f"{i:02x}" for i in seen),
        )
    for side in (1, 2):
        slot, prefix = (P1, "") if side == 1 else (P2, "2")
        for _ in range(30):
            if s.byte(slot + ID) == 0x1E:
                break
            s.tap(prefix + "down", 12)
        s.out(f"P{side} row {s.byte(slot + ID):02x}: {s.slots()}")
    s.out(
        f"SELECT.Z resident: {s.bus(0x06066000, 4) == SELECT_SIG}; "
        f"0x06066000 {s.bus(0x06066000, 4).hex()} "
        f"0x06068000 {s.bus(0x06068000, 4).hex()}"
    )
    if p2_classic and s.poke:
        old = s.bus(P2 + MARK, 1)
        s.agent.bus_write(P2 + MARK, b"\x01")
        s.out(
            f"poke Form A P2 mark {P2 + MARK:08X} old {old.hex()} new 01 frame "
            f"{s.frame} main {s.main()} (the per-side mark, set before the round "
            f"init; the Versus selection route is pending the CAMMY-row design)"
        )
    s.snap("C-list")
    for name, rest in (
        ("a", 20),
        ("2a", 120),
        ("a", 20),
        ("2a", 20),
        ("a", 20),
        ("2a", 20),
        ("a", 60),
    ):
        s.tap(name, rest)
    s.out(f"versus confirmed: {s.slots()}")
    s.check("stage select", s.until((1, 1, 3, 0), 600))
    s.tap("down", 12)
    s.tap("a", 6)


def leg_c(
    s: Session,
    tag: str,
    p2_classic: bool,
    entry: bool = False,
    quit: bool = False,
    bison: bool = False,
) -> None:
    """Versus mirror: P1 Alpha Cammy, P2 classic (mark set in RAM) or Alpha."""
    s.begin(f"{tag}-pick")
    ok = s.until(lambda m: m[:2] == (1, 1) and m[2] >= 1, 3000)
    s.advance(120)
    s.check("versus list", ok)
    if entry:
        s.entered("versus")
    versus_pick(s, p2_classic, bison)
    classic = 2 if p2_classic and s.poke else None
    s.begin(f"{tag}-fight", classic=classic)
    s.check("live", s.until(ACTIVE, 4000, 5))
    s.advance(20)
    s.live(f"{tag}-live", classic)
    s.green_check(2, bool(classic))
    s.green_check(1, False)
    s.hits(5, side=1)
    s.hits(5, side=2)
    s.snap(f"{tag}-hits")
    p1, p2 = s.word(P1 + METER), s.word(P2 + METER)
    s.check("P1 Alpha meter rose", p1 > 0, f"({p1:04x})")
    if classic:
        s.check("P2 classic meter 0000", p2 == 0, f"({p2:04x})")
    else:
        s.check("P2 Alpha meter rose", p2 > 0, f"({p2:04x})")
    if p2_classic:
        alpha_counter(s, tag, classic)
    if quit:
        s.begin(f"{tag}-quit", classic=classic)
        s.quit(training=False)
        return
    s.arcade_rounds(["lose", "lose"], classic, tag, current=True)
    s.out(f"{tag} match over: {s.slots()}")


def alpha_counter(s: Session, tag: str, classic: int | None) -> None:
    """P2 builds meter with ten whiffed Cannon Spikes, then blocks P1's Z and
    inputs the Alpha Counter (twice: 1 and 9 frames after the press). Classic
    P2 must not counter; the matched Alpha control must."""
    s.begin(f"{tag}-counter", classic=classic)
    s.set_pcs(COUNTER_NAMED)
    for _ in range(10):
        x1, x2 = s.x_of(P1), s.x_of(P2)
        toward = "2left" if x1 < x2 else "2right"
        for keys in (toward, "2down", "2down+" + toward, "2down+" + toward + "+2c"):
            s.press(keys, 4)
        s.advance(60)
    s.out(f"counter meter built: {s.slots()}")
    fired = 0
    for n, gap in enumerate((1, 9), 1):
        for _ in range(60):
            if abs(s.x_of(P2) - s.x_of(P1)) <= 50:
                break
            s.press("right" if s.x_of(P2) > s.x_of(P1) else "left", 4)
        s.advance(40)
        away = "2right" if s.x_of(P2) > s.x_of(P1) else "2left"
        m0, l0 = s.word(P2 + METER), s.word(P1 + LIFE)
        s.out(
            f"counter try {n} gap {gap} frame {s.frame}: P2 life "
            f"{s.word(P2 + LIFE):04x} action {s.bus(P2 + ACTION, 4).hex()}; {s.slots()}"
        )
        s.keys(away, 1)
        s.press("z", 4)
        s.advance(gap)
        s.keys(away, 0)
        for keys in (away, "2down+" + away, "2down+2c"):
            s.press(keys, 2)
        for f in range(0, 40):
            if f % 4 == 0:
                s.snap(f"{tag}-counter{n}-f{f:02d}")
            s.advance(1)
        m1, l1 = s.word(P2 + METER), s.word(P1 + LIFE)
        hit = counter_fired(m0, m1, l0, l1)
        fired += hit
        s.out(
            f"counter try {n}: P2 meter {m0:04x} -> {m1:04x}, P1 life {l0:04x} -> "
            f"{l1:04x}, P2 life {s.word(P2 + LIFE):04x} action "
            f"{s.bus(P2 + ACTION, 4).hex()} ({'counter' if hit else 'no counter'})"
        )
        s.advance(60)
    if classic:
        s.check("classic Alpha Counter fails", fired == 0, f"({fired} of 2)")
        s.check("classic meter 0000", s.word(P2 + METER) == 0)
    else:
        s.check("Alpha Cammy Alpha Counter fires", fired > 0, f"({fired} of 2)")
    s.drain()
    s.set_pcs({})


def versus_confirm(s: Session) -> None:
    """Both sides confirm (kick), MODE and SPEED rows, stage select: RYU."""
    for name, rest in (
        ("a", 20),
        ("2a", 120),
        ("a", 20),
        ("2a", 20),
        ("a", 20),
        ("2a", 20),
        ("a", 60),
    ):
        s.tap(name, rest)
    s.out(f"versus confirmed: {s.slots()}")
    s.check("stage select", s.until((1, 1, 3, 0), 600))
    s.tap("down", 12)
    s.tap("a", 6)


def to_row(s: Session, side: int, want: int, key: str = "down") -> None:
    slot, prefix = (P1, "") if side == 1 else (P2, "2")
    for _ in range(30):
        if s.byte(slot + ID) == want:
            break
        s.tap(prefix + key, 12)
    s.out(f"P{side} row {s.byte(slot + ID):02x}: {s.slots()}")


def chain_versus(s: Session) -> None:
    """C+ re-run with the Versus hook (Task 4b V1-V3 with H1-H4). Versus: P2
    on the Bison row, four Start presses (stock cycle, no 1E); both sides on
    the CAMMY row, P2 one Start press (poked: classic, mark 01 from V3); a
    two-round match; back on the list P2 moves off the CAMMY row and back
    with no press (must be Alpha: mark 00, blue, gauge); a live round; Quit."""
    boot(s)
    s.begin("Cr-entry")
    s.enter("versus")
    s.begin("Cr-pick")
    ok = s.until(lambda m: m[:2] == (1, 1) and m[2] >= 1, 3000)
    s.advance(120)
    s.check("versus list", ok)
    s.entered("versus")
    to_row(s, 2, 0x0A)
    seen = s.presses(4, side=2)
    s.snap("Cr-bison-row")
    s.check(
        "Versus Bison row stock, no 1E",
        seen == [0x0A, 0x18, 0x0A, 0x18, 0x0A],
        " ".join(f"{i:02x}" for i in seen),
    )
    to_row(s, 1, 0x1E)
    to_row(s, 2, 0x1E)
    seen = s.presses(1, side=2)
    s.advance(30)
    mark, want = s.byte(P2 + MARK), int(s.poke)
    s.check(
        f"P2 CAMMY row one press: 1E mark {want:02x}",
        (seen[-1], s.byte(P2 + ID), mark) == (0x1E, 0x1E, want),
        f"(id {s.byte(P2 + ID):02x} mark {mark:02x})",
    )
    s.out(f"P2 list record {s.bus(0x060635B6, 16).hex()}")
    s.snap("Cr-list")
    versus_confirm(s)
    classic = 2 if s.poke else None
    s.begin("Cr-fight", classic=2)
    s.check("live", s.until(ACTIVE, 4000, 5))
    s.advance(20)
    s.live("Cr-live", classic)
    s.green_check(2, bool(classic))
    s.green_check(1, False)
    s.hits(5, side=1)
    s.hits(5, side=2)
    s.snap("Cr-hits")
    p1, p2 = s.word(P1 + METER), s.word(P2 + METER)
    s.check("P1 Alpha meter rose", p1 > 0, f"({p1:04x})")
    if classic:
        s.check("P2 classic meter 0000", p2 == 0, f"({p2:04x})")
    else:
        s.check("P2 Alpha meter rose", p2 > 0, f"({p2:04x})")
    s.arcade_rounds(["lose", "lose"], classic, "Cr", current=True)
    s.out(f"Cr match over: {s.slots()}")
    s.begin("Cr2-pick")
    ok = s.until(lambda m: m[:2] == (1, 1) and m[2] >= 1, 4000)
    s.advance(120)
    s.check("back on the versus list", ok, f"({s.main()})")
    s.out(f"list on return: {s.slots()}; P2 record {s.bus(0x060635B6, 16).hex()}")
    s.snap("Cr2-return")
    s.tap("2up", 12)  # Off the CAMMY row and back: a pick with no press.
    s.tap("2down", 12)
    s.advance(30)
    s.out(f"P2 back on the CAMMY row, no press: {s.slots()}")
    s.check(
        "P2 CAMMY row no press: 1E mark 00",
        (s.byte(P2 + ID), s.byte(P2 + MARK)) == (0x1E, 0),
        f"(id {s.byte(P2 + ID):02x} mark {s.byte(P2 + MARK):02x})",
    )
    s.snap("Cr2-list")
    versus_confirm(s)
    s.begin("Cr2-fight")
    s.check("live", s.until(ACTIVE, 4000, 5))
    s.advance(20)
    s.live("Cr2-live", None)
    s.green_check(2, False)
    words = struct.unpack(">5H", s.bus(SHADOW + 0xD70, 10))
    s.out(
        f"P2 colours 8-C (shadow 0xD70, where leg C's classic P2 had G2) "
        f"{''.join(f'{w:04X}' for w in words)}{' =blue' if words == BLUE else ''}"
    )
    s.check("P2 colours 8-C blue", words == BLUE)
    s.cram_check("Cr2-live")
    before = s.word(P2 + METER)
    s.hits(5, side=2)
    after = s.word(P2 + METER)
    s.check("P2 Alpha meter rose", after > before, f"({before:04x} -> {after:04x})")
    s.snap("Cr2-hits")
    s.begin("Cr2-quit")
    s.quit(training=False)


def leg_short(s: Session, tag: str) -> None:
    """Training: classic pick, a live round, 3 hits, Quit (the classic game before
    the next mode entry)."""
    leg_a(s, tag, refill=False, hits=3)
    s.begin(f"{tag}-quit", classic=1)
    s.quit(training=True)


def chain_main(s: Session) -> None:
    boot(s)
    leg_e(s)
    training_entry(s, "A")
    leg_a(s, "A")
    leg_d(s)
    s.begin("A2-roster")
    training_roster(s)
    leg_a(s, "A2", refill=False, hits=5)
    s.begin("A2-quit", classic=1)
    s.quit(training=True)
    s.begin("C-entry")
    s.enter("versus")
    leg_c(s, "C", True, entry=True, quit=True)
    training_entry(s, "T2")
    leg_short(s, "T2")
    s.begin("S-entry")
    s.enter("survival")
    s.check("roster", s.roster())
    s.entered("survival")
    s.advance(60)
    for rest in (70, 70, 6):
        s.tap("x", rest)
    s.begin("S-fight")
    s.check("live", s.to_live())
    s.live("S-live", None)
    s.quit(training=False)
    training_entry(s, "T3")
    leg_short(s, "T3")
    s.begin("K-entry")
    s.enter("akuma")
    s.check("roster", s.roster())
    s.entered("akuma")
    s.advance(60)
    for rest in (70, 70, 6):
        s.tap("x", rest)
    s.begin("K-fight")
    s.check("live", s.to_live())
    s.live("K-live", None)


def chain_training(s: Session) -> None:
    boot(s)
    training_entry(s, "A")
    leg_a(s, "A")
    leg_d(s)


def chain_challenger(s: Session) -> None:
    """Arcade: P1 Alpha Cammy; P2 challenger picks classic (control: Alpha),
    mirror match, P2 loses both rounds and goes back to the CPU."""
    boot(s)
    s.begin("G-entry")
    s.enter("arcade")
    s.check("roster", s.roster())
    s.entered("arcade")
    s.advance(60)
    s.cell(0x0A)
    s.presses(2)
    for rest in (70, 70, 6):
        s.tap("x", rest)
    s.begin("G-fight0")
    s.check("live", s.to_live())
    s.live("G-p1-live", None)
    s.begin("G-join")
    s.tap("2start", 30)
    s.check("challenger roster", s.roster(3000))
    s.advance(30)
    s.pick(classic=True, side=2)
    s.snap("G-p2-pick")
    for _ in range(3):
        s.tap("2a", 70)
    s.snap("G-p2-confirmed")
    s.tap("x", 70)  # P1's SPEED box is open on the challenger roster too.
    classic = 2 if s.poke else None
    s.begin("G-mirror", classic=classic)
    s.check("live", s.until(ACTIVE, 4000, 5))
    s.advance(20)
    s.live("G-mirror-live", classic)
    s.green_check(2, s.poke)
    s.green_check(1, False)
    s.cram_check("G-mirror-live")
    s.hits(5, side=1)
    s.hits(5, side=2)
    s.snap("G-mirror-hits")
    p1, p2 = s.word(P1 + METER), s.word(P2 + METER)
    s.check("P1 Alpha meter rose", p1 > 0, f"({p1:04x})")
    if s.poke:
        s.check("P2 classic meter 0000", p2 == 0, f"({p2:04x})")
    else:
        s.check("P2 Alpha meter rose", p2 > 0, f"({p2:04x})")
    s.arcade_rounds(["win", "win"], classic, "G-mirror", current=True)
    s.begin("G-next")
    s.out(f"P2 lost the challenge: {s.slots()}")

    def next_round(m: tuple) -> bool:
        seen = s.counts.get(("G-next", "round-init-seen"), 0)
        return m == ACTIVE and seen >= 2

    s.check("next live round", s.until(next_round, 12000, 5))
    s.advance(20)
    s.live("G-next-live", None)
    p2_id, p2_mark = s.byte(P2 + ID), s.byte(P2 + MARK)
    s.check(
        "next CPU round: P2 mark 00",
        p2_mark == 0,
        f"(P2 id {p2_id:02x} mark {p2_mark:02x})",
    )


def chain_attract(s: Session, state: Path) -> None:
    """Leg F: from a live classic Arcade round (E-fight1-live): lose both rounds,
    no continue, game over; then the title and attract for 20,000 frames."""
    s.load(state)
    s.poke_group("0.BIN", "after restore")
    s.begin("F-lose", classic=1 if s.poke else None)
    s.out(f"restored: {s.slots()}")
    s.arcade_rounds(["lose", "lose"], 1 if s.poke else None, "F-lose")
    s.check("continue screen", s.until(lambda m: m[:2] == (1, 3), 3000))
    s.check("game over", s.until(lambda m: m[:2] == (1, 7), 6000))
    s.out(f"game over, classic game with no continue: {s.slots()}")
    s.begin("F-attract")
    s.out(f"start: {s.slots()}")
    start, shots = s.frame, 0
    while s.frame - start < 20000:
        s.advance(15)
        if s.counts.get(("F-attract", "round-init-seen")):
            s.out(f"attract round init: {s.slots()}")
            s.snap("F-round-init")
            break
        if (s.frame - start) // 2500 > shots:
            shots += 1
            s.snap(f"F-{s.frame}")
    s.out(f"end frame {s.frame} main {s.main()}: {s.slots()}")


def main() -> None:
    args = sys.argv[1:]
    if len(args) < 3:
        raise SystemExit(__doc__.split("\n\n")[1])
    run, label, chain = Path(args[0]).resolve(), args[1], args[2]
    control = "--control" in args
    state = Path(args[args.index("--from") + 1]).resolve() if "--from" in args else None
    s = Session(run, label, poke=not control, vhooks=chain == "versus")
    s.out(f"chain {chain} {'control (no pokes)' if control else 'Form B pokes'}")
    s.arm()
    if chain == "main":
        chain_main(s)
    elif chain == "training":
        chain_training(s)
    elif chain == "attract":
        chain_attract(s, state)
    elif chain == "challenger":
        chain_challenger(s)
    elif chain == "versus":
        chain_versus(s)
    else:
        raise SystemExit(f"unknown chain {chain}")
    s.end_phase()
    s.tsv.close()
    s.out(f"done frame {s.frame} failures {len(s.failures)}: {'; '.join(s.failures)}")


if __name__ == "__main__":
    main()

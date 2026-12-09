"""Versus CAMMY-row legs for CAM-014 Task 4b (EXP-0047 Part 4b).

usage: versus_leg.py RUN-DIR LABEL probe|proof|alt MODESELECT.mc0 [--control]

RUN-DIR is an EXP-0028 ``launch.sh`` run of the default image (no cart).
Every leg restores MODESELECT.mc0 (cursor on ARCADE), moves down to VERSUS
and confirms with A.

``probe``  No pokes. Logs which select code runs on the Versus list (the
           SELECT.Z chooser, the list setups, the form function's Start
           branch, the slot clears), the list records, and what a Start
           press does on the Ryu and CAMMY rows; then a match to a live
           round, ended by route pokes, and the screen that follows.
``alt``    As ``proof``'s pokes (V1b included), plus 0x06046311 = 01 at
           Mode Select so P2 reads the alternate table 0x06047B90. P1 Ryu
           one press (main table: 1B); the P2 cursor walked 22 rows up and
           down (the CAMMY row is capped off); P2 Ryu one press (no form);
           P2's row forced to 12 by poke, one press (V1b classic); live
           round and exchanges.
``proof``  Without ``--control``: V1-V3 (versus_hooks.py) and H3b
           (design_hooks.py) are written into 0.BIN at Mode Select, and H2,
           H4 and H3a into PLAYER.Z by ``onhit`` at the round-init entry
           0x0607616E. With ``--control``: the same inputs, no pokes.
           Match 1: P1 on the CAMMY row, one Start press, then off the row
           and back (no press); P2 on the CAMMY row, one Start press. Both
           confirm with X (punch: palette variant 0). Live round: both
           sides' ID, mark, +0xD2 and buffer colours 8-C; then six
           exchanges (P1 Z, P2 heavy kick) with both meter words sampled.
           Rounds end by route pokes (P2 life 1, timer 1). Match 2: P1
           three presses on the CAMMY row; P2 the Ryu row, one press (stock
           form 1B). Match 3, back on the list: both sides' memory; then P1
           off the CAMMY row and back, no press; live round and exchanges.

Output: every poke (address, old, new, frame, purpose), CHECK lines, the
named PCs with frames, per-phase counts of the new code's PCs, and
screenshots ``LABEL-*.png`` in RUN-DIR.
"""

from __future__ import annotations

import struct
import sys
from collections import Counter
from importlib import import_module
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
sys.path.insert(0, str(ROOT))
import pads  # noqa: E402

vh = import_module("research.experiments.EXP-0047.versus_hooks")

SLOTS = {1: 0x0604F584, 2: 0x0604F984}
RECORD = {1: 0x060635A6, 2: 0x060635B6}  # Versus list records (16 bytes)
ID, METER, D2, MARK = 0xA2, 0xBE, 0xD2, 0x11F
BUFFER8 = {1: 0x0609F2B2, 2: 0x0609F312}
GREEN = bytes.fromhex("AB08A2869A0491828900")
MAIN = 0x0604F364
SELECT_SIG = (0x06066000, bytes.fromhex("D03DD23E"))
FLAGS = 0x060635A5
ALT_FLAG = 0x06046310  # per side; saved option bytes 0x2A/0x2B of 0x060462E6
ROUND_INIT = 0x0607616E

NAMED = {  # logged with frame and registers
    0x06068F9A: "SELECT.Z chooser",
    0x06014C84: "list setup (mode)",
    0x06014E28: "list setup (substate 0)",
    0x06015520: "form fn Start branch",
    0x0601BF2E: "slot clear (whole)",
    0x0601BB58: "slot tail clear caller",
    0x0601BF72: "slot tail clear",
    ROUND_INIT: "round-init entry",
}
COUNTED = {
    0x060155D2: "join (every choosing frame)",
    0x0601550C: "alternate table 0x06047B90 chosen",
}
NEW = {
    0x0600B9A4: "V3 cave",
    0x06076526: "H2 round-init cave",
    0x0600BBA0: "H3b gain cave",
}


class Leg:
    def __init__(self, run: Path, label: str, poke: bool):
        self.run, self.label, self.poke = run, label, poke
        self.pad = pads.Pad(run)
        self.agent = self.pad.agent
        self.counts: Counter = Counter()
        self.phase = "boot"
        self.failures: list[str] = []
        self.alt = False

    def out(self, text: str) -> None:
        print(f"{self.label} {text}", flush=True)

    def check(self, what: str, passed: bool, detail: str = "") -> None:
        self.out(f"CHECK {self.phase} {what}: {'pass' if passed else 'FAIL'} {detail}")
        if not passed:
            self.failures.append(f"{self.phase} {what}")

    def bus(self, address: int, size: int) -> bytes:
        return self.agent.bus_read(address, size)

    def frame(self) -> int:
        return int(self.agent.status()["frame"])

    def main(self) -> tuple[int, ...]:
        return struct.unpack(">4H", self.bus(MAIN, 8))

    def advance(self, frames: int) -> None:
        while frames > 0:
            step = min(frames, 60)
            self.pad.advance(step)
            frames -= step
            self.drain()

    def tap(self, names: str, rest: int = 15) -> None:
        self.pad.keys(names, 1)
        self.advance(6)
        self.pad.keys(names, 0)
        self.advance(1 + rest)

    def until(self, want: tuple[int, ...], limit: int, step: int = 15) -> bool:
        for _ in range(0, limit, step):
            if self.main() == want:
                return True
            self.advance(step)
        return self.main() == want

    def snap(self, name: str) -> None:
        path = self.run / f"{self.label}-{name}.png"
        n = 1
        while path.exists():
            n += 1
            path = self.run / f"{self.label}-{name}-{n}.png"
        self.agent.screenshot(path)
        self.out(f"snap {path.name} frame {self.frame()}")

    def side(self, n: int) -> dict[str, int | str]:
        slot = SLOTS[n]
        data = self.bus(slot, 0x120)
        rec = self.bus(RECORD[n], 16)
        return {
            "id": data[ID],
            "mark": data[MARK],
            "d2": data[D2],
            "meter": struct.unpack_from(">H", data, METER)[0],
            "row": rec[1],
            "count": rec[14],
            "rec": rec.hex(),
            "buf": self.bus(BUFFER8[n], 10).hex(),
        }

    def show(self, what: str) -> dict[int, dict]:
        sides = {n: self.side(n) for n in (1, 2)}
        text = " | ".join(
            f"P{n} id {s['id']:02x} mark {s['mark']:02x} d2 {s['d2']:02x} "
            f"meter {s['meter']:04x} row {s['row']:02x} count {s['count']:02x}"
            for n, s in sides.items()
        )
        self.out(f"{what} frame {self.frame()} main {self.main()} {text}")
        return sides

    # -- events
    def arm(self) -> None:
        pcs = [*NAMED, *COUNTED, *(NEW if self.poke else ())]
        self.agent.command(
            "bpmode log",
            "bp pc " + " ".join(f"{p:08X}-{p:08X}" for p in pcs),
            f"bp write {vh.CAVE:08X}-{vh.CAVE_END:08X}",
        )

    def drain(self) -> None:
        for line in self.agent.events():
            f = dict(i.split("=", 1) for i in line.split() if "=" in i)
            pc = int(f.get("PC", "0"), 16)
            if pc in COUNTED or pc in NEW:
                self.counts[(self.phase, (COUNTED | NEW)[pc])] += 1
            elif pc in NAMED:
                self.out(
                    f"pc {pc:08X} {NAMED[pc]} frame {f.get('frame')} "
                    f"R4 {f.get('R4')} R14 {f.get('R14')} PR {f.get('PR')}"
                )
            elif "PC" not in f:  # the agent's own onhit write records
                if not self.counts[(self.phase, "onhit record")]:
                    self.out(f"onhit record (first this phase): {line[:120]}")
                self.counts[(self.phase, "onhit record")] += 1
            else:  # a CPU write into the cave range
                self.out(f"WRITE into cave range by PC {pc:08X} frame {f.get('frame')}")
                self.failures.append(f"cave write {pc:08X}")
        self.agent.clear_events()

    def end_phase(self) -> None:
        self.drain()
        for (phase, name), n in sorted(self.counts.items()):
            if phase == self.phase:
                self.out(f"count {phase} {name}: {n}")

    def begin(self, phase: str) -> None:
        self.end_phase()
        self.phase = phase
        self.out(f"== {phase} frame {self.frame()}")

    # -- pokes
    def poke_bytes(
        self, address: int, new: bytes, stock: bytes | None, why: str
    ) -> None:
        old = self.bus(address, len(new))
        if stock is not None and old != stock[: len(new)]:
            self.check(f"stock bytes at {address:08X}", False, old.hex())
            return
        self.agent.bus_write(address, new)
        self.out(
            f"poke {address:08X} old {old.hex().upper()} new {new.hex().upper()} "
            f"frame {self.frame()} main {self.main()} ({why})"
        )

    def poke_all(self) -> None:
        dh = import_module("research.experiments.EXP-0047.design_hooks")
        self.poke_bytes(
            vh.CAMMY_ROW, vh.CAMMY_ROW_NEW, vh.CAMMY_ROW_STOCK, "V1 CAMMY row"
        )
        self.poke_bytes(
            vh.ALT_CAMMY_ROW,
            vh.CAMMY_ROW_NEW,
            vh.CAMMY_ROW_STOCK,
            "V1b CAMMY row, alternate table",
        )
        self.poke_bytes(vh.JOIN, vh.join_code(), vh.JOIN_STOCK, "V2 join")
        self.poke_bytes(vh.CAVE, vh.cave_code(), b"\xff" * 32, "V3 cave")
        self.poke_bytes(dh.GAIN_CAVE, dh.gain_cave(), b"\xff" * 32, "H3b gain cave")
        refill, _end = dh.refill_block()
        self.agent.onhit_clear()
        for address, code, why in (
            (
                dh.ROUND_INIT_HOOK,
                dh.round_init_hook(dh.REFILL + 4),
                "H2 round-init hook",
            ),
            (dh.REFILL, refill, "H4 refill + round-init cave"),
            (dh.GAIN, dh.gain_entry(), "H3a gain entry"),
        ):
            self.agent.onhit_write(ROUND_INIT, address, code)
            self.out(
                f"poke {address:08X} new {code.hex().upper()} by onhit at PC "
                f"{ROUND_INIT:08X}, every round-init pass ({why}; PLAYER.Z)"
            )

    # -- route
    def enter_versus(self, state: Path) -> None:
        self.agent.run()
        self.agent.command(f"loadstate {state}", "pause")
        self.advance(2)
        self.arm()
        if self.poke:
            self.poke_all()
        if self.alt:
            self.poke_bytes(
                ALT_FLAG + 1, b"\x01", b"\x00",
                "P2 alternate table: saved option byte 0x2B (OPTION.Z PLAYER2 COM)",
            )  # fmt: skip
        self.tap("down")
        self.pad.hold("a", 6)
        self.advance(240)
        mode = self.bus(0x0604F3B3, 6).hex()
        self.out(
            f"versus entered main {self.main()} mode bytes {mode} "
            f"flags {self.bus(FLAGS, 1).hex()} SELECT.Z resident "
            f"{self.bus(SELECT_SIG[0], 4) == SELECT_SIG[1]}"
        )

    def row(self, n: int, want_row: int, key: str = "up") -> None:
        """Move side n's list cursor until its record row reads want_row."""
        key = key if n == 1 else f"2{key}"
        for _ in range(20):
            if self.side(n)["row"] == want_row:
                return
            self.tap(key, 12)
        raise RuntimeError(f"P{n} never reached row {want_row:02x}")

    def press(self, n: int, presses: int) -> list[tuple[int, int, int]]:
        """Start presses on side n; (id, mark, count) 20 frames after each."""
        out = []
        for _ in range(presses):
            self.tap("start" if n == 1 else "2start", 20)
            s = self.side(n)
            out.append((s["id"], s["mark"], s["count"]))
        self.out(f"P{n} presses -> {[f'{i:02x}/{m}/{c}' for i, m, c in out]}")
        return out

    def watch_ids(self, frames: int) -> set[int]:
        """Both sides' +0xA2 sampled every frame (a transient CLASSIC would show)."""
        seen = set()
        for _ in range(frames):
            self.pad.advance(1)
            seen |= {self.bus(SLOTS[n] + ID, 1)[0] for n in (1, 2)}
        self.drain()
        return seen

    def confirm(self) -> None:
        """X (punch: palette variant 0) on both pads for the fighters, then A on
        the MODE and SPEED rows; STAGE SELECT: RYU; to live."""
        for name, rest in (("x", 20), ("2x", 120), ("a", 20), ("2a", 20), ("a", 20),
                           ("2a", 20), ("a", 60)):  # fmt: skip
            self.tap(name, rest)
        self.check("stage select", self.until((1, 1, 3, 0), 600))
        self.tap("down", 12)  # AUTO -> RYU
        self.pad.hold("a", 6)
        self.check("round live", self.until((1, 2, 2, 1), 3000))
        self.advance(30)

    def x(self, n: int) -> int:
        return struct.unpack(">h", self.bus(SLOTS[n] + 0x10, 2))[0]

    def fight(self, exchanges: int) -> dict[int, list[int]]:
        """P1 walks in and hits with Z; P2 answers with heavy kick (port 2 C).

        Both meter words are sampled after each exchange (EXP-0047 Part 2's
        meter_probe walk-in, with both pads attacking)."""
        meters: dict[int, list[int]] = {1: [], 2: []}
        for _ in range(exchanges):
            for _ in range(40):
                if abs(self.x(2) - self.x(1)) <= 60:
                    break
                self.tap("right" if self.x(2) > self.x(1) else "left", 0)
            self.tap("z", 30)
            self.tap("2c", 30)
            for n in (1, 2):
                meters[n].append(self.side(n)["meter"])
        return meters

    def end_match(self) -> None:
        """Route pokes: P2 life 1 and timer 1, twice (P1 wins on time)."""
        for _ in range(2):
            self.until((1, 2, 2, 1), 3000)
            self.advance(20)
            for address, data, why in (
                (0x0604F9E0, b"\x00\x01\x00\x01", "P2 life 1 (end the round)"),
                (0x0604F3CD, b"\x01", "timer 1 (time over)"),
            ):
                old = self.bus(address, len(data))
                self.agent.bus_write(address, data)
                self.out(
                    f"route poke {address:08X} old {old.hex()} new {data.hex()} "
                    f"frame {self.frame()} ({why})"
                )
            self.advance(400)

    def back_to_list(self, limit: int = 4000) -> bool:
        """Advance (pressing A now and then) until the list form fn runs again."""
        for t in range(0, limit, 30):
            self.agent.clear_events()
            self.advance(30)
            if self.main()[:2] == (1, 1) and self.bus(0x060635A5, 1)[0] == 0xF0:
                sides = self.side(1)
                if sides["row"] <= 0x12:
                    self.out(
                        f"back on the list? main {self.main()} after {t + 30} frames"
                    )
                    return True
            if t % 300 == 270:
                self.tap("a", 10)
        return False


def probe(leg: Leg, state: Path) -> None:
    leg.begin("enter")
    leg.enter_versus(state)
    leg.show("list")
    leg.out(f"records {leg.bus(0x060635A0, 0x28).hex()}")
    leg.agent.run()
    leg.agent.savestate(leg.run / f"{leg.label}-versus-list.mc0")
    leg.agent.pause()
    leg.begin("ryu-presses")
    leg.press(1, 4)
    leg.show("after Ryu presses")
    leg.begin("cammy-row")
    leg.row(1, 0x12)
    leg.show("P1 on CAMMY")
    leg.press(1, 3)
    leg.show("after CAMMY presses")
    leg.row(2, 0x12)
    leg.press(2, 1)
    leg.show("P2 on CAMMY, one press")
    leg.out(f"ids seen over 30 frames {sorted(leg.watch_ids(30))}")
    leg.begin("match")
    leg.snap("list")
    leg.confirm()
    leg.show("live")
    leg.snap("live")
    leg.begin("end")
    leg.end_match()
    leg.show("after the match pokes")
    back = leg.back_to_list()
    leg.show(f"after back_to_list {back}")
    leg.snap("after")


def main() -> None:
    args = sys.argv[1:]
    if len(args) < 4 or args[2] not in ("probe", "proof", "alt"):
        raise SystemExit(__doc__)
    run, label, which, state = (
        Path(args[0]).resolve(),
        args[1],
        args[2],
        Path(args[3]).resolve(),
    )
    control = "--control" in args
    leg = Leg(run, label, poke=which != "probe" and not control)
    leg.alt = which == "alt"
    {"probe": probe, "proof": proof, "alt": alt}[which](leg, state)
    leg.end_phase()
    if leg.failures:
        raise SystemExit("FAILED: " + "; ".join(leg.failures))
    leg.out("done")


def list_ready(leg: Leg, limit: int = 4000) -> bool:
    """After a match: advance until the list is up again (main 1.1.1.1)."""
    ok = leg.until((1, 1, 1, 1), limit)
    leg.advance(60)
    return ok


def classic_checks(leg: Leg, n: int, classic: bool, s: dict) -> None:
    """Live-round state of side n: classic (poked run) or Alpha Cammy."""
    leg.check(f"P{n} id 1E", s["id"] == 0x1E, f"{s['id']:02x}")
    leg.check(
        f"P{n} mark {int(classic)}", s["mark"] == int(classic), f"{s['mark']:02x}"
    )
    leg.check(
        f"P{n} +0xD2 {2 if classic else 0}",
        s["d2"] == (2 if classic else 0),
        f"{s['d2']:02x}",
    )
    green = bytes.fromhex(s["buf"]) == GREEN
    leg.check(
        f"P{n} buffer {'G2' if classic else 'not G2'}", green == classic, s["buf"]
    )


def fight_checks(leg: Leg, meters: dict, classic: dict[int, bool]) -> None:
    for n in (1, 2):
        top = max(meters[n])
        leg.out(f"P{n} meter samples {' '.join(f'{m:x}' for m in meters[n])}")
        if classic[n]:
            leg.check(f"P{n} meter stays 0", top == 0, f"max {top:04x}")
        else:
            leg.check(f"P{n} meter rises", top > 0, f"max {top:04x}")


def proof(leg: Leg, state: Path) -> None:
    poked = leg.poke
    leg.begin("enter")
    leg.enter_versus(state)
    leg.show("list")

    leg.begin("m1-select")  # P1: press, move off and back (Alpha); P2: one press
    leg.row(1, 0x12)
    after = leg.press(1, 1)
    leg.check("P1 one press", after[-1][:2] == (0x1E, int(poked)), str(after))
    leg.tap("up", 12)  # GEN
    leg.tap("down", 12)  # back to CAMMY: a cursor move clears the count
    s = leg.show("P1 moved off and back")
    leg.check(
        "P1 back on CAMMY: Alpha, mark 0",
        (s[1]["row"], s[1]["id"], s[1]["mark"], s[1]["count"]) == (0x12, 0x1E, 0, 0),
    )
    leg.row(2, 0x12)
    after = leg.press(2, 1)
    leg.check("P2 one press", after[-1][:2] == (0x1E, int(poked)), str(after))
    seen = leg.watch_ids(30)
    leg.check(
        "only 1E in +0xA2 (no transient CLASSIC)", seen == {0x1E}, str(sorted(seen))
    )
    leg.show("m1 picks")
    leg.snap("m1-list")
    leg.begin("m1-live")
    leg.confirm()
    s = leg.show("m1 live")
    classic_checks(leg, 1, False, s[1])
    classic_checks(leg, 2, poked, s[2])
    leg.snap("m1-live")
    leg.begin("m1-fight")
    meters = leg.fight(6)
    fight_checks(leg, meters, {1: False, 2: poked})
    leg.show("m1 after fight")
    leg.snap("m1-fight")
    leg.begin("m1-end")
    leg.end_match()
    leg.check("m1 back on the list", list_ready(leg))
    leg.show("m1 list again")

    leg.begin("m2-select")  # P1: three presses (classic, Alpha, classic)
    leg.row(1, 0x12)
    after = leg.press(1, 3)
    want = [(0x1E, int(poked))] * 3 if not poked else [(0x1E, 1), (0x1E, 0), (0x1E, 1)]
    leg.check("P1 toggles", [a[:2] for a in after] == want, str(after))
    leg.row(2, 0x00, "down")  # P2: Ryu row, one press (stock form 1B)
    after = leg.press(2, 1)
    leg.check("P2 Ryu form 1B", after[-1][:2] == (0x1B, 0), str(after))
    leg.show("m2 picks")
    leg.snap("m2-list")
    leg.begin("m2-live")
    leg.confirm()
    s = leg.show("m2 live")
    classic_checks(leg, 1, poked, s[1])
    leg.snap("m2-live")
    leg.begin("m2-end")
    leg.end_match()
    leg.check("m2 back on the list", list_ready(leg))

    leg.begin("m3-select")  # back on the list after match 2
    s = leg.show("m3 list on return (no input yet)")
    leg.check(
        "P2 keeps Ryu form 1B, count 1 (stock list memory)",
        (s[2]["row"], s[2]["id"], s[2]["count"]) == (0, 0x1B, 1),
    )
    leg.check(
        f"P1 keeps the CAMMY row, mark {int(poked)}",
        (s[1]["row"], s[1]["id"], s[1]["mark"], s[1]["count"])
        == (0x12, 0x1E, int(poked), int(poked)),
    )
    leg.snap("m3-return")
    leg.tap("up", 12)  # P1 off the CAMMY row and back: a pick with no press
    leg.tap("down", 12)
    s = leg.show("m3 P1 back on CAMMY, no press")
    leg.check(
        "P1 Alpha, mark 0, count 0 on the list",
        (s[1]["row"], s[1]["id"], s[1]["mark"], s[1]["count"]) == (0x12, 0x1E, 0, 0),
    )
    leg.snap("m3-list")
    leg.begin("m3-live")
    leg.confirm()
    s = leg.show("m3 live")
    classic_checks(leg, 1, False, s[1])
    leg.snap("m3-live")
    leg.begin("m3-fight")
    meters = leg.fight(6)
    fight_checks(leg, meters, {1: False, 2: s[2]["mark"] == 1})
    leg.snap("m3-fight")


def alt(leg: Leg, state: Path) -> None:
    """P2 with 0x06046311 = 01 (alternate table 0x06047B90).

    0x060150F4 caps a flagged side's cursor at row 0x11 (no CAMMY row), so
    the P2 pad walks the list both ways and the rows seen are logged. Then
    P2's record row is forced to 0x12 by a RAM poke (a state the stock list
    never reaches) and one Start press shows what V1b gives; live round and
    exchanges follow."""
    leg.begin("enter")
    leg.enter_versus(state)
    leg.show("list")
    flags = leg.bus(ALT_FLAG, 2)
    leg.check("0x06046310 reads 00 01 on the list", flags == b"\x00\x01", flags.hex())
    leg.out(f"list flags {leg.bus(FLAGS, 1).hex()}")
    leg.begin("alt-select")
    after = leg.press(1, 1)
    leg.check("P1 Ryu form 1B (main table)", after[-1][:2] == (0x1B, 0), str(after))
    seen = []
    for key in ["2up"] * 22 + ["2down"] * 22:
        leg.tap(key, 12)
        seen.append(leg.side(2)["row"])
    leg.out(
        f"P2 rows after each tap (22 up, 22 down) {' '.join(f'{r:x}' for r in seen)}"
    )
    leg.check("P2 pad moves the cursor", len(set(seen)) > 10, str(sorted(set(seen))))
    leg.check("P2 never on row 12 (CAMMY)", 0x12 not in seen)
    leg.check("P2 reaches row 11 (GEN)", 0x11 in seen)
    leg.row(2, 0x00, "down")
    after = leg.press(2, 1)
    leg.check(
        "P2 Ryu: no form (alternate row 0 = 80 80)", after[-1][:2] == (0, 0), str(after)
    )
    leg.begin("alt-forced")
    leg.poke_bytes(
        RECORD[2] + 1, b"\x12", b"\x00", "force P2 list row 12 (unreachable)"
    )
    leg.advance(10)
    s = leg.show("P2 forced to row 12, no press")
    leg.check("P2 forced row: Alpha, mark 0", (s[2]["id"], s[2]["mark"]) == (0x1E, 0))
    after = leg.press(2, 1)
    leg.check(
        f"P2 forced row, one press: mark {int(leg.poke)} (V1b)",
        after[-1][:2] == (0x1E, int(leg.poke)),
        str(after),
    )
    leg.row(1, 0x12)
    leg.show("alt picks")
    leg.snap("alt-list")
    leg.begin("alt-live")
    leg.confirm()
    s = leg.show("alt live")
    classic_checks(leg, 1, False, s[1])
    classic_checks(leg, 2, leg.poke, s[2])
    leg.snap("alt-live")
    for _ in range(4):
        leg.advance(30)
        leg.out(f"main {leg.main()} P2 id {leg.side(2)['id']:02x}")
    leg.begin("alt-fight")
    meters = leg.fight(6)
    leg.out(f"P1 meter samples {' '.join(f'{m:x}' for m in meters[1])}")
    leg.check("P2 meter stays 0", max(meters[2]) == 0, f"max {max(meters[2]):04x}")
    leg.snap("alt-fight")


if __name__ == "__main__":
    main()

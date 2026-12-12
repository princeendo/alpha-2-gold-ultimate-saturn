"""Check fighter selection in every mode of a cold-booted launch.sh run.

usage: select_gate.py RUN-DIR --expect cammy|stock [--poke]

The emulator is frame-stepped while halted (EXP-0028 ``pads.py``). After
the cold boot the run saves ``modeselect.mc0`` with the cursor on ARCADE.
Each leg restores it, moves down to its Mode Select row and confirms with
A. No leg writes the unlock byte ``0x0600CC3A`` unless ``--poke`` is given,
which writes the stock earned value ``FF`` before the row is confirmed
(the control for an image built with ``--unlock earned``).

Legs and their rows: Arcade 0, Versus 1, Training 2, Survival 3, Akuma 4.
A roster leg records P1's fighter byte ``0x0604F626`` on a fixed walk of
24 cells (right along a row, then down), then on the M. Bison cell after
zero, one and two Start presses. The Arcade and Training legs then confirm
the fighter and wait for a live round. Training keeps state ``(1,2,2,0)``:
its menu opens there, and NORMAL MODE (A) fills both life words (144).
The Versus leg records the list
(21 Down presses), picks Cammy against Ryu when the list has her, picks
the RYU stage and waits for a live round. Every leg prints the unlock
byte, the mode bytes ``0x0604F3B3..B8``, the PCs that read or wrote the
unlock byte, the files opened, and any SH-2 exception vector hit.

``--expect`` names the selection result the run must show. ``cammy``: the
Arcade and Training M. Bison cell gives ``0A 18 1E``, the Versus list
flags carry ``F0`` and the list has a ``1E`` row. ``stock``: the cell gives
``0A 18 0A``, the flags carry no ``F0`` and the list has no ``1E`` row. In
both, Survival and Akuma give ``0A 18 0A``, every walk matches ``WALK``,
the first 18 Versus rows are ``00..11``, and without ``--poke`` the unlock
byte reads ``00`` at the title and on entering each mode. Any mismatch
fails the run.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

fight = pads.fight
SELECT = bytes.fromhex("D03DD23E")  # First words of SELECT.Z.
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
LOADERS = ("060169FE", "06016BF0")
FLAG = 0xCC3A
ROSTER = (1, 1, 2, 0)
ACTIVE = (1, 2, 2, 1)
TRAINING_MENU = (1, 2, 2, 0)
# P1's fighter byte along the 24-cell walk (EXP-0029, all 20 roster legs).
WALK = list(
    bytes.fromhex(
        "00 05 04 07 01 00 05 04 0d 0e 10 0f 11 0d 0e 10 0b 03 08 09 06 0b 03 08"
    )
)
VERSUS_STOCK_ROWS = list(range(0x12))  # The first 18 Versus list rows.
CELL_STOCK = [0x0A, 0x18, 0x0A]
CELL_CAMMY = [0x0A, 0x18, 0x1E]
MODES = {  # Mode Select row and the bytes at 0x0604F3B3..B8
    "arcade": (0, "000000000000"),
    "versus": (1, "010000000000"),
    "training": (2, "000100000000"),
    "survival": (3, "000000000100"),
    "akuma": (4, "000000000001"),
}


class Gate:
    def __init__(self, run: Path, poke: bool, cammy: bool):
        self.run = run
        self.poke = poke
        self.cammy = cammy
        self.pad = pads.Pad(run)
        self.agent = self.pad.agent
        self.failures: list[str] = []

    def read(self, offset: int, length: int = 1) -> bytes:
        return self.agent.read("workramh", offset, length)

    def main(self) -> tuple[int, ...]:
        return fight.snapshot(self.agent)["main"]

    def tap(self, names: str, rest: int = 15) -> None:
        self.pad.hold(names, 6)
        self.pad.advance(rest)

    def until(self, want: tuple[int, ...], limit: int) -> bool:
        for _ in range(0, limit, 15):
            if self.main() == want:
                return True
            self.pad.advance(15)
        return self.main() == want

    def check(self, leg: str, what: str, passed: bool) -> None:
        print(f"{leg} check {what}: {'pass' if passed else 'FAIL'}", flush=True)
        if not passed:
            self.failures.append(f"{leg} {what}")

    def events(self, leg: str) -> None:
        readers, writers, hits = set(), set(), []
        for line in self.agent.events():
            fields = dict(i.split("=", 1) for i in line.split() if "=" in i)
            pc = fields.get("PC", "")
            if pc in LOADERS:
                raw = self.agent.bus_read(int(fields["R4"], 16), 16)
                hits.append(raw.split(b"\0")[0].decode("ascii", "replace"))
            elif pc in EXCEPTIONS:
                self.failures.append(f"{leg} exception {pc}")
                print(f"{leg} EXCEPTION {line[:120]}", flush=True)
            else:  # A data breakpoint on the unlock byte.
                # 2nm0..2nm2 are the mov.b/w/l stores; the boot clear uses mov.w.
                opcode = int(fields.get("PID", "0"), 16) & 0xF00C
                (writers if opcode == 0x2000 else readers).add(pc)
        self.agent.clear_events()
        print(f"{leg} unlock readers {sorted(readers)} writers {sorted(writers)}")
        print(f"{leg} files {' '.join(hits)}", flush=True)

    def boot(self) -> None:
        ranges = " ".join(f"{pc}-{pc}" for pc in (*EXCEPTIONS, *LOADERS))
        self.agent.command("bpmode log", f"bp pc {ranges}")
        self.agent.command("bp read 0600CC3A-0600CC3A", "bp write 0600CC3A-0600CC3A")
        for _ in range(3):
            self.pad.advance(600)
        self.check("boot", "title", self.until((2, 1, 0, 0), 1200))
        flag = self.read(FLAG)
        print("boot unlock byte at title", flag.hex(), flush=True)
        if not self.poke:
            self.check("boot", "unlock byte clear", flag == b"\0")
        self.tap("start", 120)
        self.pad.hold("start", 6)
        self.check("boot", "mode select", self.until((0, 1, 0, 0), 600))
        self.agent.run()
        self.agent.savestate(self.run / "modeselect.mc0")
        self.agent.pause()
        self.events("boot")

    def enter(self, leg: str) -> None:
        row = MODES[leg][0]
        self.agent.run()
        self.agent.command(f"loadstate {self.run / 'modeselect.mc0'}", "pause")
        self.pad.advance(2)
        for _ in range(row):
            self.tap("down")
        if self.poke:
            self.agent.write("workramh", FLAG, b"\xff")
        self.pad.hold("a", 6)

    def entered(self, leg: str) -> None:
        mode = self.read(0x4F3B3, 6).hex()
        flag = self.read(FLAG)
        print(f"{leg} mode bytes {mode} unlock byte {flag.hex()}")
        self.check(leg, "mode bytes", mode == MODES[leg][1])
        if not self.poke:
            self.check(leg, "unlock byte clear", flag == b"\0")

    def snap(self, name: str) -> None:
        self.agent.screenshot(self.run / f"{name}.png")

    def roster(self, leg: str) -> list[int]:
        """Walk the roster, then press Start twice on the M. Bison cell."""
        self.enter(leg)
        ready = self.until(ROSTER, 2400) and self.read(0x66000, 4) == SELECT
        self.check(leg, "roster", ready)
        self.entered(leg)
        self.pad.advance(60)
        walk = [self.read(0x4F626)[0]]
        for move in range(23):
            self.tap("down" if move % 8 == 7 else "right", 14)
            walk.append(self.read(0x4F626)[0])
        print(f"{leg} walk {' '.join(f'{i:02x}' for i in walk)}", flush=True)
        self.check(leg, "stock walk", walk == WALK)
        for move in range(48):
            if self.read(0x4F626)[0] == 0x0A:
                self.pad.advance(30)  # A late key event would move the cursor.
                if self.read(0x4F626)[0] == 0x0A:
                    break
            self.tap("down" if move % 8 == 7 else "right", 14)
        presses = [self.read(0x4F626)[0]]
        for _ in range(2):
            self.tap("start", 45)
            presses.append(self.read(0x4F626)[0])
        self.snap(f"{leg}-bison-cell")
        print(f"{leg} bison cell {' '.join(f'{i:02x}' for i in presses)}", flush=True)
        offers = self.cammy and leg in ("arcade", "training")
        want = CELL_CAMMY if offers else CELL_STOCK
        self.check(leg, f"bison cell {'cammy' if offers else 'stock'}", presses == want)
        return presses

    def live(self, leg: str, limit: int = 3000) -> None:
        reached = self.until(ACTIVE, limit)
        self.pad.advance(60)
        state = fight.snapshot(self.agent)
        self.snap(f"{leg}-live")
        ids = " ".join(f"{i:02x}" for i in state["ids"])
        print(f"{leg} live {reached} main {state['main']} ids {ids}", flush=True)
        self.check(leg, "round live", reached)

    def arcade(self) -> None:
        presses = self.roster("arcade")
        if presses[-1] == 0x1E:
            for rest in (70, 70, 6):  # Fighter, Manual, Normal speed.
                self.tap("x", rest)
            self.live("arcade")
        self.events("arcade")

    def training(self) -> None:
        presses = self.roster("training")
        if presses[-1] == 0x1E:
            for _ in range(6):  # Fighter, Manual and speed, then the dummy's.
                self.tap("x", 70)
            self.check("training", "menu", self.until(TRAINING_MENU, 3000))
            self.pad.advance(120)
            self.snap("training-menu")
            self.tap("a", 120)  # NORMAL MODE is the first row.
            state = fight.snapshot(self.agent)
            self.snap("training-live")
            ids = " ".join(f"{i:02x}" for i in state["ids"])
            print(f"training main {state['main']} ids {ids} life {state['life']}")
            started = state["life"] == (144, 144) and state["main"] == TRAINING_MENU
            self.check("training", "round live", started)
        self.events("training")

    def table_only(self, leg: str) -> None:
        self.roster(leg)
        self.events(leg)

    def versus(self) -> None:
        leg = "versus"
        self.enter(leg)
        self.pad.advance(240)
        self.entered(leg)
        flags = self.read(0x635A5)[0]
        print(f"{leg} list flags {flags:02x}")
        self.check(leg, "list flags", flags & 0xF0 == (0xF0 if self.cammy else 0))
        rows = [fight.snapshot(self.agent)["ids"][0]]
        for _ in range(21):
            self.tap("down", 12)
            rows.append(fight.snapshot(self.agent)["ids"][0])
        self.snap("versus-list")
        print(f"{leg} list {' '.join(f'{i:02x}' for i in rows)}", flush=True)
        self.check(leg, "stock rows", rows[:18] == VERSUS_STOCK_ROWS)
        self.check(
            leg,
            f"cammy row {'present' if self.cammy else 'absent'}",
            (0x1E in rows) == self.cammy,
        )
        if 0x1E in rows:
            for _ in range(24):
                if fight.snapshot(self.agent)["ids"][0] == 0x1E:
                    break
                self.tap("down", 12)
            self.snap("versus-cammy")
            for name, rest in (
                ("a", 20),
                ("2a", 120),
                ("a", 20),
                ("2a", 20),
                ("a", 20),
                ("2a", 20),
                ("a", 60),
            ):
                self.tap(name, rest)
            self.check(leg, "stage select", self.until((1, 1, 3, 0), 600))
            self.tap("down", 12)  # AUTO to RYU.
            print(f"{leg} stage cursor {self.read(0x635A7).hex()}")
            self.pad.hold("a", 6)
            self.live(leg)
            print(f"{leg} stage word {self.read(0x4F3C4, 2).hex()}")
        self.events(leg)


def main() -> None:
    args = sys.argv[2:]
    if "--expect" not in args or args.index("--expect") + 1 >= len(args):
        raise SystemExit("usage: select_gate.py RUN-DIR --expect cammy|stock [--poke]")
    expect = args[args.index("--expect") + 1]
    if expect not in ("cammy", "stock"):
        raise SystemExit(f"--expect must be cammy or stock, not {expect!r}")
    gate = Gate(Path(sys.argv[1]).resolve(), "--poke" in args, expect == "cammy")
    gate.boot()
    gate.arcade()
    gate.versus()
    gate.training()
    gate.table_only("survival")
    gate.table_only("akuma")
    if gate.failures:
        raise SystemExit("FAILED: " + "; ".join(gate.failures))
    print("all checks passed")


if __name__ == "__main__":
    main()

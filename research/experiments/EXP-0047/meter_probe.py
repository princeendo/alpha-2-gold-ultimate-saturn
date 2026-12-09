"""Meter probe: one Training leg from the M. Bison cell, with optional RAM pokes.

usage: meter_probe.py RUN-DIR LABEL CHECKPOINT PRESSES [--poke ADDR=HEX]...
       [--onhit PC:ADDR=HEX]... [--hits N] [--custom KEYS]... [--pc PC]...
       [--move NAME=KEYS:FRAMES,...]... [--read A-B]...

CAM-014 Task 2 (EXP-0047). RUN-DIR is an EXP-0028 ``launch.sh`` run;
CHECKPOINT.mc0 is a Training roster with P1's cursor on the M. Bison cell.
The leg is EXP-0046 ``form_trace.py``'s: restore, press Start PRESSES times
(0 gives ``0A``, 1 gives ``18``), confirm with X six times 70 frames apart,
pick NORMAL MODE (A) and wait for P1 control (main state ``1.2.2.1``) plus 30
frames. From the restore on it logs, by PC:

  writes of slot byte ``+0xD2`` (P1 ``0x0604F656``, P2 ``0x0604FA56``)
  with R0, R2, R3 and R4; reads of the same two bytes; writes of P1's meter
  word ``+0xBE`` (``0x0604F642``-``0x0604F643``); file loaders; and the
  SH-2 exception vectors (an exception stops the run).

``--onhit PC:ADDR=HEX`` arms a logged PC breakpoint from the restore on and
has the agent write HEX at bus ADDR each time PC executes (EXP-0016 of the
Night Warriors Deluxe repo, ``force.py --onhit``); its hits are printed as
``onhit``. Use it to poke a byte right after its stock writer has run.
``--pc PC`` (repeatable) also logs each PC's hits, printed as ``pc``.

At the live round it applies each ``--poke`` (bus address, hex bytes; the
old bytes are printed), saves ``LABEL-live.png``, then hits the dummy N times
(default 20): walk toward it until it is within ``CLOSE`` pixels, heavy punch
(Z) 4 frames, 40 frames idle. Every 10 frames it prints P1's meter word
(``+0xBE``), ``+0xD2`` and P2's life. Then ``LABEL-hits.png``, the meter
poke ``+0xBF = 0x90`` (``LABEL-meter.png``), and the EXP-0046 Psycho Crusher
input (away 70, toward 6, away 6, toward + Z 4), with ``LABEL-super-fNN.png``
on frames 0-60. ``--move NAME=KEYS:FRAMES,...`` (repeatable; ``toward`` and
``away`` are resolved against the dummy before each move) replaces that
input; each move gets the meter poke and ``LABEL-NAME-fNN.png``, with P1's
X, action bytes ``+0x04``-``+0x07`` and meter on frames 6, 20 and 40.
``--read A-B`` adds a read watch (for example on the meter word). After
120 frames it pokes the meter to ``0x90`` again,
waits 30 frames and presses ``CUSTOM`` (Y+Z+C, MP+HP+HK: custom combo
activation) for 4 frames, with ``LABEL-cc-fNN.png`` on frames 0-60 and
180 more frames of samples. ``--custom KEYS`` (repeatable) replaces that
input; the second and later inputs are saved as ``ccN``. It prints the
mean brightness of every sixth frame of each input. Training's dummy life
does not fall, so a hit is counted when P2's action bytes
``+0x04``-``+0x07`` change 6 frames after the punch.
"""

from __future__ import annotations

import struct
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0041"))

P1, P2 = 0x0604F584, 0x0604F984
D2 = 0xD2  # Slot byte under test (H1: the no-meter flag).
METER = 0xBE  # Meter word; +0xBF is its low byte.
LIFE = 0x5C  # Displayed life word (EXP-0026 0x0604F5E0).
X_OFFSET = 0x10
LOADERS = ("060169FE", "06016BF0")
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
TRAINING_MENU = (1, 2, 2, 0)
ACTIVE = (1, 2, 2, 1)
CLOSE = 0x50
CUSTOM = "y+z+c"  # MP+HP+HK: custom combo activation (task2-cc-explore).
PSYCHO = "away:70,toward:6,away:6,toward+z:4"  # EXP-0046 Psycho Crusher input.


def parse_move(text: str) -> tuple[str, list[tuple[str, int]]]:
    """``NAME=KEYS:FRAMES,...`` -> (name, steps). ``toward``/``away`` resolve later."""
    name, _, seq = text.partition("=")
    if not name or not seq:
        raise ValueError(f"move {text!r} is not NAME=KEYS:FRAMES,...")
    steps = []
    for item in seq.split(","):
        keys, _, frames = item.partition(":")
        steps.append((keys, int(frames)))
    return name, steps


def parse_poke(text: str) -> tuple[int, bytes]:
    """``ADDR=HEX`` -> (bus address, bytes)."""
    address, _, data = text.partition("=")
    if not data:
        raise ValueError(f"poke {text!r} is not ADDR=HEX")
    return int(address, 16), bytes.fromhex(data)


def parse_args(argv: list[str]) -> tuple[list[str], dict]:
    """Split positional arguments from the options (pokes, onhits, hits, custom)."""
    positional: list[str] = []
    options: dict = {
        "pokes": [],
        "onhits": [],
        "hits": 20,
        "custom": [],
        "pcs": [],
        "moves": [],
        "reads": [],
    }
    usage = __doc__.split("\n\n")[1]
    words = iter(argv)
    for word in words:
        if not word.startswith("--"):
            positional.append(word)
            continue
        value = next(words, None)
        if value is None:
            raise SystemExit(f"{word} needs a value\n{usage}")
        if word == "--poke":
            options["pokes"].append(parse_poke(value))
        elif word == "--onhit":
            pc, _, poke = value.partition(":")
            options["onhits"].append((int(pc, 16), *parse_poke(poke)))
        elif word == "--hits":
            options["hits"] = int(value)
        elif word == "--custom":
            options["custom"].append(value)
        elif word == "--pc":
            options["pcs"].append(f"{int(value, 16):08X}")
        elif word == "--move":
            options["moves"].append(parse_move(value))
        elif word == "--read":
            start, _, end = value.partition("-")
            options["reads"].append(f"{int(start, 16):08X}-{int(end or start, 16):08X}")
        else:
            raise SystemExit(f"unknown option {word}\n{usage}")
    if len(positional) != 4:
        raise SystemExit(usage)
    options["custom"] = options["custom"] or [CUSTOM]
    options["moves"] = options["moves"] or [parse_move(f"super={PSYCHO}")]
    return positional, options


def is_store(pid: str) -> bool:
    """True when the event's opcode (low half of PID) is a store."""
    op = int(pid, 16) & 0xFFFF
    return (
        (op & 0xF008) == 0x2000  # mov.x Rm,@Rn and mov.x Rm,@-Rn (2nm0-6)
        or (op >> 12 == 0 and op & 0xF in (4, 5, 6))  # mov.x Rm,@(R0,Rn)
        or op >> 12 == 1  # mov.l Rm,@(disp,Rn)
        or op >> 9 == 0x40  # mov.b/w R0,@(disp,Rn) (80nd, 81nd)
        or op >> 8 in (0xC0, 0xC1, 0xC2)  # mov.x R0,@(disp,GBR)
    )


class Log:
    """Summarise agent events by phase, kind and PC."""

    def __init__(self, agent, label: str, onhit_pcs=(), pcs=()):
        self.agent, self.label = agent, label
        self.onhit_pcs, self.pcs = tuple(onhit_pcs), tuple(pcs)
        self.counts: dict[str, dict[tuple[str, str], list]] = defaultdict(dict)
        self.files: list[str] = []

    def drain(self, phase: str) -> None:
        for line in self.agent.events():
            fields = dict(i.split("=", 1) for i in line.split() if "=" in i)
            pc = fields.get("PC", "")
            if not pc:  # Agent notes (on-hit writes): count them by text, not frame.
                words = [w for w in line.split() if not w.startswith("frame=")]
                key = ("note", " ".join(words[:3]))
                entry = self.counts[phase].setdefault(key, [0, "-", ""])
                entry[0] += 1
                continue
            if pc in EXCEPTIONS:
                raise SystemExit(f"{self.label} exception {line[:160]}")
            if pc in LOADERS:
                raw = self.agent.bus_read(int(fields["R4"], 16), 16)
                self.files.append(raw.split(b"\0")[0].decode("ascii", "replace"))
                continue
            if pc in self.onhit_pcs:
                kind = "onhit"
            elif pc in self.pcs:
                kind = "pc"
            else:
                kind = "write" if is_store(fields.get("PID", "0")) else "read"
            regs = " ".join(
                f"{r}={fields.get(r)}" for r in ("R0", "R2", "R3", "R4", "R5", "PR")
            )
            if kind == "write":  # One line per caller of each writer.
                pc = f"{pc} PR={fields.get('PR')}"
            entry = self.counts[phase].setdefault(
                (kind, pc), [0, fields.get("frame"), regs]
            )
            entry[0] += 1
        self.agent.clear_events()

    def report(self, phase: str) -> None:
        for (kind, pc), (count, frame, regs) in sorted(self.counts[phase].items()):
            print(
                f"{self.label} {phase} {kind} PC={pc} n={count} first={frame} {regs}",
                flush=True,
            )
        if self.files:
            print(f"{self.label} {phase} files {' '.join(self.files)}", flush=True)
            self.files = []


def brightness(path: Path) -> int:
    import text_extent

    rows = text_extent.read_png(path)[-1]
    return sum(map(sum, rows)) // sum(map(len, rows))


def main() -> None:
    import pads

    (run, label, checkpoint, presses), options = parse_args(sys.argv[1:])
    pokes, onhits, hits = options["pokes"], options["onhits"], options["hits"]
    run, presses = Path(run).resolve(), int(presses)
    pad = pads.Pad(run)
    agent = pad.agent
    log = Log(agent, label, [f"{pc:08X}" for pc, _, _ in onhits], options["pcs"])
    clock = {"t": 0}

    def slot(base: int, offset: int, size: int) -> bytes:
        return agent.bus_read(base + offset, size)

    def sample() -> None:
        meter = struct.unpack(">H", slot(P1, METER, 2))[0]
        life = struct.unpack(">H", slot(P2, LIFE, 2))[0]
        print(
            f"{label} t{clock['t']:04d} meter {meter:04x} d2 {slot(P1, D2, 1).hex()} "
            f"life2 {life:04x}",
            flush=True,
        )

    def step(frames: int, phase: str) -> None:
        """Advance FRAMES, printing a sample on every tenth frame since live."""
        while frames:
            chunk = min(frames, 10 - clock["t"] % 10)
            pad.advance(chunk)
            clock["t"] += chunk
            frames -= chunk
            if clock["t"] % 10 == 0:
                sample()
        log.drain(phase)

    def press(names: str, frames: int, phase: str) -> None:
        pad.keys(names, 1)
        step(frames, phase)
        pad.keys(names, 0)
        step(1, phase)

    def tap(name: str, rest: int) -> None:
        pad.hold(name, 6)
        pad.advance(rest)
        log.drain("setup")

    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    pad.advance(2)
    pcs = " ".join(
        f"{pc}-{pc}" for pc in (*EXCEPTIONS, *LOADERS, *log.onhit_pcs, *log.pcs)
    )
    d2 = f"{P1 + D2:08X}-{P1 + D2:08X} {P2 + D2:08X}-{P2 + D2:08X}"
    agent.command(
        "bpmode log",
        f"bp pc {pcs}",
        f"bp read {' '.join([d2, *options['reads']])}",
        f"bp write {d2} {P1 + METER:08X}-{P1 + METER + 1:08X}",
    )
    for pc, address, data in onhits:
        agent.onhit_write(pc, address, data)
        print(f"{label} onhit {pc:08X} writes {address:08X} = {data.hex()}", flush=True)
    agent.clear_events()
    for _ in range(presses):
        tap("start", 45)
    print(f"{label} presses {presses} fighter {slot(P1, 0xA2, 1).hex()}", flush=True)
    for _ in range(6):
        tap("x", 70)
    for _ in range(0, 3000, 15):
        if pads.fight.snapshot(agent)["main"] == TRAINING_MENU:
            break
        pad.advance(15)
        log.drain("setup")
    pad.advance(120)
    tap("a", 120)
    for _ in range(0, 1200, 5):
        if pads.fight.snapshot(agent)["main"] == ACTIVE:
            break
        pad.advance(5)
        log.drain("setup")
    pad.advance(30)
    log.drain("setup")
    log.report("setup")
    print(
        f"{label} live {pads.fight.snapshot(agent)} D0-D3 {slot(P1, 0xD0, 4).hex(' ')}",
        flush=True,
    )

    frame = pads.fight.snapshot(agent)["frame"]
    for address, data in pokes:
        old = agent.bus_read(address, len(data))
        agent.bus_write(address, data)
        new = agent.bus_read(address, len(data))
        print(
            f"{label} poke {address:08X} old {old.hex()} new {new.hex()} frame {frame} "
            f"(live round)",
            flush=True,
        )
    sample()
    agent.screenshot(run / f"{label}-live.png")

    landed = 0
    for hit in range(hits):
        for _ in range(40):
            x1 = struct.unpack(">h", slot(P1, X_OFFSET, 2))[0]
            x2 = struct.unpack(">h", slot(P2, X_OFFSET, 2))[0]
            if abs(x2 - x1) <= CLOSE:
                break
            press("right" if x2 > x1 else "left", 4, "hits")
        before = slot(P2, 4, 4)
        press("z", 4, "hits")
        step(6, "hits")
        after = slot(P2, 4, 4)
        landed += after != before
        step(34, "hits")
        print(
            f"{label} hit {hit + 1} x {x1} {x2} p2 state {before.hex()} -> "
            f"{after.hex()}",
            flush=True,
        )
    print(f"{label} hits {hits} p2 state changed {landed}", flush=True)
    step(60, "hits")
    agent.screenshot(run / f"{label}-hits.png")
    log.report("hits")

    moves = []
    for number, (move, steps) in enumerate(options["moves"]):
        moves.append(move)
        x1 = struct.unpack(">h", slot(P1, X_OFFSET, 2))[0]
        x2 = struct.unpack(">h", slot(P2, X_OFFSET, 2))[0]
        toward = "right" if x2 > x1 else "left"
        away = "left" if toward == "right" else "right"
        old = slot(P1, 0xBF, 1)
        agent.bus_write(P1 + 0xBF, b"\x90")
        frame = pads.fight.snapshot(agent)["frame"]
        print(
            f"{label} poke {P1 + 0xBF:08X} old {old.hex()} new "
            f"{slot(P1, 0xBF, 1).hex()} frame {frame} (meter, before {move} input) "
            f"x {x1} {x2}",
            flush=True,
        )
        step(2, move)
        if number == 0:
            agent.screenshot(run / f"{label}-meter.png")
        for keys, frames in steps:
            names = "+".join(
                {"toward": toward, "away": away}.get(k, k) for k in keys.split("+")
            )
            press(names, frames, move)
        for f in range(61):
            agent.screenshot(run / f"{label}-{move}-f{f:02d}.png")
            if f in (6, 20, 40):
                x = struct.unpack(">h", slot(P1, X_OFFSET, 2))[0]
                print(
                    f"{label} {move} f{f:02d} x {x} action {slot(P1, 4, 4).hex()} "
                    f"meter {slot(P1, METER, 2).hex()}",
                    flush=True,
                )
            step(1, move)
        step(120, move)
        log.report(move)
    for number, keys in enumerate(options["custom"]):
        move = "cc" if number == 0 else f"cc{number}"
        moves.append(move)
        old = slot(P1, 0xBF, 1)
        agent.bus_write(P1 + 0xBF, b"\x90")
        frame = pads.fight.snapshot(agent)["frame"]
        print(
            f"{label} poke {P1 + 0xBF:08X} old {old.hex()} new "
            f"{slot(P1, 0xBF, 1).hex()} frame {frame} (meter, before {move} {keys})",
            flush=True,
        )
        step(30, move)
        press(keys, 4, move)
        for f in range(61):
            agent.screenshot(run / f"{label}-{move}-f{f:02d}.png")
            step(1, move)
        step(180, move)
        log.report(move)
    for move in moves:
        shades = [
            brightness(run / f"{label}-{move}-f{f:02d}.png") for f in range(0, 61, 6)
        ]
        print(f"{label} {move} brightness {shades}", flush=True)
    print(f"{label} done {pads.fight.snapshot(agent)}", flush=True)


if __name__ == "__main__":
    main()

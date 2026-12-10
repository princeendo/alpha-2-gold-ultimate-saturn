"""Run the EXP-0047 Part 5 legs on the built classic-Cammy image (CAM-015).

usage: built_legs.py RUN-DIR LABEL CHAIN [--control] [--from STATE]

RUN-DIR is an EXP-0028 ``launch.sh`` run. CHAIN is one of
``classic_poke.py``'s (``main``, ``training``, ``versus``, ``attract``,
``challenger``) or:

``refill``  leg R: Training, P1 Ryu (the roster's first cell) against the
            default dummy; at GAUGE LEVEL2, LEVEL3 and LEVEL1 both meters are
            set to 0 by a route poke and sampled every 30 frames for 240.
``mirror``  leg M: Versus, both sides on the CAMMY row, one Start press each,
            a two-round match.
``p2slot``  leg P2: Versus, P1 fighter 09, P2 on the CAMMY row with one Start press
            (classic), a two-round match P2 wins; P2's own CHA copy (not
            shared with P1) is checked against the image's ``PL1E_CHA.BIN``.
``watch``   leg W: a write watch on ``0x0600B98C..0x0600BFFF`` from the title
            through a Training classic pick and live round and a Versus
            mirror match.

Nothing is poked into the image's code. The built image is checked at every
point where ``classic_poke`` pokes (the title, each roster, each live round):
every hook target must read its ``new`` bytes (``load`` CHECK lines). Classic
picks are real presses: three on the Bison cell, one on the Versus CAMMY row
(leg C included). ``--control`` runs the same inputs as ``classic_poke
--control`` on the ``--classic-cammy off`` image, and checks that every hook
target reads its ``stock`` bytes.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Callable
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
cp = import_module("research.experiments.EXP-0047.classic_poke")
classic = import_module("research.experiments.EXP-0048.classic")
# CAM-017 H2b: classic colours 8-C are now the arcade suit greens, not CAM-015's G2.
cp.GREEN = import_module("research.experiments.EXP-0047.design_hooks").SUIT

P1, P2, ID, MARK, D2, METER = cp.P1, cp.P2, cp.ID, cp.MARK, cp.D2, cp.METER
WATCH = (0x0600B98C, 0x0600BFFF)


def load_state(
    read: Callable[[int, int], bytes], hooks: list[classic.Hook], want: str = "new"
) -> list[str]:
    """Problems (empty = pass): each hook target that does not read ``want``."""
    pokes = [p for group in cp.group_pokes(hooks).values() for p in group]
    return [
        f"{p.title} {p.address:08X} reads {state}"
        for p, state in zip(pokes, cp.states(pokes, read), strict=True)
        if state != want
    ]


class Built(cp.Session):
    def __init__(self, run: Path, label: str, control: bool):
        super().__init__(run, label, poke=not control, vhooks=True)
        self.hooks = classic.classic_hooks()
        self.groups = cp.group_pokes(self.hooks)
        self.want = "stock" if control else "new"
        self.both = False  # leg M: both sides classic (built) or Alpha (control)
        self.watch = False

    def load_check(self, file: str, why: str) -> None:
        hooks = [h for h in self.hooks if h[1] == file]
        problems = load_state(self.bus, hooks, self.want)
        self.check(
            f"load {file} hooks read {self.want} ({why})",
            not problems,
            "; ".join(problems),
        )

    def poke_group(self, file: str, why: str) -> None:
        self.load_check(file, why)

    def verify_player(self) -> None:
        self.load_check("PLAYER.Z", "live round")

    def arm(self) -> None:
        marks = " ".join(f"{s + MARK:08X}-{s + MARK:08X}" for s in cp.SLOTS)
        meters = " ".join(f"{s + METER:08X}-{s + METER + 1:08X}" for s in cp.SLOTS)
        extra = f" {WATCH[0]:08X}-{WATCH[1]:08X}" if self.watch else ""
        self.agent.command("bpmode log", f"bp write {marks} {meters}{extra}")
        self.set_pcs({})
        self.agent.onhit_clear()
        self.agent.clear_events()

    def live(self, tag: str, classic_side: int | None) -> None:
        if not self.both:
            super().live(tag, classic_side)
            return
        self.verify_player()
        self.out(f"live {tag} frame {self.frame} main {self.main()} {self.slots()}")
        self.palette(tag)
        self.snap(tag)
        want = (1, 2) if self.poke else (0, 0)
        for side, slot in ((1, P1), (2, P2)):
            got = (self.byte(slot + MARK), self.byte(slot + D2))
            self.check(
                f"P{side} mark {want[0]:02x} +0xD2 {want[1]:02x}",
                self.byte(slot + ID) == 0x1E and got == want,
                f"(id {self.byte(slot + ID):02x} mark {got[0]:02x} d2 {got[1]:02x})",
            )
            self.green_check(side, self.poke)

    def end_phase(self) -> None:
        phase = self.phase
        super().end_phase()
        if self.both and self.poke and phase.startswith("M-"):
            s = self.meter[phase].summary()
            for side in (1, 2):
                n = s[f"p{side}_nonzero"]
                self.check(
                    f"P{side} meter 0000 in every sample",
                    n == 0,
                    f"({s['samples']} samples, {n} non-zero)",
                )
        if self.watch:
            hits = [
                (pc, address, n)
                for (p, pc, address), (n, _lo, _hi) in self.writes.items()
                if p == phase and WATCH[0] <= int(address.split("/")[0], 16) <= WATCH[1]
            ]
            other = [
                (key, n)
                for key, n in self.counts.items()
                if key[0] == phase and key[1] == "other-event"
            ]
            self.check(
                f"no write in {WATCH[0]:08X}..{WATCH[1]:08X}",
                not hits and not other,
                f"(writes {hits} undecoded {other})",
            )


_alpha_counter = cp.alpha_counter


def alpha_counter(s: Built, tag: str, classic_side: int | None) -> None:
    """EXP-0047's counter phase, with P1's life filled first (both images):
    a control counter that KOs P1 ends the round and the Quit misses
    (EXP-0048 run main-4m-ctl, first try)."""
    s.route_write(P1 + cp.LIFE, b"\0\x90\0\x90", "P1 life full before the counter")
    _alpha_counter(s, tag, classic_side)


cp.alpha_counter = alpha_counter  # leg_c calls it by module name


def chain_refill(s: Built) -> None:
    """Leg R: P1 Ryu, both meters 0 at each gauge level, 240 frames."""
    cp.boot(s)
    cp.training_entry(s, "R")
    s.begin("R-pick")
    s.advance(60)
    s.check("P1 cursor on Ryu", s.byte(P1 + ID) == 0, f"({s.byte(P1 + ID):02x})")
    s.begin("R-fight")
    s.check("live round", s.confirm_training())
    s.live("R-live", None)
    for setting in (1, 2, 0):
        s.begin(f"R-refill{setting + 1}")
        s.gauge_menu(setting)
        s.set_pcs({cp.REFILL_ENTRY: "refill-entry"})
        s.route_write(P1 + METER, b"\0\0", "P1 meter 0 before the refill")
        s.route_write(P2 + METER, b"\0\0", "P2 meter 0 before the refill")
        seen = []
        for _ in range(8):
            s.advance(30)
            seen.append((s.word(P1 + METER), s.word(P2 + METER)))
        s.drain()
        s.set_pcs({})
        cap = cp.refill_cap(setting)
        s.out(
            f"refill-series LEVEL{setting + 1} ids {s.byte(P1 + ID):02x} "
            f"{s.byte(P2 + ID):02x} P1 {' '.join(f'{a:x}' for a, _ in seen)} "
            f"P2 {' '.join(f'{b:x}' for _, b in seen)}"
        )
        s.snap(s.phase)
        for side in (1, 2):
            final = seen[-1][side - 1]
            s.check(
                f"P{side} refills to {cap:02X} at LEVEL{setting + 1}",
                final == cap,
                f"({final:04x})",
            )


def mirror_pick(s: Built) -> None:
    cp.to_row(s, 1, 0x1E)
    cp.to_row(s, 2, 0x1E)
    s.presses(1, side=1)
    s.presses(1, side=2)
    s.advance(30)
    want = int(s.poke)
    for side, slot in ((1, P1), (2, P2)):
        got = (s.byte(slot + ID), s.byte(slot + MARK))
        s.check(
            f"P{side} CAMMY row one press: 1E mark {want:02x}",
            got == (0x1E, want),
            f"(id {got[0]:02x} mark {got[1]:02x})",
        )
    s.snap("M-list")
    cp.versus_confirm(s)


def versus_list(s: Built, tag: str) -> None:
    s.begin(f"{tag}-entry")
    s.enter("versus")
    s.begin(f"{tag}-pick")
    ok = s.until(lambda m: m[:2] == (1, 1) and m[2] >= 1, 3000)
    s.advance(120)
    s.check("versus list", ok)
    s.entered("versus")


def chain_mirror(s: Built) -> None:
    """Leg M: classic against classic in Versus (control: two Alpha Cammys)."""
    cp.boot(s)
    versus_list(s, "M")
    mirror_pick(s)
    s.both = True
    s.begin("M-fight")
    s.check("live", s.until(cp.ACTIVE, 4000, 5))
    s.advance(20)
    s.live("M-live", None)
    s.cram_check("M-live")
    s.hits(5, side=1)
    s.hits(5, side=2)
    s.snap("M-hits")
    for side, slot in ((1, P1), (2, P2)):
        meter = s.word(slot + METER)
        if s.poke:
            s.check(f"P{side} classic meter 0000", meter == 0, f"({meter:04x})")
        else:
            s.check(f"P{side} Alpha meter rose", meter > 0, f"({meter:04x})")
    s.arcade_rounds(["lose", "lose"], None, "M", current=True)
    s.out(f"M match over: {s.slots()}")


def chain_p2slot(s: Built) -> None:
    """Leg P2: classic Cammy on P2 against fighter 09 (her CHA at 0x00290B10)."""
    cp.boot(s)
    versus_list(s, "P2")
    # Fighter 09's CHA (419,803 bytes) outweighs Cammy's grown one, so hers
    # loads into the smaller slot at 0x00290B10 (0x0600DAE6 orders by size).
    cp.to_row(s, 1, 0x09)
    cp.to_row(s, 2, 0x1E)
    s.presses(1, side=2)
    s.advance(30)
    got = (s.byte(P1 + ID), s.byte(P2 + ID), s.byte(P2 + MARK))
    s.check(
        "P1 not Cammy, P2 CAMMY row one press",
        got[0] != 0x1E and got[1:] == (0x1E, int(s.poke)),
        f"{got}",
    )
    cp.versus_confirm(s)
    s.begin("P2-fight", classic=2 if s.poke else None)
    s.check("live", s.until(cp.ACTIVE, 4000, 5))
    s.advance(20)
    s.live("P2-live", 2 if s.poke else None)
    base = int.from_bytes(s.bus(0x0604F35C + 4, 4), "big")  # CHA_BASES[P2]
    exp = os.environ.get("LEG_EXP", "EXP-0048")
    files = "image-files" if s.poke else "no-classic-files"
    want = (ROOT / "build" / exp / files / "PL1E_CHA.BIN").read_bytes()
    have = b"".join(s.bus(base + at, 2048) for at in range(0, len(want), 2048))
    s.check(
        "P2 CHA slot holds the image's PL1E_CHA.BIN",
        base == 0x00290B10 and have[: len(want)] == want,
        f"(base {base:08X}, {len(want)} bytes)",
    )
    s.snap("P2-live")
    s.arcade_rounds(["lose", "lose"], 2 if s.poke else None, "P2", current=True)
    s.out(f"P2 match over: {s.slots()}")


def chain_watch(s: Built) -> None:
    """Leg W: write watch on the 0.BIN free run from the title onward."""
    cp.boot(s)
    s.watch = True
    s.arm()
    s.out(f"watch armed {WATCH[0]:08X}-{WATCH[1]:08X} frame {s.frame}")
    cp.training_entry(s, "W")
    cp.leg_a(s, "W", refill=False, hits=5)
    s.begin("W-quit", classic=1)
    s.quit(training=True)
    versus_list(s, "WM")
    mirror_pick(s)
    s.both = True
    s.begin("M-wfight")
    s.check("live", s.until(cp.ACTIVE, 4000, 5))
    s.advance(20)
    s.live("M-wlive", None)
    s.hits(5, side=1)
    s.arcade_rounds(["lose", "lose"], None, "M-w", current=True)
    s.begin("W-end")


def main() -> None:
    args = sys.argv[1:]
    if len(args) < 3:
        raise SystemExit(__doc__.split("\n\n")[1])
    run, label, chain = Path(args[0]).resolve(), args[1], args[2]
    control = "--control" in args
    state = Path(args[args.index("--from") + 1]).resolve() if "--from" in args else None
    s = Built(run, label, control)
    s.out(f"chain {chain} {'control image' if control else 'built image'} (no pokes)")
    s.arm()
    chains = {
        "main": lambda: cp.chain_main(s, press=True),
        "training": lambda: cp.chain_training(s),
        "versus": lambda: cp.chain_versus(s),
        "attract": lambda: cp.chain_attract(s, state),
        "challenger": lambda: cp.chain_challenger(s),
        "refill": lambda: chain_refill(s),
        "mirror": lambda: chain_mirror(s),
        "watch": lambda: chain_watch(s),
        "p2slot": lambda: chain_p2slot(s),
    }
    if chain not in chains:
        raise SystemExit(f"unknown chain {chain}")
    chains[chain]()
    s.end_phase()
    s.tsv.close()
    s.out(f"done frame {s.frame} failures {len(s.failures)}: {'; '.join(s.failures)}")


if __name__ == "__main__":
    main()

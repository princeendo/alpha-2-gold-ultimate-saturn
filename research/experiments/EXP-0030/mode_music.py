"""Check Cammy's stage music in Arcade, Versus and Training (CAM-004).

usage: mode_music.py RUN-DIR --expect stage|theme

The run is a cold-booted EXP-0028 launch.sh session on an image built with
``--unlock default``. The EXP-0029 selection gate (``select_gate.Gate``)
saves Mode Select, then reaches a live round with Cammy in each mode by pad
input only: Arcade against a random first opponent, Versus against Ryu on
the RYU stage, and Training against Ken. In each live round this script
reads the stage word ``0x0604F3C4``, the cue table entry
``0x0604998C[stage]`` and the two stream names at ``0x06062AD8`` and
``0x06062AEC``. A cue ``CC`` streams ``SCC0.MUS`` then ``SCC1.MUS``
(EXP-0005).

Each stage music request (``0x0601F8F2``: ``jsr 0x060193D6`` with
R4 = 1, R5 = cue) is logged as a ``music request`` line for the leg.

``--expect stage``: Arcade plays the cue of its stage and Versus keeps the
stock rule, cue ``3C`` (Cammy's theme, cue table entry 20). ``--expect
theme``: Arcade and Versus play cue ``3C`` (the EXP-0029 image). Training
is recorded 600 frames after NORMAL MODE without an expected value;
compare it across images. Gen Music must be Saturn (cold default), so cue
``12`` keeps its stock names. Any mismatch fails the run.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0029"))
import select_gate

CUE_TABLE = 0x4998C
THEME_CUE = 0x3C
REQUEST = "0601F8F2"


class MusicGate(select_gate.Gate):
    """The EXP-0029 gate with the stage music request logged as well."""

    def boot(self) -> None:
        super().boot()
        pcs = (*select_gate.EXCEPTIONS, *select_gate.LOADERS, REQUEST)
        self.agent.command("bp pc " + " ".join(f"{pc}-{pc}" for pc in pcs))

    def events(self, leg: str) -> None:
        lines = self.agent.events()
        for line in lines:
            fields = dict(i.split("=", 1) for i in line.split() if "=" in i)
            if fields.get("PC") == REQUEST:
                print(
                    f"{leg} music request frame {fields.get('frame')} "
                    f"R4 {fields.get('R4')} R5 {fields.get('R5')}",
                    flush=True,
                )
        rest = [line for line in lines if f"PC={REQUEST}" not in line]
        self.agent.events = lambda: rest  # The stock report sees the other lines.
        try:
            super().events(leg)
        finally:
            del self.agent.events


def names_for(cue: int) -> list[str]:
    return [f"S{cue:02X}{part}.MUS" for part in (0, 1)]


def music(gate, leg: str, want_theme: bool | None) -> None:
    stage = int.from_bytes(gate.read(0x4F3C4, 2), "big")
    cue = gate.read(CUE_TABLE + stage)[0] if stage < 0x20 else None
    names = [
        gate.agent.bus_read(a, 16).split(b"\0")[0].decode("ascii", "replace")
        for a in (0x06062AD8, 0x06062AEC)
    ]
    ids = " ".join(f"{i:02x}" for i in select_gate.fight.snapshot(gate.agent)["ids"])
    shown = "none" if cue is None else f"{cue:02x}"
    print(
        f"{leg} music ids {ids} stage {stage:04x} stage cue {shown} "
        f"names {' '.join(names)}",
        flush=True,
    )
    if want_theme is None:
        return
    want = names_for(THEME_CUE if want_theme else (cue if cue is not None else -1))
    gate.check(leg, f"music {'theme' if want_theme else 'stage'}", names == want)


def main() -> None:
    args = sys.argv[2:]
    if args[:1] != ["--expect"] or len(args) != 2 or args[1] not in ("stage", "theme"):
        raise SystemExit(__doc__)
    stage_rule = args[1] == "stage"
    gate = MusicGate(Path(sys.argv[1]).resolve(), poke=False, cammy=True)
    gate.boot()
    gate.check("boot", "gen music saturn", gate.read(0xBE30) == b"\0")
    gate.arcade()
    music(gate, "arcade", not stage_rule)
    gate.versus()
    music(gate, "versus", True)
    gate.training()
    gate.pad.advance(600)
    gate.events("training-later")
    music(gate, "training", None)
    if gate.failures:
        raise SystemExit("FAILED: " + "; ".join(gate.failures))
    print("all checks passed")


if __name__ == "__main__":
    main()

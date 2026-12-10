"""Fixed-input Versus fight for speed, command load and control identity (CAM-017).

usage: perf_leg.py RUN-DIR LABEL PAIR [FRAMES]

RUN-DIR is an EXP-0028 ``launch.sh`` run of any image (CAM-015 or CAM-017).
PAIR: ``classic`` (both sides on the CAMMY row, one Start press each),
``alpha`` (CAMMY row, no press: P1 variant 1, P2 variant 0) or ``ryu-bison``
(P1 Ryu, P2 Bison). Cold boot, Versus, live round; then FRAMES (default 1800)
frames of the same scripted inputs on both pads, set frame by frame from the
live frame, so every build sees identical inputs at identical relative frames.

Writes ``LABEL-perf.tsv``, one row per frame: relative frame, timer, round,
both life words, RAM ``CMD_COUNT``, the drawn commands in the VDP1 VRAM list,
the SHA-256 of those commands and the SHA-256 of all VDP1 VRAM. Screenshots
every 300 frames. No hook check: the image may be CAM-015's, whose hooks differ.
"""

import hashlib
import sys
from importlib import import_module
from pathlib import Path

legs = import_module("research.experiments.EXP-0048.built_legs")
f = import_module("research.experiments.EXP-0051.facts")
fp = import_module("research.experiments.EXP-0049.frame_parts")
cp = legs.cp

CYCLE = 150
# (start, length, keys) within each CYCLE; P1 written facing right. P2 uses the
# same table mirrored, offset by half a cycle.
SCRIPT = (
    (0, 30, "right"),
    (30, 4, "down"),
    (34, 4, "down+right"),
    (38, 4, "right"),
    (42, 4, "right+b"),
    (60, 4, "x"),
    (80, 4, "right"),
    (84, 4, "down"),
    (88, 4, "down+right"),
    (92, 4, "down+right+b"),
    (110, 6, "down+c"),
    (130, 4, "up"),
)


def held(frame: int, p2: bool) -> set[str]:
    at = (frame + (CYCLE // 2 if p2 else 0)) % CYCLE
    keys: set[str] = set()
    for start, length, names in SCRIPT:
        if start <= at < start + length:
            for k in names.split("+"):
                if p2:
                    k = {"right": "left", "left": "right"}.get(k, k)
                keys.add(("2" if p2 else "") + k)
    return keys


def commands(s) -> tuple[int, int, str, str]:
    """RAM ``CMD_COUNT``; drawn commands in the VDP1 VRAM list (``frame_parts.walk``);
    SHA-256 of those 32-byte commands; SHA-256 of all VDP1 VRAM."""
    vram = s.agent.read("vdp1vram", 0, 0x80000)
    found = fp.walk(vram)
    cmds = b"".join(vram[a : a + 32] for a, _c in found)
    return (
        s.word(f.CMD_COUNT),
        len(found),
        hashlib.sha256(cmds).hexdigest()[:16],
        hashlib.sha256(vram).hexdigest()[:16],
    )


class Perf(legs.Built):
    def load_check(self, file: str, why: str) -> None:
        self.out(f"load check skipped ({file}, {why})")


def pick(s: Perf, pair: str) -> None:
    if pair == "ryu-bison":
        s.cell(0x00, 1)
        s.cell(0x0A, 2)
    else:
        cp.to_row(s, 1, 0x1E)
        cp.to_row(s, 2, 0x1E)
        if pair == "classic":
            s.presses(1, side=1)
            s.presses(1, side=2)
    s.advance(30)
    s.out(f"picked {pair}: {s.slots()}")
    cp.versus_confirm(s)


def main() -> None:
    run, label, pair = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
    frames = int(sys.argv[4]) if len(sys.argv) > 4 else 1800
    assert pair in ("classic", "alpha", "ryu-bison"), pair
    s = Perf(run, label, control=False)
    cp.boot(s)
    legs.versus_list(s, "F")
    pick(s, pair)
    s.begin("F-fight")
    s.check("live", s.until(cp.ACTIVE, 4000, 5))
    s.advance(20)
    live = s.frame
    s.out(f"live frame {live} main {s.main()} {s.slots()}")
    s.snap("F-live")
    on: set[str] = set()
    with (run / f"{label}-perf.tsv").open("w") as out:
        out.write(
            "rel\ttimer\tround\tlife1\tlife2\tcmd_count\twalked\tcmd_sha\tvram_sha\n"
        )
        for rel in range(frames):
            want = held(rel, False) | held(rel, True)
            if on - want:
                s.keys("+".join(sorted(on - want)), 0)
            if want - on:
                s.keys("+".join(sorted(want - on)), 1)
            on = want
            s.advance(1)
            count, walked, sha, vram = commands(s)
            row = (
                rel,
                s.byte(cp.TIMER),
                s.byte(cp.ROUND),
                s.word(cp.P1 + cp.LIFE),
                s.word(cp.P2 + cp.LIFE),
                count,
                walked,
                sha,
                vram,
            )
            out.write("\t".join(str(v) for v in row) + "\n")
            if rel % 300 == 299:
                s.snap(f"F-{rel + 1:04d}")
    if on:
        s.keys("+".join(sorted(on)), 0)
    s.end_phase()
    failed = "; ".join(s.failures)
    s.out(f"done frame {s.frame} live {live} failures {len(s.failures)}: {failed}")


if __name__ == "__main__":
    main()

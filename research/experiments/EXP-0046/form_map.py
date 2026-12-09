"""Map the fighter forms that Start presses give on each Arcade roster cell.

usage: form_map.py RUN-DIR --mode arcade|training [--mode ...] [--side 1|2]

CAM-012 (EXP-0046). RUN-DIR is a cold-booted EXP-0025 ``launch.sh`` run.
The boot, mode entry and checks are EXP-0029 ``select_gate.py``'s (imported,
unchanged): it saves ``modeselect.mc0`` with the cursor on ARCADE, and every
mode leg restores it. In each mode the roster is saved once (``roster-MODE``)
with the cursor on its first cell. A walk of 48 moves (right along a row,
down after every 8th, the EXP-0029 walk) records the fighter byte at each
position; each distinct byte is one cell. For each cell the leg restores the
roster, replays the moves to it, waits 30 frames, then presses Start
(6 frames, 45 idle) four times, reading the fighter byte after each press
and saving ``MODE-pSIDE-cell-XX-pN.png`` (N = 0 before the first press).

``--side 2`` runs the M. Bison cell only, on P2: P2 joins with Start, its
cursor (``0x0604FA26``) moves right to Adon (``05``), down until it is on
the last row (``02 0A 0C``), then right until it reads ``0A``, and P2's Start presses
give the forms. Each leg checks that the cursor is on its cell before the
first press.

Output, one line per cell:
``MODE pSIDE cell BASE at K presses B0 B1 B2 B3 B4 forms A1 A2 ...``
then ``MODE pSIDE ids ...`` (every byte seen) and the loaded files.
"""

import sys
from pathlib import Path

P1_BYTE = 0x4F626  # Work RAM H offsets of the fighter bytes.
P2_BYTE = 0x4FA26
PRESSES = 4
MOVES = 48
BISON = 0x0A
BOTTOM_ROW = (0x02, 0x0A, 0x0C)  # The roster's last row (stock walk).
P2_COLUMN = 0x05  # P2 reaches the last row by moving down from this cell.


def cycle(bytes_seen: list[int]) -> list[int]:
    """Distinct IDs in press order, up to the first repeat of the base."""
    out = [bytes_seen[0]]
    for value in bytes_seen[1:]:
        if value == out[0]:
            break
        if value not in out:
            out.append(value)
    return out


def form_table(rows: dict[int, list[int]]) -> dict[int, list[int]]:
    """Each base ID with alternates, mapped to those alternates."""
    return {base: forms[1:] for base, forms in rows.items() if len(forms) > 1}


def walk_p2(gate: object, path: list[int], name: str, done: object, limit: int) -> None:
    """Tap NAME up to LIMIT times until done(P2 byte); append each byte."""
    for _ in range(limit):
        if done(path[-1]):
            return
        gate.tap(name, 14)
        path.append(gate.read(P2_BYTE)[0])


def hexes(values: list[int]) -> str:
    return " ".join(f"{v:02x}" for v in values)


def main() -> None:
    args = sys.argv[2:]
    modes = [args[i + 1] for i, a in enumerate(args) if a == "--mode"]
    side = int(args[args.index("--side") + 1]) if "--side" in args else 1
    if (
        not modes
        or any(m not in ("arcade", "training") for m in modes)
        or side not in (1, 2)
    ):
        raise SystemExit(__doc__.split("\n\n")[1])
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0029"))
    import select_gate  # The emulator stack loads only for the CLI.

    gate = select_gate.Gate(Path(sys.argv[1]).resolve(), poke=False, cammy=False)
    gate.boot()

    def move(k: int) -> None:
        gate.tap("down" if k % 8 == 7 else "right", 14)

    for mode in modes:
        gate.enter(mode)
        ready = (
            gate.until(select_gate.ROSTER, 2400)
            and gate.read(0x66000, 4) == select_gate.SELECT
        )
        gate.check(mode, "roster", ready)
        gate.entered(mode)
        gate.pad.advance(60)
        gate.agent.run()
        gate.agent.savestate(gate.run / f"roster-{mode}.mc0")
        gate.agent.pause()

        def restore() -> None:
            gate.agent.run()
            gate.agent.command(f"loadstate {gate.run / f'roster-{mode}.mc0'}", "pause")  # noqa: B023
            gate.pad.advance(2)

        seen: set[int] = set()
        rows: dict[int, list[int]] = {}
        if side == 1:
            walk = [gate.read(P1_BYTE)[0]]
            for k in range(MOVES):
                move(k)
                walk.append(gate.read(P1_BYTE)[0])
            print(f"{mode} p1 walk {hexes(walk)}", flush=True)
            cells = {}
            for k, value in enumerate(walk):
                cells.setdefault(value, k)
            byte, start = P1_BYTE, "start"
        else:
            byte, start = P2_BYTE, "2start"
            cells = {BISON: None}
        for base, at in cells.items():
            restore()
            if side == 1:
                for k in range(at):
                    move(k)
            else:
                gate.tap("2start", 60)  # P2 joins.
                print(f"{mode} p2 joined at {gate.read(P2_BYTE)[0]:02x}", flush=True)
                path = [gate.read(P2_BYTE)[0]]

                # Down from Ken's column (P2's join cell) cycles 10 0B 11 01;
                # down from Adon's (05) reaches the last row (probe-p2 log).
                walk_p2(gate, path, "2right", lambda v: v == P2_COLUMN, 5)
                walk_p2(gate, path, "2down", lambda v: v in BOTTOM_ROW, 6)
                walk_p2(gate, path, "2right", lambda v: v == BISON, 3)
                print(f"{mode} p2 path {hexes(path)}", flush=True)
                at = len(path) - 1
            gate.pad.advance(30)
            presses = [gate.read(byte)[0]]
            gate.check(mode, f"p{side} cursor on {base:02x}", presses[0] == base)
            gate.snap(f"{mode}-p{side}-cell-{base:02x}-p0")
            for n in range(1, PRESSES + 1):
                gate.tap(start, 45)
                presses.append(gate.read(byte)[0])
                gate.snap(f"{mode}-p{side}-cell-{base:02x}-p{n}")
            seen.update(presses)
            rows[presses[0]] = cycle(presses)
            forms = hexes(rows[presses[0]][1:])
            print(
                f"{mode} p{side} cell {base:02x} at {at}",
                f"presses {hexes(presses)} forms {forms}",
                flush=True,
            )
        print(f"{mode} p{side} ids {hexes(sorted(seen))}", flush=True)
        table = form_table(rows)
        print(
            f"{mode} p{side} table "
            + "; ".join(f"{b:02x}: {hexes(f)}" for b, f in table.items())
        )
        gate.events(mode)
    if gate.failures:
        raise SystemExit("FAILED: " + "; ".join(gate.failures))
    print("done")


if __name__ == "__main__":
    main()

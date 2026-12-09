"""Cammy's in-fight colour RAM in a Training round (EXP-0047 Part 3).

usage: palette_live.py live RUN-DIR LABEL CHECKPOINT BUTTON
       palette_live.py poke RUN-DIR LABEL STATE [INDEX=WORD ...]

``live``: RUN-DIR is an EXP-0028 ``launch.sh`` run of the default image;
CHECKPOINT.mc0 is a Training roster with P1's cursor on the M. Bison cell.
The leg presses Start twice (6 frames, 45 idle; fighter byte 1E), confirms
the fighter with BUTTON (a b c x y z), then X five times, 70 frames apart
(Manual and speed, the dummy's fighter and settings), as EXP-0046
``form_trace.py`` does. It waits for the Training menu, picks NORMAL MODE
(A) and waits until P1 has control (main state ``1.2.2.1``) plus 30
frames. From the first Start press it logs calls of the palette loader
``0x0608168E`` (R4 slot, R5 palette set), CPU writes to P1's colour 8 in
the CRAM shadow (``0x06054A1C``) and in the restore copy (``0x06063DB4``),
reads of P1's palette-set pointer ``0x0600C060`` and calls of the copy
``0x06037E34`` from Cammy's palette sets or into the CRAM shadow, and prints them and
P1's slot bytes
+0xC0..+0xDF, writes work RAM H to build/EXP-0047/task3-ram-LABEL.bin,
saves LABEL-live.png and LABEL-live.mc0, and writes that state's VDP2
colour RAM to build/EXP-0047/task3-cram-LABEL.bin.

``poke``: restores STATE.mc0 and writes each WORD (hex) to P1's bank INDEX
(hex) in the game's CRAM shadow (``0x06054A0C + 2 * INDEX``), then sets
the upload flag ``0x06053C06`` to 1. It advances 2 frames, saves LABEL.mc0
and LABEL.png, then 120 more for LABEL-f122.mc0 and .png, and prints the
colour RAM bank 0x700 from each state with whether the pokes are there.
With no INDEX=WORD it still sets the flag: the unpoked control.
"""

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
import pads  # noqa: E402

sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/memory"))
import mcs_extract as mcs  # noqa: E402

fight = pads.fight
P1 = 0x0604F584
LOADER = 0x0608168E  # PLAYER.Z: copy palette set R5 for slot R4 to the CRAM shadow.
SHADOW = 0x06054A0C  # P1 bank in the CRAM shadow (0x06053C0C + 0xE00).
FLAG = 0x06053C06  # Set to 1 by the loader: upload the shadow to CRAM.
BACKUP = 0x06063DA4  # P1 copy the restore at 0x0602A51A reads (0x06063CE4 + 0xC0).
DMA = 0x06037E34  # 0.BIN copy: R4 destination, R5 source, R6 count.
SET0, END = 0x060A872C, 0x060A89EC  # PL1E0.Z palette sets 0 and 1 (+0x160 each).
BANK = 0xE00  # P1 body bank in colour RAM (colours 0x700-0x70F).
TRAINING_MENU = (1, 2, 2, 0)
ACTIVE = (1, 2, 2, 1)


def cram(state: Path) -> bytes:
    """VDP2 colour RAM (4 KiB, big-endian words) from a Mednafen save state.

    The agent build has no colour RAM space (its ``physical`` space reads
    0x05F00000 as zeros), so this parses VDP2/CRAM with the NWD
    ``mcs_extract.py`` (uint16 elements, stored little-endian here).
    """
    state_data = mcs.parse_state(state.read_bytes())
    stored = state_data.sections["VDP2"]["CRAM"]
    return stored if state_data.header.big_endian_data else mcs.swap_elements(stored, 2)


def save(agent, state: Path, out: Path) -> bytes:
    """Save a state (the agent saves only while running), write its CRAM to OUT."""
    agent.run()
    agent.savestate(state)
    agent.pause()
    data = cram(state)
    out.write_bytes(data)
    return data


def live(run: Path, label: str, checkpoint: str, button: str) -> None:
    pad = pads.Pad(run)
    agent = pad.agent

    def tap(name: str, rest: int) -> None:
        pad.hold(name, 6)
        pad.advance(rest)

    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    pad.advance(2)
    shadow = f"{SHADOW + 0x10:08X}-{SHADOW + 0x11:08X}"
    backup = f"{BACKUP + 0x10:08X}-{BACKUP + 0x11:08X}"
    agent.command(
        "bpmode log",
        f"bp pc {LOADER:08X}-{LOADER:08X} {DMA:08X}-{DMA:08X}",
        f"bp write {shadow} {backup} 06055A1C-06055A1D 26054A1C-26054A1D",
        "bp read 0600C060-0600C063",
    )
    agent.clear_events()
    for _ in range(2):
        tap("start", 45)
    fighter = agent.read("workramh", 0x4F626, 1)[0]
    print(f"{label} fighter {fighter:02x}", flush=True)
    if fighter != 0x1E:
        raise SystemExit(f"fighter {fighter:02x}, wanted 1e")
    tap(button, 70)
    for _ in range(5):
        tap("x", 70)
    for _ in range(0, 3000, 15):
        if fight.snapshot(agent)["main"] == TRAINING_MENU:
            break
        pad.advance(15)
    pad.advance(120)
    tap("a", 120)
    for _ in range(0, 1200, 5):
        if fight.snapshot(agent)["main"] == ACTIVE:
            break
        pad.advance(5)
    pad.advance(30)
    print(f"{label} live {fight.snapshot(agent)}", flush=True)
    slot = agent.bus_read(P1 + 0xC0, 0x20)
    print(f"{label} slot+C0 {slot.hex(' ')}", flush=True)
    out = ROOT / "build/EXP-0047"
    out.mkdir(parents=True, exist_ok=True)
    for line in agent.events():
        fields = dict(i.split("=", 1) for i in line.split() if "=" in i)
        keys = ("frame", "PC", "PR", "R4", "R5", "R6")
        source, target = int(fields["R5"], 16), int(fields["R4"], 16) & 0x0FFFFFFF
        if fields.get("PC") == f"{DMA:08X}" and not (
            SET0 <= source < END or SHADOW - 0xE00 <= target < SHADOW + 0x200
        ):
            continue  # Only copies from Cammy's palette sets or into the shadow.
        print(f"{label} event {' '.join(f'{k} {fields.get(k)}' for k in keys)}")
    agent.clear_events()
    agent.command("bp pc", "bp write", "bp read")
    blocks = range(0, 0x100000, 0x10000)
    ram = b"".join(agent.read("workramh", o, 0x10000) for o in blocks)
    (out / f"task3-ram-{label}.bin").write_bytes(ram)
    agent.screenshot(run / f"{label}-live.png")
    save(agent, run / f"{label}-live.mc0", out / f"task3-cram-{label}.bin")
    print(f"{label} saved {fight.snapshot(agent)}", flush=True)


def poke(run: Path, label: str, state: str, mapping: dict[int, int]) -> None:
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (state + '.mc0')}", "pause")
    frame = fight.snapshot(agent)["frame"]
    for index, word in sorted(mapping.items()):
        address = SHADOW + 2 * index
        old = agent.bus_read(address, 2).hex().upper()
        print(f"{label} f{frame} poke {address:08X} [{index:X}] {old} -> {word:04X}")
        agent.bus_write(address, struct.pack(">H", word))
    old = agent.bus_read(FLAG, 1).hex().upper()
    print(f"{label} frame {frame} poke {FLAG:08X} {old} -> 01 (upload flag)")
    agent.bus_write(FLAG, b"\x01")
    out = ROOT / "build/EXP-0047"
    for step, name in ((2, label), (120, f"{label}-f122")):
        pad.advance(step)
        data = save(agent, run / f"{name}.mc0", out / f"task3-cram-{name}.bin")
        bank = struct.unpack(">16H", data[BANK : BANK + 32])
        good = all(bank[i] == w for i, w in mapping.items())
        words = " ".join(f"{w:04X}" for w in bank)
        print(f"{name} {fight.snapshot(agent)} cram E00 {words} poked {good}")
        agent.screenshot(run / f"{name}.png")


def main() -> None:
    args = sys.argv[1:]
    if len(args) == 5 and args[0] == "live":
        live(Path(args[1]).resolve(), args[2], args[3], args[4])
    elif len(args) >= 4 and args[0] == "poke":
        mapping = {int(i, 16): int(w, 16) for i, w in (a.split("=") for a in args[4:])}
        poke(Path(args[1]).resolve(), args[2], args[3], mapping)
    else:
        raise SystemExit(__doc__.split("\n\n")[0])


if __name__ == "__main__":
    main()

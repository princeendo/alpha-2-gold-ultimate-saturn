"""Watch a Training fight load from a cold boot (CAM-017 Task 6).

usage: fight_state.py RUN-DIR LABEL [alpha]

Cold boot of the image in RUN-DIR (EXP-0028 ``launch.sh``), Training, P1
classic Cammy (``alpha``: Alpha Cammy) against the default dummy, as EXP-0049
``parts_leg.py``. After the Training menu (NORMAL MODE), every 30 frames for
2,400 it logs the master's PC and how many 64-byte blocks of P1's ``PL1E0.Z``
(``0x060A2C00``) and ``PL1E_CHA.BIN`` (``0x00200000``) match the files in
``build/EXP-0051/grown``, and the table pointer ``0x0600C06C``; then it scans
work RAM for both files' first bytes and checks for a live round.
"""

import os
import sys
from importlib import import_module
from pathlib import Path

legs = import_module("research.experiments.EXP-0048.built_legs")
cp = legs.cp


def main() -> None:
    run, label = Path(sys.argv[1]).resolve(), sys.argv[2]
    alpha = len(sys.argv) > 3 and sys.argv[3] == "alpha"
    cp.NAMED["00000000"] = "null-call"  # a jump to 0 runs the BIOS reset code
    s = legs.Built(run, label, control=False)
    s.arm()
    if os.environ.get("SMPC"):  # log every write to the SMPC registers instead
        s.agent.command("bp write 00100000-0010007F 20100000-2010007F")
    cp.boot(s)
    cp.training_entry(s, "P")
    s.begin("P-pick")
    s.advance(60)
    s.cell(0x0A)
    s.presses(2 if alpha else 3)
    s.begin("P-fight", classic=None if alpha else 1)
    grown = Path(__file__).resolve().parents[3] / "build/EXP-0051/grown"
    z, cha = (grown / "PL1E0.Z").read_bytes(), (grown / "PL1E_CHA.BIN").read_bytes()

    def read(address: int, n: int) -> bytes:
        return b"".join(
            s.agent.bus_read(address + i, min(2048, n - i)) for i in range(0, n, 2048)
        )

    for _ in range(6):
        s.tap("x", 70)
    s.check("training menu", s.until(cp.TRAINING_MENU, 3000))
    s.advance(120)
    restore = os.environ.get("RESTORE")  # "LO:HI" Z offsets (hex) put back to stock
    if restore:
        lo, hi = (int(v, 16) for v in restore.split(":"))
        stock = (grown.parents[0] / "no-classic-files/PL1E0.Z").read_bytes()
        live = read(0x060A2C00, len(stock))
        n = 0
        for at in range(lo, min(hi, len(stock))):
            if live[at] != stock[at]:
                s.agent.bus_write(0x060A2C00 + at, stock[at : at + 1])
                n += 1
        s.out(f"restore {restore}: {n} bytes put back, Z head {live[:4].hex()}")
    for env, address in (("ZTAIL", 0x060A2C00 + 83_803), ("CHATAIL", 0x00262A20)):
        if os.environ.get(env):  # bisection: bytes to write over a grown tail
            data = Path(os.environ[env]).read_bytes()
            for at in range(0, len(data), 2048):
                s.agent.bus_write(address + at, data[at : at + 2048])
            s.out(f"{env}: wrote {len(data)} bytes at {address:08X}")
    s.keys("a", 1)  # NORMAL MODE
    last = None
    for step in range(700):  # frame by frame through the load and round init
        s.advance(1)
        if step == 8:
            s.keys("a", 0)
        if step == 0:
            files = grown.parents[0] / "image-files"
            for name, address in (
                ("PL1E_CHA.BIN", 0x00200000),
                ("PL01_CHA.BIN", 0x00290B10),
                ("PL1E0.Z", 0x060A2C00),
                ("PL011.Z", 0x060BFC00),
                ("PLAYER.Z", 0x06075C00),
            ):
                want = (files / name).read_bytes()
                got = read(address, len(want))
                bad = [
                    i
                    for i in range(0, len(want), 2048)
                    if got[i : i + 2048] != want[i : i + 2048]
                ]
                first = hex(bad[0]) if bad else "-"
                s.out(
                    f"loaded {name} at {address:08X}: {len(bad)} bad, first {first}"
                )
        pc = s.agent.regs().get("PC", 0)
        head = read(0x060A2C00, 16)
        tail = read(0x060A2C00 + 83_803, len(z) - 83_803)
        bad = [
            i
            for i in range(0, len(tail), 256)
            if tail[i : i + 256] != z[83_803 + i : 83_803 + i + 256]
        ]
        table = read(0x0600C06C, 8).hex()
        state = (pc >> 24, head, len(bad), table)
        if state != last:
            where = f"{83_803 + bad[0]:X}" if bad else "-"
            s.out(
                f"step frame {s.frame} PC {pc:08X} Z@060A2C00 {head[:4].hex()} "
                f"tail bad 256B {len(bad)} first Z+{where} table {table}"
            )
            last = state
    for _ in range(20):
        s.advance(30)
        rz, rc = read(0x060A2C00, len(z)), read(0x00200000, len(cha))
        zs = sum(rz[i : i + 64] == z[i : i + 64] for i in range(0, len(z), 64))
        cs = sum(rc[i : i + 64] == cha[i : i + 64] for i in range(0, len(cha), 64))
        s.out(
            f"watch frame {s.frame} Z blocks {zs}/{-(-len(z) // 64)} CHA blocks "
            f"{cs}/{-(-len(cha) // 64)} table {read(0x0600C06C, 4).hex()} "
            f"PC {s.agent.regs().get('PC', 0):08X}"
        )
    for name, data in (("PL1E0.Z", z), ("PL1E_CHA.BIN", cha)):
        for base, size in ((0x00200000, 0x100000), (0x06000000, 0x100000)):
            ram = read(base, size)
            at = ram.find(data[:64])
            where = "none" if at < 0 else hex(base + at)
            s.out(f"scan {name} head in {base:08X}: {where}")
    s.check("live round", s.to_live())
    s.out(f"done frame {s.frame} failures {len(s.failures)}: {'; '.join(s.failures)}")


if __name__ == "__main__":
    main()

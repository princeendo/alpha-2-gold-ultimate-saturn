"""Verify all four DRA-037 hardware-reported fixes on SFA2G-DRA-037 (EXP-0155).

usage: verify_dra037.py MODE RUN

Modes (all run in Mednafen 1.32.1 with 4 MiB, icache on, ``-sound.volume 0``):
- ``linn-alpha-x``: Dramatic Battle, Linn (P1) + Alpha Cammy picked with ``X``.
  Checks:
  1. Bug 1: P2 select nameplate stays ``CAMMY`` even after ``P2+0xA2`` is overwritten
     with Match 1's opponent during P1's style/speed menus.
  2. Bug 2: Linn HUD portrait faces right toward the timer with zero occlusion.
  3. Bug 3: Repainting ``P1_ROW`` (burn) paints partner Cammy, and restoring
     ``STORED`` (whose word 0 is ``0x0000`` for Linn) restores partner Cammy back to
     her normal palette.
  4. Bug 4: Partner Alpha Cammy picked with ``X`` wears stock blue
     (``fb0c e28c ca08 b184 a100 815e``), not pink.
- ``linn-alpha-a``: Dramatic Battle, Linn (P1) + Alpha Cammy picked with ``A``
  (stock teal/green ``bbd2 9b0e 9a8a 9206 8942 80de``).
- ``linn-classic-x``: Dramatic Battle, Linn (P1) + Classic Cammy picked with ``X``
  (green suit + red beret).
- ``linn-classic-a``: Dramatic Battle, Linn (P1) + Classic Cammy picked with ``A``
  (white suit + pink beret).
- ``versus-linn``: Versus, Linn (P1) vs Linn (P2); captures fight HUD to inspect both
  mirrored facing directions next to the round timer.
"""

from __future__ import annotations

import struct
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0135"))
import arcade

play = arcade.play
mode = import_module("research.experiments.EXP-0093.dramatic")
fc = import_module("research.experiments.EXP-0086.fight_colours")
contact = mode.contact
drawing = mode.drawing

FIGHTING = (1, 2, 2, 1)
PARTNER_ROW = drawing.PALETTE + 32 * mode.PARTNER_BANK
ALPHA_X = struct.pack(">6H", 0xFB0C, 0xE28C, 0xCA08, 0xB184, 0xA100, 0x815E)
ALPHA_A = struct.pack(">6H", 0xBBD2, 0x9B0E, 0x9A8A, 0x9206, 0x8942, 0x80DE)
CLASSIC_X = struct.pack(">6H", *fc.CLASSIC[0])
CLASSIC_A = struct.pack(">6H", *fc.CLASSIC[1])
BERET_X = struct.pack(">5H", *fc.berets(0))
BERET_A = struct.pack(">5H", *fc.berets(1))


def move_to(p: play.Play, slot: int, target: int, pad: str = "") -> None:
    """Move ``slot``'s cursor to fighter ``target`` (0x1E via Bison 0x0A)."""
    want = 0x0A if target == 0x1E else target
    for step in range(48):
        if p.byte(slot + 0xA2) == want:
            return
        btn = pad + ("down" if step % 5 == 4 else "right")
        p.pad.hold(btn, 6)
        p.pad.advance(14)
    raise RuntimeError(f"cursor did not reach {want:02X}, at {p.byte(slot + 0xA2):02X}")


def pick(
    p: play.Play,
    slot: int,
    spec: tuple[int, int, int],
    key: str,
    name: str,
    pad: str = "",
) -> None:
    target, starts, mark = spec
    move_to(p, slot, target, pad)
    for _ in range(max(starts, 6)):
        if (p.byte(slot + 0xA2), p.byte(slot + 0x11F)) == (target, mark):
            break
        p.press(pad + "start", 45)
    got = (p.byte(slot + 0xA2), p.byte(slot + 0x11F))
    assert got == (target, mark), f"{name}: got {got}, want {(target, mark)}"
    p.press(pad + key, 45)


def run_dramatic(
    name: str,
    p: play.Play,
    third_spec: tuple[int, int, int],
    third_key: str,
    want_suit: bytes,
    want_beret: bytes | None = None,
    check_select_and_burn: bool = False,
) -> None:
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.load(p.run / "menu.mc0")
    p.agent.clear_events()
    p.row(6)  # Dramatic Battle
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    pick(p, play.P1, (0x04, 3, 2), "x", f"{name}-p1")
    pick(p, play.P2, third_spec, third_key, f"{name}-p2")
    if check_select_and_burn:
        p.snap(f"{name}-partner-picked")
    snapped_opp = False
    for t in range(450):
        now = p.words(play.MAIN, 4)
        if now == FIGHTING:
            break
        if check_select_and_burn and now[:2] == (1, 1) and not snapped_opp:
            p2_id = p.byte(play.P2 + 0xA2)
            playing = p.byte(play.G + mode.PLAYING)
            if p2_id != 0x1E and playing == 1:
                p.pad.advance(4)
                p.snap(f"{name}-after-opponent-set")
                print(
                    f"{name}: select check P2+0xA2={p2_id:02X} PLAYING={playing}",
                    flush=True,
                )
                snapped_opp = True
        if now[:2] == (1, 1) and t % 3 == 0:
            p.press("x", 10)
        p.pad.advance(10)
    else:
        raise RuntimeError(f"{name}: fight not reached: {p.state()}")

    p.pad.advance(90)
    p.snap(f"{name}-start")
    row = p.agent.bus_read(PARTNER_ROW, 32)
    got_suit = row[16:28]
    print(f"{name}: partner suit={got_suit.hex()} want={want_suit.hex()}", flush=True)
    assert got_suit == want_suit, f"{name}: suit {got_suit.hex()} != {want_suit.hex()}"
    if want_beret is not None:
        beret = p.agent.bus_read(mode.BERET_ROW, 10)
        print(
            f"{name}: partner beret={beret.hex()} want={want_beret.hex()}", flush=True
        )
        assert beret == want_beret, f"{name}: beret {beret.hex()} != {want_beret.hex()}"

    if check_select_and_burn:
        # Verify contact.py:one live in Mednafen across burn and unburn when P1 is Linn:
        # break at base.ONE (0x0607609E) until r4 == THIRD, then break at its return PC.
        p1_word0 = struct.unpack(">H", p.agent.bus_read(contact.P1_ROW, 2))[0]
        stored_full = p.agent.bus_read(contact.STORED, 32)
        stored0 = struct.unpack(">H", stored_full[:2])[0]
        plain_before = p.agent.bus_read(contact.PLAIN, 32)
        print(
            f"{name}: burn setup p1_row[0]={p1_word0:04x} stored[0]={stored0:04x}",
            flush=True,
        )
        assert stored0 == 0x0000, f"expected Linn stored[0]==0x0000, got {stored0:04x}"
        assert p.agent.bus_read(PARTNER_ROW, 32) == plain_before

        base_one = f"{mode.base.ONE:08X}-{mode.base.ONE:08X}"
        p.agent.bpmode("halt")
        p.agent.breakpoints("pc", [base_one])
        pr: int | None = None
        for _ in range(40):
            p.agent.run()
            p.agent.wait_halted()
            regs = {k.lower(): v for k, v in p.agent.regs().items()}
            if regs.get("r4") == play.THIRD:
                pr = regs["pr"]
                break
        assert pr is not None, "never hit base.ONE for THIRD"
        ret_bp = f"{pr:08X}-{pr:08X}"
        print(f"{name}: base.ONE(THIRD) return PC={pr:08X}", flush=True)

        # Burn phase: simulate base.ONE repainting P1_ROW to solid red/orange, halt
        # right after contact.py:one finishes painting (0x060A108C) to inspect it.
        burn_row = struct.pack(">16H", 0x8000, *[0x801F] * 15)
        done_bp = f"{pr + 0x2A:08X}-{pr + 0x2A:08X}"  # 0x060A108C (as_it_was)
        p.agent.breakpoints("pc", [ret_bp])
        p.agent.run()
        p.agent.wait_halted()
        kept0 = struct.unpack(">H", p.agent.bus_read(contact.KEPT, 2))[0]
        assert kept0 == 0x0001, f"expected KEPT[0]==0x0001 sentinel, got {kept0:04x}"
        p.agent.bus_write(contact.P1_ROW, burn_row)
        p.agent.breakpoints("pc", [done_bp])
        p.agent.run()
        p.agent.wait_halted()
        row_burned = p.agent.bus_read(PARTNER_ROW, 32)
        p.snap(f"{name}-burned")
        want_burned = struct.pack(">6H", *[0x801F] * 6)
        print(f"{name}: burned suit={row_burned[16:28].hex()}", flush=True)
        assert row_burned[16:28] == want_burned, (
            f"burn did not repaint partner: {row_burned[16:28].hex()}"
        )

        # Unburn phase: restore Linn's STORED (word 0 == 0x0000!) just like 0x0607CFB4.
        p.agent.breakpoints("pc", [ret_bp])
        p.agent.run()
        p.agent.wait_halted()
        p.agent.bus_write(contact.P1_ROW, stored_full)
        p.agent.bpmode("log")
        p.agent.breakpoints("pc", [arcade.FAULTS])
        p.agent.clear_events()
        p.pad.advance(4)
        row_after = p.agent.bus_read(PARTNER_ROW, 32)
        p.snap(f"{name}-unburned")
        print(
            f"{name}: unburned suit={row_after[16:28].hex()} "
            f"plain={plain_before[16:28].hex()}",
            flush=True,
        )
        assert row_after == plain_before, (
            f"partner did not unburn: {row_after.hex()} != {plain_before.hex()}"
        )
        if not snapped_opp:
            print(f"{name}: warning - opponent overwrite snap missed", flush=True)

    exc = p.agent.events()
    print(f"{name}: exceptions={len(exc)}", flush=True)
    assert len(exc) == 0, f"{name}: faults={exc[:3]}"


def run_versus(p: play.Play) -> None:
    versus_list = 0x060635A6
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.load(p.run / "menu.mc0")
    p.agent.clear_events()
    p.row(2)  # Versus Mode list (row 19 is Linn, EXP-0150)
    p.pad.advance(400)
    for s in range(2):
        for _ in range(24):
            if p.byte(versus_list + 16 * s + 3) == 19:
                break
            p.press("2up" if s else "up", 14)
        else:
            raise RuntimeError(f"versus: P{s + 1} did not reach row 19")
    ids = [(p.byte(slot + 0xA2), p.byte(slot + 0x11F)) for slot in (play.P1, play.P2)]
    print(f"versus-linn: list ids={ids}", flush=True)
    p.press("a+2b", 60)
    p.press("a+2a", 40)
    p.press("a", 40)
    p.press("start", 120)
    p.press("a+2a")
    p.until(FIGHTING, 6000, 20)
    p.pad.advance(90)
    p.snap("versus-linn-hud")
    exc = p.agent.events()
    print(f"versus-linn: exceptions={len(exc)}", flush=True)
    assert len(exc) == 0, f"versus-linn: faults={exc[:3]}"


def main() -> None:
    name, run = sys.argv[1], Path(sys.argv[2])
    p = play.Play(run)
    if name == "linn-alpha-x":
        run_dramatic(name, p, (0x1E, 1, 0), "x", ALPHA_X, check_select_and_burn=True)
    elif name == "linn-alpha-a":
        run_dramatic(name, p, (0x1E, 1, 0), "a", ALPHA_A)
    elif name == "linn-classic-x":
        run_dramatic(name, p, (0x1E, 2, 1), "x", CLASSIC_X, BERET_X)
    elif name == "linn-classic-a":
        run_dramatic(name, p, (0x1E, 2, 1), "a", CLASSIC_A, BERET_A)
    elif name == "versus-linn":
        run_versus(p)
    else:
        raise SystemExit(f"unknown mode {name!r}")


if __name__ == "__main__":
    main()

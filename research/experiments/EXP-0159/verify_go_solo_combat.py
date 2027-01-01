"""Verify Go Solo combat, voices, and edge cases in Mednafen (DRA-034, EXP-0159).

usage: verify_go_solo_combat.py SUBCMD RUN
Subcommands:
  boot, natural_bar, ko_p2_first_natural, ko_third_first_natural,
  throws, crossup, projectiles_and_ff, supers, double_ko, timeout_and_draw,
  voices, mirror, pacing, cart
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
solo = import_module("research.experiments.EXP-0158.solo")
v158 = import_module("research.experiments.EXP-0158.verify_go_solo_proto")

G, P1, P2, THIRD, MAIN = play.G, play.P1, play.P2, play.THIRD, play.MAIN
FIGHTING = (1, 2, 2, 1)
TIMER = G + 0x49
LOOPS = G + 0x56


def rd16(p: play.Play, addr: int) -> int:
    return int(struct.unpack(">h", p.agent.bus_read(addr, 2))[0])


def rd_u32(p: play.Play, addr: int) -> int:
    return int(struct.unpack(">I", p.agent.bus_read(addr, 4))[0])


def set_life(p: play.Play, slot: int, value: int) -> None:
    p.agent.bus_write(slot + mode.LIFE, struct.pack(">2h", value, value))


def bar_cells(p: play.Play) -> list[int]:
    raw = p.agent.bus_read(mode.SCREEN + 0xD8 * 4, 19 * 4)
    return list(struct.unpack(">19I", raw))


def ensure_fight1(p: play.Play) -> None:
    if (p.run / "fight1.mc0").exists():
        p.load(p.run / "fight1.mc0")
        return
    if (p.run / "menu.mc0").exists():
        p.load(p.run / "menu.mc0")
    else:
        p.menu()
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    p.row(6)  # Dramatic Battle
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    p.press("x", 45)
    v158.wait_fight(p, "solo-f1", first=True)
    p.save("fight1")


def run_boot(p: play.Play) -> None:
    ensure_fight1(p)
    p.snap("boot-fight1")
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    cpus = (p.byte(P1 + 0xC5), p.byte(P2 + 0xC5), p.byte(THIRD + 0xC5))
    xs = (rd16(p, P1 + 0x10), rd16(p, P2 + 0x10), rd16(p, THIRD + 0x10))
    print(f"[boot] ids={ids} cpus={cpus} xs={xs} exc={len(p.agent.events())}")
    assert ids[0] == 0x00 and ids[1] == 0x0A
    assert cpus == (0, 1, 1)
    assert xs[0] < xs[1] and xs[0] < xs[2]
    assert len(p.agent.events()) == 0


def run_natural_bar(p: play.Play) -> None:
    ensure_fight1(p)
    p.agent.clear_events()
    # Freeze CPU inputs momentarily? No, let natural combat play while P1 attacks both.
    d8_0 = rd_u32(p, mode.SCREEN + 0xD8 * 4)
    p2_hp0 = rd16(p, P2 + mode.LIFE)
    th_hp0 = rd16(p, THIRD + mode.LIFE)
    swaps = 0
    seen_p2_dmg = False
    seen_th_dmg = False
    for step in range(40):
        p2_hp = rd16(p, P2 + mode.LIFE)
        th_hp = rd16(p, THIRD + mode.LIFE)
        if p2_hp < p2_hp0 and not seen_p2_dmg:
            seen_p2_dmg = True
            cells = bar_cells(p)
            p.snap("natural-bar-p2")
            print(
                f"[natural_bar] P2 hit {p2_hp0}->{p2_hp} d8={cells[0]:#x} "
                f"d9..ea={hex(cells[1])}..{hex(cells[18])}"
            )
            swaps += 1
        if th_hp < th_hp0 and not seen_th_dmg:
            seen_th_dmg = True
            cells = bar_cells(p)
            p.snap("natural-bar-third")
            print(
                f"[natural_bar] THIRD hit {th_hp0}->{th_hp} d8={cells[0]:#x} "
                f"d9..ea={hex(cells[1])}..{hex(cells[18])}"
            )
            swaps += 1
        if seen_p2_dmg and seen_th_dmg:
            break
        # Step close to whichever CPU hasn't been hit yet without touching life!
        target = THIRD if seen_p2_dmg else P2
        ax = rd16(p, P1 + 0x10)
        dx = rd16(p, target + 0x10)
        if abs(dx - ax) > 64:
            p.agent.bus_write(target + 0x10, struct.pack(">h", ax + 48))
        p.fight(18, "toward+y,-,toward+z,-,toward+b,-", "-")
        # If target wasn't hit yet, keep P1 healthy naturally only if very low.
        if step == 39:
            break
    d8_1 = rd_u32(p, mode.SCREEN + 0xD8 * 4)
    cells = bar_cells(p)
    # Every cell in 0xD9..0xEA should have attribute 0x407E (top 16 bits) after damage.
    attrs = {(c >> 16) & 0xFFFF for c in cells[1:]}
    print(
        f"[natural_bar] swaps={swaps} d8_0={d8_0:#x} d8_1={d8_1:#x} "
        f"p2={rd16(p, P2 + mode.LIFE)} third={rd16(p, THIRD + mode.LIFE)} "
        f"attrs={[hex(a) for a in sorted(attrs)]} exc={len(p.agent.events())}"
    )
    assert seen_p2_dmg and seen_th_dmg, "did not land natural hits on both CPUs"
    assert d8_1 == d8_0, (hex(d8_0), hex(d8_1))
    assert attrs == {0x407E}, attrs
    assert len(p.agent.events()) == 0


def ko_natural(p: play.Play, defender: int, other: int) -> None:
    """Finish ``defender`` using real P1 throws (never writing defender's life)."""
    for _step in range(200):
        if rd16(p, defender + mode.LIFE) < 0:
            return
        if p.words(MAIN, 4) != FIGHTING:
            return
        p.agent.bus_write(TIMER, bytes([99]))
        if rd16(p, P1 + mode.LIFE) < 60:
            set_life(p, P1, 120)
        if 0 <= rd16(p, other + mode.LIFE) < 60:
            set_life(p, other, 120)
        ax = rd16(p, P1 + 0x10)
        p.agent.bus_write(defender + 0x10, struct.pack(">h", ax + 28))
        if rd16(p, other + mode.LIFE) >= 0:
            p.agent.bus_write(other + 0x10, struct.pack(">h", max(400, ax + 240)))
        # Wait long enough between attempts for throw/knockdown recovery to clear.
        p.pad.hold("right+z", 4)
        p.pad.advance(36)
    raise RuntimeError(f"natural KO of {defender:#x} failed: {p.state()}")


def resnap(p: play.Play, name: str) -> None:
    path = p.run / f"{name}.png"
    if path.exists():
        path.unlink()
    p.snap(name)


def run_ko_order(p: play.Play, first: int, second: int, tag: str) -> None:
    ensure_fight1(p)
    p.agent.clear_events()
    ko_natural(p, first, second)
    p.pad.advance(45)
    now = p.words(MAIN, 4)
    wins_mid = p.byte(P1 + mode.WINS)
    link = rd_u32(p, P1 + 0x40)
    cells_mid = bar_cells(p)
    resnap(p, f"ko-{tag}-down")
    print(
        f"[ko_{tag}:mid] main={now} wins={wins_mid} link={link:#x} "
        f"d9..ea={hex(cells_mid[1])}..{hex(cells_mid[18])}"
    )
    assert now == FIGHTING, now
    assert wins_mid == 0, wins_mid
    assert link == second, hex(link)
    ko_natural(p, second, first)
    p.pad.advance(35)
    wins_end = p.byte(P1 + mode.WINS)
    res_end = p.byte(mode.RESULT)
    resnap(p, f"ko-{tag}-win")
    print(
        f"[ko_{tag}:end] wins={wins_end} result={res_end} exc={len(p.agent.events())}"
    )
    assert wins_end == 1, wins_end
    assert res_end & 1 == 1, res_end
    # Wait for clean Round 2 entry.
    v158.wait_fight(p, f"ko_{tag}-r2", first=False)
    print(f"[ko_{tag}:r2] entered R2 exc={len(p.agent.events())}")
    assert len(p.agent.events()) == 0


def try_throw(p: play.Play, attacker: int, defender: int, is_p1: bool) -> bool:
    for _ in range(18):
        ax = rd16(p, attacker + 0x10)
        off = 32 if is_p1 else -32
        p.agent.bus_write(defender + 0x10, struct.pack(">h", ax + off))
        if is_p1:
            p.pad.hold("right+z", 6)
        else:
            p.pad.advance(6)
        for _f in range(12):
            p.pad.advance(2)
            th_a = p.byte(attacker + mode.THROW)
            th_d = p.byte(defender + mode.THROW)
            if th_a != 0 or th_d != 0:
                p.snap(f"throw-{attacker:#x}-{defender:#x}")
                p.pad.advance(60)
                return True
        if is_p1:
            p.pad.hold("left+z", 6)
            for _f in range(12):
                p.pad.advance(2)
                if p.byte(attacker + mode.THROW) != 0:
                    p.snap(f"throw-{attacker:#x}-{defender:#x}")
                    p.pad.advance(60)
                    return True
    return False


def run_throws(p: play.Play) -> None:
    ensure_fight1(p)
    p.agent.clear_events()
    set_life(p, P1, 144)
    set_life(p, P2, 144)
    set_life(p, THIRD, 144)
    # Keep THIRD far away while P1 throws P2.
    p.agent.bus_write(THIRD + 0x10, struct.pack(">h", rd16(p, P1 + 0x10) + 180))
    ok_p2 = try_throw(p, P1, P2, True)
    # Keep P2 KO'd or far while P1 throws THIRD.
    p.agent.bus_write(P2 + 0x10, struct.pack(">h", rd16(p, P1 + 0x10) + 200))
    set_life(p, P1, 144)
    set_life(p, THIRD, 144)
    ok_th = try_throw(p, P1, THIRD, True)
    # Also let P1 throw with a clean state check; check no fighter stuck in THROW.
    p.pad.advance(30)
    stuck = (
        p.byte(P1 + mode.THROW),
        p.byte(P2 + mode.THROW),
        p.byte(THIRD + mode.THROW),
    )
    print(
        f"[throws] p1->p2={ok_p2} p1->third={ok_th} stuck={stuck} "
        f"exc={len(p.agent.events())}"
    )
    assert ok_p2 and ok_th, f"missing throw: p1->p2={ok_p2} p1->third={ok_th}"
    assert stuck == (0, 0, 0), stuck
    assert len(p.agent.events()) == 0


def run_crossup(p: play.Play) -> None:
    ensure_fight1(p)
    p.agent.clear_events()
    ax0 = rd16(p, P1 + 0x10)
    # Place P2 right in front of P1 so a forward jump crosses over cleanly.
    p.agent.bus_write(P2 + 0x10, struct.pack(">h", ax0 + 36))
    p.agent.bus_write(THIRD + 0x10, struct.pack(">h", ax0 + 200))
    p.pad.hold("up+right", 20)
    for _ in range(16):
        p.agent.bus_write(P2 + 0x10, struct.pack(">h", ax0 + 36))
        p.pad.advance(2)
    ax1 = rd16(p, P1 + 0x10)
    p2x = rd16(p, P2 + 0x10)
    link = rd_u32(p, P1 + 0x40)
    resnap(p, "crossup")
    print(
        f"[crossup] ax0={ax0} ax1={ax1} p2x={p2x} link={link:#x} "
        f"exc={len(p.agent.events())}"
    )
    assert ax1 > p2x, (ax1, p2x)
    assert link in (P2, THIRD), hex(link)
    assert len(p.agent.events()) == 0


def run_projectiles_and_ff(p: play.Play) -> None:
    ensure_fight1(p)
    p.agent.clear_events()
    # 1) P1 Hadouken hitting THIRD while P2 is behind P1 (tests shots_solo).
    ax = rd16(p, P1 + 0x10)
    set_life(p, P1, 144)
    set_life(p, P2, 144)
    set_life(p, THIRD, 144)
    th_before = rd16(p, THIRD + mode.LIFE)
    hit_third = False
    saw_proj = False
    # Briefly KO P2 so P1 faces THIRD directly and nothing interrupts Hadouken.
    set_life(p, P2, -1)
    p.pad.advance(20)
    for _ in range(12):
        ax = rd16(p, P1 + 0x10)
        p.agent.bus_write(THIRD + 0x10, struct.pack(">h", ax + 100))
        p.pad.hold("down", 3)
        p.pad.hold("down+right", 3)
        p.pad.hold("right+x", 5)
        for _f in range(16):
            p.agent.bus_write(THIRD + 0x10, struct.pack(">h", ax + 100))
            p.pad.advance(2)
            if p.byte(0x060534B2) != 0:
                saw_proj = True
            if rd16(p, THIRD + mode.LIFE) < th_before:
                hit_third = True
                resnap(p, "projectile-hit-third")
                break
        if hit_third:
            break
    th_after = rd16(p, THIRD + mode.LIFE)
    # 2) Friendly-fire check: overlap P2 and THIRD while P1 retreats far.
    p.agent.bus_write(P1 + 0x10, struct.pack(">h", 380))
    p.agent.bus_write(P2 + 0x10, struct.pack(">h", 660))
    p.agent.bus_write(THIRD + 0x10, struct.pack(">h", 690))
    set_life(p, P2, 144)
    set_life(p, THIRD, 144)
    p.pad.advance(180)
    ff_p2 = rd16(p, P2 + mode.LIFE)
    ff_th = rd16(p, THIRD + mode.LIFE)
    print(
        f"[projectiles_and_ff] proj={saw_proj} third={th_before}->{th_after} "
        f"hit={hit_third} ff_p2={ff_p2} ff_third={ff_th} exc={len(p.agent.events())}"
    )
    assert hit_third, f"Hadouken did not damage THIRD ({th_before}->{th_after})"
    assert ff_p2 == 144 and ff_th == 144, (ff_p2, ff_th)
    assert len(p.agent.events()) == 0


def run_supers(p: play.Play) -> None:
    ensure_fight1(p)
    p.agent.clear_events()
    # Fill P1 meter to level 3 and trigger Shinku Hadouken (d, df, f, d, df, f + X).
    p.agent.bus_write(P1 + mode.rules.METER, struct.pack(">h", 3 * mode.LEVEL))
    meter_before = rd16(p, P1 + mode.rules.METER)
    ax = rd16(p, P1 + 0x10)
    p.agent.bus_write(P2 + 0x10, struct.pack(">h", ax + 110))
    p.agent.bus_write(THIRD + 0x10, struct.pack(">h", ax + 160))
    saw_flash = False
    for _ in range(8):
        for _q in range(2):
            p.pad.hold("down", 3)
            p.pad.hold("down+right", 3)
            p.pad.hold("right", 3)
        p.pad.hold("x", 6)
        for _f in range(15):
            p.pad.advance(2)
            if p.byte(P1 + mode.FLASH) != 0 and not saw_flash:
                saw_flash = True
                p.snap("super-flash")
        if saw_flash:
            break
    meter_after = rd16(p, P1 + mode.rules.METER)
    print(
        f"[supers] meter={meter_before}->{meter_after} flash={saw_flash} "
        f"exc={len(p.agent.events())}"
    )
    assert saw_flash or meter_after < meter_before, (meter_before, meter_after)
    assert len(p.agent.events()) == 0


def run_double_ko(p: play.Play) -> None:
    ensure_fight1(p)
    p.agent.clear_events()
    # P2 already KO, P1 and THIRD both drop to -1 on the same tick.
    set_life(p, P2, -1)
    set_life(p, P1, -1)
    set_life(p, THIRD, -1)
    p.pad.advance(25)
    res = p.byte(mode.RESULT)
    p.snap("double-ko")
    print(f"[double_ko] result={res} exc={len(p.agent.events())}")
    assert res == 3, res
    assert len(p.agent.events()) == 0


def run_timeout_and_draw(p: play.Play) -> None:
    for case, (p1_hp, p2_hp, th_hp), want_res in (
        ("win", (120, 40, 30), 1),
        ("loss", (40, 60, 50), 2),
        ("draw", (80, 50, 30), 3),
    ):
        ensure_fight1(p)
        p.agent.clear_events()
        set_life(p, P1, p1_hp)
        set_life(p, P2, p2_hp)
        set_life(p, THIRD, th_hp)
        p.agent.bus_write(TIMER, bytes([1]))
        # Wait for timer expiry -> TIME_OVER != 0 -> RESULT set.
        for _ in range(90):
            p.pad.advance(5)
            if p.byte(mode.TIME_OVER) != 0 and p.byte(mode.RESULT) != 0:
                break
        # Advance 15 more frames to ensure own_life_solo preserves RESULT.
        p.pad.advance(15)
        res = p.byte(mode.RESULT)
        to = p.byte(mode.TIME_OVER)
        if case == "draw":
            p.snap("timeout-draw")
        print(
            f"[timeout:{case}] hp=({p1_hp},{p2_hp},{th_hp}) to={to:#x} "
            f"res={res} want={want_res} exc={len(p.agent.events())}"
        )
        assert to != 0, to
        assert res == want_res, (case, res, want_res)
        assert len(p.agent.events()) == 0


def find_voices_labels() -> dict[str, int]:
    """Return address map for voices_solo labels inside EXTRA."""
    partner_row = mode.drawing.PALETTE + mode.PARTNER_BANK * 32
    from unittest.mock import patch

    with (
        patch.object(mode.drawing, "BANK", solo.P2_BANK),
        patch.object(mode.contact, "ROW", partner_row),
        patch.object(mode.contact, "P1_ROW", solo.P2_ROW),
    ):
        _, _, one = solo.area_solo()
        a = mode.Code(mode.EXTRA)
        solo.extra_solo({}, bytes(480 * 31), 0x04, one)
    # Build standalone extra_solo with label capture is cleaner via solo.voices_solo
    # inside a fresh Code? Instead compute directly from extra_solo's exact layout:
    return dict(a.labels)


def find_voice_channel_addr() -> int:
    """Locate voices_solo's 'channel' long inside EXTRA payload."""
    partner_row = mode.drawing.PALETTE + mode.PARTNER_BANK * 32
    from unittest.mock import patch

    with (
        patch.object(mode.drawing, "BANK", solo.P2_BANK),
        patch.object(mode.contact, "ROW", partner_row),
        patch.object(mode.contact, "P1_ROW", solo.P2_ROW),
    ):
        _, _, one = solo.area_solo()
        cart = solo.extra_solo({}, bytes(480 * 31), 0x04, one)
    # Signature of voices_solo's data tail:
    # hushed(0), channel(2, 2, 0), clips(48 zero bytes), sound_map(20 bytes)
    sig = (
        struct.pack(">IIII", 0, 2, 2, 0)
        + bytes(48)
        + struct.pack(
            ">II",
            (0 << 28) | (mode.VOICE_BANK << 24) | mode.TONES,
            (1 << 31) | (mode.SONGS - mode.TONES),
        )
    )
    off = cart.index(sig)
    return int(mode.EXTRA + off + 4)


def run_voices(p: play.Play) -> None:
    """Trigger THIRD voices before & after P2 KO; verify ROUND_CALLS restore."""
    ensure_fight1(p)
    p.agent.clear_events()
    ch_addr = find_voice_channel_addr()
    call_sz = mode.ROUND_CALLS_END - mode.ROUND_CALLS
    round_calls_0 = p.agent.bus_read(mode.SOUND_RAM + mode.ROUND_CALLS, call_sz)
    # Wait through Fight so THIRD can speak (hushed clears on Fight call).
    p.pad.advance(120)
    # Let THIRD fight naturally for 240 frames while P2 alive.
    seen_alive_ch: set[int] = set()
    for _ in range(12):
        p.fight(20, "-", "-")
        seen_alive_ch.add(rd_u32(p, ch_addr))
    clips_mid = p.agent.bus_read(mode.SOUND_RAM + mode.CLIPS, 256)
    changed_clips = any(b != 0 for b in clips_mid)
    # Now KO P2 and let THIRD fight while P2 is KO (channels 3/4 path).
    set_life(p, P2, -1)
    set_life(p, P1, 144)
    set_life(p, THIRD, 144)
    seen_ko_ch: set[int] = set()
    for _ in range(12):
        p.fight(20, "toward+y,-", "-")
        seen_ko_ch.add(rd_u32(p, ch_addr))
    # Check P2 KO -> THIRD finishes round or next round restores ROUND_CALLS.
    set_life(p, THIRD, -1)
    p.pad.advance(45)
    v158.wait_fight(p, "voices-r2", first=False)
    round_calls_r2 = p.agent.bus_read(mode.SOUND_RAM + mode.ROUND_CALLS, call_sz)
    calls_match = round_calls_r2 == round_calls_0
    print(
        f"[voices] clips_written={changed_clips} round_calls_restored={calls_match} "
        f"ch_addr={ch_addr:#x} alive_ch={sorted(seen_alive_ch)} "
        f"ko_ch={sorted(seen_ko_ch)} exc={len(p.agent.events())}"
    )
    assert changed_clips, "THIRD voice clips did not stream into sound RAM"
    assert calls_match, "ROUND_CALLS did not restore before Round 2"
    assert seen_alive_ch <= {2, 6}, seen_alive_ch
    assert seen_ko_ch & {3, 4} or seen_ko_ch <= {2, 3, 4, 6}, seen_ko_ch
    assert 0 not in seen_ko_ch and 1 not in seen_ko_ch, seen_ko_ch
    assert len(p.agent.events()) == 0


def run_mirror(p: play.Play) -> None:
    """Verify 3x Ryu mirror picks 3 distinct palette rows."""
    p.menu()
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    p.row(6)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    p.press("x", 45)
    # Force P2 fighter ID to Ryu (0x00) before fighting setup.
    p.agent.bus_write(P2 + 0xA2, bytes([0x00]))
    v158.wait_fight(p, "mirror-f1", first=True)
    p.pad.advance(15)
    row_p1 = p.agent.bus_read(solo.STOCK_P1_ROW, 32)
    row_p2 = p.agent.bus_read(solo.P2_ROW, 32)
    row_th = p.agent.bus_read(mode.drawing.PALETTE + mode.PARTNER_BANK * 32, 32)
    p.snap("mirror-ryu")
    distinct = len({row_p1[4:], row_p2[4:], row_th[4:]})
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    print(f"[mirror] ids={ids} distinct_rows={distinct} exc={len(p.agent.events())}")
    print(f"  p1={row_p1[:16].hex()}")
    print(f"  p2={row_p2[:16].hex()}")
    print(f"  th={row_th[:16].hex()}")
    assert (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2)) == (
        0x00,
        0x00,
        0x00,
    )
    assert distinct == 3, distinct
    assert len(p.agent.events()) == 0


def run_pacing(p: play.Play) -> None:
    ensure_fight1(p)
    p.agent.clear_events()
    loops = 0
    prev = p.byte(0x0604F37C)
    for _ in range(10):
        p.pad.advance(30)
        cur = p.byte(0x0604F37C)
        loops += (cur - prev) & 0xFF
        prev = cur
    print(f"[pacing] loops_in_300={loops} exc={len(p.agent.events())}")
    assert loops >= 250, loops
    assert len(p.agent.events()) == 0


def run_cart(p: play.Play) -> None:
    p.menu()
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    p.row(6)  # Dramatic Battle should stay locked without 4 MiB RAM.
    p.pad.advance(90)
    now = p.words(MAIN, 4)
    print(f"[cart] after row(6) main={now} exc={len(p.agent.events())}")
    assert now != (1, 1, 2, 0), f"should be locked without 4 MiB: {now}"
    assert len(p.agent.events()) == 0


def main() -> None:
    cmd, run = sys.argv[1], Path(sys.argv[2])
    p = play.Play(run)
    {
        "boot": run_boot,
        "natural_bar": run_natural_bar,
        "ko_p2_first_natural": lambda q: run_ko_order(q, P2, THIRD, "p2"),
        "ko_third_first_natural": lambda q: run_ko_order(q, THIRD, P2, "third"),
        "throws": run_throws,
        "crossup": run_crossup,
        "projectiles_and_ff": run_projectiles_and_ff,
        "supers": run_supers,
        "double_ko": run_double_ko,
        "timeout_and_draw": run_timeout_and_draw,
        "voices": run_voices,
        "mirror": run_mirror,
        "pacing": run_pacing,
        "cart": run_cart,
    }[cmd](p)


if __name__ == "__main__":
    main()

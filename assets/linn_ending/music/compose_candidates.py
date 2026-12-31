"""Compose and render 4 distinct 50-second ending themes for Lt. Linn Kurosawa.

All compositions hit the exact 60 fps storyboard timeline from assets/linn_ending/story.json:
  0:00.00  Pic 1 (01D2)     - Bison lab scan (serious tension)
  0:08.00  Pic 2 (02F)      - Katana smash begins
  0:08.82  Flash 1 peak     - White katana impact flash (E03 frame 49)
  0:09.20  Flash 2 peak     - Cool blue secondary spark flash (E03 frame 72)
  0:11.00  E04 shift        - "You can't manufacture a warrior's soul"
  0:15.00  Pic 3 (03D2)     - Charlie hangar sunrise (harmonic release)
  0:27.00  E08 lift         - Yacht party invite (groove/color bloom)
  0:34.50  Pic 4 (04DB3-D)  - Night yacht pool serenity
  0:45.00  E12 cadence      - "She wasn't complaining." -> warm Bbmaj9 resolution
  0:49.00  Staff Roll cue   - Seamless handoff into S3A0.MUS (Bb maj opening, ~87 BPM)
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_master as sm  # noqa: E402

SR = sm.SAMPLE_RATE
TOTAL_FRAMES = sm.TOTAL_FRAMES
OUT_DIR = Path(__file__).resolve().parents[3] / "build/linn-ending-music"


# ---------------------------------------------------------------------------
# Musical MIDI helper primitives
# ---------------------------------------------------------------------------

def sec(t: float) -> int:
    return int(round(t * SR))


def clamp7(v: float | int) -> int:
    return max(0, min(127, int(round(v))))


def pb_val(semitones: float, pb_range: float = 2.0) -> tuple[int, int]:
    """Convert semitones to 14-bit MIDI pitch bend (LSB, MSB)."""
    norm = max(-1.0, min(1.0, semitones / pb_range))
    val = int(round(8192 + norm * 8191))
    val = max(0, min(16383, val))
    return val & 0x7F, (val >> 7) & 0x7F


# General MIDI drum note numbers (channel 9)
KICK = 36
KICK_ALT = 35
RIM = 37
SNARE = 38
CLAP = 39
SNARE_EL = 40
TOM_L = 41
HH_C = 42
TOM_FL = 43
HH_P = 44
TOM_M = 45
HH_O = 46
TOM_LM = 47
TOM_H = 48
CRASH1 = 49
TOM_HH = 50
RIDE = 51
CHINA = 52
BELL = 53
TAMB = 54
SPLASH = 55
CRASH2 = 57
RIDE2 = 59
SHAKER = 70
ORCH_CRASH = 57
TIMP_LOW = 41


class StemBuilder:
    """Collects sample-accurate, humanized MIDI events grouped by mix stem."""

    def __init__(self, seed: int = 1996):
        self.stems: dict[str, list[list[int]]] = {
            "drums": [],
            "bass": [],
            "keys_guitar": [],
            "strings_brass": [],
            "lead_pads": [],
            "fx": [],
        }
        self.rng = random.Random(seed)
        self._ch_stem: dict[int, str] = {}

    def setup_channel(
        self,
        ch: int,
        stem: str,
        prog: int,
        vol: int = 104,
        pan: int = 64,
        expr: int = 116,
        bank_msb: int = 0,
        bank_lsb: int = 0,
        pb_range_semis: int = 2,
    ) -> None:
        assert 0 <= ch <= 15
        self._ch_stem[ch] = stem
        ev = self.stems[stem]
        base = -22_000 + ch * 400
        if ch == 9:
            ev.append([base, 0xC9, clamp7(prog), 0])
            ev.append([base + 40, 0xB9, 7, clamp7(vol)])
            ev.append([base + 80, 0xB9, 10, clamp7(pan)])
            ev.append([base + 120, 0xB9, 11, clamp7(expr)])
            ev.append([base + 160, 0xB9, 91, 0])
            ev.append([base + 200, 0xB9, 93, 0])
            return
        ev.append([base, 0xB0 | ch, 0, clamp7(bank_msb)])
        ev.append([base + 30, 0xB0 | ch, 32, clamp7(bank_lsb)])
        ev.append([base + 60, 0xC0 | ch, clamp7(prog), 0])
        ev.append([base + 90, 0xB0 | ch, 7, clamp7(vol)])
        ev.append([base + 120, 0xB0 | ch, 10, clamp7(pan)])
        ev.append([base + 150, 0xB0 | ch, 11, clamp7(expr)])
        ev.append([base + 180, 0xB0 | ch, 91, 0])  # Dry: reverb added in studio_master
        ev.append([base + 210, 0xB0 | ch, 93, 0])  # Dry: chorus added in studio_master
        ev.append([base + 240, 0xB0 | ch, 1, 0])
        # RPN 0,0 Pitch bend sensitivity
        ev.append([base + 260, 0xB0 | ch, 101, 0])
        ev.append([base + 280, 0xB0 | ch, 100, 0])
        ev.append([base + 300, 0xB0 | ch, 6, clamp7(pb_range_semis)])
        ev.append([base + 320, 0xB0 | ch, 38, 0])
        lsb, msb = pb_val(0.0, float(pb_range_semis))
        ev.append([base + 340, 0xE0 | ch, lsb, msb])

    def _ev(self, ch: int) -> list[list[int]]:
        return self.stems[self._ch_stem[ch]]

    def cc(self, ch: int, t: float, num: int, val: int) -> None:
        f = max(-2000, sec(t))
        self._ev(ch).append([f, 0xB0 | ch, clamp7(num), clamp7(val)])

    def cc_curve(self, ch: int, num: int, points: Sequence[tuple[float, float]], rate_hz: float = 40.0) -> None:
        """Linearly interpolate CC values across (time_s, val) breakpoints."""
        if len(points) < 2:
            return
        for (t0, v0), (t1, v1) in zip(points, points[1:]):
            dt = t1 - t0
            if dt <= 0:
                self.cc(ch, t0, num, int(round(v0)))
                continue
            steps = max(2, int(math.ceil(dt * rate_hz)))
            for i in range(steps):
                u = i / float(steps)
                val = v0 + (v1 - v0) * u
                self.cc(ch, t0 + dt * u, num, int(round(val)))
        self.cc(ch, points[-1][0], num, int(round(points[-1][1])))

    def pb_curve(self, ch: int, points: Sequence[tuple[float, float]], pb_range: float = 2.0, rate_hz: float = 60.0) -> None:
        ev = self._ev(ch)
        for (t0, s0), (t1, s1) in zip(points, points[1:]):
            dt = t1 - t0
            if dt <= 0:
                lsb, msb = pb_val(s0, pb_range)
                ev.append([max(0, sec(t0)), 0xE0 | ch, lsb, msb])
                continue
            steps = max(2, int(math.ceil(dt * rate_hz)))
            for i in range(steps):
                u = i / float(steps)
                lsb, msb = pb_val(s0 + (s1 - s0) * u, pb_range)
                ev.append([max(0, sec(t0 + dt * u)), 0xE0 | ch, lsb, msb])
        lsb, msb = pb_val(points[-1][1], pb_range)
        ev.append([max(0, sec(points[-1][0])), 0xE0 | ch, lsb, msb])

    def note(
        self,
        ch: int,
        t: float,
        dur: float,
        pitch: int,
        vel: int,
        jitter_ms: float = 4.0,
        vel_jitter: int = 3,
    ) -> None:
        jt = self.rng.uniform(-jitter_ms, jitter_ms) * 1e-3 if jitter_ms > 0 else 0.0
        jv = self.rng.randint(-vel_jitter, vel_jitter) if vel_jitter > 0 else 0
        t_on = max(0.0, t + jt)
        t_off = min(49.94, t_on + max(0.03, dur))
        if t_on >= 49.90:
            return
        v = clamp7(max(12, vel + jv))
        p = clamp7(pitch)
        ev = self._ev(ch)
        ev.append([sec(t_on), 0x90 | ch, p, v])
        ev.append([sec(t_off), 0x80 | ch, p, 0])

    def drum(self, t: float, note: int, vel: int, dur: float = 0.25, jitter_ms: float = 2.5, vel_jitter: int = 3) -> None:
        self.note(9, t, dur, note, vel, jitter_ms=jitter_ms, vel_jitter=vel_jitter)

    def chord(
        self,
        ch: int,
        t: float,
        dur: float,
        notes: Sequence[int],
        vel: int,
        strum_ms: float = 16.0,
        jitter_ms: float = 3.0,
        pedal: bool = False,
        up: bool = True,
    ) -> None:
        seq = list(notes) if up else list(reversed(notes))
        if pedal:
            self.cc(ch, max(0.0, t - 0.035), 64, 0)
            self.cc(ch, t + 0.015, 64, 127)
        for i, p in enumerate(seq):
            dt = i * strum_ms * 1e-3
            v_adj = vel + (4 if i == len(seq) - 1 else 0) - max(0, i - 1) * 1
            self.note(ch, t + dt, max(0.05, dur - dt), p, v_adj, jitter_ms=jitter_ms)
        if pedal:
            self.cc(ch, min(49.85, t + dur - 0.04), 64, 0)

    def melody_note(
        self,
        ch: int,
        t: float,
        dur: float,
        pitch: int,
        vel: int,
        vib_max: int = 56,
        vib_delay: float = 0.14,
        scoop_semis: float = 0.0,
        pb_range: float = 2.0,
        swell: bool = False,
        base_expr: int = 112,
    ) -> None:
        """Expressive lead note with optional pitch scoop, delayed vibrato, and CC11 bloom."""
        self.note(ch, t, dur, pitch, vel, jitter_ms=3.5, vel_jitter=2)
        if abs(scoop_semis) > 1e-3:
            self.pb_curve(ch, [(t, scoop_semis), (t + min(0.09, dur * 0.25), 0.0)], pb_range=pb_range)
        if vib_max > 0 and dur >= 0.30:
            self.cc_curve(
                ch,
                1,
                [
                    (t, 0),
                    (t + min(vib_delay, dur * 0.35), 4),
                    (t + min(vib_delay + 0.26, dur * 0.72), vib_max),
                    (t + dur - 0.03, max(0, vib_max // 3)),
                    (t + dur, 0),
                ],
                rate_hz=28.0,
            )
        else:
            self.cc(ch, t, 1, 0)
        if swell and dur >= 0.45:
            lo = max(55, int(base_expr * 0.74))
            hi = min(127, int(base_expr * 1.07))
            self.cc_curve(
                ch,
                11,
                [(t, lo), (t + dur * 0.38, hi), (t + dur * 0.80, base_expr), (t + dur, max(lo, base_expr - 14))],
                rate_hz=30.0,
            )

    def arp_block(
        self,
        ch: int,
        t: float,
        dur: float,
        notes: Sequence[int],
        vel: int,
        step_s: float = 0.25,
        pattern: Sequence[int] | None = None,
        legato: float = 1.6,
    ) -> None:
        pat = pattern or list(range(len(notes)))
        cur = t
        idx = 0
        while cur < t + dur - 0.02:
            p = notes[pat[idx % len(pat)] % len(notes)]
            accent = 6 if (idx % 4 == 0) else (-3 if idx % 2 == 1 else 0)
            self.note(ch, cur, min(step_s * legato, t + dur - cur + 0.12), p, vel + accent, jitter_ms=3.5)
            cur += step_s
            idx += 1

    def harp_gliss(self, ch: int, t: float, dur: float, notes: Sequence[int], vel_start: int = 58, vel_end: int = 92) -> None:
        n = len(notes)
        for i, p in enumerate(notes):
            u = i / max(1, n - 1)
            v = int(round(vel_start + (vel_end - vel_start) * u))
            self.note(ch, t + u * dur, 1.85, p, v, jitter_ms=2.0, vel_jitter=2)

    def sorted_stems(self) -> dict[str, list[list[int]]]:
        return {
            name: sorted(evs, key=lambda e: e[0])
            for name, evs in self.stems.items()
            if evs
        }


# ---------------------------------------------------------------------------
# Composition 1: "Steel and Dawn" (Classic Alpha 2 Cinematic Orchestral-Fusion)
# ---------------------------------------------------------------------------

def build_01_steel_and_dawn() -> tuple[dict[str, list[list[int]]], dict]:
    sb = StemBuilder(seed=101)
    # Channel assignment
    sb.setup_channel(0, "keys_guitar", prog=4, vol=106, pan=54, expr=114)       # EP1 Rhodes
    sb.setup_channel(1, "keys_guitar", prog=0, vol=98, pan=74, expr=110)        # Acoustic Piano
    sb.setup_channel(2, "bass", prog=33, vol=116, pan=64, expr=118)             # Finger Bass
    sb.setup_channel(3, "strings_brass", prog=49, vol=102, pan=48, expr=104)    # Slow Strings
    sb.setup_channel(4, "strings_brass", prog=48, vol=94, pan=82, expr=100)     # String Ensemble
    sb.setup_channel(5, "strings_brass", prog=60, vol=106, pan=56, expr=110)    # French Horn
    sb.setup_channel(6, "lead_pads", prog=73, vol=106, pan=66, expr=112)        # Flute (Pic 3 & 4 lead)
    sb.setup_channel(7, "lead_pads", prog=89, vol=82, pan=64, expr=94)          # Warm Pad
    sb.setup_channel(8, "fx", prog=46, vol=104, pan=80, expr=114)               # Orchestral Harp
    sb.setup_channel(9, "drums", prog=0, vol=108, pan=64, expr=116)             # Standard kit
    sb.setup_channel(10, "fx", prog=47, vol=112, pan=50, expr=118)              # Timpani
    sb.setup_channel(11, "fx", prog=98, vol=86, pan=72, expr=100)               # FX Crystal
    sb.setup_channel(12, "keys_guitar", prog=29, vol=102, pan=58, expr=114)     # Overdrive Guitar (flash)
    sb.setup_channel(13, "fx", prog=119, vol=92, pan=64, expr=110)              # Reverse Cymbal
    sb.setup_channel(14, "lead_pads", prog=11, vol=92, pan=46, expr=108)        # Vibraphone shimmer

    # === PIC 1 (0:00.0 - 0:08.0): G min lab tension, 4 bars @ 120 BPM (2.0 s/bar) ===
    sb.cc_curve(3, 11, [(0.0, 58), (2.0, 82), (4.0, 96), (6.0, 112), (7.8, 122), (8.0, 88)])
    sb.cc_curve(4, 11, [(0.0, 48), (4.0, 84), (7.8, 114), (8.0, 82)])
    sb.cc_curve(7, 11, [(0.0, 62), (7.8, 92), (8.0, 74)])

    # Ominous lab chord progression: Gm(add9) | EbMaj7/G | Cm9 | D7sus4 -> D7(b9)
    p1_chords = [
        (0.0, 2.0, [43, 50, 55, 58, 62], 31),
        (2.0, 2.0, [43, 51, 55, 58, 62], 31),
        (4.0, 2.0, [48, 51, 55, 58, 62], 36),
        (6.0, 1.0, [50, 55, 57, 60, 64], 38),
        (7.0, 1.0, [50, 54, 57, 60, 63], 38),
    ]
    for t, d, notes, bnote in p1_chords:
        sb.chord(3, t, d, notes, 78, strum_ms=10.0)
        sb.chord(7, t, d, [n for n in notes[:4]], 68, strum_ms=12.0)
        sb.note(2, t, d - 0.06, bnote, 86, jitter_ms=3.0)
        sb.note(1, t, d - 0.04, notes[0] + 12, 64, jitter_ms=4.0)

    # Cold clinical crystal arpeggio (Bison's diagnostic scan)
    scan_notes = [
        (0.0, [67, 74, 79, 82, 74, 79, 70, 74]),
        (2.0, [67, 74, 79, 82, 75, 79, 70, 75]),
        (4.0, [67, 72, 75, 79, 74, 79, 72, 75]),
        (6.0, [66, 69, 74, 78, 69, 74, 75, 78]),
    ]
    for t, seq in scan_notes:
        sb.arp_block(11, t, 1.95, seq, 58, step_s=0.25, legato=1.15)

    # Brooding French horn minor statement of Linn's motif (D-C-Bb-A -> G)
    sb.melody_note(5, 0.50, 1.35, 62, 76, vib_max=44, swell=True, base_expr=98)
    sb.melody_note(5, 2.00, 0.85, 63, 82, vib_max=40, swell=True, base_expr=102)
    sb.melody_note(5, 3.00, 0.90, 62, 78, vib_max=40, swell=True, base_expr=100)
    sb.melody_note(5, 4.00, 0.95, 60, 88, vib_max=48, swell=True, base_expr=108)
    sb.melody_note(5, 5.00, 0.90, 58, 86, vib_max=46, swell=True, base_expr=106)
    sb.melody_note(5, 6.00, 1.85, 57, 94, vib_max=58, swell=True, base_expr=114)

    # Tense timpani heartbeat & rising roll into katana smash
    for tt, v in [(0.0, 82), (1.5, 58), (2.0, 86), (3.5, 62), (4.0, 92), (5.5, 68), (6.0, 96)]:
        sb.note(10, tt, 0.65, 43, v, jitter_ms=3.0)
    for k in range(10):
        u = k / 9.0
        sb.note(10, 6.75 + u * 1.15, 0.25, 38, int(48 + 68 * u), jitter_ms=2.0)
    # Reverse cymbal rising into 0:08.0 & 0:08.82
    sb.note(13, 6.55, 1.45, 62, 82, jitter_ms=0.0)
    # Distant ticking rim pulse
    for i in range(16):
        t = i * 0.5
        if i % 2 == 1:
            sb.drum(t, RIM, 42 + min(26, i * 2), dur=0.12)

    # === PIC 2 (0:08.0 - 0:15.0): Katana Smash + Flash 1 (8.82) + Flash 2 (9.20) + Warrior's Soul (11.0) ===
    # 0:08.0 initial lunge impact (Gm)
    sb.drum(8.0, KICK, 114)
    sb.drum(8.0, CRASH2, 88, dur=1.8)
    sb.note(10, 8.0, 0.9, 43, 108)
    sb.chord(4, 8.0, 0.78, [43, 50, 55, 58, 62, 67], 94, strum_ms=6.0)
    sb.note(2, 8.0, 0.75, 31, 106)
    sb.note(13, 8.0, 0.82, 64, 96, jitter_ms=0.0)

    # 0:08.82 FLASH 1 (White Katana Smash!)
    sb.drum(8.82, KICK, 126)
    sb.drum(8.82, SNARE, 120)
    sb.drum(8.82, CRASH1, 118, dur=2.6)
    sb.note(10, 8.82, 1.2, 43, 122)
    sb.chord(12, 8.82, 1.15, [43, 50, 55], 118, strum_ms=4.0)
    sb.chord(4, 8.82, 1.4, [55, 58, 62, 67, 74], 110, strum_ms=6.0)
    sb.note(2, 8.82, 1.2, 31, 120)

    # 0:09.20 FLASH 2 (Cool Blue Spark Shatter!)
    sb.drum(9.20, SPLASH, 98, dur=1.6)
    sb.harp_gliss(8, 9.20, 0.65, [86, 82, 79, 74, 70, 67, 62, 58], vel_start=92, vel_end=56)
    sb.arp_block(11, 9.20, 0.95, [86, 82, 79, 74, 70, 67], 78, step_s=0.11, legato=1.6)

    # 0:10.65 pickup fill into Warrior's Soul noble lift (11.0 - 15.0)
    for k, note_t in enumerate([(10.62, TOM_H), (10.75, TOM_M), (10.88, TOM_L)]):
        sb.drum(note_t[0], note_t[1], 88 + k * 10)
    sb.drum(11.0, KICK, 112)
    sb.drum(11.0, CRASH1, 96, dur=2.2)

    # E04: "But you can't manufacture a warrior's soul." (EbMaj7 -> Fadd9 -> Gm9 -> F13sus4)
    soul_prog = [
        (11.0, 1.35, [51, 55, 58, 62, 67], 39),
        (12.35, 1.30, [53, 57, 60, 65, 67], 41),
        (13.65, 1.35, [53, 60, 63, 67, 70], 41),  # F9sus4 resolving cleanly into BbMaj9 at 15.0!
    ]
    sb.cc_curve(3, 11, [(8.0, 96), (8.82, 120), (10.5, 84), (11.0, 108), (14.4, 118), (15.0, 92)])
    sb.cc_curve(4, 11, [(8.0, 92), (8.82, 116), (10.5, 76), (11.0, 104), (14.6, 112), (15.0, 86)])
    for t, d, notes, bnote in soul_prog:
        sb.chord(3, t, d, notes, 92, strum_ms=10.0)
        sb.chord(4, t, d, [n + 12 for n in notes[:3]], 82, strum_ms=12.0)
        sb.note(2, t, d - 0.05, bnote, 100)
        sb.chord(1, t, d, notes[:4], 76, strum_ms=14.0, pedal=True)

    # Soaring noble horn resolution
    sb.melody_note(5, 11.00, 0.90, 67, 100, vib_max=48, swell=True, base_expr=112)
    sb.melody_note(5, 11.95, 0.40, 69, 98, vib_max=20)
    sb.melody_note(5, 12.35, 1.15, 70, 106, vib_max=56, swell=True, base_expr=118)
    sb.melody_note(5, 13.65, 1.25, 69, 102, vib_max=54, swell=True, base_expr=112)
    sb.harp_gliss(8, 14.35, 0.62, [58, 62, 65, 69, 72, 74, 77, 81], vel_start=58, vel_end=90)

    # === PIC 3 (0:15.0 - 0:34.5): Sunrise Hangar & Yacht Invite — 8 bars (2.4375 s/bar, ~98.5 BPM) ===
    bar3 = 19.5 / 8.0
    beat3 = bar3 / 4.0
    p3_prog = [
        ("BbMaj9", [46, 53, 57, 60, 62], 34, 62),
        ("Gm9",    [43, 50, 53, 57, 58], 43, 58),
        ("EbMaj9", [51, 55, 58, 62, 65], 39, 63),
        ("F9sus4", [53, 58, 60, 63, 67], 41, 65),
        ("Gm9",    [43, 50, 53, 57, 58], 43, 62),
        ("Dm9",    [50, 53, 57, 60, 64], 38, 60),
        ("EbMaj9", [51, 55, 58, 62, 65], 39, 63),
        ("F13sus4",[53, 58, 60, 62, 67], 41, 65),
    ]
    sb.cc_curve(3, 11, [(15.0, 82), (21.5, 92), (27.0, 104), (33.5, 112), (34.5, 86)])
    sb.cc_curve(4, 11, [(15.0, 74), (24.75, 88), (27.0, 100), (33.8, 108), (34.5, 78)])
    sb.cc_curve(7, 11, [(15.0, 74), (27.0, 88), (34.5, 84)])

    for bi, (_, notes, bnote, _) in enumerate(p3_prog):
        bt = 15.0 + bi * bar3
        # Warm EP chords with gentle rhythmic breathing
        sb.chord(0, bt, bar3 * 0.56, notes[1:] + [notes[0] + 24], 76 if bi < 4 else 82, strum_ms=16.0, pedal=True)
        sb.chord(0, bt + beat3 * 2.5, bar3 * 0.36, notes[1:], 62 if bi < 4 else 68, strum_ms=14.0, pedal=False)
        sb.chord(3, bt, bar3 - 0.04, notes, 72 if bi < 4 else 80, strum_ms=14.0)
        sb.chord(7, bt, bar3, notes[:4], 66 if bi < 4 else 72, strum_ms=12.0)

        # Warm melodic finger bass pocket
        sb.note(2, bt, beat3 * 1.45, bnote, 94)
        sb.note(2, bt + beat3 * 1.5, beat3 * 0.45, bnote + 7, 74)
        sb.note(2, bt + beat3 * 2.0, beat3 * 1.4, bnote, 88)
        sb.note(2, bt + beat3 * 3.5, beat3 * 0.45, bnote + (5 if bi % 2 == 0 else 2), 78)

        # Soft sunrise drum groove (blooms gently after bar 2, lifts with ride+tamb at yacht invite ~27.0!)
        if bi == 0:
            sb.drum(bt, CRASH1, 78, dur=2.2)
            sb.drum(bt, KICK, 84)
            sb.drum(bt + beat3 * 2.0, RIM, 62)
            sb.drum(bt + beat3 * 3.0, HH_C, 48)
        else:
            sb.drum(bt, KICK, 88 if bi < 5 else 96)
            sb.drum(bt + beat3 * 2.5, KICK, 74 if bi < 5 else 82)
            sb.drum(bt + beat3 * 1.0, RIM if bi < 5 else SNARE, 70 if bi < 5 else 78)
            sb.drum(bt + beat3 * 3.0, RIM if bi < 5 else SNARE, 72 if bi < 5 else 82)
            hat = HH_C if bi < 5 else RIDE
            for e in range(8):
                sb.drum(bt + e * beat3 * 0.5, hat, (56 if e % 2 == 0 else 42) + (6 if bi >= 5 else 0), dur=0.22)
            if bi >= 5:  # Yacht invite bloom right after 0:27.0!
                for e in range(4):
                    sb.drum(bt + (e + 0.5) * beat3, SHAKER, 54, dur=0.14)
        if bi == 7:
            sb.drum(bt + beat3 * 3.0, TOM_M, 78)
            sb.drum(bt + beat3 * 3.5, TOM_L, 84)
            sb.harp_gliss(8, bt + beat3 * 2.6, 0.8, [58, 62, 65, 67, 70, 74, 77], vel_start=50, vel_end=78)

    # Sunrise flute melody (Linn's motif reborn in radiant Bb Major!)
    flute_p3 = [
        # Bar 1 (BbMaj9)
        (15.0 + 0.0 * bar3 + 0.5 * beat3, beat3 * 1.4, 74, 86, True),
        (15.0 + 0.0 * bar3 + 2.0 * beat3, beat3 * 0.9, 77, 88, False),
        (15.0 + 0.0 * bar3 + 3.0 * beat3, beat3 * 0.9, 74, 82, False),
        # Bar 2 (Gm9)
        (15.0 + 1.0 * bar3 + 0.0 * beat3, beat3 * 1.8, 72, 86, True),
        (15.0 + 1.0 * bar3 + 2.0 * beat3, beat3 * 1.6, 69, 82, True),
        # Bar 3 (EbMaj9)
        (15.0 + 2.0 * bar3 + 0.0 * beat3, beat3 * 1.2, 70, 88, True),
        (15.0 + 2.0 * bar3 + 1.5 * beat3, beat3 * 0.5, 72, 84, False),
        (15.0 + 2.0 * bar3 + 2.0 * beat3, beat3 * 1.7, 74, 92, True),
        # Bar 4 (F9sus4)
        (15.0 + 3.0 * bar3 + 0.0 * beat3, beat3 * 2.6, 72, 88, True),
        (15.0 + 3.0 * bar3 + 3.0 * beat3, beat3 * 0.8, 70, 78, False),
        # Bar 5 (Gm9 - "the gate's crew..." lift)
        (15.0 + 4.0 * bar3 + 0.0 * beat3, beat3 * 1.3, 74, 92, True),
        (15.0 + 4.0 * bar3 + 1.5 * beat3, beat3 * 0.5, 77, 94, False),
        (15.0 + 4.0 * bar3 + 2.0 * beat3, beat3 * 1.8, 79, 98, True),
        # Bar 6 (Dm9 - yacht invite lift right at 0:27.2!)
        (15.0 + 5.0 * bar3 + 0.0 * beat3, beat3 * 1.4, 76, 94, True),
        (15.0 + 5.0 * bar3 + 1.5 * beat3, beat3 * 0.5, 77, 96, False),
        (15.0 + 5.0 * bar3 + 2.0 * beat3, beat3 * 1.7, 74, 90, True),
        # Bar 7 (EbMaj9)
        (15.0 + 6.0 * bar3 + 0.0 * beat3, beat3 * 1.3, 70, 90, True),
        (15.0 + 6.0 * bar3 + 1.5 * beat3, beat3 * 0.5, 74, 92, False),
        (15.0 + 6.0 * bar3 + 2.0 * beat3, beat3 * 1.8, 77, 96, True),
        # Bar 8 (F13sus4 -> longing smile into pool!)
        (15.0 + 7.0 * bar3 + 0.0 * beat3, beat3 * 2.5, 79, 94, True),
        (15.0 + 7.0 * bar3 + 2.8 * beat3, beat3 * 1.1, 77, 86, True),
    ]
    for t, d, p, v, sw in flute_p3:
        sb.melody_note(6, t, d, p, v, vib_max=48, swell=sw, base_expr=112)

    # Gentle piano sparkle echoes during Pic 3
    for bi in [0, 2, 4, 6]:
        bt = 15.0 + bi * bar3
        sb.arp_block(1, bt + beat3 * 2.0, beat3 * 1.8, [74, 77, 81, 82], 54, step_s=beat3 * 0.5, legato=1.8)

    # === PIC 4 (0:34.5 - 0:49.0): Night Yacht Pool Serenity — 5 bars (2.90 s/bar, ~82.8 BPM!) ===
    bar4 = 14.5 / 5.0
    beat4 = bar4 / 4.0
    p4_prog = [
        ("EbMaj9",  [51, 55, 58, 62, 65], 39),
        ("Dm7",     [50, 57, 60, 64, 67], 38),
        ("Cm9",     [48, 55, 58, 62, 63], 36),
        ("F13sus4", [53, 58, 60, 62, 67], 41),
        ("BbMaj9",  [46, 53, 57, 60, 62], 34),
    ]
    sb.cc_curve(3, 11, [(34.5, 84), (38.0, 92), (43.5, 96), (46.1, 102), (48.8, 72), (49.7, 24)])
    sb.cc_curve(7, 11, [(34.5, 86), (46.1, 92), (49.2, 42), (49.8, 12)])

    for bi, (_, notes, bnote) in enumerate(p4_prog):
        bt = 34.5 + bi * bar4
        hold_d = bar4 if bi < 4 else 3.4
        sb.chord(0, bt, hold_d, notes, 72 if bi < 4 else 76, strum_ms=22.0, pedal=True)
        sb.chord(3, bt, hold_d, notes[:4], 68 if bi < 4 else 74, strum_ms=18.0)
        sb.chord(7, bt, hold_d, notes[:4], 66 if bi < 4 else 70, strum_ms=16.0)
        sb.note(2, bt, hold_d * 0.92, bnote, 84 if bi < 4 else 88)
        # Water ripple vibes + harp arpeggios
        sb.arp_block(14, bt + 0.12, bar4 - 0.15 if bi < 4 else 2.2, [n + 12 for n in notes[1:]], 52, step_s=beat4 * 0.75, legato=2.2)
        if bi < 4:
            sb.drum(bt, RIDE, 46, dur=1.4)
            sb.drum(bt + beat4 * 2.0, RIM, 44, dur=0.2)
            sb.drum(bt + beat4 * 3.0, SHAKER, 40, dur=0.18)
            sb.note(2, bt + beat4 * 2.5, beat4 * 1.4, bnote + 7, 72)
        else:
            sb.drum(bt, SPLASH, 54, dur=2.6)
            sb.harp_gliss(8, bt + 0.05, 1.45, [58, 62, 65, 69, 72, 74, 77, 81, 82], vel_start=52, vel_end=82)
            sb.note(1, bt + 0.1, 3.3, 46, 72)
            sb.note(1, bt + 0.18, 3.2, 58, 70)
            sb.note(1, bt + 0.28, 3.1, 69, 68)
            sb.note(1, bt + 0.40, 3.0, 74, 66)

    # Tender poolside flute closing melody (echoing the opening motif at peace)
    flute_p4 = [
        (34.5 + 0.0 * bar4 + 0.3 * beat4, beat4 * 2.6, 74, 82, True),
        (34.5 + 0.0 * bar4 + 3.0 * beat4, beat4 * 0.9, 72, 76, False),
        (34.5 + 1.0 * bar4 + 0.0 * beat4, beat4 * 2.2, 69, 80, True),
        (34.5 + 1.0 * bar4 + 2.4 * beat4, beat4 * 1.4, 72, 78, True),
        (34.5 + 2.0 * bar4 + 0.0 * beat4, beat4 * 1.8, 70, 82, True),
        (34.5 + 2.0 * bar4 + 2.0 * beat4, beat4 * 1.8, 74, 84, True),
        (34.5 + 3.0 * bar4 + 0.0 * beat4, beat4 * 2.6, 72, 82, True),
        (34.5 + 3.0 * bar4 + 2.8 * beat4, beat4 * 1.1, 74, 80, True),
        (34.5 + 4.0 * bar4 + 0.0 * beat4, 3.1, 74, 78, True),  # Rests on D above Bbmaj9!
    ]
    for t, d, p, v, sw in flute_p4:
        sb.melody_note(6, t, d, p, v, vib_max=44, swell=sw, base_expr=102)
    # Soft final harmonic horn pad glow at 46.1s
    sb.melody_note(5, 46.1, 3.0, 62, 66, vib_max=30, swell=True, base_expr=88)

    cfg = {
        "stem_gains": {"drums": -2.5, "bass": 0.5, "keys_guitar": 0.5, "strings_brass": 0.0, "lead_pads": 0.8, "fx": 0.0},
        "hall_rt60_s": 2.25,
        "hall_predelay_ms": 24.0,
        "hall_damp_hz": 5000.0,
        "hall_return": 0.66,
        "room_return": 0.48,
        "lead_delay_wet": 0.12,
        "lead_delay_s": 0.40,
        "master_width": 1.34,
        "saturn_lpf_hz": 13_800.0,
        "target_lkfs": -16.0,
        "fadeout_start_s": 48.7,
        "fadeout_end_s": 49.82,
        "hall_seed": 2001,
    }
    return sb.sorted_stems(), cfg


# ---------------------------------------------------------------------------
# Composition 2: "Bushido Circuit" (AvP Cyber-Samurai -> 1996 Smooth Jazz-Fusion)
# ---------------------------------------------------------------------------

def build_02_bushido_circuit() -> tuple[dict[str, list[list[int]]], dict]:
    sb = StemBuilder(seed=202)
    sb.setup_channel(0, "keys_guitar", prog=4, vol=110, pan=50, expr=118)       # EP1 Rhodes
    sb.setup_channel(1, "keys_guitar", prog=26, vol=98, pan=78, expr=112)       # Jazz Guitar comp
    sb.setup_channel(2, "bass", prog=38, vol=112, pan=64, expr=118)             # Synth Bass (Pic 1-2)
    sb.setup_channel(3, "bass", prog=35, vol=118, pan=64, expr=120)             # Fretless Bass (Pic 3-4)
    sb.setup_channel(4, "lead_pads", prog=65, vol=110, pan=62, expr=116)        # Alto Sax (Fusion lead)
    sb.setup_channel(5, "lead_pads", prog=89, vol=86, pan=64, expr=96)          # Warm Pad
    sb.setup_channel(6, "strings_brass", prog=62, vol=96, pan=48, expr=102)     # Synth Brass accents
    sb.setup_channel(7, "fx", prog=107, vol=102, pan=82, expr=112)              # Koto (Japanese cyber-motif)
    sb.setup_channel(8, "fx", prog=98, vol=84, pan=42, expr=98)                 # Crystal shimmer
    sb.setup_channel(9, "drums", prog=0, vol=112, pan=64, expr=118)             # Standard tight kit
    sb.setup_channel(10, "keys_guitar", prog=30, vol=100, pan=68, expr=114)     # Dist Guitar slash
    sb.setup_channel(11, "lead_pads", prog=11, vol=96, pan=44, expr=108)        # Vibes (yacht pool duet)
    sb.setup_channel(12, "fx", prog=119, vol=90, pan=64, expr=110)              # Reverse cymbal

    # === PIC 1 (0:00.0 - 0:08.0): Sleek F minor / C dorian spy-lab pulse — 3 bars @ 90 BPM (2.667 s/bar) ===
    b1 = 8.0 / 3.0
    bt1 = b1 / 4.0
    p1_chords = [
        ([53, 56, 60, 63, 67], 41),  # Fm9
        ([50, 56, 60, 63, 67], 38),  # Dm7b5
        ([49, 53, 56, 60, 63], 37),  # DbMaj7 -> rising tension
    ]
    sb.cc_curve(5, 11, [(0.0, 58), (4.0, 82), (7.8, 108), (8.0, 76)])
    for bi, (notes, bn) in enumerate(p1_chords):
        t0 = bi * b1
        # Tight syncopated cyber bass ostinato
        for step, off in [(0.0, 0), (0.75, 0), (1.5, 7), (2.0, 0), (2.75, 10), (3.5, 7)]:
            sb.note(2, t0 + step * bt1, bt1 * 0.42, bn + off, 96 if step in (0.0, 2.0) else 76)
        # Brooding Rhodes minor 9 stabs
        sb.chord(0, t0, bt1 * 1.4, notes, 78, strum_ms=10.0, pedal=True)
        sb.chord(0, t0 + bt1 * 2.5, bt1 * 1.2, notes, 66, strum_ms=12.0)
        sb.chord(5, t0, b1, notes[:4], 68, strum_ms=10.0)
        # Icy Japanese koto cyber-arpeggio (nod to Linn's blade & AvP!)
        sb.arp_block(7, t0, b1 - 0.05, [n + 12 for n in notes[:4]], 74, step_s=bt1 * 0.5, pattern=[0, 2, 1, 3, 2, 0, 3, 1], legato=0.8)
        # Crisp spy-thriller drum groove
        sb.drum(t0, KICK, 96)
        sb.drum(t0 + bt1 * 1.5, KICK, 76)
        sb.drum(t0 + bt1 * 2.0, KICK, 88)
        sb.drum(t0 + bt1 * 1.0, RIM, 80)
        sb.drum(t0 + bt1 * 3.0, RIM, 86)
        for s in range(16):
            accent = 58 if s % 4 == 0 else (40 if s % 2 == 0 else 28)
            sb.drum(t0 + s * bt1 * 0.25, HH_C, accent, dur=0.1)
    # Reverse cymbal riser into katana smash
    sb.note(12, 6.7, 1.3, 62, 86, jitter_ms=0.0)
    sb.note(12, 7.6, 1.22, 64, 98, jitter_ms=0.0)

    # === PIC 2 (0:08.0 - 0:15.0): Katana slash + Flash 1 (8.82) + Flash 2 (9.20) + Shift (11.0) ===
    sb.drum(8.0, KICK, 114)
    sb.drum(8.0, CRASH2, 88, dur=1.6)
    sb.chord(6, 8.0, 0.78, [41, 48, 53, 56, 60], 98, strum_ms=5.0)
    sb.note(2, 8.0, 0.75, 29, 108)

    # 0:08.82 FLASH 1: Sharp koto gliss + distorted cyber-slash chord + tight snare/crash
    sb.drum(8.82, KICK, 126)
    sb.drum(8.82, SNARE, 122)
    sb.drum(8.82, CRASH1, 116, dur=2.2)
    sb.chord(10, 8.82, 1.05, [41, 48, 53], 116, strum_ms=3.0)
    sb.chord(6, 8.82, 0.9, [53, 56, 60, 67], 110, strum_ms=4.0)
    sb.harp_gliss(7, 8.82, 0.32, [60, 65, 68, 72, 77, 80, 84], vel_start=72, vel_end=112)
    sb.note(2, 8.82, 0.95, 29, 118)

    # 0:09.20 FLASH 2: Descending glassy crystal + warm sustain glue
    sb.drum(9.20, SPLASH, 96, dur=1.4)
    sb.harp_gliss(8, 9.20, 0.55, [87, 84, 80, 77, 72, 68, 63], vel_start=92, vel_end=48)
    sb.chord(5, 9.20, 1.85, [53, 56, 60, 63], 70, strum_ms=10.0)
    sb.pb_curve(2, [(9.20, 0.0), (9.80, -3.0), (10.35, 0.0)], pb_range=6.0)

    # 0:11.0 - 0:15.0: Heroic sax/synth-brass answer ("warrior's soul") -> BbMaj9 at 15.0!
    sb.drum(10.75, TOM_H, 86)
    sb.drum(10.88, TOM_M, 92)
    sb.drum(11.0, KICK, 110)
    sb.drum(11.0, CRASH1, 90, dur=1.8)
    soul = [
        (11.0, 1.35, [53, 56, 60, 63, 67], 41),  # Fm9
        (12.35, 1.30, [51, 55, 58, 62, 65], 39), # EbMaj9
        (13.65, 1.35, [53, 58, 60, 63, 67], 41), # F9sus4 -> S3A0-style BbMaj9!
    ]
    for t, d, notes, bn in soul:
        sb.chord(0, t, d, notes, 88, strum_ms=12.0, pedal=True)
        sb.chord(6, t, d * 0.85, notes[1:], 84, strum_ms=8.0)
        sb.note(2, t, d - 0.05, bn, 102)
    sb.melody_note(4, 11.00, 0.90, 68, 96, vib_max=48, scoop_semis=-0.8, swell=True, base_expr=114)
    sb.melody_note(4, 11.95, 0.40, 70, 94, vib_max=18)
    sb.melody_note(4, 12.35, 1.15, 74, 104, vib_max=58, scoop_semis=-0.5, swell=True, base_expr=118)
    sb.melody_note(4, 13.65, 1.25, 72, 98, vib_max=52, swell=True, base_expr=112)

    # === PIC 3 (0:15.0 - 0:34.5): Breezy 1996 Japanese Jazz-Fusion (7 bars @ 86.15 BPM = 2.7857 s/bar!) ===
    # Matches S3A0.MUS tempo (~87 BPM) & harmonic vocabulary!
    bar3 = 19.5 / 7.0
    bt3 = bar3 / 4.0
    p3_chords = [
        ("BbMaj9", [46, 53, 57, 60, 62], 34),
        ("Gm11",   [43, 50, 53, 57, 60], 43),
        ("EbMaj9", [51, 55, 58, 62, 65], 39),
        ("F13sus4",[53, 58, 60, 62, 67], 41),
        ("Dm7",    [50, 57, 60, 64, 67], 38),  # ~26.1s leading into yacht invite 27.0!
        ("Gm9",    [43, 50, 53, 57, 58], 43),
        ("Cm9->F", [48, 55, 58, 62, 63], 36),
    ]
    sb.cc_curve(5, 11, [(15.0, 68), (26.1, 88), (34.0, 96), (34.5, 84)])

    for bi, (_, notes, bn) in enumerate(p3_chords):
        t0 = 15.0 + bi * bar3
        # Iconic city-pop Rhodes comping (ghost anticipation on the 'and' of 2!)
        if bi < 6:
            sb.chord(0, t0, bt3 * 1.45, notes, 78 if bi < 4 else 84, strum_ms=14.0, pedal=True)
            sb.chord(0, t0 + bt3 * 1.75, bt3 * 1.1, notes[1:], 68 if bi < 4 else 76, strum_ms=10.0)
            sb.chord(0, t0 + bt3 * 3.0, bt3 * 0.9, notes[1:], 64 if bi < 4 else 72, strum_ms=12.0)
        else:
            # Bar 7 turnaround: Cm9 (beats 1-2) -> F13sus4 (beats 3-4)
            sb.chord(0, t0, bt3 * 1.9, [48, 55, 58, 62, 63], 82, strum_ms=14.0, pedal=True)
            sb.chord(0, t0 + bt3 * 2.0, bt3 * 1.95, [53, 58, 60, 62, 67], 86, strum_ms=14.0, pedal=True)

        # Warm singing fretless bassline (slides & fifths)
        sb.note(3, t0, bt3 * 1.35, bn, 96)
        sb.note(3, t0 + bt3 * 1.5, bt3 * 0.45, bn + 7, 80)
        sb.note(3, t0 + bt3 * 2.0, bt3 * 0.95, bn + (12 if bi >= 4 else 5), 86)
        if bi < 6:
            sb.note(3, t0 + bt3 * 3.25, bt3 * 0.65, bn + 2, 78)
        else:
            sb.note(3, t0 + bt3 * 2.0, bt3 * 1.35, 41, 96)
            sb.note(3, t0 + bt3 * 3.5, bt3 * 0.45, 43, 82)

        # Clean jazz guitar gentle chord stabs (offbeat coastal bounce after bar 1)
        if bi >= 1:
            gnotes = [n + 12 for n in notes[1:4]]
            sb.chord(1, t0 + bt3 * 1.5, bt3 * 0.35, gnotes, 58 if bi < 4 else 68, strum_ms=18.0)
            sb.chord(1, t0 + bt3 * 3.5, bt3 * 0.35, gnotes, 56 if bi < 4 else 66, strum_ms=18.0)

        # Warm synth brass kiss on yacht invite bar (bi == 4, 5, 6)
        if bi == 4:
            sb.chord(6, t0 + bt3 * 1.3, bt3 * 1.0, [62, 65, 69, 72], 70, strum_ms=10.0)
        if bi == 6:
            sb.chord(6, t0 + bt3 * 2.0, bt3 * 1.7, [60, 62, 65, 67], 74, strum_ms=10.0)

        # Silky 90s Saturn fusion drum pocket
        if bi == 0:
            sb.drum(t0, CRASH1, 78, dur=1.8)
        sb.drum(t0, KICK, 92 if bi < 4 else 98)
        sb.drum(t0 + bt3 * 2.25, KICK, 80)
        if bi >= 2:
            sb.drum(t0 + bt3 * 2.75, KICK, 66)
        sb.drum(t0 + bt3 * 1.0, RIM if bi < 4 else SNARE, 74 if bi < 4 else 80)
        sb.drum(t0 + bt3 * 3.0, RIM if bi < 4 else SNARE, 78 if bi < 4 else 84)
        hat = HH_C if bi < 4 else RIDE
        for e in range(8):
            sb.drum(t0 + e * bt3 * 0.5, hat, (56 if e % 2 == 0 else 40) + (6 if bi >= 4 else 0), dur=0.18)
        if bi >= 4:
            for e in range(4):
                sb.drum(t0 + (e + 0.5) * bt3, SHAKER, 50, dur=0.14)
        if bi == 6:
            sb.drum(t0 + bt3 * 3.5, TOM_M, 76)
            sb.drum(t0 + bt3 * 3.75, TOM_L, 80)

    # Soulful Japanese fusion Alto Sax melody (effortlessly cool!)
    sax_p3 = [
        (15.0 + 0.25 * bt3, bt3 * 1.25, 70, 92, -0.6),
        (15.0 + 1.50 * bt3, bt3 * 0.50, 72, 90, 0.0),
        (15.0 + 2.00 * bt3, bt3 * 1.50, 74, 98, -0.4),
        (15.0 + 1.0 * bar3 + 0.00 * bt3, bt3 * 1.4, 72, 92, 0.0),
        (15.0 + 1.0 * bar3 + 1.50 * bt3, bt3 * 0.5, 69, 86, 0.0),
        (15.0 + 1.0 * bar3 + 2.00 * bt3, bt3 * 1.6, 67, 88, -0.5),
        (15.0 + 2.0 * bar3 + 0.50 * bt3, bt3 * 1.2, 69, 92, 0.0),
        (15.0 + 2.0 * bar3 + 1.75 * bt3, bt3 * 0.75, 70, 94, 0.0),
        (15.0 + 2.0 * bar3 + 2.50 * bt3, bt3 * 1.4, 74, 100, -0.4),
        (15.0 + 3.0 * bar3 + 0.00 * bt3, bt3 * 2.2, 72, 94, 0.0),
        (15.0 + 3.0 * bar3 + 2.50 * bt3, bt3 * 1.1, 70, 86, 0.0),
        # Yacht invite lift (starts right around 0:26.1 -> 0:27.5!)
        (15.0 + 4.0 * bar3 + 0.50 * bt3, bt3 * 1.2, 76, 98, -0.5),
        (15.0 + 4.0 * bar3 + 1.75 * bt3, bt3 * 0.5, 77, 100, 0.0),
        (15.0 + 4.0 * bar3 + 2.25 * bt3, bt3 * 1.6, 74, 96, -0.3),
        (15.0 + 5.0 * bar3 + 0.25 * bt3, bt3 * 1.2, 72, 94, 0.0),
        (15.0 + 5.0 * bar3 + 1.50 * bt3, bt3 * 0.5, 74, 96, 0.0),
        (15.0 + 5.0 * bar3 + 2.00 * bt3, bt3 * 1.8, 77, 102, -0.6),
        (15.0 + 6.0 * bar3 + 0.00 * bt3, bt3 * 1.8, 75, 96, 0.0),
        (15.0 + 6.0 * bar3 + 2.00 * bt3, bt3 * 1.9, 74, 92, -0.3),
    ]
    for t, d, p, v, sc in sax_p3:
        sb.melody_note(4, t, d, p, v, vib_max=58, vib_delay=0.14, scoop_semis=sc, swell=True, base_expr=114)

    # === PIC 4 (0:34.5 - 0:49.0): Night Yacht Poolside Lounge — 5 bars (~82.8 BPM = 2.90 s/bar) ===
    bar4 = 14.5 / 5.0
    bt4 = bar4 / 4.0
    p4_chords = [
        ([51, 55, 58, 62, 65], 39),  # EbMaj9
        ([50, 57, 60, 64, 67], 38),  # Dm9
        ([48, 55, 58, 62, 63], 36),  # Cm9
        ([53, 58, 60, 62, 67], 41),  # F13sus4
        ([46, 53, 57, 60, 62], 34),  # BbMaj9 -> straight into S3A0!
    ]
    sb.cc_curve(5, 11, [(34.5, 84), (45.8, 92), (48.9, 44), (49.7, 12)])
    for bi, (notes, bn) in enumerate(p4_chords):
        t0 = 34.5 + bi * bar4
        hold = bar4 if bi < 4 else 3.45
        sb.chord(0, t0, hold, notes, 74 if bi < 4 else 76, strum_ms=22.0, pedal=True)
        sb.chord(5, t0, hold, notes[:4], 68 if bi < 4 else 70, strum_ms=16.0)
        sb.note(3, t0, hold * 0.9, bn, 88)
        if bi < 4:
            sb.note(3, t0 + bt4 * 2.5, bt4 * 1.4, bn + 7, 74)
            sb.drum(t0, RIDE, 44, dur=1.2)
            sb.drum(t0 + bt4 * 2.0, RIM, 42, dur=0.18)
            sb.drum(t0 + bt4 * 1.5, SHAKER, 36, dur=0.14)
            sb.drum(t0 + bt4 * 3.5, SHAKER, 36, dur=0.14)
            # Vibes gentle water-shimmer response
            sb.arp_block(11, t0 + bt4 * 1.0, bt4 * 2.8, [n + 12 for n in notes[1:]], 58, step_s=bt4 * 0.75, legato=2.2)
        else:
            sb.drum(t0, SPLASH, 48, dur=2.6)
            sb.arp_block(11, t0 + 0.08, 1.9, [69, 72, 74, 77, 81], 60, step_s=0.22, legato=2.6)
            sb.note(7, t0 + 0.35, 2.2, 74, 62)
            sb.note(7, t0 + 0.55, 2.1, 77, 58)
            sb.note(7, t0 + 0.78, 2.0, 81, 56)

    # Intimate breathing Alto Sax nightcap
    sax_p4 = [
        (34.5 + 0.3 * bt4, bt4 * 2.5, 74, 82, -0.5),
        (34.5 + 1.0 * bar4 + 0.2 * bt4, bt4 * 2.4, 72, 78, -0.3),
        (34.5 + 2.0 * bar4 + 0.0 * bt4, bt4 * 1.8, 70, 80, 0.0),
        (34.5 + 2.0 * bar4 + 2.0 * bt4, bt4 * 1.8, 74, 84, -0.4),
        (34.5 + 3.0 * bar4 + 0.0 * bt4, bt4 * 2.4, 72, 80, 0.0),
        (34.5 + 3.0 * bar4 + 2.6 * bt4, bt4 * 1.2, 69, 74, 0.0),
        (34.5 + 4.0 * bar4 + 0.0 * bt4, 3.0, 74, 74, -0.3),
    ]
    for t, d, p, v, sc in sax_p4:
        sb.melody_note(4, t, d, p, v, vib_max=50, vib_delay=0.18, scoop_semis=sc, swell=True, base_expr=102)

    cfg = {
        "stem_gains": {"drums": -1.5, "bass": 0.5, "keys_guitar": 0.8, "strings_brass": -1.0, "lead_pads": 0.6, "fx": 0.2},
        "reverb_sends": {"drums": 0.14, "bass": 0.04, "keys_guitar": 0.26, "strings_brass": 0.42, "lead_pads": 0.34, "fx": 0.56},
        "hall_rt60_s": 1.85,
        "hall_predelay_ms": 20.0,
        "hall_damp_hz": 5600.0,
        "hall_return": 0.58,
        "room_return": 0.56,
        "chorus": {"keys_guitar": 0.28, "strings_brass": 0.16, "lead_pads": 0.14},
        "lead_delay_wet": 0.16,
        "lead_delay_s": 0.35,
        "master_width": 1.38,
        "saturn_lpf_hz": 14_200.0,
        "target_lkfs": -16.0,
        "fadeout_start_s": 48.7,
        "fadeout_end_s": 49.82,
        "hall_seed": 2002,
    }
    return sb.sorted_stems(), cfg


# ---------------------------------------------------------------------------
# Composition 3: "Thirteenth Corps" (Military Elegy -> Acoustic Sunrise & Harbor)
# ---------------------------------------------------------------------------

def build_03_thirteenth_corps() -> tuple[dict[str, list[list[int]]], dict]:
    sb = StemBuilder(seed=303)
    sb.setup_channel(0, "keys_guitar", prog=0, vol=108, pan=56, expr=114)       # Grand Piano
    sb.setup_channel(1, "keys_guitar", prog=24, vol=106, pan=74, expr=116)      # Nylon Acoustic Guitar
    sb.setup_channel(2, "keys_guitar", prog=25, vol=90, pan=44, expr=104)       # Steel Guitar harmonics
    sb.setup_channel(3, "bass", prog=33, vol=110, pan=64, expr=114)             # Finger Bass (enters late Pic 3)
    sb.setup_channel(4, "strings_brass", prog=49, vol=102, pan=48, expr=104)    # Slow Strings
    sb.setup_channel(5, "strings_brass", prog=60, vol=106, pan=58, expr=112)    # French Horn
    sb.setup_channel(6, "lead_pads", prog=77, vol=108, pan=68, expr=114)        # Shakuhachi (Pic 2/3 soul)
    sb.setup_channel(7, "lead_pads", prog=73, vol=100, pan=62, expr=108)        # Flute (Pic 4 serenity)
    sb.setup_channel(8, "lead_pads", prog=94, vol=76, pan=64, expr=90)          # Halo Pad
    sb.setup_channel(9, "drums", prog=0, vol=98, pan=64, expr=108)              # Soft kit / distant snare
    sb.setup_channel(10, "fx", prog=47, vol=108, pan=52, expr=116)              # Timpani
    sb.setup_channel(11, "fx", prog=46, vol=102, pan=78, expr=112)              # Harp
    sb.setup_channel(12, "lead_pads", prog=11, vol=98, pan=48, expr=110)        # Vibraphone

    # === PIC 1 (0:00.0 - 0:08.0): Solemn D min military elegy (4 bars @ 120 BPM = 2.0 s/bar) ===
    sb.cc_curve(4, 11, [(0.0, 56), (4.0, 88), (7.8, 112), (8.0, 84)])
    sb.cc_curve(8, 11, [(0.0, 48), (6.0, 74), (8.0, 58)])
    p1 = [
        (0.0, 2.0, [38, 45, 50, 53, 57], 38),  # Dm
        (2.0, 2.0, [34, 46, 50, 53, 57], 34),  # BbMaj7
        (4.0, 2.0, [43, 50, 55, 58, 62], 43),  # Gm
        (6.0, 2.0, [33, 45, 52, 55, 58], 33),  # A7(b9) tension
    ]
    for t, d, notes, bn in p1:
        sb.chord(4, t, d, notes[1:], 74, strum_ms=14.0)
        sb.chord(8, t, d, notes[1:4], 56, strum_ms=16.0)
        # Spare bare acoustic piano octaves + gentle descending notes
        sb.note(0, t, d - 0.08, bn, 72)
        sb.note(0, t + 0.02, d - 0.08, bn + 12, 66)
        sb.note(0, t + 0.5, 0.9, notes[2] + 12, 58)
        sb.note(0, t + 1.0, 0.85, notes[3] + 12, 62)
        sb.note(0, t + 1.5, 0.45, notes[1] + 12, 54)
        # Distant military heartbeat (timpani + quiet snare)
        sb.note(10, t, 0.75, bn if bn >= 36 else bn + 12, 82)
        sb.drum(t + 1.0, SNARE, 44, dur=0.14)
        sb.drum(t + 1.25, SNARE, 32, dur=0.12)
        sb.drum(t + 1.5, SNARE, 48, dur=0.14)
    # Somber French horn call
    sb.melody_note(5, 0.5, 1.4, 62, 74, vib_max=40, swell=True, base_expr=94)
    sb.melody_note(5, 2.0, 1.85, 65, 80, vib_max=46, swell=True, base_expr=102)
    sb.melody_note(5, 4.0, 1.8, 67, 84, vib_max=50, swell=True, base_expr=106)
    sb.melody_note(5, 6.0, 1.85, 64, 90, vib_max=56, swell=True, base_expr=112)
    # Soft roll rising to 0:08.0
    for k in range(8):
        sb.drum(6.95 + k * 0.13, SNARE, 42 + k * 8, dur=0.12)

    # === PIC 2 (0:08.0 - 0:15.0): Sharp Shakuhachi Slash + Horn Resolve ===
    sb.note(10, 8.0, 0.85, 38, 108)
    sb.drum(8.0, KICK, 104)
    sb.chord(4, 8.0, 0.8, [45, 50, 53, 57, 62], 92, strum_ms=8.0)

    # 0:08.82 FLASH 1: Fierce shakuhachi + orchestral horn + timpani + cymbal!
    sb.note(10, 8.82, 1.3, 38, 124)
    sb.drum(8.82, CRASH1, 108, dur=2.5)
    sb.drum(8.82, SNARE, 106)
    sb.chord(4, 8.82, 1.5, [50, 53, 57, 62, 69], 108, strum_ms=6.0)
    sb.melody_note(6, 8.82, 1.05, 74, 114, vib_max=64, scoop_semis=-1.2, swell=True, base_expr=122)

    # 0:09.20 FLASH 2: Descending cool harp shimmer
    sb.harp_gliss(11, 9.20, 0.72, [86, 81, 77, 74, 69, 65, 62, 57], vel_start=92, vel_end=46)

    # 0:11.0 - 0:15.0: Noble transition ("warrior's soul") into warm F Major!
    soul = [
        (11.0, 1.35, [46, 53, 58, 62, 65], 46),  # BbMaj7
        (12.35, 1.30, [48, 55, 60, 64, 67], 48), # C6
        (13.65, 1.35, [41, 48, 53, 57, 60], 41), # Fmaj7 warm landing before dawn!
    ]
    sb.cc_curve(4, 11, [(8.0, 84), (8.82, 116), (10.5, 76), (11.0, 98), (14.8, 86)])
    for t, d, notes, bn in soul:
        sb.chord(4, t, d, notes[1:], 84, strum_ms=14.0)
        sb.chord(0, t, d, notes[:4], 76, strum_ms=16.0, pedal=True)
        sb.note(3, t, d - 0.04, bn, 82)
    sb.melody_note(5, 11.00, 1.25, 69, 98, vib_max=50, swell=True, base_expr=112)
    sb.melody_note(5, 12.35, 1.20, 72, 102, vib_max=54, swell=True, base_expr=116)
    sb.melody_note(6, 13.65, 1.35, 69, 92, vib_max=48, swell=True, base_expr=106)

    # === PIC 3 (0:15.0 - 0:34.5): Intimate Acoustic Sunrise — NO heavy drums! (8 bars @ 2.4375 s/bar) ===
    bar3 = 19.5 / 8.0
    bt3 = bar3 / 4.0
    p3 = [
        ([53, 57, 60, 64, 67], 41),  # Fmaj9
        ([50, 53, 57, 60, 64], 38),  # Dm9
        ([46, 53, 57, 60, 62], 34),  # BbMaj9
        ([48, 53, 55, 58, 62], 36),  # C9sus4
        ([50, 53, 57, 60, 64], 38),  # Dm9
        ([45, 52, 55, 59, 60], 33),  # Am9 (opens warm sky!)
        ([46, 53, 57, 60, 62], 34),  # BbMaj9
        ([48, 55, 57, 60, 62], 36),  # C13sus4
    ]
    sb.cc_curve(4, 11, [(15.0, 66), (21.5, 78), (27.0, 88), (34.0, 92), (34.5, 72)])
    sb.cc_curve(8, 11, [(15.0, 58), (27.0, 74), (34.5, 78)])
    for bi, (notes, bn) in enumerate(p3):
        t0 = 15.0 + bi * bar3
        # Delicate Nylon acoustic guitar fingerpicking (Travis-style arpeggio!)
        gpat = [0, 2, 1, 3, 2, 4, 3, 2]
        sb.arp_block(1, t0, bar3 - 0.04, notes, 72 if bi < 5 else 78, step_s=bt3 * 0.5, pattern=gpat, legato=2.1)
        # Gentle piano resonance chords
        sb.chord(0, t0, bar3 * 0.85, notes[:4], 64 if bi < 4 else 70, strum_ms=22.0, pedal=True)
        sb.chord(4, t0, bar3 - 0.04, notes[1:], 62 if bi < 5 else 72, strum_ms=16.0)
        # Soft finger bass enters warmly at E07 (bi >= 3, ~22.3s)
        if bi >= 3:
            sb.note(3, t0, bt3 * 2.4, bn, 80)
            sb.note(3, t0 + bt3 * 2.5, bt3 * 1.4, bn + 7, 66)
        # Subtle steel guitar chime + shaker breeze at yacht invite (bi >= 5, ~27.2s)
        if bi >= 5:
            sb.arp_block(2, t0 + bt3 * 0.5, bar3 - 0.3, [n + 12 for n in notes[2:]], 52, step_s=bt3, legato=2.4)
            for e in range(4):
                sb.drum(t0 + (e + 0.5) * bt3, SHAKER, 38, dur=0.14)

    # Intimate Shakuhachi / Flute conversation (Charlie & Linn at the hangar dawn)
    mel_p3 = [
        (6, 15.0 + 0.5 * bt3, bt3 * 2.4, 72, 86),
        (6, 15.0 + 3.0 * bt3, bt3 * 0.9, 69, 78),
        (6, 15.0 + 1.0 * bar3, bt3 * 2.6, 65, 84),
        (7, 15.0 + 2.0 * bar3 + 0.2 * bt3, bt3 * 1.6, 70, 82),
        (7, 15.0 + 2.0 * bar3 + 2.0 * bt3, bt3 * 1.8, 74, 86),
        (7, 15.0 + 3.0 * bar3, bt3 * 2.8, 72, 84),
        (6, 15.0 + 4.0 * bar3 + 0.3 * bt3, bt3 * 2.2, 69, 88),
        (6, 15.0 + 4.0 * bar3 + 2.6 * bt3, bt3 * 1.2, 72, 90),
        (7, 15.0 + 5.0 * bar3, bt3 * 1.8, 76, 86),
        (7, 15.0 + 5.0 * bar3 + 2.0 * bt3, bt3 * 1.8, 72, 84),
        (6, 15.0 + 6.0 * bar3, bt3 * 1.8, 70, 88),
        (6, 15.0 + 6.0 * bar3 + 2.0 * bt3, bt3 * 1.8, 74, 92),
        (7, 15.0 + 7.0 * bar3, bt3 * 2.5, 74, 86),
        (7, 15.0 + 7.0 * bar3 + 2.7 * bt3, bt3 * 1.2, 72, 78),
    ]
    for ch, t, d, p, v in mel_p3:
        sb.melody_note(ch, t, d, p, v, vib_max=42, swell=True, base_expr=104)

    # === PIC 4 (0:34.5 - 0:49.0): Starlit Harbor Poolside Serenade — 5 bars (2.90 s/bar) ===
    bar4 = 14.5 / 5.0
    bt4 = bar4 / 4.0
    p4 = [
        ([51, 55, 58, 62, 65], 39),  # EbMaj9 (water shimmer)
        ([50, 57, 60, 64, 67], 38),  # Dm9
        ([48, 55, 58, 62, 63], 36),  # Cm9
        ([53, 58, 60, 62, 67], 41),  # F13sus4
        ([46, 53, 57, 60, 62], 34),  # BbMaj9 harmonic peace -> S3A0!
    ]
    sb.cc_curve(4, 11, [(34.5, 68), (46.0, 74), (48.9, 28), (49.7, 8)])
    sb.cc_curve(8, 11, [(34.5, 72), (46.0, 78), (49.0, 26), (49.8, 8)])
    for bi, (notes, bn) in enumerate(p4):
        t0 = 34.5 + bi * bar4
        hold = bar4 if bi < 4 else 3.45
        sb.chord(0, t0, hold, notes[:4], 66 if bi < 4 else 68, strum_ms=26.0, pedal=True)
        sb.chord(8, t0, hold, notes[:4], 58, strum_ms=20.0)
        sb.note(3, t0, hold * 0.88, bn, 76 if bi < 4 else 72)
        if bi < 4:
            sb.arp_block(1, t0 + 0.12, bar4 - 0.15, notes, 66, step_s=bt4 * 0.65, pattern=[0, 2, 1, 3, 4, 2], legato=2.4)
            sb.arp_block(12, t0 + bt4 * 1.5, bt4 * 2.2, [n + 12 for n in notes[1:4]], 50, step_s=bt4 * 0.75, legato=2.5)
        else:
            # Unaccompanied-feeling harbor bell resolution
            sb.harp_gliss(11, t0 + 0.04, 1.55, [58, 62, 65, 69, 72, 74, 77, 81, 82], vel_start=50, vel_end=78)
            sb.note(12, t0 + 0.3, 2.8, 74, 58)
            sb.note(12, t0 + 0.45, 2.6, 81, 52)
            sb.note(0, t0 + 0.02, 3.2, 46, 68)
            sb.note(0, t0 + 0.14, 3.1, 62, 64)
            sb.note(0, t0 + 0.24, 3.0, 69, 60)

    # Gentle solo flute closing sigh
    for t, d, p, v in [
        (34.5 + 0.3 * bt4, bt4 * 2.5, 74, 78),
        (34.5 + 1.0 * bar4 + 0.2 * bt4, bt4 * 2.4, 72, 76),
        (34.5 + 2.0 * bar4 + 0.0 * bt4, bt4 * 2.0, 70, 76),
        (34.5 + 2.0 * bar4 + 2.1 * bt4, bt4 * 1.8, 74, 80),
        (34.5 + 3.0 * bar4 + 0.0 * bt4, bt4 * 2.7, 72, 78),
        (34.5 + 4.0 * bar4 + 0.0 * bt4, 2.9, 74, 72),
    ]:
        sb.melody_note(7, t, d, p, v, vib_max=38, swell=True, base_expr=96)

    cfg = {
        "stem_gains": {"drums": -3.0, "bass": 0.0, "keys_guitar": 1.6, "strings_brass": -0.6, "lead_pads": 0.8, "fx": 0.4},
        "hall_rt60_s": 2.45,
        "hall_predelay_ms": 26.0,
        "hall_damp_hz": 4900.0,
        "hall_return": 0.68,
        "room_return": 0.42,
        "chorus": {"keys_guitar": 0.18, "strings_brass": 0.20, "lead_pads": 0.16},
        "lead_delay_wet": 0.12,
        "lead_delay_s": 0.42,
        "master_width": 1.22,
        "saturn_lpf_hz": 13_600.0,
        "target_lkfs": -16.0,
        "fadeout_start_s": 48.6,
        "fadeout_end_s": 49.82,
        "hall_seed": 2003,
    }
    return sb.sorted_stems(), cfg


# ---------------------------------------------------------------------------
# Composition 4: "Across the Gate" (90s Saturn Melodic Synth-Rock -> Pool Ballad)
# ---------------------------------------------------------------------------

def build_04_across_the_gate() -> tuple[dict[str, list[list[int]]], dict]:
    sb = StemBuilder(seed=404)
    sb.setup_channel(0, "keys_guitar", prog=27, vol=108, pan=30, expr=116)      # Clean Chorus Guitar (Pic 3-4)
    sb.setup_channel(1, "keys_guitar", prog=30, vol=98, pan=96, expr=114)       # Distortion Guitar Rhythm (Pic 1-2)
    sb.setup_channel(2, "lead_pads", prog=29, vol=108, pan=62, expr=118)        # Overdrive Guitar Solo Lead
    sb.setup_channel(3, "bass", prog=33, vol=116, pan=64, expr=120)             # Finger Rock Bass
    sb.setup_channel(4, "keys_guitar", prog=5, vol=102, pan=92, expr=114)       # EP2 FM-gloss chords (90s Capcom!)
    sb.setup_channel(5, "strings_brass", prog=62, vol=96, pan=36, expr=104)     # Synth Brass (Alpha 2 punch)
    sb.setup_channel(6, "strings_brass", prog=49, vol=94, pan=92, expr=100)     # Slow Strings pad
    sb.setup_channel(7, "lead_pads", prog=89, vol=86, pan=64, expr=96)          # Warm Pad
    sb.setup_channel(8, "fx", prog=98, vol=88, pan=88, expr=102)                # Crystal sparkle
    sb.setup_channel(9, "drums", prog=16, vol=112, pan=64, expr=118)            # POWER DRUM KIT (90s rock!)
    sb.setup_channel(10, "fx", prog=119, vol=92, pan=64, expr=110)              # Reverse Cymbal
    sb.setup_channel(11, "lead_pads", prog=11, vol=96, pan=36, expr=110)        # Vibes (pool shimmer)

    # === PIC 1 (0:00.0 - 0:08.0): Bison's key Bb minor! Heavy driving rock tension (4 bars @ 120 BPM) ===
    sb.cc_curve(6, 11, [(0.0, 56), (4.0, 84), (7.8, 108), (8.0, 82)])
    p1 = [
        (0.0, 2.0, [46, 53, 58], 34),  # Bb5
        (2.0, 2.0, [42, 49, 54], 30),  # Gb5
        (4.0, 2.0, [44, 51, 56], 32),  # Ab5
        (6.0, 2.0, [41, 48, 53], 29),  # F5 dominant tension!
    ]
    for bi, (t, d, gnotes, bn) in enumerate(p1):
        # Chugging 8th-note bass & palm-muted crunch guitar
        for e in range(8):
            et = t + e * 0.25
            acc = 102 if e in (0, 3, 6) else 76
            sb.note(3, et, 0.22, bn, acc)
            if e in (0, 3, 4, 6):
                sb.chord(1, et, 0.22, gnotes, 82 if e in (0, 4) else 70, strum_ms=4.0)
        sb.chord(5, t, 0.85, gnotes + [gnotes[0] + 12], 82, strum_ms=6.0)
        sb.chord(6, t, d, [n + 12 for n in gnotes], 72, strum_ms=10.0)
        # Slow heavy power-rock drums
        sb.drum(t, KICK, 110)
        sb.drum(t + 0.75, KICK, 92)
        sb.drum(t + 1.0, SNARE, 106)
        sb.drum(t + 1.5, KICK, 96)
        for e in range(4):
            sb.drum(t + e * 0.5, HH_O if (bi == 3 and e == 3) else HH_C, 66, dur=0.22)
    sb.note(10, 6.7, 1.3, 62, 86, jitter_ms=0.0)
    # Menacing descending guitar lead line
    sb.melody_note(2, 1.0, 1.4, 65, 92, vib_max=48, scoop_semis=-0.5, swell=True, base_expr=112)
    sb.melody_note(2, 3.0, 1.4, 61, 94, vib_max=50, swell=True, base_expr=114)
    sb.melody_note(2, 5.0, 1.3, 63, 98, vib_max=54, swell=True, base_expr=116)
    sb.melody_note(2, 6.4, 1.5, 65, 104, vib_max=60, swell=True, base_expr=120)

    # === PIC 2 (0:08.0 - 0:15.0): Katana power-chord slash + diving spark + Bb Major triumphant breakout! ===
    sb.drum(8.0, KICK, 118)
    sb.drum(8.0, CRASH2, 100, dur=1.8)
    sb.chord(1, 8.0, 0.78, [46, 53, 58], 106, strum_ms=3.0)
    sb.note(3, 8.0, 0.76, 34, 114)

    # 0:08.82 FLASH 1: Full rock band impact + soaring bent harmonic scream!
    sb.drum(8.82, KICK, 126)
    sb.drum(8.82, SNARE, 124)
    sb.drum(8.82, CRASH1, 120, dur=2.5)
    sb.chord(1, 8.82, 1.2, [46, 53, 58], 120, strum_ms=3.0)
    sb.chord(5, 8.82, 0.9, [58, 61, 65, 70], 112, strum_ms=5.0)
    sb.note(3, 8.82, 1.15, 34, 120)
    sb.melody_note(2, 8.82, 0.45, 70, 116, vib_max=20, scoop_semis=-2.0)

    # 0:09.20 FLASH 2: Dramatic diving pitch-bend guitar spark + splash!
    sb.drum(9.20, SPLASH, 98, dur=1.4)
    sb.pb_curve(2, [(9.20, 0.0), (10.15, -2.0), (10.35, 0.0)], pb_range=2.0)
    sb.arp_block(8, 9.20, 0.85, [85, 82, 77, 73, 70], 82, step_s=0.11, legato=1.6)

    # Drum fill 10.35 -> 11.00
    for k, (ft, fm) in enumerate([(10.45, TOM_H), (10.60, TOM_M), (10.75, TOM_L), (10.88, SNARE)]):
        sb.drum(ft, fm, 92 + k * 8)

    # 0:11.0 - 0:15.0: Breakout GbMaj7 -> Ab6 -> F13sus4 -> BbMaj9 (parallel major triumph!)
    sb.drum(11.0, KICK, 116)
    sb.drum(11.0, CRASH1, 102, dur=2.2)
    breakout = [
        (11.0, 1.35, [42, 49, 54, 58, 61], 30),  # GbMaj7
        (12.35, 1.30, [44, 51, 56, 60, 63], 32), # Ab6
        (13.65, 1.35, [41, 48, 53, 58, 62], 29), # F13sus4 -> radiant BbMaj9!
    ]
    for t, d, notes, bn in breakout:
        sb.chord(1, t, d, notes[:3], 92, strum_ms=5.0)
        sb.chord(5, t, d, notes[1:], 86, strum_ms=8.0)
        sb.note(3, t, d - 0.04, bn, 104)
    sb.melody_note(2, 11.00, 1.25, 70, 108, vib_max=56, scoop_semis=-1.0, swell=True, base_expr=120)
    sb.melody_note(2, 12.35, 1.20, 72, 110, vib_max=58, swell=True, base_expr=120)
    sb.melody_note(2, 13.65, 1.30, 74, 108, vib_max=60, swell=True, base_expr=118)

    # === PIC 3 (0:15.0 - 0:34.5): 90s Capcom Soft-Rock / AOR Hero Ending (8 bars @ 2.4375 s/bar) ===
    bar3 = 19.5 / 8.0
    bt3 = bar3 / 4.0
    p3 = [
        ([46, 53, 57, 60, 62], 34),  # BbMaj9
        ([43, 50, 53, 57, 58], 43),  # Gm9
        ([51, 55, 58, 62, 65], 39),  # EbMaj9
        ([53, 58, 60, 62, 67], 41),  # F13sus4
        ([46, 53, 57, 60, 62], 34),  # BbMaj9
        ([50, 53, 57, 60, 64], 38),  # Dm9 (yacht invite lift around 27s!)
        ([51, 55, 58, 62, 65], 39),  # EbMaj9
        ([53, 58, 60, 62, 67], 41),  # F13sus4 -> pool fade!
    ]
    sb.cc_curve(6, 11, [(15.0, 70), (24.75, 86), (27.0, 96), (34.0, 98), (34.5, 78)])
    for bi, (notes, bn) in enumerate(p3):
        t0 = 15.0 + bi * bar3
        # Iconic 90s chorus clean-guitar shimmering arpeggio
        sb.arp_block(0, t0, bar3 - 0.04, [n + 12 for n in notes[1:]], 74 if bi < 5 else 80, step_s=bt3 * 0.5, pattern=[0, 1, 2, 3, 2, 1, 0, 2], legato=1.8)
        sb.chord(4, t0, bar3 * 0.72, notes, 72 if bi < 5 else 78, strum_ms=14.0, pedal=True)
        sb.chord(6, t0, bar3 - 0.04, notes[1:], 68 if bi < 5 else 78, strum_ms=12.0)
        if bi in (0, 4, 5):
            sb.chord(5, t0, bt3 * 1.2, notes[1:], 72 if bi == 0 else 78, strum_ms=8.0)

        # Steady melodic rock-ballad bass
        for e in range(4):
            sb.note(3, t0 + e * bt3, bt3 * 0.88, bn + (7 if e == 2 else 0), 94 if e in (0, 2) else 80)

        # Tight upbeat AOR rock groove (relaxes in bar 8)
        if bi == 0:
            sb.drum(t0, CRASH1, 86, dur=2.0)
        sb.drum(t0, KICK, 98)
        sb.drum(t0 + bt3 * 2.0, KICK, 90)
        sb.drum(t0 + bt3 * 2.5, KICK, 80)
        sb.drum(t0 + bt3 * 1.0, SNARE, 86 if bi < 5 else 92)
        sb.drum(t0 + bt3 * 3.0, SNARE, 88 if bi < 5 else 94)
        hat = HH_C if bi < 5 else RIDE
        for e in range(8):
            sb.drum(t0 + e * bt3 * 0.5, hat, 58 if e % 2 == 0 else 44, dur=0.18)
        if bi == 7:
            sb.drum(t0 + bt3 * 3.0, TOM_M, 82)
            sb.drum(t0 + bt3 * 3.5, TOM_L, 78)

    # Catchy soaring Alpha-2-style guitar melody (heroic & nostalgic!)
    gtr_p3 = [
        (15.0 + 0.0 * bar3, bt3 * 1.5, 74, 96, -0.5),
        (15.0 + 0.0 * bar3 + 1.5 * bt3, bt3 * 0.5, 77, 94, 0.0),
        (15.0 + 0.0 * bar3 + 2.0 * bt3, bt3 * 1.8, 79, 102, -0.8),
        (15.0 + 1.0 * bar3, bt3 * 1.8, 74, 94, 0.0),
        (15.0 + 1.0 * bar3 + 2.0 * bt3, bt3 * 1.8, 72, 92, 0.0),
        (15.0 + 2.0 * bar3, bt3 * 1.4, 70, 94, -0.5),
        (15.0 + 2.0 * bar3 + 1.5 * bt3, bt3 * 0.5, 74, 98, 0.0),
        (15.0 + 2.0 * bar3 + 2.0 * bt3, bt3 * 1.8, 77, 104, -0.7),
        (15.0 + 3.0 * bar3, bt3 * 2.6, 74, 96, 0.0),
        (15.0 + 4.0 * bar3, bt3 * 1.4, 74, 98, -0.5),
        (15.0 + 4.0 * bar3 + 1.5 * bt3, bt3 * 0.5, 77, 100, 0.0),
        (15.0 + 4.0 * bar3 + 2.0 * bt3, bt3 * 1.8, 81, 108, -1.0),
        (15.0 + 5.0 * bar3, bt3 * 1.5, 79, 102, 0.0),
        (15.0 + 5.0 * bar3 + 1.7 * bt3, bt3 * 0.6, 77, 98, 0.0),
        (15.0 + 5.0 * bar3 + 2.3 * bt3, bt3 * 1.6, 74, 96, -0.4),
        (15.0 + 6.0 * bar3, bt3 * 1.4, 70, 96, 0.0),
        (15.0 + 6.0 * bar3 + 1.5 * bt3, bt3 * 0.5, 74, 98, 0.0),
        (15.0 + 6.0 * bar3 + 2.0 * bt3, bt3 * 1.8, 77, 104, -0.6),
        (15.0 + 7.0 * bar3, bt3 * 2.4, 79, 100, 0.0),
        (15.0 + 7.0 * bar3 + 2.6 * bt3, bt3 * 1.2, 74, 90, 0.0),
    ]
    for t, d, p, v, sc in gtr_p3:
        sb.melody_note(2, t, d, p, v, vib_max=58, vib_delay=0.14, scoop_semis=sc, swell=True, base_expr=114)

    # === PIC 4 (0:34.5 - 0:49.0): Dreamy Poolside Ballad (Overdrive bows out; clean guitar & EP shimmer!) ===
    bar4 = 14.5 / 5.0
    bt4 = bar4 / 4.0
    p4 = [
        ([51, 55, 58, 62, 65], 39),  # EbMaj9
        ([50, 57, 60, 64, 67], 38),  # Dm9
        ([48, 55, 58, 62, 63], 36),  # Cm9
        ([53, 58, 60, 62, 67], 41),  # F13sus4
        ([46, 53, 57, 60, 62], 34),  # BbMaj9
    ]
    sb.cc_curve(6, 11, [(34.5, 78), (45.8, 86), (48.9, 32), (49.7, 10)])
    sb.cc_curve(7, 11, [(34.5, 82), (45.8, 88), (49.0, 30), (49.8, 10)])
    for bi, (notes, bn) in enumerate(p4):
        t0 = 34.5 + bi * bar4
        hold = bar4 if bi < 4 else 3.45
        sb.chord(4, t0, hold, notes, 78 if bi < 4 else 80, strum_ms=22.0, pedal=True)
        sb.chord(6, t0, hold, notes[:4], 72, strum_ms=18.0)
        sb.chord(7, t0, hold, notes[:4], 72, strum_ms=16.0)
        sb.note(3, t0, hold * 0.9, bn, 86)
        if bi < 4:
            sb.arp_block(0, t0 + 0.05, bar4 - 0.1, [n + 12 for n in notes[1:]], 74, step_s=bt4 * 0.5, pattern=[0, 2, 1, 3, 2, 1], legato=2.2)
            sb.drum(t0, KICK, 74)
            sb.drum(t0 + bt4 * 2.0, RIM, 60)
            sb.drum(t0, RIDE, 46, dur=1.4)
            sb.drum(t0 + bt4 * 2.0, RIDE, 40, dur=1.2)
            sb.arp_block(11, t0 + bt4 * 0.5, bt4 * 3.0, [n + 12 for n in notes[1:]], 48, step_s=bt4 * 0.75, legato=2.4)
        else:
            sb.drum(t0, SPLASH, 54, dur=2.6)
            sb.harp_gliss(0, t0 + 0.08, 0.9, [58, 62, 65, 69, 74, 81], vel_start=58, vel_end=78)
            sb.arp_block(8, t0 + 0.25, 2.2, [74, 77, 81, 82, 86], 56, step_s=0.35, legato=2.4)

    # Gentle clean-guitar/vibes closing motif (zero distortion — pure night-sky peace!)
    for t, d, p, v in [
        (34.5 + 0.2 * bt4, bt4 * 2.2, 74, 76),
        (34.5 + 1.0 * bar4 + 0.2 * bt4, bt4 * 2.2, 72, 74),
        (34.5 + 2.0 * bar4 + 0.0 * bt4, bt4 * 1.8, 70, 76),
        (34.5 + 2.0 * bar4 + 2.0 * bt4, bt4 * 1.8, 74, 78),
        (34.5 + 3.0 * bar4 + 0.0 * bt4, bt4 * 2.4, 72, 76),
        (34.5 + 4.0 * bar4 + 0.0 * bt4, 3.0, 74, 72),
    ]:
        sb.melody_note(11, t, d, p, v, vib_max=20, swell=True, base_expr=94)

    cfg = {
        "stem_gains": {"drums": -1.0, "bass": 0.8, "keys_guitar": 0.6, "strings_brass": -0.8, "lead_pads": 0.5, "fx": -0.4},
        "hall_rt60_s": 2.0,
        "hall_predelay_ms": 22.0,
        "hall_damp_hz": 5400.0,
        "hall_return": 0.60,
        "room_return": 0.58,
        "chorus": {"keys_guitar": 0.30, "strings_brass": 0.18, "lead_pads": 0.18},
        "lead_delay_wet": 0.22,
        "lead_delay_s": 0.36,
        "lead_delay_fb": 0.28,
        "master_width": 1.38,
        "saturn_lpf_hz": 14_000.0,
        "target_lkfs": -16.0,
        "fadeout_start_s": 48.7,
        "fadeout_end_s": 49.82,
        "hall_seed": 2004,
    }
    return sb.sorted_stems(), cfg


TRACKS = [
    ("01_steel_and_dawn.wav", "Steel and Dawn — Classic Alpha 2 Cinematic Orchestral-Fusion", build_01_steel_and_dawn),
    ("02_bushido_circuit.wav", "Bushido Circuit — AvP Cyber-Samurai to 1996 Smooth Jazz-Fusion", build_02_bushido_circuit),
    ("03_thirteenth_corps.wav", "Thirteenth Corps — Military Elegy to Acoustic Sunrise & Harbor", build_03_thirteenth_corps),
    ("04_across_the_gate.wav", "Across the Gate — 90s Saturn Melodic Synth-Rock to Poolside Ballad", build_04_across_the_gate),
]


def main() -> None:
    report = {}
    for fname, title, builder in TRACKS:
        print(f"Rendering {fname} ({title}) ...", flush=True)
        stems, cfg = builder()
        out_wav = OUT_DIR / fname
        res = sm.mix_and_master(stems, out_wav, cfg)
        res["title"] = title
        report[fname] = res
        print(
            f"  -> lkfs={res['lkfs']:.2f} peak={res['peak_db']:.2f} tp={res['true_peak_db']:.2f} "
            f"S/M={res['side_mid_db']:.2f} dB",
            flush=True,
        )
    (OUT_DIR / "render_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("All 4 candidates rendered.")


if __name__ == "__main__":
    main()

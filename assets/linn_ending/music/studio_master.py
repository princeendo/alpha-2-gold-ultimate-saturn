"""Studio-grade MIDI stem rendering and 1996 Capcom Saturn mastering pipeline.

Uses the compiled macOS CoreAudio Roland GS renderer (`render_midi_events`)
for per-stem dry rendering at 48 kHz float32, then applies:
  - Per-stem EQ, analog warmth, Dimension-D stereo chorus, and tight room ERs
  - Realistic Lexicon/SRV-330 inspired algorithmic stereo hall impulse response
  - Subtle ping-pong delay on melodic leads where requested
  - Soft-knee stereo-linked glue compression on the master bus
  - Natural Sega Saturn 32 kHz continuity HF roll-off (keeping 48 kHz clarity)
  - BS.1770-4 loudness normalization to -16.0 LKFS (via EXP-0033/loudness.py)
  - Linked-stereo -0.1 dBFS peak limiter (EXP-0006/build_cue.py algorithm)
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research" / "experiments" / "EXP-0033"))
import loudness as bs1770  # noqa: E402

SAMPLE_RATE = 48_000
DURATION_S = 50.0
TOTAL_FRAMES = int(SAMPLE_RATE * DURATION_S)  # 2,400,000 frames exact
RENDERER = ROOT / "build/linn-ending-music/render_midi_events"
SOUNDBANK = "/System/Library/Components/CoreAudio.component/Contents/Resources/gs_instruments.dls"


# ---------------------------------------------------------------------------
# Filter & EQ helpers
# ---------------------------------------------------------------------------

def _butter_sos(cutoff: float | tuple[float, float], btype: str, order: int = 2) -> np.ndarray:
    nyq = 0.5 * SAMPLE_RATE
    if isinstance(cutoff, tuple):
        norm = (cutoff[0] / nyq, cutoff[1] / nyq)
    else:
        norm = cutoff / nyq
    return signal.butter(order, norm, btype=btype, output="sos")


def hpf(audio: np.ndarray, freq: float, order: int = 2) -> np.ndarray:
    return signal.sosfiltfilt(_butter_sos(freq, "highpass", order), audio, axis=0)


def lpf(audio: np.ndarray, freq: float, order: int = 2) -> np.ndarray:
    return signal.sosfiltfilt(_butter_sos(freq, "lowpass", order), audio, axis=0)


def biquad_peaking(freq: float, q: float, gain_db: float) -> tuple[np.ndarray, np.ndarray]:
    a = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * freq / SAMPLE_RATE
    alpha = math.sin(w0) / (2.0 * q)
    cw = math.cos(w0)
    b0 = 1.0 + alpha * a
    b1 = -2.0 * cw
    b2 = 1.0 - alpha * a
    a0 = 1.0 + alpha / a
    a1 = -2.0 * cw
    a2 = 1.0 - alpha / a
    return np.array([b0, b1, b2]) / a0, np.array([1.0, a1 / a0, a2 / a0])


def biquad_shelf(freq: float, gain_db: float, kind: str = "high", slope: float = 0.707) -> tuple[np.ndarray, np.ndarray]:
    a = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * freq / SAMPLE_RATE
    cw = math.cos(w0)
    sw = math.sin(w0)
    alpha = sw / 2.0 * math.sqrt((a + 1.0 / a) * (1.0 / slope - 1.0) + 2.0)
    sq = 2.0 * math.sqrt(a) * alpha
    if kind == "low":
        b0 = a * ((a + 1.0) - (a - 1.0) * cw + sq)
        b1 = 2.0 * a * ((a - 1.0) - (a + 1.0) * cw)
        b2 = a * ((a + 1.0) - (a - 1.0) * cw - sq)
        a0 = (a + 1.0) + (a - 1.0) * cw + sq
        a1 = -2.0 * ((a - 1.0) + (a + 1.0) * cw)
        a2 = (a + 1.0) + (a - 1.0) * cw - sq
    else:
        b0 = a * ((a + 1.0) + (a - 1.0) * cw + sq)
        b1 = -2.0 * a * ((a - 1.0) + (a + 1.0) * cw)
        b2 = a * ((a + 1.0) + (a - 1.0) * cw - sq)
        a0 = (a + 1.0) - (a - 1.0) * cw + sq
        a1 = 2.0 * ((a - 1.0) - (a + 1.0) * cw)
        a2 = (a + 1.0) - (a - 1.0) * cw - sq
    return np.array([b0, b1, b2]) / a0, np.array([1.0, a1 / a0, a2 / a0])


def apply_eq(audio: np.ndarray, b: np.ndarray, a: np.ndarray) -> np.ndarray:
    return signal.lfilter(b, a, audio, axis=0)


def soft_sat(audio: np.ndarray, drive: float = 1.15) -> np.ndarray:
    if drive <= 1.0:
        return audio
    norm = math.tanh(drive)
    return np.tanh(audio * drive) / norm


def mono_below(audio: np.ndarray, freq: float = 140.0) -> np.ndarray:
    sos_lp = _butter_sos(freq, "lowpass", 2)
    sos_hp = _butter_sos(freq, "highpass", 2)
    low = signal.sosfiltfilt(sos_lp, audio, axis=0)
    high = signal.sosfiltfilt(sos_hp, audio, axis=0)
    low_m = low.mean(axis=1, keepdims=True)
    return np.repeat(low_m, 2, axis=1) + high


def ms_width(audio: np.ndarray, side_gain: float = 1.0) -> np.ndarray:
    mid = 0.5 * (audio[:, 0] + audio[:, 1])
    side = 0.5 * (audio[:, 0] - audio[:, 1]) * side_gain
    return np.column_stack((mid + side, mid - side))


# ---------------------------------------------------------------------------
# 1990s Stereo Chorus & Algorithmic Hall / Room Impulse Responses
# ---------------------------------------------------------------------------

def stereo_chorus(audio: np.ndarray, wet: float = 0.22, rate_hz: float = 0.42, depth_ms: float = 1.6, base_ms: float = 11.5) -> np.ndarray:
    """Dimension-D / CE-300 inspired quadrature stereo chorus."""
    if wet <= 0.0:
        return audio
    n = len(audio)
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    idx = np.arange(n, dtype=np.float64)
    base = base_ms * 1e-3 * SAMPLE_RATE
    depth = depth_ms * 1e-3 * SAMPLE_RATE

    d_l = idx - (base + depth * np.sin(2.0 * math.pi * rate_hz * t))
    d_r = idx - (base + depth * np.sin(2.0 * math.pi * (rate_hz * 1.19) * t + math.pi * 0.65))
    d_l = np.clip(d_l, 0, n - 1)
    d_r = np.clip(d_r, 0, n - 1)

    # Cross-fed slightly for wide lush 90s synth sheen without mono collapse
    wet_l = np.interp(d_l, idx, 0.85 * audio[:, 0] + 0.15 * audio[:, 1])
    wet_r = np.interp(d_r, idx, 0.15 * audio[:, 0] + 0.85 * audio[:, 1])
    # Gently roll extreme highs on chorus path so it sits velvety behind dry signal
    wet_sig = lpf(np.column_stack((wet_l, wet_r)), 8500.0, 2)
    return audio * (1.0 - 0.35 * wet) + wet_sig * wet


def make_hall_ir(
    rt60_s: float = 2.05,
    predelay_ms: float = 22.0,
    hf_damp_hz: float = 5200.0,
    seed: int = 1996,
) -> np.ndarray:
    """Generate a smooth, non-metallic Lexicon-style stereo hall impulse response."""
    rng = np.random.default_rng(seed)
    ir_len = int(SAMPLE_RATE * max(rt60_s * 1.45, 0.8))
    ir = np.zeros((ir_len, 2), dtype=np.float64)

    # Early reflections cluster (warm studio hall walls)
    er_taps = [
        (0.0085, 0.48, 0.18),
        (0.0132, 0.16, 0.44),
        (0.0197, 0.40, 0.24),
        (0.0261, 0.21, 0.38),
        (0.0343, 0.32, 0.17),
        (0.0419, 0.14, 0.31),
        (0.0527, 0.24, 0.19),
    ]
    for delay_s, g_l, g_r in er_taps:
        pos = int(delay_s * SAMPLE_RATE)
        if pos < ir_len:
            ir[pos, 0] += g_l
            ir[pos, 1] += g_r

    # Late diffuse tail: dual-band decay (warmer lows, faster-decaying highs)
    pre = int(predelay_ms * 1e-3 * SAMPLE_RATE)
    tail_len = ir_len - pre
    t = np.arange(tail_len, dtype=np.float64) / SAMPLE_RATE

    # Smooth fade-in attack over 18 ms so the tail blooms behind transients
    bloom = np.minimum(1.0, t / 0.018) ** 1.5
    env_low = bloom * np.exp(-6.9078 * t / (rt60_s * 1.12))
    env_mid = bloom * np.exp(-6.9078 * t / rt60_s)
    env_high = bloom * np.exp(-6.9078 * t / (rt60_s * 0.56))

    noise = rng.standard_normal((tail_len, 2))
    # Split tail into 3 frequency bands for authentic frequency-dependent RT60
    sos_lo = _butter_sos(450.0, "lowpass", 2)
    sos_hi = _butter_sos(max(2400.0, hf_damp_hz * 0.65), "highpass", 2)
    lo = signal.sosfilt(sos_lo, noise, axis=0)
    hi = signal.sosfilt(sos_hi, noise, axis=0)
    mid = noise - lo - hi

    tail = lo * (env_low[:, None] * 0.85) + mid * (env_mid[:, None] * 1.0) + hi * (env_high[:, None] * 0.72)
    tail = lpf(tail, hf_damp_hz, 2)
    tail = hpf(tail, 130.0, 2)
    # Normalize tail energy nicely relative to ERs
    rms = np.sqrt(np.mean(tail**2)) + 1e-12
    tail *= 0.028 / rms
    ir[pre:] += tail

    # Normalize overall RMS across IR so wet gains remain intuitive across RT60s
    energy = math.sqrt(float(np.sum(ir**2)) / 2.0) + 1e-12
    return ir / energy


def convolve_stereo_ir(audio: np.ndarray, ir: np.ndarray) -> np.ndarray:
    n = len(audio)
    out = np.empty((n, 2), dtype=np.float64)
    out[:, 0] = signal.fftconvolve(audio[:, 0], ir[:, 0], mode="full")[:n]
    out[:, 1] = signal.fftconvolve(audio[:, 1], ir[:, 1], mode="full")[:n]
    return out


def ping_pong_delay(audio: np.ndarray, delay_s: float = 0.375, feedback: float = 0.28, damp_hz: float = 3600.0, wet: float = 0.14) -> np.ndarray:
    """Gentle 1990s stereo ping-pong echo for melodic synth/guitar leads."""
    if wet <= 0.0:
        return np.zeros_like(audio)
    d = max(1, int(round(delay_s * SAMPLE_RATE)))
    n = len(audio)
    mono_in = 0.5 * (audio[:, 0] + audio[:, 1])
    out_l = np.zeros(n, dtype=np.float64)
    out_r = np.zeros(n, dtype=np.float64)
    # Up to 5 taps covers > 99% of energy at feedback <= 0.35
    gain = 1.0
    for k in range(1, 7):
        start = k * d
        if start >= n:
            break
        gain *= feedback
        if k % 2 == 1:
            out_l[start:] += mono_in[: n - start] * gain
        else:
            out_r[start:] += mono_in[: n - start] * gain
    delayed = lpf(hpf(np.column_stack((out_l, out_r)), 280.0, 2), damp_hz, 2)
    return delayed * wet


# ---------------------------------------------------------------------------
# Master Dynamics & Limiting
# ---------------------------------------------------------------------------

def glue_compress(audio: np.ndarray, threshold_db: float = -18.0, ratio: float = 2.0, attack_ms: float = 25.0, release_ms: float = 180.0) -> np.ndarray:
    """Smooth linked-stereo SSL-style bus glue compressor."""
    env_src = np.max(np.abs(audio), axis=1)
    att_c = math.exp(-1.0 / (SAMPLE_RATE * attack_ms * 1e-3))
    rel_c = math.exp(-1.0 / (SAMPLE_RATE * release_ms * 1e-3))

    # Block-level envelope (4-sample blocks = 0.08 ms) keeps Python super fast & click-free
    blk = 16
    n = len(env_src)
    pad = (-n) % blk
    if pad:
        env_src_p = np.pad(env_src, (0, pad), mode="edge")
    else:
        env_src_p = env_src
    blk_peak = env_src_p.reshape(-1, blk).max(axis=1)
    att_b = att_c ** blk
    rel_b = rel_c ** blk

    env_b = np.empty_like(blk_peak)
    cur = 0.0
    for i, x in enumerate(blk_peak):
        if x > cur:
            cur = att_b * cur + (1.0 - att_b) * x
        else:
            cur = rel_b * cur + (1.0 - rel_b) * x
        env_b[i] = cur

    env_db = 20.0 * np.log10(np.maximum(env_b, 1e-9))
    over = np.maximum(0.0, env_db - threshold_db)
    # Soft knee 4 dB
    knee = 4.0
    in_knee = (env_db > threshold_db - knee / 2.0) & (env_db < threshold_db + knee / 2.0)
    gr_db = np.zeros_like(env_db)
    slope = 1.0 - 1.0 / ratio
    gr_db[env_db >= threshold_db + knee / 2.0] = -slope * over[env_db >= threshold_db + knee / 2.0]
    x_k = env_db[in_knee] - threshold_db + knee / 2.0
    gr_db[in_knee] = -slope * (x_k * x_k) / (2.0 * knee)

    gain_b = 10.0 ** (gr_db / 20.0)
    gain = np.interp(np.arange(n), np.arange(len(gain_b)) * blk + blk * 0.5, gain_b)
    return audio * gain[:, None]


def peak_limit(audio: np.ndarray, ceiling_db: float = -0.1) -> np.ndarray:
    """Linked-stereo lookahead peak limiter matching EXP-0006/build_cue.py."""
    ceiling = 10.0 ** (ceiling_db / 20.0)
    need = np.minimum(1.0, ceiling / np.maximum(np.abs(audio).max(axis=1), 1e-9))
    if need.min() >= 1.0:
        return audio
    hold = 96  # 2 ms at 48 kHz (matches HOLD=64 at 32 kHz)
    span = 2 * hold + 1
    padded = np.pad(need, 2 * hold, mode="edge")
    held = np.lib.stride_tricks.sliding_window_view(padded, span).min(axis=1)
    window = np.hanning(span + 2)[1:-1]
    gain = np.convolve(held, window / window.sum(), mode="valid")
    return audio * gain[:, None]


# ---------------------------------------------------------------------------
# Subprocess wrapper for Swift CoreAudio renderer
# ---------------------------------------------------------------------------

def render_stem(events: list[list[int]], total_frames: int = TOTAL_FRAMES, preroll_frames: int = 24_000) -> np.ndarray:
    if not RENDERER.exists():
        raise FileNotFoundError(f"Missing compiled renderer at {RENDERER}")
    if not events:
        return np.zeros((total_frames, 2), dtype=np.float64)

    job = {
        "sample_rate": SAMPLE_RATE,
        "preroll_frames": preroll_frames,
        "total_frames": total_frames,
        "soundbank": SOUNDBANK,
        "events": events,
    }
    with tempfile.TemporaryDirectory() as td:
        job_path = Path(td) / "job.json"
        out_path = Path(td) / "stem.f32"
        job_path.write_text(json.dumps(job), encoding="utf-8")
        proc = subprocess.run(
            [str(RENDERER), str(job_path), str(out_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"render_midi_events failed ({proc.returncode}): {proc.stderr}")
        raw = np.fromfile(out_path, dtype="<f4")
        if raw.size != total_frames * 2:
            raise RuntimeError(f"Unexpected stem sample count {raw.size}, expected {total_frames * 2}")
        return raw.reshape(total_frames, 2).astype(np.float64)


# ---------------------------------------------------------------------------
# Full Multi-Stem Mix + Master Pipeline
# ---------------------------------------------------------------------------

def mix_and_master(
    stems_events: dict[str, list[list[int]]],
    out_wav: Path,
    cfg: dict[str, Any] | None = None,
    render: Any = None,
) -> dict[str, Any]:
    """Render all stems, apply studio FX & mastering, export 48 kHz 16-bit WAV."""
    cfg = cfg or {}
    stem_gains = cfg.get("stem_gains", {})
    reverb_sends = cfg.get("reverb_sends", {
        "drums": 0.14,
        "bass": 0.04,
        "keys_guitar": 0.24,
        "strings_brass": 0.42,
        "lead_pads": 0.34,
        "fx": 0.48,
    })
    chorus_amounts = cfg.get("chorus", {
        "keys_guitar": 0.22,
        "strings_brass": 0.16,
        "lead_pads": 0.14,
    })
    room_ir = make_hall_ir(rt60_s=0.45, predelay_ms=7.0, hf_damp_hz=4400.0, seed=1995)
    hall_ir = make_hall_ir(
        rt60_s=cfg.get("hall_rt60_s", 2.05),
        predelay_ms=cfg.get("hall_predelay_ms", 22.0),
        hf_damp_hz=cfg.get("hall_damp_hz", 5200.0),
        seed=cfg.get("hall_seed", 1996),
    )

    bus_dry = np.zeros((TOTAL_FRAMES, 2), dtype=np.float64)
    bus_room = np.zeros((TOTAL_FRAMES, 2), dtype=np.float64)
    bus_hall = np.zeros((TOTAL_FRAMES, 2), dtype=np.float64)

    stem_stats: dict[str, dict[str, float]] = {}

    for name, events in stems_events.items():
        if not events:
            continue
        x = (render or render_stem)(events)
        # Clean DC offset on every stem
        x -= x.mean(axis=0, keepdims=True)
        gain_db = float(stem_gains.get(name, 0.0))
        x *= 10.0 ** (gain_db / 20.0)

        if name == "drums":
            x = hpf(x, 34.0, 2)
            x = apply_eq(x, *biquad_peaking(320.0, 1.4, -1.8))
            x = apply_eq(x, *biquad_shelf(4500.0, 1.2, "high"))
            x = soft_sat(x, 1.18)
            bus_room += x * float(reverb_sends.get(name, 0.14))
        elif name == "bass":
            x = hpf(x, 32.0, 2)
            x = apply_eq(x, *biquad_shelf(85.0, 1.6, "low"))
            x = apply_eq(x, *biquad_peaking(720.0, 1.2, 1.2))
            x = soft_sat(x, 1.16)
            x = mono_below(x, 150.0)
            bus_room += x * float(reverb_sends.get(name, 0.04))
        elif name == "keys_guitar":
            x = hpf(x, 105.0, 2)
            x = apply_eq(x, *biquad_peaking(280.0, 1.2, -1.2))
            x = apply_eq(x, *biquad_shelf(3800.0, 1.0, "high"))
            x = stereo_chorus(x, wet=float(chorus_amounts.get(name, 0.22)), rate_hz=0.39, depth_ms=1.6, base_ms=11.0)
            bus_hall += x * float(reverb_sends.get(name, 0.24))
        elif name == "strings_brass":
            x = hpf(x, 95.0, 2)
            x = apply_eq(x, *biquad_peaking(2200.0, 1.3, -1.6))
            x = apply_eq(x, *biquad_shelf(6000.0, 0.8, "high"))
            x = stereo_chorus(x, wet=float(chorus_amounts.get(name, 0.16)), rate_hz=0.31, depth_ms=1.9, base_ms=14.2)
            x = ms_width(x, 1.12)
            bus_hall += x * float(reverb_sends.get(name, 0.42))
        elif name == "lead_pads":
            x = hpf(x, 115.0, 2)
            x = apply_eq(x, *biquad_peaking(3100.0, 1.1, 1.1))
            x = apply_eq(x, *biquad_peaking(6800.0, 2.0, -1.4))
            x = stereo_chorus(x, wet=float(chorus_amounts.get(name, 0.14)), rate_hz=0.45, depth_ms=1.3, base_ms=10.5)
            d_wet = float(cfg.get("lead_delay_wet", 0.14))
            if d_wet > 0.0:
                echo = ping_pong_delay(
                    x,
                    delay_s=float(cfg.get("lead_delay_s", 0.375)),
                    feedback=float(cfg.get("lead_delay_fb", 0.26)),
                    wet=d_wet,
                )
                bus_dry += echo
                bus_hall += echo * 0.35
            bus_hall += x * float(reverb_sends.get(name, 0.34))
        elif name == "fx":
            x = hpf(x, 80.0, 2)
            x = ms_width(x, 1.18)
            bus_hall += x * float(reverb_sends.get(name, 0.48))
        else:
            x = hpf(x, 80.0, 2)
            bus_hall += x * float(reverb_sends.get(name, 0.25))

        rms_val = math.sqrt(float(np.mean(x**2))) + 1e-12
        stem_stats[name] = {
            "rms_db": round(20.0 * math.log10(rms_val), 2),
            "peak_db": round(20.0 * math.log10(float(np.abs(x).max()) + 1e-12), 2),
        }
        bus_dry += x

    # Sum algorithmic room + hall returns (high-pass reverb returns at 160 Hz for crystal-clear low end)
    wet_room = hpf(convolve_stereo_ir(bus_room, room_ir), 140.0, 2) * float(cfg.get("room_return", 0.55))
    wet_hall = hpf(convolve_stereo_ir(bus_hall, hall_ir), 180.0, 2) * float(cfg.get("hall_return", 0.62))
    mix = bus_dry + wet_room + wet_hall

    # Pre-normalize to roughly -18 dBFS peak so glue threshold behaves consistently
    pre_peak = float(np.abs(mix).max()) + 1e-12
    mix *= 0.80 / pre_peak

    # Master EQ: subtle warmth + authentic 1996 Saturn 32 kHz continuity HF roll-off
    mix = hpf(mix, 28.0, 2)
    mix = apply_eq(mix, *biquad_shelf(110.0, float(cfg.get("master_low_db", 0.6)), "low"))
    mix = apply_eq(mix, *biquad_peaking(2600.0, 0.9, float(cfg.get("master_pres_db", -0.4))))
    mix = lpf(mix, float(cfg.get("saturn_lpf_hz", 13_800.0)), 3)

    # Glue compressor
    mix = glue_compress(
        mix,
        threshold_db=float(cfg.get("glue_thresh_db", -19.5)),
        ratio=float(cfg.get("glue_ratio", 2.0)),
        attack_ms=25.0,
        release_ms=180.0,
    )

    # Stereo width tuning (target classic Saturn S/M ratio around -6.5 to -10 dB)
    mix = ms_width(mix, float(cfg.get("master_width", 1.06)))

    # Smooth fade-in (0.04 s) and clean fade-out to silence before 49.98 s
    fi_n = int(0.04 * SAMPLE_RATE)
    mix[:fi_n] *= (0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi_n))))[:, None]
    fo_start = int(float(cfg.get("fadeout_start_s", 48.6)) * SAMPLE_RATE)
    fo_end = int(float(cfg.get("fadeout_end_s", 49.85)) * SAMPLE_RATE)
    fo_len = max(1, fo_end - fo_start)
    mix[fo_start:fo_end] *= (0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo_len))))[:, None]
    mix[fo_end:] = 0.0

    # Target -16.0 LKFS with iterative peak limiting (EXP-0006/EXP-0033 spec)
    target_lkfs = float(cfg.get("target_lkfs", -16.0))
    for _ in range(4):
        cur_lkfs = bs1770.integrated(mix, SAMPLE_RATE)
        delta_db = target_lkfs - cur_lkfs
        mix *= 10.0 ** (delta_db / 20.0)
        mix = peak_limit(mix, ceiling_db=-0.2)

    final_lkfs = bs1770.integrated(mix, SAMPLE_RATE)
    final_tp = bs1770.true_peak_db(mix, SAMPLE_RATE)
    if final_tp > -0.1:
        mix *= 10.0 ** ((-0.12 - final_tp) / 20.0)
        final_lkfs = bs1770.integrated(mix, SAMPLE_RATE)
        final_tp = bs1770.true_peak_db(mix, SAMPLE_RATE)

    # Final safety clip and PCM16 write
    pcm16 = np.rint(np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(out_wav), SAMPLE_RATE, pcm16)

    mid = 0.5 * (mix[:, 0] + mix[:, 1])
    side = 0.5 * (mix[:, 0] - mix[:, 1])
    sm_db = 20.0 * math.log10((np.sqrt(np.mean(side**2)) + 1e-12) / (np.sqrt(np.mean(mid**2)) + 1e-12))

    return {
        "out_wav": str(out_wav),
        "lkfs": round(final_lkfs, 2),
        "peak_db": round(bs1770.peak_db(pcm16 / 32768.0), 2),
        "true_peak_db": round(final_tp, 2),
        "side_mid_db": round(sm_db, 2),
        "stems": stem_stats,
    }

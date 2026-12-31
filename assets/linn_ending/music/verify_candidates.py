"""Verify technical specs, section contrast, spectral balance, and S3A0 handoff."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research" / "experiments" / "EXP-0033"))
import loudness as bs1770  # noqa: E402

OUT_DIR = Path(__file__).resolve().parents[3] / "build/linn-ending-music"
LOCAL_DIR = ROOT / "local" / "linn_ending_music"
S3A0_WAV = LOCAL_DIR / "reference_wavs" / "S3A0_opening_12s.wav"
HANDOFF_WAV = LOCAL_DIR / "handoff_check.wav"

CANDIDATES = [
    "01_steel_and_dawn.wav",
    "02_bushido_circuit.wav",
    "03_thirteenth_corps.wav",
    "04_across_the_gate.wav",
]

BANDS = [
    (40, 120),
    (120, 350),
    (350, 1200),
    (1200, 4000),
    (4000, 10000),
    (10000, 15500),
]


def rms_db(x: np.ndarray) -> float:
    return 10.0 * math.log10(float(np.mean(x**2)) + 1e-18)


def centroid_hz(x: np.ndarray, sr: int) -> float:
    mono = x.mean(axis=1)
    freqs, psd = signal.welch(mono, fs=sr, nperseg=min(4096, len(mono)))
    mask = freqs >= 40.0
    p = psd[mask]
    f = freqs[mask]
    denom = float(np.sum(p))
    return float(np.sum(f * p) / denom) if denom > 0 else 0.0


def band_profile_db(x: np.ndarray, sr: int) -> dict[str, float]:
    # Resample to 32 kHz so bands match analyze_stock_endings.py exactly
    x32 = signal.resample_poly(x, 2, 3, axis=0) if sr == 48_000 else x
    sr_use = 32_000 if sr == 48_000 else sr
    mono = x32.mean(axis=1)
    freqs, psd = signal.welch(mono, fs=sr_use, nperseg=4096)
    out = {}
    for lo, hi in BANDS:
        m = (freqs >= lo) & (freqs < hi)
        power = float(np.trapezoid(psd[m], freqs[m]))
        out[f"{lo}-{hi}"] = round(10.0 * math.log10(power + 1e-18), 1)
    return out


def side_mid_db(x: np.ndarray) -> float:
    mid = 0.5 * (x[:, 0] + x[:, 1])
    side = 0.5 * (x[:, 0] - x[:, 1])
    return 20.0 * math.log10((np.sqrt(np.mean(side**2)) + 1e-12) / (np.sqrt(np.mean(mid**2)) + 1e-12))


def main() -> None:
    # Load S3A0 opening resampled to 48 kHz
    s3_sr, s3_pcm = wavfile.read(str(S3A0_WAV))
    s3 = s3_pcm.astype(np.float64) / 32768.0
    if s3_sr == 32_000:
        s3 = signal.resample_poly(s3, 3, 2, axis=0)
    s3_8s = s3[: 48_000 * 8]

    handoff_parts: list[np.ndarray] = []
    gap = np.zeros((48_000 * 1, 2), dtype=np.float64)
    results = {}

    all_ok = True
    for fname in CANDIDATES:
        path = OUT_DIR / fname
        sr, pcm = wavfile.read(str(path))
        ok_fmt = (sr == 48_000 and pcm.ndim == 2 and pcm.shape == (2_400_000, 2) and pcm.dtype == np.int16)
        x = pcm.astype(np.float64) / 32768.0
        lkfs = bs1770.integrated(x, sr)
        pk = bs1770.peak_db(x)
        tp = bs1770.true_peak_db(x, sr)
        clips = int(np.sum((pcm >= 32767) | (pcm <= -32768)))
        sm_db = side_mid_db(x)

        sec_metrics = {}
        for label, a, b in [
            ("pic1_0_8", 0.0, 8.0),
            ("pic2_8_15", 8.0, 15.0),
            ("flash1_8.82", 8.75, 9.05),
            ("flash2_9.20", 9.15, 9.45),
            ("pic3_15_34.5", 15.0, 34.5),
            ("pic4_34.5_49", 34.5, 49.0),
            ("tail_49.7_50", 49.7, 50.0),
        ]:
            seg = x[int(a * sr) : int(b * sr)]
            sec_metrics[label] = {
                "rms_db": round(rms_db(seg), 2),
                "peak_db": round(float(20.0 * math.log10(np.abs(seg).max() + 1e-12)), 2),
                "centroid_hz": round(centroid_hz(seg, sr), 1),
            }

        bands = band_profile_db(x, sr)
        tail_ok = sec_metrics["tail_49.7_50"]["rms_db"] < -45.0
        lkfs_ok = abs(lkfs - (-16.0)) <= 0.6
        tp_ok = tp <= -0.05
        passed = ok_fmt and lkfs_ok and tp_ok and tail_ok and (clips == 0)
        if not passed:
            all_ok = False

        results[fname] = {
            "pass": passed,
            "format_ok": ok_fmt,
            "duration_s": round(len(pcm) / sr, 3),
            "lkfs": round(lkfs, 2),
            "peak_db": round(pk, 2),
            "true_peak_db": round(tp, 2),
            "clips": clips,
            "side_mid_db": round(sm_db, 2),
            "bands_32k_db": bands,
            "sections": sec_metrics,
        }

        print(
            f"{fname:26s} PASS={passed} lkfs={lkfs:6.2f} pk={pk:5.2f} tp={tp:5.2f} "
            f"S/M={sm_db:6.2f} tail={sec_metrics['tail_49.7_50']['rms_db']:6.1f}dB "
            f"p1={sec_metrics['pic1_0_8']['rms_db']:5.1f} p2={sec_metrics['pic2_8_15']['rms_db']:5.1f} "
            f"f1pk={sec_metrics['flash1_8.82']['peak_db']:5.1f} "
            f"p3={sec_metrics['pic3_15_34.5']['rms_db']:5.1f} p4={sec_metrics['pic4_34.5_49']['rms_db']:5.1f}"
        )

        # Build handoff snippet: candidate [42.0..49.0] -> exact 0:49.0 handoff into S3A0 opening 8s!
        cand_end = x[int(42.0 * sr) : int(49.0 * sr)].copy()
        # Note: play residual candidate tail over S3A0 opening 0..1s just like crossfade / natural release!
        combo = np.zeros((48_000 * 15, 2), dtype=np.float64)
        combo[: len(cand_end)] = cand_end
        tail_ov = x[int(49.0 * sr) : int(50.0 * sr)]
        combo[len(cand_end) : len(cand_end) + len(s3_8s)] += s3_8s
        combo[len(cand_end) : len(cand_end) + len(tail_ov)] += tail_ov
        combo = np.clip(combo, -0.99, 0.99)
        handoff_parts.append(combo)
        handoff_parts.append(gap)

    handoff_audio = np.vstack(handoff_parts[:-1])
    HANDOFF_WAV.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(HANDOFF_WAV), 48_000, np.rint(handoff_audio * 32767.0).astype(np.int16))
    (OUT_DIR / "verify_report.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote {HANDOFF_WAV} ({len(handoff_audio)/48000:.2f} s). All passed: {all_ok}")


if __name__ == "__main__":
    main()

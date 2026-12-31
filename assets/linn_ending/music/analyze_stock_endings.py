"""Extract all 18 stock Saturn ending themes (S20-S38) and 3 Staff Roll themes (S39-S3B)
from the pinned USA Street Fighter Alpha 2 Gold Track 1 (read-only), measure DSP metrics,
and emit individual 32 kHz stereo WAVs + 3 compact audition reels for listening.
"""

from __future__ import annotations

import importlib.util
import json
import struct
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from tools.disc.iso9660 import Track, primary_volume, walk  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "loudness", REPO_ROOT / "research/experiments/EXP-0033/loudness.py"
)
assert spec and spec.loader
loud_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(loud_mod)

TRACK1 = (
    REPO_ROOT
    / "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
)
OUT_DIR = REPO_ROOT / "local/linn_ending_music/reference_wavs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SR = 32_000
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJ_TEMPLATE = np.array(
    [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
)
MIN_TEMPLATE = np.array(
    [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
)

CUE_LABELS = {
    0x20: "Ryu (pt 1)",
    0x21: "Ryu (pt 2)",
    0x22: "Ken",
    0x23: "Akuma (pt 1) / Akuma Staff Roll",
    0x24: "Akuma (pt 2)",
    0x25: "Charlie (pt 1)",
    0x26: "Charlie (pt 2)",
    0x27: "Chun-Li",
    0x28: "Adon (pt 1)",
    0x29: "Adon (pt 2)",
    0x2A: "Sodom",
    0x2B: "Guy",
    0x2C: "Birdie",
    0x2D: "Rose",
    0x2E: "M. Bison",
    0x2F: "Sagat",
    0x30: "Dan",
    0x31: "Sakura (pt 1)",
    0x32: "Sakura (pt 2)",
    0x33: "Rolento",
    0x34: "Dhalsim",
    0x35: "Zangief (pt 1)",
    0x36: "Zangief (pt 2)",
    0x37: "Gen (pt 1)",
    0x38: "Gen (pt 2)",
    0x39: "Staff Roll A (Ken/Sodom/Guy)",
    0x3A: "Staff Roll B (Chun-Li/Linn/Charlie/Adon/Rose/Bison/Sagat/Rolento/Gen)",
    0x3B: "Staff Roll C (Ryu/Birdie/Dan/Sakura/Dhalsim/Zangief)",
    0x3C: "Cammy Stage/Theme (stock)",
}


def decode_mus(raw: bytes) -> np.ndarray:
    """Decode Saturn .MUS (32 kHz big-endian i16, 2048 R then 2048 L) -> (N, 2) float64 L,R."""
    arr = np.frombuffer(raw, dtype=">i2").reshape(-1, 2, 2048).transpose(0, 2, 1)
    arr = arr.reshape(-1, 2)
    return arr[:, ::-1].astype(np.float64) / 32768.0


def write_wav_i16(path: Path, sig: np.ndarray, sr: int = SR) -> None:
    pcm = np.clip(np.rint(sig * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def estimate_key_and_chroma(sig: np.ndarray, sr: int = SR) -> tuple[str, float, list[float]]:
    mono = sig.mean(axis=1)
    win = 4096
    hop = 2048
    if len(mono) < win:
        return "?", 0.0, [0.0] * 12
    n_frames = (len(mono) - win) // hop + 1
    frames = np.lib.stride_tricks.sliding_window_view(mono, win)[::hop][:n_frames]
    frames = frames * np.hanning(win)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    valid = (freqs >= 65.0) & (freqs <= 2000.0)
    f_v = freqs[valid]
    pcs = np.rint(69.0 + 12.0 * np.log2(f_v / 440.0)).astype(int) % 12
    mean_mag = mag[:, valid].mean(axis=0)
    chroma = np.array([mean_mag[pcs == pc].sum() for pc in range(12)], dtype=np.float64)
    chroma_norm = chroma / (chroma.max() + 1e-12)
    best_k, best_c = "?", -9.0
    for r in range(12):
        cm = float(np.corrcoef(chroma, np.roll(MAJ_TEMPLATE, r))[0, 1])
        cn = float(np.corrcoef(chroma, np.roll(MIN_TEMPLATE, r))[0, 1])
        if cm > best_c:
            best_c, best_k = cm, f"{NOTES[r]} maj"
        if cn > best_c:
            best_c, best_k = cn, f"{NOTES[r]} min"
    return best_k, best_c, [round(float(x), 3) for x in chroma_norm]


def estimate_bpm(sig: np.ndarray, sr: int = SR) -> float:
    mono = sig.mean(axis=1)
    win = 2048
    hop = 512
    if len(mono) < win * 8:
        return 0.0
    n_frames = (len(mono) - win) // hop + 1
    frames = np.lib.stride_tricks.sliding_window_view(mono, win)[::hop][:n_frames]
    frames = frames * np.hanning(win)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    flux = np.maximum(0.0, np.diff(mag, axis=0)).sum(axis=1)
    flux -= flux.mean()
    ac = np.correlate(flux, flux, mode="full")[len(flux) - 1 :]
    fps = sr / hop
    min_lag = int(fps * 60.0 / 180.0)
    max_lag = min(len(ac) - 1, int(fps * 60.0 / 58.0))
    lag = min_lag + int(np.argmax(ac[min_lag : max_lag + 1]))
    return round(60.0 * fps / lag, 1)


def make_excerpt(sig: np.ndarray, max_sec: float = 15.0) -> np.ndarray:
    """Take up to max_sec seconds; if longer than max_sec, capture intro + body fade-out."""
    max_len = int(max_sec * SR)
    if len(sig) <= max_len:
        out = sig.copy()
    else:
        out = sig[:max_len].copy()
        fade = int(0.45 * SR)
        out[-fade:] *= np.linspace(1.0, 0.0, fade)[:, None]
    return out


def make_tone_marker(freq: float = 880.0, dur: float = 0.08) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.sin(np.pi * t / dur)
    beep = 0.04 * env * np.sin(2.0 * np.pi * freq * t)
    return np.column_stack([beep, beep])


def main() -> None:
    manifest: dict[str, object] = {"sample_rate": SR, "cues": {}, "reels": {}}
    sigs_by_cue: dict[int, np.ndarray] = {}

    with TRACK1.open("rb") as f:
        track = Track(f, TRACK1.stat().st_size)
        pv = primary_volume(track)
        entries = {
            e.path.split(";")[0]: e
            for e in walk(track, int(pv["root_lsn"]), int(pv["root_size"]))
        }
        prog = track.read(entries["0.BIN"].lsn, entries["0.BIN"].size_bytes)
        ending_z = track.read(entries["ENDING.Z"].lsn, entries["ENDING.Z"].size_bytes)

        # Verify Staff Roll mapping table at ENDING.Z+0x160FC (0x0607C0FC)
        staff_table = struct.unpack_from(">18H", ending_z, 0x0607C0FC - 0x06066000)
        manifest["staff_roll_table"] = {
            f"{i:02X}": f"0x{v:02X}" for i, v in enumerate(staff_table)
        }
        print("Staff roll cue for 04 (Chun-Li / Linn host):", f"0x{staff_table[4]:02X}")

        # Verify Ending Sounds table at 0.BIN 0x0604EC6C
        sound_table = struct.unpack_from(">18H", prog, 0x0604EC6C - 0x06008000)
        manifest["ending_sound_table"] = {
            f"{i:02X}": f"0x{v:02X}" for i, v in enumerate(sound_table)
        }

        for cue in range(0x20, 0x3C):
            prefix = f"S{cue:02X}"
            parts = [p for p in (f"{prefix}0.MUS", f"{prefix}1.MUS") if p in entries]
            if not parts:
                continue
            decoded_parts = [decode_mus(track.read(entries[p].lsn, entries[p].size_bytes)) for p in parts]
            full = np.concatenate(decoded_parts, axis=0)
            sigs_by_cue[cue] = full

            wav_path = OUT_DIR / f"{prefix}.wav"
            write_wav_i16(wav_path, full, SR)

            lkfs = float(loud_mod.integrated(full, SR))
            pk = float(loud_mod.peak_db(full))
            rms = float(loud_mod.rms_db(full))
            tail_2s = float(loud_mod.rms_db(full[-2 * SR :] + 1e-12))
            tail_05s = float(loud_mod.rms_db(full[-SR // 2 :] + 1e-12))
            mid = 0.5 * (full[:, 0] + full[:, 1])
            side = 0.5 * (full[:, 0] - full[:, 1])
            side_mid_db = float(
                10.0 * np.log10((np.mean(side**2) + 1e-12) / (np.mean(mid**2) + 1e-12))
            )
            key, key_corr, chroma = estimate_key_and_chroma(full, SR)
            bpm = estimate_bpm(full, SR)

            f_psd, psd = signal.welch(mid, fs=SR, nperseg=4096)
            bands = [(40, 120), (120, 350), (350, 1200), (1200, 4000), (4000, 10000), (10000, 15500)]
            band_db = {}
            for lo, hi in bands:
                m = (f_psd >= lo) & (f_psd < hi)
                band_db[f"{lo}-{hi}"] = round(float(10.0 * np.log10(np.trapezoid(psd[m], f_psd[m]) + 1e-15)), 1)

            rec = {
                "prefix": prefix,
                "label": CUE_LABELS.get(cue, prefix),
                "parts": [
                    {"file": p, "duration_s": round(len(dp) / SR, 2)}
                    for p, dp in zip(parts, decoded_parts, strict=True)
                ],
                "structure": "single-file" if len(parts) == 1 else "intro+loop",
                "duration_s": round(len(full) / SR, 2),
                "lkfs": round(lkfs, 2),
                "rms_db": round(rms, 2),
                "peak_db": round(pk, 2),
                "side_mid_db": round(side_mid_db, 2),
                "last_2s_rms_db": round(tail_2s, 1),
                "last_05s_rms_db": round(tail_05s, 1),
                "bpm_est": bpm,
                "key_est": key,
                "key_corr": round(key_corr, 3),
                "chroma": chroma,
                "band_db": band_db,
            }
            manifest["cues"][prefix] = rec
            print(
                f"{prefix} [{rec['structure']:11s}] {rec['duration_s']:6.2f}s | "
                f"LKFS={lkfs:6.2f} Pk={pk:5.2f} S/M={side_mid_db:5.1f} | "
                f"BPM~{bpm:5.1f} {key:6s} ({key_corr:.2f}) | {rec['label']}"
            )

        # Save opening 12 s of S3A0.MUS specifically for key/chord/intro analysis & handoff audition
        s3a0 = decode_mus(track.read(entries["S3A0.MUS"].lsn, entries["S3A0.MUS"].size_bytes))
        s3a_open = s3a0[: 12 * SR]
        write_wav_i16(OUT_DIR / "S3A0_opening_12s.wav", s3a_open, SR)
        open_key, open_corr, open_chroma = estimate_key_and_chroma(s3a0[: 6 * SR], SR)
        manifest["s3a0_opening"] = {
            "first_6s_key_est": open_key,
            "first_6s_key_corr": round(open_corr, 3),
            "first_6s_chroma": open_chroma,
            "s3a0_duration_s": round(len(s3a0) / SR, 2),
        }
        print(f"S3A0 opening 6s key est: {open_key} (r={open_corr:.3f}), chroma={open_chroma}")

    # Build 3 compact audition reels so we can listen to every single cue via read_file
    reels_spec = {
        "reel_1_S20_to_S28.wav": (list(range(0x20, 0x29)), 14.0),
        "reel_2_S29_to_S32.wav": (list(range(0x29, 0x33)), 15.0),
        "reel_3_S33_to_S3B.wav": (list(range(0x33, 0x3C)), 15.0),
    }
    gap = np.zeros((int(0.35 * SR), 2), dtype=np.float64)
    marker = make_tone_marker()

    for reel_name, (cue_list, max_sec) in reels_spec.items():
        chunks = []
        cursor = 0
        timeline = []
        for cue in cue_list:
            if cue not in sigs_by_cue:
                continue
            prefix = f"S{cue:02X}"
            ex = make_excerpt(sigs_by_cue[cue], max_sec)
            start_s = cursor / SR
            chunks.extend([marker, gap[: int(0.15 * SR)], ex, gap])
            cursor += len(marker) + int(0.15 * SR) + len(ex) + len(gap)
            timeline.append(
                {
                    "prefix": prefix,
                    "label": CUE_LABELS[cue],
                    "start_s": round(start_s, 2),
                    "audio_start_s": round(start_s + (len(marker) + int(0.15 * SR)) / SR, 2),
                    "audio_end_s": round(start_s + (len(marker) + int(0.15 * SR) + len(ex)) / SR, 2),
                }
            )
        reel_sig = np.concatenate(chunks, axis=0)
        write_wav_i16(OUT_DIR / reel_name, reel_sig, SR)
        manifest["reels"][reel_name] = {
            "duration_s": round(len(reel_sig) / SR, 2),
            "timeline": timeline,
        }
        print(f"Wrote {reel_name}: {len(reel_sig)/SR:.1f}s ({len(timeline)} cues)")

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print("Saved manifest.json")


if __name__ == "__main__":
    main()

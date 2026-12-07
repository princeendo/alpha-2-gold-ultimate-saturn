"""Compare the Saturn and Arcade Gen recordings of two gen_sheet.sh runs.

usage: gen_level.py SATURN-RUN-DIR ARCADE-RUN-DIR

Both runs follow the same frame schedule from a halted cold boot, and both
fighters stand idle, so the only planned difference is the Gen stream.
Recording time is taken as frame / 59.8828 (NTSC Saturn); the recording
length agrees with the last logged frame to about 0.2 s, and the offset is
the same in both runs. Each window is integrated BS.1770 loudness (EXP-0033
loudness.py) of the mix. The pause window must be at least 30 dB below the
round-one window in both runs (the music stops). No sample may be at the
16-bit limit. Prints one line per window and RESULT PASS or FAIL.
"""

import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0033"))
import loudness

FPS = 59.8828
# Frames from the gen_sheet.sh logs: cue 0x12 requested at 4496, Start at
# 5135 (pause), Start at 5502 (resume), timer 4 at 9402 and 99 again at
# 10002 (round two), last read at 13602. Windows keep about 0.5 s margins.
WINDOWS = {
    "round one, before pause": (4560, 5100),
    "paused": (5170, 5460),
    "round one, after resume": (5540, 9380),
    "round two": (10060, 13580),
}


def read(run: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(run / "run.wav")) as w:
        rate = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), "<i2")
    return data.reshape(-1, 2).astype(np.float64) / 32768.0, rate


def window(samples: np.ndarray, rate: int, frames: tuple[int, int]) -> np.ndarray:
    start, end = (round(f / FPS * rate) for f in frames)
    return samples[start:end]


def main() -> None:
    saturn, rate = read(Path(sys.argv[1]))
    arcade, rate2 = read(Path(sys.argv[2]))
    assert rate == rate2
    ok = True
    level, rms = {}, {}
    for name, frames in WINDOWS.items():
        s = window(saturn, rate, frames)
        a = window(arcade, rate, frames)
        ls, la = rms[name] = tuple(
            10 * np.log10(max(np.mean(x**2), 1e-12)) for x in (s, a)
        )
        if name != "paused":
            ls, la = loudness.integrated(s, rate), loudness.integrated(a, rate)
        level[name] = (ls, la)
        print(
            f"{name:26} saturn {ls:7.2f}  arcade {la:7.2f}"
            f"  arcade-saturn {la - ls:+6.2f}"
            f"  ({'RMS dBFS' if name == 'paused' else 'LKFS'}, {len(s) / rate:.1f} s)"
        )
    for run, i in (("saturn", 0), ("arcade", 1)):
        drop = rms["round one, before pause"][i] - rms["paused"][i]
        print(f"{run} pause drop {drop:.1f} dB (RMS)")
        ok &= drop >= 30
    for run, samples in (("saturn", saturn), ("arcade", arcade)):
        limit = int(np.count_nonzero(np.abs(samples) >= 32767 / 32768))
        print(
            f"{run} peak {loudness.peak_db(samples):.2f} dBFS, samples at limit {limit}"
        )
        ok &= limit == 0
    print("RESULT", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

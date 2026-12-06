"""Compare Gen music levels in matched Saturn and Arcade Mednafen captures.

usage: capture_level.py CATALOG SATURN-LOG SATURN-RUN ARCADE-LOG ARCADE-RUN
                        [--tolerance LU] [--guard SECONDS]

CATALOG is the ``iso9660.py --check`` output of the image that ran. Each
LOG/RUN pair is one gen_route.sh capture: run.wav and the SCSP key-on trace
in mednafen.log.

Loop. The Gen fight's intro onset is found as in EXP-0032 ``check_loop``.
The body onset and its first repeat are found jointly: the mean
correlation of 2 s body excerpts at 1, 5, 9 ... 45 s is maximised within
0.5 s of the predicted time. (A single excerpt at 1 s, as in EXP-0032,
matches a repeated phrase in the arcade body 47 ms late.) The loop passes
when the period is the body length within 0.03 s, the intro-to-body gap is
within 10 ms, and the repeat scores at least half the body onset's score.
The EXP-0032 excerpt rule (90 % of 2 s excerpts at 5 s steps, and the
seam excerpt, within 10 ms) is printed for information: the unchanged
stock arcade stream fails it, because repeated bars 0.18-0.21 s apart
outscore the right one under fight sound.

Music level. Key-on times come from the trace on the recording's clock
(EXP-0032 ``round_keyons`` offset). In both body passes, every stretch
from GUARD seconds after a sound-effect or voice key-on to the next one,
at least 0.4 s long, holds music only. Its K-weighted power is compared
with the decoded body's at the same body position (scaled by the measured
period). The in-game gain is the ratio of the summed powers, and the music
level is the stream's own loudness plus that gain. A power ratio does not
depend on how well the played copy correlates with the stream.

Mix. BS.1770 integrated loudness of one body loop of the recording, for
information only: the two rounds' sound effects are not identical.

The gate passes when the music difference (Arcade minus Saturn) is within
the tolerance, both loops pass, and no recorded sample is at the 16-bit
limit. Exit status 0 on pass, 1 on fail.
"""

import argparse
import itertools
import math
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

loud = import_module("research.experiments.EXP-0033.loudness")
stream = import_module("research.experiments.EXP-0004.compare_stream")
verify = import_module("research.experiments.EXP-0032.verify_capture")
RATE = verify.RATE  # analysis rate for onsets
WAV_RATE = 48_000
LIMIT = 32767
JOINT = tuple(range(1, 49, 4))  # body excerpt offsets (s) for the onset search
SHORTEST = 0.4  # shortest music-only stretch, s


def joint_onset(audio, body, lo: float, hi: float) -> tuple[float, float]:
    """Body start in [lo, hi] that best fits the excerpts at JOINT offsets."""
    a, b = round(lo * RATE), round(hi * RATE)
    count = round(verify.SPAN * RATE)
    curves = []
    for offset in JOINT:
        at = round(offset * RATE)
        curves.append(verify.curve(audio, body[at : at + count], a + at, b + at))
    total = np.mean(curves, axis=0)
    index = int(np.nanargmax(total))
    return (a + index) / RATE, float(total[index])


def loop(audio, pair, request: float) -> dict:
    intro, body = pair
    lengths = len(intro) / RATE, len(body) / RATE
    head = intro[: round(min(verify.SPAN, lengths[0]) * RATE)]
    onset, _ = verify.peak(audio, head, request - 0.5, request + 10)
    guess = onset + lengths[0]
    body0, score = joint_onset(audio, body, guess - 0.5, guess + 0.5)
    guess = body0 + lengths[1]
    body1, repeat = joint_onset(audio, body, guess - 0.5, guess + 0.5)
    good = total = 0
    for base in (body0, body1):
        for offset in np.arange(0, lengths[1] - verify.SPAN, 5.0):
            probe = body[round(offset * RATE) : round((offset + verify.SPAN) * RATE)]
            want = base + offset
            if np.ptp(probe) == 0 or (want + verify.SPAN + 0.5) * RATE > len(audio):
                continue
            at, _ = verify.peak(audio, probe, want - 0.5, want + 0.5)
            total += 1
            good += abs(at - want) <= 0.01
    seam = np.concatenate([body[-RATE:], body[:RATE]])
    at, _ = verify.peak(audio, seam, body1 - 1.5, body1 - 0.5)
    period = body1 - body0
    return {
        "onset": onset,
        "body0": body0,
        "score": score,
        "gap": body0 - onset - lengths[0],
        "period": period,
        "repeat": repeat,
        "length": lengths[1],
        "seam": at - (body1 - 1.0),
        "placed": (good, total),
        "excerpts": total > 0
        and good >= 0.9 * total
        and abs(at - (body1 - 1.0)) <= 0.01,
        "ok": abs(period - lengths[1]) <= 0.03
        and abs(body0 - onset - lengths[0]) <= 0.01
        and repeat >= 0.5 * score,
    }


def weighted_power(samples: np.ndarray, rate: int) -> np.ndarray:
    """Per-sample K-weighted power summed over channels, at 48 kHz."""
    audio = loud.to_rate(samples, rate)
    audio = signal.lfilter(*loud.SHELF, audio, axis=0)
    audio = signal.lfilter(*loud.HIGHPASS, audio, axis=0)
    return (audio**2).sum(axis=1)


def effect_times(catalog: Path, run: Path, audio: np.ndarray) -> tuple[list, str]:
    """Recording times of every non-stream key-on, and the clock report."""
    trace = (run / "mednafen.log").read_text(errors="replace")
    events = verify.keyon_events(trace)
    restart = verify.after_restart(events)
    banks = verify.match_keyons.disc_banks(catalog)
    names: dict[str, str] = {}
    offset, score, other = verify.counter_offset(
        audio.sum(axis=1), verify.offset_references(events[restart:], banks, names)
    )
    ok = score - other >= verify.OFFSET_MARGIN
    times = sorted(
        int(e["sample"]) / verify.KEYON_RATE + offset
        for e in events[restart:]
        if int(e["bytes"]) < 65534  # the two stream ring buffers are 65534+
    )
    report = (
        f"key-on clock +{offset:.4f}s (score {score:.3f}, elsewhere {other:.3f}) "
        f"{'PASS' if ok else 'FAIL'}"
    )
    return times, report


def music_gain(record, body, body0, period, times, guard) -> tuple[float, float, int]:
    """In-game gain (dB) from music-only stretches, its spread, and seconds."""
    scale = len(body) / WAV_RATE / period  # body seconds per recording second
    rec_sum = body_sum = seconds = 0.0
    parts = []
    edges = [*times, math.inf]
    for left, right in itertools.pairwise(edges):
        lo, hi = max(left + guard, body0), min(right, body0 + 2 * period)
        if hi - lo < SHORTEST:
            continue
        a, b = round(lo * WAV_RATE), round(hi * WAV_RATE)
        start = round(((lo - body0) % period) * scale * WAV_RATE)
        index = (start + np.arange(round((b - a) * scale))) % len(body)
        rec, ref = record[a:b].sum(), body[index].sum() / scale
        rec_sum, body_sum, seconds = rec_sum + rec, body_sum + ref, seconds + hi - lo
        parts.append(10 * math.log10(rec / ref))
    return 10 * math.log10(rec_sum / body_sum), float(np.std(parts)), seconds


def measure(catalog: Path, log: Path, run: Path, prefix: str, guard: float) -> dict:
    text = log.read_text()
    rate, raw = wavfile.read(run / "run.wav")
    if rate != WAV_RATE:
        raise ValueError("expected a 48 kHz recording")
    per_frame = len(raw) / rate / max(verify.frames_in(text))
    fight = verify.parse_fights(text)[0]
    names = [name.split(";")[0] for name in fight["names"][:2]]
    if [n[:3] for n in names] != [prefix, prefix]:
        raise ValueError(f"{log.name}: fight one streams {names}, expected {prefix}")
    decoded = [stream.read_music(catalog, n) for n in names]
    pair = tuple(stream.resample(x, 32000) for x in decoded)
    audio = stream.resample(raw.astype(float), rate)
    found = loop(audio, pair, fight["frame"] * per_frame)
    body0, period = found["body0"], found["period"]
    body = decoded[1] / 32768
    seconds = len(body) / 32000
    record = raw.astype(float) / 32768
    start = round(body0 * rate)
    window = record[start : start + round(seconds * rate)]
    if (body0 + 2 * period) * rate > len(record):
        raise ValueError(f"{log.name}: recording ends inside the second body pass")
    times, clock = effect_times(catalog, run, audio)
    stream_lkfs = loud.integrated(body, 32000)
    gain, spread, quiet = music_gain(
        weighted_power(record, rate),
        weighted_power(body, 32000),
        body0,
        period,
        times,
        guard,
    )
    return {
        "names": names,
        "loop": found,
        "clock": clock,
        "seconds": seconds,
        "mix": loud.integrated(window, rate),
        "stream": stream_lkfs,
        "gain": gain,
        "spread": spread,
        "quiet": quiet,
        "music": stream_lkfs + gain,
        "at_limit": int((np.abs(raw.astype(int)) >= LIMIT).sum()),
        "peak": loud.peak_db(record),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("catalog", type=Path)
    parser.add_argument("paths", type=Path, nargs=4)
    parser.add_argument("--tolerance", type=float, default=1.0)
    parser.add_argument("--guard", type=float, default=1.0)
    args = parser.parse_args()
    rows = {}
    for label, prefix, (log, run) in (
        ("saturn", "S12", args.paths[:2]),
        ("arcade", "S3D", args.paths[2:]),
    ):
        row = rows[label] = measure(args.catalog, log, run, prefix, args.guard)
        lp = row["loop"]
        print(
            f"{label}: {'/'.join(row['names'])} intro onset {lp['onset']:.4f}s, "
            f"body onset {lp['body0']:.4f}s (score {lp['score']:.3f}, gap "
            f"{lp['gap']:+.4f}s), period {lp['period']:.4f}s (file "
            f"{lp['length']:.4f}s, score {lp['repeat']:.3f}), seam "
            f"{lp['seam']:+.4f}s, excerpts in place {lp['placed'][0]}/"
            f"{lp['placed'][1]} (EXP-0032 rule "
            f"{'PASS' if lp['excerpts'] else 'FAIL'}, info): loop "
            f"{'PASS' if lp['ok'] else 'FAIL'}"
        )
        print(
            f"  {row['clock']}; music-only {row['quiet']:.1f}s (guard "
            f"{args.guard:.1f}s): in-game gain {row['gain']:+.2f} dB (spread "
            f"{row['spread']:.2f} dB); stream {row['stream']:.2f} -> music "
            f"{row['music']:.2f} LKFS; mix {row['mix']:.2f} LKFS over "
            f"{row['seconds']:.3f}s; recording peak {row['peak']:.2f} dBFS, "
            f"{row['at_limit']} samples at limit"
        )
    mix = rows["arcade"]["mix"] - rows["saturn"]["mix"]
    music = rows["arcade"]["music"] - rows["saturn"]["music"]
    print(f"arcade minus saturn: music {music:+.2f} LU (mix {mix:+.2f} LU, info)")
    checks = {
        "music within tolerance": abs(music) <= args.tolerance,
        "both loops": all(row["loop"]["ok"] for row in rows.values()),
        "no recorded sample at the 16-bit limit": all(
            row["at_limit"] == 0 for row in rows.values()
        ),
    }
    for name, ok in checks.items():
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    passed = all(checks.values())
    print("GATE", "PASS" if passed else "FAIL", f"(tolerance {args.tolerance:.1f} LU)")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

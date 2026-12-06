"""Verify one EXP-0032 capture offline against the image's decoded streams.

usage: verify_capture.py CATALOG LOG RUN-DIR

CATALOG is the ISO catalog of the image that ran (iso9660.py --check), LOG
the capture_route.sh output and RUN-DIR the run with run.wav and the SCSP
key-on trace in mednafen.log.

1. Fights. Each stage music request (``0601F8F2``, R5 = cue) is paired with
   the stage word and stream names read when its match went live. Each
   candidate is one ``SCC0.MUS``/``SCC1.MUS`` content pair on the image
   (pairs with identical bytes are one candidate, keyed "0B=14"). Its
   playback (intro, then body) gives six 2-second excerpts starting 0.5,
   2.5 ... 10.5 s in. For every onset from 0.5 s before the request to 6 s
   after it, the excerpts' stereo correlations at their own offsets are
   averaged; the candidate's score is the best average. A fight passes
   when the candidate holding the pair named in RAM ranks first, its onset
   is 0 to 1 s after the request, and it scores at least 0.08 above the
   next candidate. (Set after the exploratory runs: absolute scores were
   0.16 to 0.70 under fight sound, the quiet Arcade Gen stream lowest, and
   no other candidate scored above 0.12.)
2. Loop (when the log has a long round). From the intro onset, the body
   onset and its first repeat are found with a body excerpt. The repeat
   period must equal the body length within 0.03 s. Every 2-second body
   excerpt at 5-second steps, in both passes, must peak within 10 ms of
   its predicted time (search +-0.5 s) for at least 90% of excerpts, and
   the excerpt across the loop seam (last second, first second) must too.
3. Sound effects and voices. Key-ons started inside the long round are
   attributed to SET banks by exact sample bytes (EXP-0025
   match_keyons.py). The report lists each bank sample and its count.

Times: the recording and the agent frame counter both start at power-on,
and the emulator only runs while frames are stepped, so seconds = frame *
(recording length / last logged frame).

The key-on trace prints the SCSP sample counter, which Mednafen zeroes on
the SMPC clock change (SOUND_Reset in smpc.cpp), early in boot. Key-ons
after the last restart are placed on the recording by a measured offset:
up to 16 bank samples keyed after the restart are decoded at their traced
pitch, each is correlated with the recording, and the offset that best
lines them all up is taken. It must lead every offset more than 1 s away
by OFFSET_MARGIN, or the run fails. (Set after five acceptance runs gave
21.1275-21.1279 s with margins 0.148-0.368.)
"""

import ast
import collections
import json
import re
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import match_keyons  # noqa: E402

stream = import_module("research.experiments.EXP-0004.compare_stream")
RATE = stream.ANALYSIS_RATE
NAME = re.compile(r"S([0-9A-F]{2})0\.MUS;1")
EXCERPTS = (0.5, 2.5, 4.5, 6.5, 8.5, 10.5)
SPAN = 2.0
KEYON_RATE = 44100
OFFSET_REFERENCES = 16
OFFSET_SPAN = 0.25
OFFSET_MARGIN = 0.1


def frames_in(log_text: str) -> list[int]:
    return [int(m) for m in re.findall(r"'frame': (\d+)", log_text)]


def parse_fights(text: str) -> list[dict]:
    # Fight one: capture_route.sh reads the stage word and names, then prints
    # the request event. Later fights: observe.py "hit" then "music" lines.
    fights, pending = [], None
    first = {"names": []}
    for line in text.splitlines():
        words = line.split()
        if line.startswith("  event") and "0601F8F2" in line:
            fights.append({"frame": int(words[1]), "cue": int(words[6], 16), **first})
        elif line.startswith("hit") and words[2] == "0601F8F2":
            pending = {"frame": int(words[1]), "cue": int(words[6], 16)}
        elif line.startswith("  read 0604F3C4"):
            first["stage"] = int(words[2] + words[3], 16)
        elif line.startswith("  read 06062AD8") or line.startswith("  read 06062AEC"):
            first["names"].append(
                bytes.fromhex("".join(words[2:])).split(b"\0")[0].decode()
            )
        elif line.startswith("music ") and pending:
            fights.append(
                {
                    **pending,
                    "stage": int(words[4], 16),
                    "names": words[6:8],
                    "ids": words[1:3],
                }
            )
            pending = None
    return fights


def load_pairs(catalog: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Decoded pairs by key; byte-identical pairs share one key ("0B=14")."""
    data = json.loads(catalog.read_text())
    files = {item["path"]: item["sha256"] for item in data["files"]}
    groups: dict[tuple[str, str], list[str]] = {}
    for path in sorted(files):
        match = NAME.fullmatch(path)
        body = f"S{match[1]}1.MUS;1" if match else None
        if match and body in files:
            groups.setdefault((files[path], files[body]), []).append(match[1])
    pairs = {}
    for keys in groups.values():
        pairs["=".join(keys)] = tuple(
            stream.resample(stream.read_music(catalog, f"S{keys[0]}{part}.MUS"), 32000)
            for part in (0, 1)
        )
    return pairs


def playback(pair, seconds: float) -> np.ndarray:
    intro, body = pair
    count = round(seconds * RATE)
    tail = np.take(body, range(max(count - len(intro), 0)), axis=0, mode="wrap")
    return np.concatenate([intro, tail])[:count]


def curve(audio, reference, lo: int, hi: int) -> np.ndarray:
    """Stereo-mean correlation for reference starts lo..hi (analysis samples)."""
    if lo < 0 or hi + len(reference) > len(audio):
        return np.full(hi - lo + 1, np.nan)
    return np.mean(
        [
            stream.correlation(audio[lo : hi + len(reference), c], reference[:, c])
            for c in (0, 1)
        ],
        axis=0,
    )


def peak(audio, reference, first: float, last: float):
    lo = max(round(first * RATE), 0)
    hi = min(round(last * RATE), len(audio) - len(reference))
    if hi <= lo:
        return float("nan"), float("-inf")
    scores = curve(audio, reference, lo, hi)
    index = int(scores.argmax())
    return (lo + index) / RATE, float(scores[index])


def identify(audio, pairs, request: float):
    lo, hi = round((request - 0.5) * RATE), round((request + 6) * RATE)
    count = round(SPAN * RATE)
    results = []
    for key, pair in pairs.items():
        play = playback(pair, EXCERPTS[-1] + SPAN)
        curves = [
            curve(
                audio,
                play[round(o * RATE) : round(o * RATE) + count],
                lo + round(o * RATE),
                hi + round(o * RATE),
            )
            for o in EXCERPTS
        ]
        total = np.mean(curves, axis=0)
        index = int(np.nanargmax(total))
        parts = [float(c[index]) for c in curves]
        results.append((float(total[index]), key, (lo + index) / RATE, parts))
    results.sort(key=lambda r: r[0], reverse=True)
    return results


def check_loop(audio, pair, request: float, end: float) -> list[str]:
    intro, body = pair
    lengths = len(intro) / RATE, len(body) / RATE
    report, failures = [], []
    head = intro[: round(min(SPAN, lengths[0]) * RATE)]
    onset, score = peak(audio, head, request - 0.5, request + 10)
    report.append(
        f"intro onset {onset:.4f}s score {score:.3f} (request {request:.3f}s)"
    )
    probe = body[round(1.0 * RATE) : round((1.0 + SPAN) * RATE)]
    at, score = peak(audio, probe, onset + lengths[0] - 1, onset + lengths[0] + 4)
    body0 = at - 1.0
    report.append(
        f"body onset {body0:.4f}s score {score:.3f}, "
        f"intro-to-body gap {body0 - onset - lengths[0]:+.4f}s"
    )
    at, score = peak(audio, probe, body0 + lengths[1] + 0.5, body0 + lengths[1] + 1.5)
    body1 = at - 1.0
    period = body1 - body0
    report.append(
        f"first repeat {body1:.4f}s score {score:.3f}, period {period:.4f}s "
        f"(body file {lengths[1]:.4f}s)"
    )
    if abs(period - lengths[1]) > 0.03:
        failures.append("repeat period")
    seam = np.concatenate([body[-RATE:], body[:RATE]])
    at, score = peak(audio, seam, body1 - 1.5, body1 - 0.5)
    report.append(
        f"loop seam at {at - (body1 - 1.0):+.4f}s from prediction, score {score:.3f}"
    )
    if abs(at - (body1 - 1.0)) > 0.01:
        failures.append("loop seam")
    good = total = 0
    worst = 1.0
    for base in (body0, body1):
        for offset in np.arange(0, lengths[1] - SPAN, 5.0):
            want = base + offset
            if want + SPAN > end:
                break
            probe = body[round(offset * RATE) : round((offset + SPAN) * RATE)]
            if np.ptp(probe) == 0:
                continue
            at, score = peak(audio, probe, want - 0.5, want + 0.5)
            total += 1
            good += abs(at - want) <= 0.01
            worst = min(worst, score)
    report.append(
        f"body excerpts in place {good}/{total}, lowest peak score {worst:.3f}"
    )
    if total == 0 or good < 0.9 * total:
        failures.append("body excerpts")
    return [*report, f"loop {'FAIL ' + ', '.join(failures) if failures else 'PASS'}"]


def keyon_events(trace: str) -> list[dict[str, str]]:
    return [
        dict(f.split("=", 1) for f in line.split()[1:])
        for line in trace.splitlines()
        if line.startswith("GOLD_SCSP_KEYON ")
    ]


def after_restart(events: list[dict[str, str]]) -> int:
    """Index of the first key-on after the trace counter last went backwards."""
    samples = [int(e["sample"]) for e in events]
    return max(
        (i for i in range(1, len(samples)) if samples[i] < samples[i - 1]), default=0
    )


def keyon_pcm(event: dict[str, str], name: str, banks: dict[str, bytes]):
    """The traced sample's bytes from its bank, and its playback rate in Hz."""
    bank, offset = name.split(",")[0].split("+")
    regs = bytes.fromhex(event["regs"])
    eight_bit = bool(int.from_bytes(regs[0:2], "big") & 0x10)
    pitch = int.from_bytes(regs[16:18], "big")
    octave = (pitch >> 11) & 0xF
    octave -= 16 if octave >= 8 else 0
    hertz = KEYON_RATE * 2**octave * (1 + (pitch & 0x3FF) / 1024)
    start = int(offset, 16)
    data = banks[bank][start : start + int(event["bytes"])]
    pcm = np.frombuffer(data, dtype=np.int8 if eight_bit else ">i2").astype(float)
    return pcm, hertz


def counter_offset(mono: np.ndarray, references) -> tuple[float, float, float]:
    """Offset that places (counter seconds, reference) pairs on the recording.

    Each reference's correlation curve over counter + offset, pooled over
    +-2 analysis samples, is averaged; the peak is then refined on the
    unpooled average. Returns the best offset, its pooled score and the best
    pooled score more than 1 s away from it.
    """
    count = min(round((len(mono) / RATE - t - 1) * RATE) for t, _ in references)
    if count <= RATE:
        raise ValueError("recording too short for the key-on references")
    pooled, exact = np.zeros(count), np.zeros(count)
    for at, reference in references:
        lo = round(at * RATE)
        scores = stream.correlation(mono[lo : lo + count + len(reference)], reference)
        scores = scores[:count]
        exact += scores
        pooled += np.maximum.reduce([np.roll(scores, k) for k in range(-2, 3)])
    pooled /= len(references)
    index = int(pooled.argmax())
    away = np.abs(np.arange(count) - index) > RATE
    lo = max(index - 2, 0)
    best = lo + int(exact[lo : index + 3].argmax())
    return best / RATE, float(pooled[index]), float(pooled[away].max())


def offset_references(events, banks, names: dict[str, str]):
    """Up to OFFSET_REFERENCES decoded bank samples, evenly spread."""
    found = []
    for event in events:
        if not 4000 <= int(event["bytes"]) < 65534:
            continue
        name = names.setdefault(event["sha256"], match_keyons.source(event, banks))
        if name == "not in any SET":
            continue
        pcm, hertz = keyon_pcm(event, name, banks)
        reference = signal.resample_poly(pcm, RATE, round(hertz))
        if len(reference) >= OFFSET_SPAN * RATE:
            found.append(
                (
                    int(event["sample"]) / KEYON_RATE,
                    reference[: round(OFFSET_SPAN * RATE)],
                )
            )
    step = max(1, len(found) // OFFSET_REFERENCES)
    return found[::step][:OFFSET_REFERENCES]


def round_keyons(audio, trace: str, banks, first: float, end: float):
    """Bank key-ons inside first..end s of the recording, and a clock report.

    Returns (report lines, clock ok, [(seconds, counter, slot, source,
    bytes)], stream key-on count).
    """
    events = keyon_events(trace)
    restart = after_restart(events)
    names: dict[str, str] = {}
    offset, score, other = counter_offset(
        audio.sum(axis=1), offset_references(events[restart:], banks, names)
    )
    clock_ok = score - other >= OFFSET_MARGIN
    report = [
        f"key-on clock: counter restarted before key-on {restart + 1} of "
        f"{len(events)}; recording = counter + {offset:.4f}s (score {score:.3f}, "
        f"best elsewhere {other:.3f}) {'PASS' if clock_ok else 'FAIL'}"
    ]
    found, music = [], 0
    for event in events[restart:]:
        at = int(event["sample"]) / KEYON_RATE + offset
        if not first <= at <= end:
            continue
        name = names.setdefault(event["sha256"], match_keyons.source(event, banks))
        if name == "not in any SET" and int(event["bytes"]) >= 65534:
            music += 1
            continue
        found.append((at, int(event["sample"]), event["slot"], name, event["bytes"]))
    return report, clock_ok, found, music


def main() -> None:
    catalog, log, run = (Path(a) for a in sys.argv[1:4])
    text = log.read_text()
    rate, raw = wavfile.read(run / "run.wav")
    seconds = len(raw) / rate
    last = max(frames_in(text))
    per_frame = seconds / last
    print(f"recording {seconds:.3f}s, last frame {last}, {1 / per_frame:.4f} frames/s")
    audio = stream.resample(raw.astype(float), rate)
    pairs = load_pairs(catalog)
    print(f"candidate pairs: {' '.join(pairs)}")
    fights = parse_fights(text)
    ok = True
    for index, fight in enumerate(fights):
        request = fight["frame"] * per_frame
        named = fight["names"][0][1:3]
        results = identify(audio, pairs, request)
        best, second = results[0], results[1]
        passed = (
            named in best[1].split("=")
            and 0 <= best[2] - request <= 1
            and best[0] - second[0] >= 0.08
        )
        ok &= passed
        parts = " ".join(f"{x:.2f}" for x in best[3])
        print(
            f"fight {index + 1}: request frame {fight['frame']} cue {fight['cue']:02X} "
            f"stage {fight['stage']:02X} names {'/'.join(fight['names'])} -> best "
            f"S{best[1]} {best[0]:.3f} onset {best[2] - request:+.3f}s [{parts}], "
            f"next S{second[1]} {second[0]:.3f} {'PASS' if passed else 'FAIL'}"
        )
    long_start = re.search(r"^long-start (\{.*\})", text, re.M)
    long_end = re.search(r"^long-end (\{.*\})", text, re.M)
    if long_start and long_end:
        first = ast.literal_eval(long_start[1])["frame"]
        end = ast.literal_eval(long_end[1])["frame"]
        fight = max(
            (f for f in fights if f["frame"] <= first), key=lambda f: f["frame"]
        )
        key = next(k for k in pairs if fight["names"][0][1:3] in k.split("="))
        print(
            f"long round frames {first}-{end} ({(end - first) * per_frame:.1f}s), "
            f"stream {fight['names'][0]}/{fight['names'][1]}"
        )
        for line in check_loop(
            audio, pairs[key], fight["frame"] * per_frame, end * per_frame
        ):
            print(" ", line)
            ok &= not line.startswith("loop FAIL")
        banks = match_keyons.disc_banks(catalog)
        report, clock_ok, found, music = round_keyons(
            audio,
            (run / "mednafen.log").read_text(errors="replace"),
            banks,
            first * per_frame,
            end * per_frame,
        )
        for line in report:
            print(" ", line)
        ok &= clock_ok
        counts = collections.Counter(f"{name} {size}" for *_, name, size in found)
        print(
            f"  key-ons in the long round: {sum(counts.values())} bank samples "
            f"({len(counts)} distinct), {music} stream-buffer key-ons"
        )
        for name, count in sorted(counts.items()):
            print(f"    {count:4d} {name}")
    print("RESULT", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()

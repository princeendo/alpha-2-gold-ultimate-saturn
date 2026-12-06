"""Compare the bank key-ons of two EXP-0032 long rounds.

usage: compare_keyons.py CATALOG-A LOG-A RUN-A CATALOG-B LOG-B RUN-B

Each run's key-ons inside its long round are found as verify_capture.py
does (measured key-on clock). Prints both counts, whether the two
sequences of (bank sample, SCSP slot) are the same in the same order and,
if so, the range of start-time differences in trace samples (B - A).
"""

import ast
import re
import sys
from importlib import import_module
from pathlib import Path

from scipy.io import wavfile

verify = import_module("research.experiments.EXP-0032.verify_capture")


def round_keyons(catalog: Path, log: Path, run: Path):
    text = log.read_text()
    rate, raw = wavfile.read(run / "run.wav")
    per_frame = len(raw) / rate / max(verify.frames_in(text))
    audio = verify.stream.resample(raw.astype(float), rate)
    first, end = (
        ast.literal_eval(re.search(rf"^long-{edge} (\{{.*\}})", text, re.M)[1])["frame"]
        for edge in ("start", "end")
    )
    report, ok, found, _ = verify.round_keyons(
        audio,
        (run / "mednafen.log").read_text(errors="replace"),
        verify.match_keyons.disc_banks(catalog),
        first * per_frame,
        end * per_frame,
    )
    print(run.name, report[0])
    return ok, found


def main() -> None:
    args = [Path(a) for a in sys.argv[1:7]]
    ok_a, a = round_keyons(*args[:3])
    ok_b, b = round_keyons(*args[3:])
    same = [(x[2], x[3]) for x in a] == [(x[2], x[3]) for x in b]
    print(f"key-ons: {len(a)} vs {len(b)}, same order and slots: {same}")
    if same and a:
        deltas = [y[1] - x[1] for x, y in zip(a, b, strict=True)]
        print(f"start differences {min(deltas)} to {max(deltas)} trace samples")
    print("RESULT", "SAME" if same and ok_a and ok_b else "DIFFERENT")


if __name__ == "__main__":
    main()

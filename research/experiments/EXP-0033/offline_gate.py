"""Offline BGM-003 gate: Gen music level, clipping, loops and layout.

usage: offline_gate.py STOCK-CATALOG CONTROL-CATALOG CANDIDATE-CATALOG GAIN-DB
                       [--tolerance LU] [--limited]

Catalogs are ``iso9660.py --check`` outputs. The Saturn streams (``S120``,
``S121``) come from the stock disc. The arcade streams (``S3D0``, ``S3D1``)
come from the control image (no gain) and the candidate image (built with
``--gen-gain GAIN-DB``). For each stream it prints BS.1770 integrated
loudness, RMS, sample peak and true peak. The gate passes when:

1. the candidate's arcade body is within the tolerance of the Saturn body,
2. no candidate arcade sample reaches the 16-bit limit,
3. the candidate's arcade files have the control's sizes and LBAs, and
   each sample is the control's times the gain, to rounding, so the loop
   points and the intro-to-body handoff are unchanged,
4. Track 1 differs from the control only inside the two arcade extents.

With ``--limited`` (a ``--gen-limiter`` build), check 3 allows samples to
depart from the control times the gain only within the limiter's reach
(2 x EXP-0006 ``HOLD`` samples, wrapping in the body) of a frame whose
scaled peak exceeds the limiter ceiling, and only towards zero. It prints
each limited region with its length and deepest gain reduction.

It also prints the largest gain that does not clip and its loudness
residual. Exit status is 0 on pass and 1 on fail.
"""

import argparse
import json
import sys
from importlib import import_module
from pathlib import Path

import numpy as np

loud = import_module("research.experiments.EXP-0033.loudness")
stream = import_module("research.experiments.EXP-0004.compare_stream")
cue = import_module("research.experiments.EXP-0006.build_cue")
RATE = 32_000
RAW = 2352
LIMIT = 32767


def entry(catalog: Path, name: str) -> dict:
    files = json.loads(catalog.read_text())["files"]
    return next(item for item in files if item["path"] == f"{name};1")


def levels(samples: np.ndarray) -> dict:
    x = samples / 32768
    return {
        "seconds": len(x) / RATE,
        "lkfs": loud.integrated(x, RATE),
        "rms": loud.rms_db(x),
        "peak": loud.peak_db(x),
        "true_peak": loud.true_peak_db(x, RATE),
        "at_limit": int((np.abs(samples) >= LIMIT).sum()),
    }


def show(label: str, row: dict) -> None:
    print(
        f"{label:<16} {row['seconds']:7.3f} s  {row['lkfs']:7.2f} LKFS  "
        f"RMS {row['rms']:7.2f}  peak {row['peak']:6.2f}  "
        f"true peak {row['true_peak']:6.2f} dBFS  at limit {row['at_limit']}"
    )


def reach(scaled: np.ndarray, wrap: bool) -> np.ndarray:
    """Frames within the limiter's reach of a scaled peak above its ceiling."""
    over = np.flatnonzero(np.abs(scaled).max(axis=1) > cue.CEILING)
    near = np.zeros(len(scaled), dtype=bool)
    for index in over:
        span = np.arange(index - 2 * cue.HOLD, index + 2 * cue.HOLD + 1)
        span = span % len(scaled) if wrap else span[(span >= 0) & (span < len(scaled))]
        near[span] = True
    return near


def limited_regions(name: str, cand, scaled, bound: float, wrap: bool) -> bool:
    """Print the regions where cand departs from scaled; check they are allowed."""
    near = reach(scaled, wrap)
    off = (np.abs(cand - scaled) > bound).any(axis=1)
    ok = not (off & ~near).any()
    ok &= bool((np.abs(cand[off]) <= np.abs(scaled[off]) + bound).all())
    frames = np.flatnonzero(off)
    groups: list[list[int]] = []
    for frame in frames:
        if groups and frame - groups[-1][-1] <= 2 * cue.HOLD:
            groups[-1].append(int(frame))
        else:
            groups.append([int(frame)])
    for group in groups:
        lo, hi = group[0], group[-1] + 1
        before = 20 * np.log10(np.abs(scaled[lo:hi]).max() / 32768)
        after = 20 * np.log10(np.abs(cand[lo:hi]).max() / 32768)
        print(
            f"  {name} limited {lo / RATE:.4f}-{hi / RATE:.4f}s "
            f"({(hi - lo) / RATE * 1000:.1f} ms), peak {before:+.2f} -> "
            f"{after:+.2f} dBFS"
        )
    print(f"  {name}: {len(frames)} frames departed, all within reach: {ok}")
    return ok


def changed_sectors(control: Path, candidate: Path) -> list[int]:
    changed = []
    with control.open("rb") as a, candidate.open("rb") as b:
        lba = 0
        while True:
            left, right = a.read(RAW * 512), b.read(RAW * 512)
            if not left and not right:
                return changed
            if left != right:
                for i in range(0, max(len(left), len(right)), RAW):
                    if left[i : i + RAW] != right[i : i + RAW]:
                        changed.append(lba + i // RAW)
            lba += 512


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("stock", type=Path)
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("gain", type=float)
    parser.add_argument("--tolerance", type=float, default=1.0)
    parser.add_argument("--limited", action="store_true")
    args = parser.parse_args()
    scale = 10 ** (args.gain / 20)

    saturn = {n: stream.read_music(args.stock, n) for n in ("S120.MUS", "S121.MUS")}
    control = {n: stream.read_music(args.control, n) for n in ("S3D0.MUS", "S3D1.MUS")}
    candidate = {
        n: stream.read_music(args.candidate, n) for n in ("S3D0.MUS", "S3D1.MUS")
    }
    rows = {}
    for label, group in (
        ("stock", saturn),
        ("control", control),
        ("candidate", candidate),
    ):
        for name, samples in group.items():
            rows[label, name] = levels(samples)
            show(f"{label} {name[:4]}", rows[label, name])

    target = rows["stock", "S121.MUS"]["lkfs"]
    gaps = {}
    for label in ("control", "candidate"):
        for intro, body, ref_intro in (("S3D0.MUS", "S3D1.MUS", "S120.MUS"),):
            gaps[label] = rows[label, body]["lkfs"] - target
            intro_gap = rows[label, intro]["lkfs"] - rows["stock", ref_intro]["lkfs"]
            print(
                f"{label}: body {gaps[label]:+.2f} LU, intro {intro_gap:+.2f} LU "
                "against Saturn"
            )
    peak = max(np.abs(x).max() for x in control.values())
    clean = 20 * np.log10(LIMIT / peak)
    needed = -gaps["control"]
    print(
        f"needed gain {needed:+.2f} dB; largest clean gain {clean:+.2f} dB "
        f"leaves {clean - needed:+.2f} LU"
    )

    checks = {}
    checks["level within tolerance"] = abs(gaps["candidate"]) <= args.tolerance
    checks["no sample at the 16-bit limit"] = all(
        rows["candidate", n]["at_limit"] == 0 for n in candidate
    )
    same_layout = all(
        (entry(args.control, n)["lsn"], entry(args.control, n)["size_bytes"])
        == (entry(args.candidate, n)["lsn"], entry(args.candidate, n)["size_bytes"])
        for n in candidate
    )
    bound = 0.5 * (1 + scale)
    if args.limited:
        within = all(
            limited_regions(
                n[:4], candidate[n], control[n] * scale, bound, n == "S3D1.MUS"
            )
            for n in candidate
        )
        error = 0.0 if within else np.inf
    else:
        error = max(np.abs(candidate[n] - control[n] * scale).max() for n in candidate)
        print(f"sample error against control x gain: {error:.3f} (bound {bound:.3f})")
    for label, group in (("control", control), ("candidate", candidate)):
        intro, body = group["S3D0.MUS"], group["S3D1.MUS"]
        print(
            f"{label} steps: intro->body {body[0] - intro[-1]}, "
            f"body wrap {body[0] - body[-1]}"
        )
    checks["loops and handoff unchanged"] = same_layout and error <= bound
    track = {
        label: Path(json.loads(path.read_text())["track"])
        for label, path in (("control", args.control), ("candidate", args.candidate))
    }
    extents = set()
    for name in candidate:
        item = entry(args.candidate, name)
        extents.update(range(item["lsn"], item["lsn"] + item["size_bytes"] // 2048))
    changed = changed_sectors(track["control"], track["candidate"])
    print(
        f"Track 1 sectors changed: {len(changed)}, outside arcade extents: "
        f"{len(set(changed) - extents)}"
    )
    checks["only arcade extents changed"] = bool(changed) and set(changed) <= extents

    for name, ok in checks.items():
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    passed = all(checks.values())
    print("GATE", "PASS" if passed else "FAIL", f"(tolerance {args.tolerance:.1f} LU)")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

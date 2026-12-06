"""Offline BGM-003 gate: Gen music level, clipping, loops and layout.

usage: offline_gate.py STOCK-CATALOG CONTROL-CATALOG CANDIDATE-CATALOG GAIN-DB
                       [--tolerance LU]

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
    error = max(np.abs(candidate[n] - control[n] * scale).max() for n in candidate)
    bound = 0.5 * (1 + scale)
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

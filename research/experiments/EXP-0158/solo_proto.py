"""Build isolated Go Solo one-fight prototype disc (DRA-034, EXP-0158).

usage: python -m research.experiments.EXP-0158.solo_proto OUT-DIR

One human (``P1``) faces M. Bison (``P2``, CPU) and Chun-Li (``0x04``, ``THIRD``, CPU)
inside Dramatic Battle with ``course=False, choose=False, talk=False, gallery=False,
survival=False``. Does not modify ``dramatic.py`` or ``build_combined.py``.
"""

from __future__ import annotations

import argparse
import sys
from functools import partial
from importlib import import_module

mode = import_module("research.experiments.EXP-0093.dramatic")
combined = import_module("research.experiments.EXP-0027.build_combined")
solo = import_module("research.experiments.EXP-0158.solo")

SECOND_CPU = 0x04  # Chun-Li


def build_proto(
    files: dict[str, bytes],
    orig_build: object,
    second_cpu: int = SECOND_CPU,
    linn: bool = False,
    **_ignored: object,
) -> dict[str, bytes]:
    assert callable(orig_build)
    out: dict[str, bytes] = orig_build(
        files,
        partner=second_cpu,
        course=False,
        choose=False,
        talk=False,
        gallery=False,
        linn=linn,
        survival=False,
    )
    out[mode.PAYLOAD] = solo.payload(
        files[mode.PROGRAM],
        files["PLAYER.Z"],
        files["PLAYER.COL"],
        second_cpu=second_cpu,
        linn=linn,
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", help="Output directory (must not exist yet)")
    parser.add_argument(
        "--second-cpu",
        type=lambda s: int(s, 0),
        default=SECOND_CPU,
        help="Fighter ID for THIRD CPU (default 0x04 Chun-Li)",
    )
    args = parser.parse_args()
    mode.build = partial(build_proto, orig_build=mode.build, second_cpu=args.second_cpu)
    evidence = "local/evidence"
    sys.argv[1:] = [
        "local/disc_images/saturn_gold_us",
        args.out,
        f"{evidence}/EXP-0003/track1-files.json",
        f"{evidence}/EXP-0005/final-isolated/run.wav",
        f"{evidence}/EXP-0025/portrait-stock/cammy-portrait.bin",
        *("--cammy-demo", "final", "--colours", "on", "--dramatic", "on"),
    ]
    combined.main()


if __name__ == "__main__":
    main()

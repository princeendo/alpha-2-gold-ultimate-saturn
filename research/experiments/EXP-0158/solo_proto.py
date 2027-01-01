"""Build isolated Go Solo one-fight prototype disc (DRA-034, EXP-0158).

usage: python -m research.experiments.EXP-0158.solo_proto OUT-DIR

One human (``P1``) faces M. Bison (``P2``, CPU) and Chun-Li (``0x04``, ``THIRD``, CPU)
inside Dramatic Battle with ``course=False, choose=False, talk=False, gallery=False,
survival=False``. Does not modify ``dramatic.py`` or ``build_combined.py``.
"""

from __future__ import annotations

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
    linn: bool = False,
    **_ignored: object,
) -> dict[str, bytes]:
    assert callable(orig_build)
    out: dict[str, bytes] = orig_build(
        files,
        partner=SECOND_CPU,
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
        second_cpu=SECOND_CPU,
    )
    return out


def main() -> None:
    out = sys.argv[1]
    mode.build = partial(build_proto, orig_build=mode.build)
    evidence = "local/evidence"
    sys.argv[1:] = [
        "local/disc_images/saturn_gold_us",
        out,
        f"{evidence}/EXP-0003/track1-files.json",
        f"{evidence}/EXP-0005/final-isolated/run.wav",
        f"{evidence}/EXP-0025/portrait-stock/cammy-portrait.bin",
        *("--cammy-demo", "final", "--colours", "on", "--dramatic", "on"),
    ]
    combined.main()


if __name__ == "__main__":
    main()

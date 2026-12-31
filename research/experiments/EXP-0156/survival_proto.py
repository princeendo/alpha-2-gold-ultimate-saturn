"""Build isolated Dramatic Survival two-fight prototype disc (DRA-033, EXP-0156).

usage: python -m research.experiments.EXP-0156.survival_proto OUT-DIR

Fixed partner Chun-Li (``0x04``), ``survival=True``, ``course=False``, ``choose=False``,
``talk=False``. Patches Mode Select Survival init ``0x060276EA`` (``e301`` -> ``e302``)
so selecting Survival sets ``G+0x33 = 2`` directly for Step 2 verification.
"""

from __future__ import annotations

import sys
from functools import partial
from importlib import import_module

mode = import_module("research.experiments.EXP-0093.dramatic")
combined = import_module("research.experiments.EXP-0027.build_combined")

PARTNER = 0x04  # Chun-Li
SURV_INIT_SITE = 0x060276EA
SURV_INIT_OLD = bytes.fromhex("E301")  # mov #1,r3
SURV_INIT_NEW = bytes.fromhex("E302")  # mov #2,r3


def build_proto(
    files: dict[str, bytes],
    orig_build: object,
    linn: bool = False,
) -> dict[str, bytes]:
    assert callable(orig_build)
    out: dict[str, bytes] = orig_build(
        files,
        partner=PARTNER,
        course=False,
        choose=False,
        talk=False,
        linn=linn,
        survival=True,
    )
    prog = bytearray(out[mode.PROGRAM])
    off = SURV_INIT_SITE - mode.PROGRAM_BASE
    if prog[off : off + 2] != SURV_INIT_OLD:
        raise ValueError(f"unexpected bytes at {SURV_INIT_SITE:#010x}")
    prog[off : off + 2] = SURV_INIT_NEW
    out[mode.PROGRAM] = bytes(prog)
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

"""Run EXP-0014 check_mix.py with the Soul Spark effect-send byte masked.

usage: rose_mix.py SIDE CATALOG TRACE WAV --music NAME

check_mix.py compares the whole send/pan register word of the Soul Spark
call and projectile with F500 (P1) or E700 (P2). EXP-0008 and EXP-0014
claim direct-send level 7 and pan 15 or 07, the high byte. The low byte
holds the effect-send level and pan, which the driver leaves as the voice
slot last had them: in EXP-0027 the second projectile took slot 16 after a
DF effect-send sound on both the combined and the EXP-0014 control image.
This writes a copy of the trace with that low byte zeroed for the two
Soul Spark samples only, then runs check_mix.py unchanged on the copy.
"""

import sys
import tempfile
from importlib import import_module
from pathlib import Path

mix = import_module("research.experiments.EXP-0014.check_mix")


def masked(line: str) -> str:
    if not line.startswith("GOLD_SCSP_KEYON ") or (
        f"sha256={mix.VOICE}" not in line and f"sha256={mix.PROJECTILE}" not in line
    ):
        return line
    head, regs = line.split(" regs=", 1)
    before = regs[46:48]
    if before != "00":
        print(f"masked effect send {before} in key-on {head.split()[1]}")
    return f"{head} regs={regs[:46]}00{regs[48:]}"


def main() -> None:
    trace = Path(sys.argv[3])
    lines = trace.read_text(errors="replace").splitlines()
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "mednafen.log"
        copy.write_text("\n".join(masked(line) for line in lines) + "\n")
        sys.argv[3] = str(copy)
        mix.main()


if __name__ == "__main__":
    main()

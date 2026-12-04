"""Summarise Rose's Soul Spark key-ons in a GOLD_SCSP_KEYON trace.

usage: keyons.py MEDNAFEN-LOG

Prints each key-on of the four Soul Spark samples from EXP-0008: the
mirror call and projectile (``PL091.SET`` + 0x02DE and + 0x2682E, pitch
words 7156 and 7000) and the mixed call and projectile (``PL090.SET`` +
0x6A68 and + 0x02DE, pitch words 69D1 and 6800). The digests are those
in EXP-0014 check_mix.py and the EXP-0008 sample table.
"""

import sys
from pathlib import Path

MIRROR = {
    "8a9cb1887b90a670afb329784d33db02190cfbac91c77474cb95a17859ada246": "mirror call",
    "4d676b43e406a730c38dfa063e023b252d2892f6e9b55d7b5e5f01a5aa81186e": "mirror shot",
}
MIXED_PITCH = {"69d1": "mixed call", "6800": "mixed shot"}
MIXED_BYTES = {"mixed call": 7155, "mixed shot": 3287}


def main() -> None:
    for line in Path(sys.argv[1]).read_text().splitlines():
        if not line.startswith("GOLD_SCSP_KEYON "):
            continue
        event = dict(field.split("=", 1) for field in line.split()[1:])
        pitch, pan = event["regs"][32:36], event["regs"][44:48]
        name = MIRROR.get(event["sha256"])
        if name is None:
            name = MIXED_PITCH.get(pitch.lower())
            if name is None or int(event["bytes"]) != MIXED_BYTES[name]:
                continue
        seconds = int(event["sample"]) / 44100
        print(
            f"{seconds:8.3f}s {name:11} start={event['start']} "
            f"bytes={event['bytes']} pitch={pitch} pan={pan} {event['sha256'][:12]}"
        )


if __name__ == "__main__":
    main()

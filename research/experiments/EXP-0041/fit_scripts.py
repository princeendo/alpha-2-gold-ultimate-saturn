"""Check the supplied CAM-008/CAM-009 exchanges against the stock demo limits.

usage: fit_scripts.py [WIDTH]

Wraps each supplied message (docs/cammy_arcade_scripts.md, wording kept,
runs of spaces collapsed) greedily at WIDTH characters (default 32, the
EXP-0041 measurement) and reports the line and record counts against the
stock limits: three lines per record, and four record slots for a rival
or final scene.
"""

import sys
import textwrap

SCRIPTS = {
    "mid-boss Dhalsim (rival slots, 4)": [
        (
            "Cammy",
            "Target in range... Master of Yoga: Dhalsim... "
            "Standing by to measure his fighting data...  Commencing...",
        ),
        (
            "Dhalsim",
            "Is she an assassin of Shadaloo?  Her aura is disturbing... "
            "Her eyes...  They are not human.   They are just like... a machine.",
        ),
        (
            "Cammy",
            "Your words...  Useless! "
            "And now I will extract your fighting data from you!",
        ),
    ],
    "final M. Bison (final slots, 4)": [
        (
            "Bison",
            "Impressive!  Most impressive!! "
            "But it's just too annoying to see a mere copy of myself.",
        ),
        ("Cammy", "A copy?!  Am I...  A copy... of Master Bison...?!"),
        ("Bison", "That's right.  We have the same DNA.  You're only a copy of me."),
        ("Cammy", "!!"),
        ("Bison", "But, you are a worthless defect!  And now I will break you!"),
    ],
}


def main() -> None:
    width = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    for scene, messages in SCRIPTS.items():
        records = 0
        print(f"== {scene}")
        for speaker, text in messages:
            lines = textwrap.wrap(" ".join(text.split()), width)
            need = -(-len(lines) // 3)
            records += need
            print(f"  {speaker:7} {len(lines)} lines -> {need} record(s)")
            for line in lines:
                print(f"     |{line:<{width}}| {len(line)}")
        print(
            f"  records needed: {records}; slots: 4; "
            + ("fits" if records <= 4 else "DOES NOT FIT")
        )


if __name__ == "__main__":
    main()

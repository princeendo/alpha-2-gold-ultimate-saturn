"""Run EXP-0021 verify_audio.py with the event window found by content.

usage: verify_music.py CATALOG MODE LOOP-REPLAY ROUND-REPLAY

Every check of EXP-0021 verify_audio.py runs unchanged except where it
selects the nine non-music key-ons. verify_audio.py takes them from SCSP
sample times 52.5-71 s. That counter does not follow the replay's own
clock: on the EXP-0021 image, paced replays from two title checkpoints put
the same events 2.2 s and 13.7 s from the control times, the second with
the control checkpoint's main state (EXP-0027). This wrapper applies the
same filter (8-bit key-ons below sound-RAM 0x78000) to the whole trace and
accepts the first run of nine consecutive events whose fields hash to the
digest that all four EXP-0021 control runs printed. It reports where that run starts.
"""

import hashlib
import sys
from importlib import import_module
from pathlib import Path

audio = import_module("research.experiments.EXP-0021.verify_audio")
CONTROL = "e82e54477945727e71b12cebd7417cac631483be573a1f7838027ec8b30b03ea"


def events(log: Path) -> list[tuple[float, tuple[str, ...]]]:
    found = []
    for line in log.read_text().splitlines():
        if not line.startswith("GOLD_SCSP_KEYON "):
            continue
        fields = dict(item.split("=", 1) for item in line.split()[1:])
        if int(fields["start"], 16) < 0x78000:
            registers = fields["regs"]
            found.append(
                (
                    int(fields["sample"]) / 44100,
                    (
                        fields["sha256"],
                        fields["bytes"],
                        registers[32:36],
                        registers[44:48],
                    ),
                )
            )
    return found


def control_window(log: Path) -> list[tuple[str, ...]]:
    trace = events(log)
    for index in range(len(trace) - 8):
        window = [event for _, event in trace[index : index + 9]]
        if hashlib.sha256(repr(window).encode()).hexdigest() == CONTROL:
            print(f"control event run at SCSP {trace[index][0]:.3f} s")
            return window
    return []


if __name__ == "__main__":
    audio.non_music_events = control_window
    sys.argv[0] = audio.__file__
    audio.main()

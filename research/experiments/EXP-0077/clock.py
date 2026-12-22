"""Log which frames of an ending the game's main loop and scene code ran.

usage: clock.py FIGHTER-ID(decimal)

Runs one stock ending exactly as EXP-0074 trace.py does and prints, whenever
it changes, the frame and how far two counters are behind the frame number
(modulo 256): byte 0x0604F37C, which the main loop advances once per pass
(0x0600EC90), and byte 0x0604F37D, which the scene code's last call advances
(0x0601E09C). A frame on which a counter does not advance is a frame that
code did not complete. No sound is output.
"""

import ctypes as c
import sys
from pathlib import Path

fighter = int(sys.argv[1])
sys.argv = sys.argv[:1]  # capture.py then only loads the core and checkpoint
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0063"))
import capture as cap  # noqa: E402

COUNTERS = cap.ram + 0x100000 + 0x4F37C  # host-order words: bytes are swapped

assert cap.core.retro_unserialize(cap.data, len(cap.data))
c.c_ubyte.from_address(cap.base + 0x91).value = fighter
last = None
for t in range(16000):
    cap.core.retro_run()
    if c.string_at(cap.base, 10)[4] >= 4:
        break
    scene, loop = c.string_at(COUNTERS, 2)
    behind = ((t - loop) % 256, (t - scene) % 256)
    if behind != last:
        print(t, "clock", *behind)
        last = behind
print("end", t)

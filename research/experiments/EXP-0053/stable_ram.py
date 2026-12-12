"""Sample high work RAM after ENDING.Z through a stock ending and credits.

usage: stable_ram.py RUN-DIR CHECKPOINT FRAMES STEP

Loads CHECKPOINT, then every STEP frames reads work RAM-H 0x06080458..0x060FFFFF
and marks bytes that differ from the first sample. Prints the ten longest
spans that never changed, with their value, and the main state at the end.
A never-changed span is a candidate only: a sample can miss a write that is
later restored.
"""

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

START, END = 0x80458, 0x100000
run = Path(sys.argv[1]).resolve()
pad = fight.Pad(run)
agent = pad.agent
agent.run()
agent.loadstate(run / sys.argv[2])
agent.pause()
first = None
changed = bytearray(END - START)
for _ in range(int(sys.argv[3]) // int(sys.argv[4])):
    pad.advance(int(sys.argv[4]))
    ram = agent.read("workramh", START, END - START)
    if first is None:
        first = ram
        continue
    for i, (a, b) in enumerate(zip(first, ram, strict=False)):
        if a != b:
            changed[i] = 1
main = struct.unpack(">4H", agent.read("workramh", 0x4F364, 8))
spans, i = [], 0
while i < len(changed):
    if changed[i]:
        i += 1
        continue
    j = i
    while j < len(changed) and not changed[j]:
        j += 1
    spans.append((j - i, 0x06000000 + START + i, first[i:j]))
    i = j
for size, address, data in sorted(spans, reverse=True)[:10]:
    fill = f"uniform {data[0]:02X}" if data.count(data[0]) == len(data) else "mixed"
    print(f"{address:08X} {size:7d} bytes {fill}")
print("frame", agent.status()["frame"], "main", " ".join(f"{w:04X}" for w in main))

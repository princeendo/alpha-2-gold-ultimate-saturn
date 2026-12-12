"""Log the per-fighter ending-table readers from a stock clear checkpoint.

usage: trace_readers.py RUN-DIR CHECKPOINT FRAMES

Loads CHECKPOINT (.mc0) in a launch.sh run, logs every execution of the
reader PCs found by the static read (pack loader, routine dispatch, sound
reads, Bison's step dispatch), and every 30 frames prints the ending ID byte
0x0604F3F4 and the step words 0x0604F364..0x0604F36D.
"""

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

READERS = {
    "0600E46A": "pack loader 0x060461B4[ID]",
    "0600E474": "pack loader 0x06045CB0[ID]",
    "0600E482": "pack loader 0x0604622C[ID]",
    "0602F984": "sound 0x0604EC6C[ID] (a)",
    "0602FC70": "sound 0x0604EC6C[ID] (b)",
    "0602F9BC": "routine 0x0604EBF4[ID]",
    "060699D8": "Bison step 0x06079FA8[0x0604F36A]",
}

run = Path(sys.argv[1]).resolve()
pad = fight.Pad(run)
agent = pad.agent
agent.run()
agent.loadstate(run / sys.argv[2])
agent.pause()
agent.clear_events()
agent.command("bpmode log", "bp pc " + " ".join(f"{pc}-{pc}" for pc in READERS))
last = None
for _ in range(int(sys.argv[3]) // 30):
    pad.advance(30)
    for event in agent.events():
        tag = next((v for k, v in READERS.items() if k in event.upper()), "?")
        print(f"frame {agent.status()['frame']}  {tag}  |  {event}")
    ram = agent.read("workramh", 0x4F364, 0x94)
    now = (ram[0x90], struct.unpack_from(">5H", ram, 0))
    if now != last:
        print(
            f"frame {agent.status()['frame']}  id {now[0]:02X}  steps "
            + " ".join(f"{w:04X}" for w in now[1])
        )
        last = now
agent.command("bp pc")

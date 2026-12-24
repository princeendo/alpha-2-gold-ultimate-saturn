"""Draw P1's life bar with its trailing end above, below and further below life.

usage: bar.py RUN-DIR STATE.mc0

RUN-DIR is a running EXP-0093 start.sh; STATE is any fight in play on its image.
A count of 1 for ``handler`` means the game took its address-error exit and reset.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play as driver

HANDLER = "06036EC4"

play = driver.Play(Path(sys.argv[1]))
for life, trailing in ((0x87, 0x90), (0x87, 0x81), (0x87, 0x79)):
    play.load(Path(sys.argv[2]))
    play.agent.command("bpmode log", f"bp pc {HANDLER}")
    play.agent.clear_events()
    play.agent.bus_write(driver.P1 + 0x5C, bytes([0, life, 0, trailing]))
    play.pad.advance(20)
    hits = sum(" PC=" in event for event in play.agent.events())
    play.agent.command("bp pc")
    print(f"life {life:02X} trailing {trailing:02X} handler {hits} {play.state()}")

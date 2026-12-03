"""Advance Arcade by time-over wins in an isolated Mednafen trace."""

import argparse
import importlib
import struct
import sys
from pathlib import Path

RAM_START = 0x4F364
ACTIVE_ROUND = (1, 2, 2, 1)
ENDING_LOAD = "PC=0602F95A "


def advance(agent, output: Path) -> None:
    if not agent.halted():
        raise ValueError("pause at the first active Arcade round before advancing")

    initial_hits = len(agent.events())
    wins = 0
    for _ in range(240):
        if any(ENDING_LOAD in line for line in agent.events()[initial_hits:]):
            agent.screenshot(output / "ending-entry.png")
            return

        ram = agent.read("workramh", RAM_START, 1760)
        state = struct.unpack_from(">4H", ram)
        stage = struct.unpack_from(">H", ram, 0x4F3C4 - RAM_START)[0]
        timer = ram[0x4F3CD - RAM_START]
        round_index = ram[0x4F3C7 - RAM_START]
        player = ram[0x4F626 - RAM_START]
        opponent = ram[0x4FA26 - RAM_START]
        player_life = struct.unpack_from(">2H", ram, 0x4F5E0 - RAM_START)
        opponent_life = struct.unpack_from(">2H", ram, 0x4F9E0 - RAM_START)
        if (
            state == ACTIVE_ROUND
            and 25 <= timer <= 99
            and all(40 <= life <= 144 for life in player_life)
            and all(20 <= life <= 144 for life in opponent_life)
        ):
            wins += 1
            frame = agent.status()["frame"]
            print(
                f"{wins:02d} frame={frame} player={player:02x} "
                f"opponent={opponent:02x} stage={stage:02x} round={round_index} "
                f"timer={timer} life={player_life} opponent_life={opponent_life}",
                flush=True,
            )
            agent.screenshot(output / f"round-{wins:02d}-before.png")
            agent.write("workramh", 0x4F9E0, bytes.fromhex("0001 0001"))
            agent.write("workramh", 0x4F3CD, b"\x01")

        agent.frames(105)
        agent.wait_halted(timeout=9)

    raise RuntimeError("ending dispatch was not reached within 25,200 frames")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    client_dir = Path(__file__).resolve().parents[4] / (
        "night_warriors_deluxe/tools/mednafen"
    )
    sys.path.insert(0, str(client_dir))
    agent = importlib.import_module("agent").Agent(args.agent_dir.resolve())
    args.output.mkdir()
    advance(agent, args.output.resolve())


if __name__ == "__main__":
    main()

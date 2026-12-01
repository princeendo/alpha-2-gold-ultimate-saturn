"""Trace extra SET transfer records using the stock game's native CD loader."""

import argparse
from importlib import import_module
from pathlib import Path

SOURCES = {"long": "PL091.SET", "exact": "PL100.Z"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stock", "short", "long", "exact"))
    parser.add_argument("catalog", type=Path)
    parser.add_argument("agent_dir", type=Path)
    args = parser.parse_args()
    import_module("research.experiments.EXP-0011.overlay")
    agent = import_module("agent").Agent(args.agent_dir)
    commands = [
        "bpmode log",
        "bp pc 06018406-06018406 0601840A-0601840A 06016F22-06016F22",
    ]
    if args.mode != "stock":
        commands.append(
            "onhit 06018406 write workramh 48478 "
            "06048ce40000020025a0a14000000200a5a06800"
        )
    if args.mode in SOURCES:
        name_hex = (SOURCES[args.mode].encode("ascii") + b"\0").hex()
        commands.append(f"onhit 06018406 write workramh 47FE9 {name_hex}")
        commands.append("onhit 0601840A write workramh 47FE9 504c3039302e53455400")
        residency = import_module("research.experiments.EXP-0009.analyze_residency")
        stock = residency.disc_files(args.catalog, {"PL090.SET"})["PL090.SET"]
        scratch = stock[0x19000:0x19200].hex()
        commands.append(f"onhit 0601840A write workramh 48CE4 {scratch}")
        for offset in range(0, 0x18E2A, 1024):
            chunk = stock[offset : min(offset + 1024, 0x18E2A)].hex()
            commands.append(
                f"onhit 0601840A write scspram {0x46000 + offset:X} {chunk}"
            )
    agent.command(*commands)
    print(f"Configured {len(commands)} debugger commands for {args.mode}")


if __name__ == "__main__":
    main()

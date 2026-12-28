"""Name the sounds of Linn's moves (LIN-001, EXP-0127).

Reads ``commands.tsv`` (commands.lua: the samples each command starts) and the
``log.tsv`` files of play as Linn (capture.lua), and lists each command that comes
with one of her poses, with its last sample start before the volume is set (the
driver writes the start twice; the first still has the bank of the voice before).

usage: linn_sounds.py SAMPLES_TSV COMMANDS_TSV OUT_TSV LOG_TSV...
"""

import csv
import sys
from collections import Counter, defaultdict

HERS = range(0x16D000, 0x171800)  # her animation scripts


def starts(rows: list[list[str]]) -> dict[str, tuple[str, str, str]]:
    """Start address, pitch and volume of each command's first voice to sound."""
    out: dict[str, tuple[str, str, str]] = {}
    at: dict[tuple[str, str], str] = {}
    for row in rows:
        command = row[0]
        if row[2] != "volume":
            at[command, row[3]] = row[2]
        elif command not in out and row[5] != "0000" and (command, row[3]) in at:
            out[command] = (at[command, row[3]], row[5], row[4])
    return out


def main() -> None:
    samples, commands, target, *logs = sys.argv[1:]
    with open(samples) as f:
        index = {r["start"]: r for r in csv.DictReader(f, delimiter="\t")}
    with open(commands) as f:
        sound = starts(list(csv.reader(f, delimiter="\t")))
    seen: Counter[str] = Counter()
    count: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for log in logs:
        pose, since = "0", 0
        with open(log) as f:
            for time, kind, value, *_ in csv.reader(f, delimiter="\t"):
                if kind == "pose":
                    pose, since = value, int(time)
                    seen[pose] += 1
                elif (
                    kind == "command"
                    and int(time) - since <= 1
                    and int(pose, 16) in HERS
                ):
                    count[value][pose] += 1
    with open(target, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["command", "sample", "seconds", "pitch", "volume", "poses"])
        for command in sorted(count):
            poses = [
                f"{p}:{n}/{seen[p]}"
                for p, n in sorted(count[command].items())
                if n > 1 and n >= 0.3 * seen[p]
            ]
            if poses and command in sound:
                at, pitch, volume = sound[command]
                s = index[at]
                w.writerow(
                    [command, s["sample"], s["seconds"], pitch, volume, " ".join(poses)]
                )


if __name__ == "__main__":
    main()

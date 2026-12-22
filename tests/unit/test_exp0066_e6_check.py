"""e6_check.awk accepts a won replay whose perfect rounds all logged the counter."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "research/experiments/EXP-0066/e6_check.awk"
ROUND = "round 00 win {'main': (1, 2, 2, 1), 'life': (144, 144)}"
COUNTER = "data hit n=1 frame=438 mode=log PC=0607B818 RPC=0607B81C"
LIFE = "data hit n=2 frame=818 mode=log PC=0607625E RPC=06076262"
PERFECT = "state 3 {'main': (1, 2, 2, 3), 'timer': 0, 'life': (144, 1)}"
DAMAGED = "state 3 {'main': (1, 2, 2, 3), 'timer': 0, 'life': (132, 1)}"
AFTER = "state 8 {'main': (1, 2, 3, 1), 'life': (144, 1)}"  # shown after a loss too
MAP = "state 12 {'main': (1, 2, 4, 1), 'life': (144, 1)}"
GOOD = [ROUND, COUNTER, PERFECT]


@pytest.mark.parametrize(
    ("lines", "code"),
    [
        ([*GOOD, LIFE, *GOOD, AFTER, MAP], 0),
        ([ROUND, LIFE, DAMAGED, ROUND, DAMAGED, AFTER, MAP], 0),
        ([*GOOD, LIFE, ROUND, PERFECT, AFTER, MAP], 1),  # round 2 not logged
        ([ROUND, PERFECT, *GOOD, AFTER, MAP], 1),  # round 1 not logged
        ([ROUND, LIFE, PERFECT, AFTER, MAP], 1),  # only a write to the life word
        ([*GOOD, *GOOD, AFTER], 1),  # lost, or cut short
        ([], 1),
    ],
)
def test_e6_check(lines: list[str], code: int) -> None:
    log = "".join(line + "\n" for line in lines)
    run = subprocess.run(["awk", "-f", CHECK], input=log, text=True, check=False)
    assert run.returncode == code

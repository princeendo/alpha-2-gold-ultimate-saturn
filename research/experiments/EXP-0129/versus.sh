#!/usr/bin/env bash
# From menu.mc0, start VERSUS with Chun-Li on both sides and save the fight.
# usage: versus.sh RUN NAME [MARK1 [MARK2]]   a mark is slot +0x11F in hexadecimal
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
down=()
for _ in 1 2 3 4; do down+=("press down+2down" "idle 12"); done
./invenv.sh python research/experiments/EXP-0093/play.py "$1" "load menu" "row 2" "idle 400" \
    "${down[@]}" "press a+2a" "idle 60" "press a+2a" "idle 40" "press a" "idle 40" \
    "poke p1+11F ${3:-02}" "poke p2+11F ${4:-02}" "press start" "idle 120" state "snap $2-before" \
    "press a+2a" "poke p1+11F ${3:-02}" "poke p2+11F ${4:-02}" "wait 2400" "idle 30" state \
    "save $2" "snap $2"

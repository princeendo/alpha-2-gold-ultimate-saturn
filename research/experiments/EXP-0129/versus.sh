#!/usr/bin/env bash
# From menu.mc0, start VERSUS with Chun-Li on both sides and save the fight.
# usage: [ID1=NN] [COLOUR2=N] versus.sh RUN NAME [MARK1 [MARK2]]
# A mark is slot +0x11F in hexadecimal. ID1 makes P1 another fighter, and COLOUR2 is the
# number of P2's costume, both in hexadecimal.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
down=()
for _ in 1 2 3 4; do down+=("press down+2down" "idle 12"); done
slots=("poke p1+11F ${3:-02}" "poke p2+11F ${4:-02}")
if [[ -n ${ID1:-} ]]; then slots+=("poke p1+A2 $ID1"); fi
if [[ -n ${COLOUR2:-} ]]; then slots+=("poke p2+CC 0$COLOUR2"); fi
./invenv.sh python research/experiments/EXP-0093/play.py "$1" "load menu" "row 2" "idle 400" \
    "${down[@]}" "press a+2a" "idle 60" "press a+2a" "idle 40" "press a" "idle 40" \
    "${slots[@]}" "press start" "idle 120" state "snap $2-before" \
    "press a+2a" "${slots[@]}" "wait 2400" "idle 30" state \
    "save $2" "snap $2"

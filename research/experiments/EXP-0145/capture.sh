#!/usr/bin/env bash
# Record a Versus fight with GEN MUSIC on ARCADE, muted, with a 4 MiB cartridge.
# usage: capture.sh BUILD NAME ID STAGE [FRAMES]   e.g. capture.sh after gen 11 12
# Ryu against ID on STAGE, both in hexadecimal, on build/EXP-0145/BUILD.
# -> local/evidence/EXP-0145/BUILD-NAME (must not exist) and BUILD-NAME.wav
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
export QA=EXP-0145 GOLD_IMAGE=build/EXP-0145/$1
run=$PWD/local/evidence/$QA/$1-$2
export GOLD_SOUNDRECORD=$run.wav
bash research/experiments/EXP-0093/start.sh "$1-$2"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"' EXIT
./invenv.sh python research/experiments/EXP-0093/play.py "$run" menu "poke 0600BE30 01" "row 2"
confirm=()
for key in a 2a a 2a a 2a a; do confirm+=("hold $key 6" "idle 60"); done
./invenv.sh python research/experiments/EXP-0028/pads.py "$run" fight 'idle 240' \
    'pick 1 00' "pick 2 $3" snap "${confirm[@]}" 'until 1.1.3.0 600' "stage $4" snap \
    'hold a 6' 'until 1.2.2.1 3000' 'read 0600BE30 1' 'read 0604F3C4 2' \
    'read 06062AD8 29' "idle ${5:-2700}" 'read 06062AD8 29' snap

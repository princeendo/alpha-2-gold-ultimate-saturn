#!/usr/bin/env bash
# Cold boot to a live Versus round, Cammy (P1) against Ryu (P2), saved as live.mc0.
# usage: versus.sh LOOK CART -> local/evidence/EXP-0096/air-LOOK (must not exist);
# LOOK is cammy or classic. Leaves Mednafen halted for airguard.py. Stop it with:
# kill $(cat RUN/mednafen.pid RUN/fifo-holder.pid)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
run=$PWD/local/evidence/EXP-0096/air-$1
[[ ! -e $run ]]
mkdir -p "$run/agent"
printf 'pause\n' > "$run/agent/cmd"
GOLD_CART=$2 bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/EXP-0095/release/Street Fighter Collection (USA) (Disc 2).cue"
tap() { steps+=("hold $1 6" "idle ${2:-15}"); }
steps=('idle 600' 'idle 600' 'idle 600' 'until 2.1.0.0 1200')
tap start 120
steps+=('hold start 6' 'until 0.1.0.0 600')
tap down
tap a 240
steps+=('pick 1 1E' 'pick 2 00')
[[ $1 == cammy ]] || tap start 45
for key in a:20 2a:120 a:20 2a:20 a:20 2a:20 a:60; do tap "${key%:*}" "${key#*:}"; done
steps+=('until 1.1.3.0 600' 'stage 01' 'hold a 6' 'until 1.2.2.1 3000' 'idle 60'
    'read 0604F6A3 1' 'read 0604F656 1' snap 'save live')
./invenv.sh python -B research/experiments/EXP-0028/pads.py "$run" versus "${steps[@]}" \
    > "$run/versus.log" 2>&1
tail -7 "$run/versus.log"

#!/usr/bin/env bash
# P2 joins at the Arcade roster as Classic (key P2KEY), beats P1's Regular
# (P1KEY) and goes on as the human: roster, confirm, WINNER, map, VS and fight.
# usage: p2_arcade.sh BUILD P1KEY P2KEY -> local/evidence/EXP-0086/p2-BUILD-P1KEY-P2KEY
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
name=p2-$1-$2-$3
run=$PWD/local/evidence/EXP-0086/$name
steps=('roster 9000' 'until 1.1.2.0 1500' 'idle 360' 'hold 2start 6' 'idle 60')
for move in right right down down down 2left 2left 2down 2down 2down; do
    steps+=("hold $move 6" 'idle 14')
done
for key in start start 2start 2start 2start; do steps+=("hold $key 6" 'idle 40'); done
steps+=(snap "hold $2 6" 'idle 60' snap "hold 2$3 6" 'idle 60' snap
    'hold x+2x 6' 'idle 70' 'hold x+2x 6' 'idle 70' snap 'until 1.2.2.1 6000' 'idle 60'
    'read 0604F6A2 2' 'read 0604FAA2 2' 'save fight' snap)
bash research/experiments/EXP-0086/pads_run.sh "EXP-0086/$1" "$name" none "${steps[@]}"
sleep 1
mkdir "$run/after"
cp "$run/fight.mc0" "$run/after/"
trap 'kill "$(cat "$run/after/mednafen.pid")" "$(cat "$run/after/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=none bash research/experiments/EXP-0025/launch.sh "$run/after" \
    "$PWD/build/EXP-0086/$1/Street Fighter Collection (USA) (Disc 2).cue" > "$run/launch.log" 2>&1
sleep 5
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run/after" won 5400 \
    'load fight' lose > "$run/after/run.log" 2>&1

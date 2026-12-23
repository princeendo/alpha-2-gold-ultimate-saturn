#!/usr/bin/env bash
# Cammy into her first Arcade fight. usage: arcade_colours.sh BUILD LOOK KEY [CART]
# LOOK is regular or classic, KEY the confirm button. Shots: roster, confirm,
# map, exchange, VS, fight. -> local/evidence/EXP-0086/arcade-BUILD-LOOK-KEY-CART
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
build=$1 look=$2 key=$3 cart=${4:-none}
steps=('roster 9000' 'until 1.1.2.0 1500' 'idle 360')
for move in right right down down down; do steps+=("hold $move 6" 'idle 14'); done
for _ in 1 2; do steps+=('hold start 6' 'idle 40'); done
[[ $look == regular ]] || steps+=('hold start 6' 'idle 40')
steps+=(snap "hold $key 6" 'idle 70' snap 'hold x 6' 'idle 70' 'hold x 6' 'idle 60' snap)
for _ in 1 2 3 4 5 6 7 8 9 10; do steps+=('idle 60' snap); done
steps+=('until 1.2.2.1 6000' 'idle 60' 'save fight' 'read 0604F6A2 2' 'read 0604F650 1'
    'read 06054A1C 12' 'read 0605463C 10' snap)
bash research/experiments/EXP-0086/pads_run.sh "EXP-0086/$build" "arcade-$build-$look-$key-$cart" "$cart" "${steps[@]}"

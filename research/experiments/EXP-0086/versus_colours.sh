#!/usr/bin/env bash
# Two Cammys in Versus, one fight per button pair, with a shot and the colours
# in use. usage: versus_colours.sh BUILD LOOK [PAIR...]; LOOK is regular,
# classic, or second (only P2 classic); a PAIR is P1's and P2's confirm button (xa yb zc xx by default).
# -> local/evidence/EXP-0086/versus-BUILD-LOOK-PAIRS, which must not exist.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
build=$1 look=$2
shift 2
[[ $# -gt 0 ]] || set -- xa yb zc xx
name=$(IFS=-; echo "$*")
tap() { steps+=("hold $1 6" "idle ${2:-15}"); }
steps=('idle 600' 'idle 600' 'idle 600' 'until 2.1.0.0 1200')
tap start 120
steps+=('hold start 6' 'until 0.1.0.0 600')
tap down
tap a 240
steps+=('pick 1 1E' 'pick 2 1E')
if [[ $look == classic ]]; then tap start 45; fi
if [[ $look != regular ]]; then tap 2start 45; fi
steps+=('save list')
for pair in "$@"; do
    steps+=('load list')
    for key in "${pair:0:1}:20" "2${pair:1:1}:120" a:20 2a:20 a:20 2a:20 a:60; do
        tap "${key%:*}" "${key#*:}"
    done
    steps+=('until 1.1.3.0 600' 'stage 01' 'hold a 6' 'until 1.2.2.1 3000' 'idle 60')
    # choice, mark; variant; colours 8-D of each side's bank; both beret banks
    steps+=("save fight-$pair" 'read 0604F6A2 2' 'read 0604F650 1' 'read 06054A1C 12'
        'read 0604FAA2 2' 'read 0604FA50 1' 'read 0605497C 12' 'read 0605463C 10' 'read 060547FC 10' snap)
done
bash research/experiments/EXP-0086/pads_run.sh "EXP-0086/$build" "versus-$build-$look-$name" none "${steps[@]}"

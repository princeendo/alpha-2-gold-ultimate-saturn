#!/usr/bin/env bash
# One later screen from an arcade_colours.sh fight. usage: screens.sh BUILD LOOK KEY LEG [CART]
# LEG: demo (WINNER, exchange with Dhalsim, VS), winner, continue, over or reselect.
# -> local/evidence/EXP-0086/LEG-BUILD-LOOK-KEY-CART, which must not exist.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
build=$1 key=$2-$3 leg=$4 cart=${5:-none}
ev=$PWD/local/evidence/EXP-0086
run=$ev/$leg-$build-$key-$cart
mkdir "$run"
cp "$ev/arcade-$build-$key-$cart/fight.mc0" "$run/"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=$cart bash research/experiments/EXP-0025/launch.sh "$run" \
    "$PWD/build/EXP-0086/$build/Street Fighter Collection (USA) (Disc 2).cue" > "$run/launch.log" 2>&1
sleep 5
py=(./invenv.sh python -B)
case $leg in
    demo) "${py[@]}" research/experiments/EXP-0067/portraits.py "$run" demo fight poke 4F668 05 ;;
    winner)
        "${py[@]}" research/experiments/EXP-0026/observe.py "$run" win 9000 'load fight' win 'until 1.2.3.5'
        "${py[@]}" research/experiments/EXP-0025/fight.py "$run" winner 'idle 120' snap
        ;;
    continue) "${py[@]}" research/experiments/EXP-0068/figures.py "$run" continue fight lose start 400 ;;
    over) "${py[@]}" research/experiments/EXP-0068/figures.py "$run" over fight lose ;;
    reselect) # lose, continue, choose the same look with C
        "${py[@]}" research/experiments/EXP-0026/observe.py "$run" lost 9000 'load fight' lose \
            'at 1.3.1.6=start' 'until 1.1.2.0'
        steps=('idle 30' 'hold start 6' 'idle 40' 'hold start 6' 'idle 40')
        [[ $2 == regular ]] || steps+=('hold start 6' 'idle 40')
        steps+=(snap 'hold c 6' 'idle 70' snap 'hold x 6' 'idle 70' 'hold x 6' 'idle 240' snap)
        "${py[@]}" research/experiments/EXP-0025/fight.py "$run" again "${steps[@]}"
        "${py[@]}" research/experiments/EXP-0026/observe.py "$run" round 6000 'until 1.2.2.1'
        "${py[@]}" research/experiments/EXP-0025/fight.py "$run" round 'idle 60' snap
        ;;
esac > "$run/run.log" 2>&1

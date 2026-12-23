#!/usr/bin/env bash
# Arcade from a cold boot to the title, winning every round: later maps, VS,
# WINNER, ending and name entry. usage: clear.sh BUILD LOOK KEY [CART]
# -> local/evidence/EXP-0086/clear-BUILD-LOOK-KEY-CART, which must not exist.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
key=$1-$2-$3-${4:-none}
run=$PWD/local/evidence/EXP-0086/clear-$key
bash research/experiments/EXP-0086/arcade_colours.sh "$@" > /dev/null
mkdir "$run"
cp "$PWD/local/evidence/EXP-0086/arcade-$key/fight.mc0" "$run/"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=${4:-none} bash research/experiments/EXP-0025/launch.sh "$run" \
    "$PWD/build/EXP-0086/$1/Street Fighter Collection (USA) (Disc 2).cue" > "$run/launch.log" 2>&1
sleep 5
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 70000 \
    'load fight' win 'until 2.1.0.0' > "$run/run.log" 2>&1
grep -q "'main': (1, 5," "$run/run.log"
[[ $(grep -c 'SH-2 exception' "$run/run.log") == 0 ]]
echo "cleared $key"

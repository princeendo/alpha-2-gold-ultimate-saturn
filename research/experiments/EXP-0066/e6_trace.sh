#!/usr/bin/env bash
# Replay a fight won on time and log the writes to P1's +0xE6 and life (EXP-0066).
# usage: e6_trace.sh RUN EXPERIMENT SRC CHECKPOINT
# RUN must not exist. Uses build/EXPERIMENT/image, which made SRC/CHECKPOINT.mc0.
# Exits 1 if the fight was not won (no main state 1.2.3), or if a round ended with
# P1's life full and no +0xE6 write (0x0607B818, a win on time) was logged.
set -euo pipefail
[[ $# == 4 ]] || { sed -n 3p "$0" >&2; exit 2; }
mkdir "$1"
run=$(cd -- "$1" && pwd) src=$(cd -- "$3" && pwd)
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
cp "$src/$4.mc0" "$run/"
GOLD_CART=none bash research/experiments/EXP-0025/launch.sh "$run" "$PWD/build/$2/image/Street Fighter Collection (USA) (Disc 2).cue"
sleep 5
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" e6 2400 "load $4" win 'watch 0604F66A' 'watch 0604F5E0-0604F5E1' > "$run/e6.log" 2>&1
grep -q "^state .*'main': (1, 2, 3," "$run/e6.log" || { echo "fight not won"; exit 1; }
if grep -q "'main': (1, 2, 2, 3).*'life': (144," "$run/e6.log"; then
    grep -q '^data .* PC=0607B818 ' "$run/e6.log" || { echo "no +0xE6 write logged"; exit 1; }
else
    echo "no perfect round: no +0xE6 write expected"
fi

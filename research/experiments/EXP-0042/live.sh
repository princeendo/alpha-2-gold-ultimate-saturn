#!/usr/bin/env bash
# usage: live.sh SRC-RUN NEW-RUN CART : trace from SRC's pre-final checkpoint, then follow to live
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
src=$1; run=$2; cart=$3
cue="$PWD/build/EXP-0042/image/Street Fighter Collection (USA) (Disc 2).cue"
mkdir -p "$run"; cp "$src/clear-vs03.mc0" "$run/"
exec > "$run/driver.log" 2>&1
GOLD_CART="$cart" bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
o="./invenv.sh python -B research/experiments/EXP-0026/observe.py"
t="./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py $run"
sleep 5
$t live clear-vs03 12000 win > "$run/live.log" 2>&1 || echo "live exit $?"
$o "$run" live-after 3000 'until 1.2.2.1' win > "$run/live-after.log" 2>&1 || echo "after exit $?"
$o "$run" live-fight 1500 win > "$run/live-fight.log" 2>&1 || echo "fight exit $?"
echo done

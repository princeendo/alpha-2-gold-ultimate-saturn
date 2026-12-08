#!/usr/bin/env bash
# usage: gate.sh RUN-DIR CART (cammy|rose) (trace|notrace) (cont|nocont)
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
run=$1; cart=$2; fighter=$3; dotrace=$4; docont=$5
cue="$PWD/build/EXP-0042/image/Street Fighter Collection (USA) (Disc 2).cue"
mkdir -p "$run"
exec > "$run/driver.log" 2>&1
set -x
GOLD_CART="$cart" bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
if [[ $fighter == rose ]]; then
  ./invenv.sh python -B research/experiments/EXP-0042/select_rose.py "$run" > "$run/select.log" 2>&1
else
  ./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select cammy > "$run/select.log" 2>&1
fi
o="./invenv.sh python -B research/experiments/EXP-0026/observe.py"
t="./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py $run"
$o "$run" clear 60000 'load fight1-active' win > "$run/observe.log" 2>&1 &
obs=$!
while kill -0 $obs 2>/dev/null && [[ ! -f "$run/clear-vs0a.mc0" ]]; do sleep 2; done
sleep 5
kill $obs 2>/dev/null || true
wait $obs || true
ls -tr "$run"/clear-vs*.mc0
pre=$(basename "$(ls -tr "$run"/clear-vs*.mc0 | tail -2 | head -1)" .mc0)
echo "prefinal $pre"
if [[ $dotrace == trace ]]; then
  $t final "$pre" 12000 win > "$run/final.log" 2>&1 || echo "trace exit $?"
fi
if [[ $docont == cont ]]; then
  $o "$run" cont0a 4000 'load clear-vs0a' lose 'at 1.3.1.6=start' 'until 1.1.2.0' > "$run/cont0a.log" 2>&1 || echo "cont exit $?"
  if [[ $fighter == cammy ]]; then
    ./invenv.sh python -B research/experiments/EXP-0025/fight.py "$run" roster 'idle 30' snap \
        'hold start 6' 'idle 36' 'hold start 6' 'idle 40' snap 'hold x 6' 'idle 70' snap \
        'hold x 6' 'idle 70' snap 'hold x 6' 'idle 40' snap > "$run/reselect-keys.log" 2>&1
  else
    ./invenv.sh python -B research/experiments/EXP-0025/fight.py "$run" roster 'idle 30' snap \
        'idle 7' 'idle 36' 'idle 7' 'idle 40' snap 'hold x 6' 'idle 70' snap \
        'hold x 6' 'idle 70' snap 'hold x 6' 'idle 40' snap > "$run/reselect-keys.log" 2>&1
  fi
  $o "$run" reselect 15 > "$run/reselect.log" 2>&1
  $t retry reselect-s001 12000 win > "$run/retry.log" 2>&1 || echo "retry exit $?"
fi
echo done

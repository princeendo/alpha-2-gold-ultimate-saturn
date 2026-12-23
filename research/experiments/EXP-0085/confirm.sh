#!/usr/bin/env bash
# Halted cold boot, then confirm_run.py. usage: confirm.sh IMAGE CART SCENARIO
# IMAGE is a folder of build/EXP-0085 (release or control). The run goes to
# local/evidence/EXP-0085/confirm-IMAGE-CART-SCENARIO, which must not exist.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
run=$PWD/local/evidence/EXP-0085/confirm-$1-$2-$3
[[ ! -e $run ]] || { echo "$run exists" >&2; exit 2; }
mkdir -p "$run/agent"
printf 'pause\n' > "$run/agent/cmd" # halt at the first agent poll (EXP-0032)
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=$2 bash research/experiments/EXP-0028/launch.sh "$run" \
    "$PWD/build/EXP-0085/$1/Street Fighter Collection (USA) (Disc 2).cue"
sleep 2
status=0
./invenv.sh --with pillow==13.0.0 python -B research/experiments/EXP-0085/confirm_run.py "$run" "$3" \
    > "$run/run.log" 2>&1 || status=$?
echo "confirm-$1-$2-$3 exit $status: $(tail -1 "$run/run.log")"
exit "$status"

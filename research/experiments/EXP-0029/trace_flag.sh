#!/usr/bin/env bash
# Log every CPU read and write of the unlock bytes 0x0600CC35..CC3F from
# power-on, then on the Arcade roster, the Versus list and the Training
# roster, with stock menu input only.
# usage: trace_flag.sh CUE EVIDENCE-DIR CART
#
# The breakpoints are set two seconds after launch, before the BIOS loads
# 0.BIN. Each leg starts from the Mode Select checkpoint saved by the first
# and prints the agent event log for that leg.
set -euo pipefail
if [[ $# != 3 ]]; then
    printf 'usage: %s CUE EVIDENCE-DIR CART\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
run="$evidence/trace-$cart"
GOLD_CART="$cart" bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
agent() { ./invenv.sh python -B ../night_warriors_deluxe/tools/mednafen/agent.py --dir "$run/agent" "$@"; }
pads() { ./invenv.sh python -B research/experiments/EXP-0028/pads.py "$run" "$@"; }
events() {  # Print and clear the event log for one leg.
    printf 'events %s\n' "$1"
    if [[ -f "$run/agent/events.log" ]]; then
        cut -c1-200 "$run/agent/events.log"
        rm "$run/agent/events.log"
    fi
}
tap() { printf '%s\n' "hold $1 6" "idle ${2:-15}"; }
agent 'bpmode log' 'bp read 0600CC35-0600CC3F' 'bp write 0600CC35-0600CC3F'
pads boot 'idle 600' 'idle 600' 'idle 600' 'until 2.1.0.0 1200' 'read 0600CC35 11' snap
events boot-to-title
pads mode 'hold start 6' 'idle 120' 'hold start 6' 'until 0.1.0.0 600' 'read 0600CC35 11' \
    snap 'save modeselect'
events title-to-modeselect
pads arcade 'hold a 6' 'roster 600' 'idle 360' snap 'cell 0A' 'idle 20' \
    'hold start 6' 'idle 40' 'hold start 6' 'idle 60' snap 'read 0604F626 1'
events arcade-roster
steps=()
while IFS= read -r line; do steps+=("$line"); done < <(
    printf '%s\n' 'load modeselect' 'idle 2'; tap down; tap a 240
    printf '%s\n' snap 'read 060635A5 1'
    for _ in $(seq 24); do tap down 12; done
    printf '%s\n' snap
)
pads versus "${steps[@]}"
events versus-list
steps=()
while IFS= read -r line; do steps+=("$line"); done < <(
    printf '%s\n' 'load modeselect' 'idle 2'; tap down; tap down
    printf '%s\n' 'hold a 6'
    printf '%s\n' 'until 1.1.2.0 2400' 'idle 60' snap 'cell 0A' 'idle 20' \
        'hold start 6' 'idle 40' 'hold start 6' 'idle 60' snap 'read 0604F626 1'
)
pads training "${steps[@]}"
events training-roster

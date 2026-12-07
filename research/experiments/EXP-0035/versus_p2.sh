#!/usr/bin/env bash
# QA-001 fighter-order check: Cammy as P2 in Versus, then a Cammy mirror,
# on the release candidate from a halted cold boot. Pad input only;
# nothing is written to RAM.
# usage: versus_p2.sh CUE RUN-DIR CART
#
# Match A: pad 1 keeps Ryu, pad 2 presses Up once from Ryu (Cammy expected,
# as HW-002 case G), both confirm, RYU on STAGE SELECT. Pad 2 attacks
# during round one; then both idle through the time-over into round two;
# Quit (Start, B, Down, Down, A) to Mode Select. Match B: Versus again,
# both cursors moved to Cammy by fighter byte (pick: the Versus list keeps
# each pad's last row), RYU stage, round live, P1 and P2 attack, Quit. Stage music requests (0x0601F8F2, R5 =
# cue) and file loads are logged.
set -euo pipefail
if [[ $# != 3 ]]; then
    sed -n '2,5p' "$0" >&2
    exit 2
fi
cue=$1
run=$2
cart=$3
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
mkdir -p "$run/agent"
printf 'pause\n' > "$run/agent/cmd"   # halt at the first agent poll (EXP-0032)
GOLD_CART="$cart" bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
pads() { ./invenv.sh python -B research/experiments/EXP-0028/pads.py "$run" "$@"; }
tap() { printf '%s\n' "hold $1 6" "idle ${2:-15}"; }
quit() {
    tap start 30; tap b 20; tap down 20; tap down 20
    printf '%s\n' 'hold a 6' 'until 12.2.0.0 3000' snap 'hold start 6' 'until 0.1.0.0 600' snap
}
live() {
    printf '%s\n' 'until 1.1.3.0 600' 'stage 01' snap 'hold a 6' 'until 1.2.2.1 3000' \
        'idle 60' 'read 0604F3C4 2' 'read 06062AD8 29' 'read 0600CC3A 1' events snap
}
confirm() { tap a 20; tap 2a 120; tap a 20; tap 2a 20; tap a 20; tap 2a 20; tap a 60; }
steps=()
while IFS= read -r line; do steps+=("$line"); done < <(
    printf '%s\n' 'pc 0601F8F2 060169FE 06016BF0' 'idle 600' 'idle 600' 'idle 600' \
        'until 2.1.0.0 1200' snap 'read 0600CC3A 1'
    tap start 120
    printf '%s\n' 'hold start 6' 'until 0.1.0.0 600'
    # Mode Select: Down once to VERSUS (as cammy_sheet.sh).
    tap down; tap a 240
    printf '%s\n' snap
    tap 2up 20; printf '%s\n' snap
    confirm
    live
    for _ in 1 2 3 4; do tap 2x 40; tap 2c 40; done
    printf '%s\n' 'idle 120' snap events
    for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13; do printf '%s\n' 'idle 600'; done
    printf '%s\n' 'read 06062AD8 29' 'read 0604F3C4 2' events snap
    quit
    printf '%s\n' events
    tap down; tap a 240
    printf '%s\n' snap
    printf '%s\n' 'pick 1 1E' 'pick 2 1E' snap
    confirm
    live
    for _ in 1 2 3 4; do tap x 40; tap 2x 40; done
    printf '%s\n' 'idle 600' snap events
    quit
    printf '%s\n' events 'read 0600CC3A 1'
)
pads p2 "${steps[@]}"
grep -i 'cart' "$run/mednafen.log" | head -3

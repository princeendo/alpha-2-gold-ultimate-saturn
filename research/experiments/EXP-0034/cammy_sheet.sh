#!/usr/bin/env bash
# HW-002 sheet cases C2 and C3 menu steps as the tester does them, from a
# halted cold boot. Pad input only; nothing is written to RAM.
# usage: cammy_sheet.sh CUE RUN-DIR CART
#
# Arcade: M. Bison cell, Start twice (Cammy), X X X; fight one live; then
# the sheet's Quit (Start, B, Down, Down, A) back to Mode Select. Versus:
# pad 1 presses Up once from Ryu (Cammy expected), pad 2 keeps Ryu, both
# confirm, RYU on STAGE SELECT; round live; Quit. Training: Cammy, NORMAL
# MODE, then Start, Down x3 to QUIT, A, back to Mode Select. Stage music requests
# (0x0601F8F2, R5 = cue) and file loads are logged.
set -euo pipefail
if [[ $# != 3 ]]; then
    sed -n '2,4p' "$0" >&2
    exit 2
fi
cue=$1
run=$2
cart=$3
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
mkdir -p "$run/agent"
printf 'pause\n' > "$run/agent/cmd"
GOLD_CART="$cart" bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
pads() { ./invenv.sh python -B research/experiments/EXP-0028/pads.py "$run" "$@"; }
tap() { printf '%s\n' "hold $1 6" "idle ${2:-15}"; }
quit() {
    tap start 30; tap b 20; tap down 20; tap down 20
    printf '%s\n' 'hold a 6' 'until 12.2.0.0 3000' snap 'hold start 6' 'until 0.1.0.0 600' snap
}
steps=()
while IFS= read -r line; do steps+=("$line"); done < <(
    printf '%s\n' 'pc 0601F8F2 060169FE 06016BF0' 'idle 600' 'idle 600' 'idle 600' \
        'until 2.1.0.0 1200' snap 'read 0600CC3A 1'
    tap start 120
    printf '%s\n' 'hold start 6' 'until 0.1.0.0 600' snap 'hold a 6' 'roster 2400' \
        'idle 60' 'cell 0A' 'idle 30'
    tap start 45; tap start 45
    printf '%s\n' snap 'read 0604F626 1'
    tap x 70; tap x 70; tap x 6
    printf '%s\n' 'until 1.2.2.1 3000' 'idle 60' 'read 0604F3C4 2' 'read 06062AD8 29' \
        events snap 'idle 600'
    quit
    printf '%s\n' events
    tap down; tap a 240
    printf '%s\n' snap
    tap up 20; printf '%s\n' snap
    tap a 20; tap 2a 120; tap a 20; tap 2a 20; tap a 20; tap 2a 20; tap a 60
    printf '%s\n' 'until 1.1.3.0 600' 'stage 01' snap 'hold a 6' 'until 1.2.2.1 3000' \
        'idle 60' 'read 0604F3C4 2' 'read 06062AD8 29' events snap 'idle 300'
    quit
    printf '%s\n' events
    # Training: Down twice from ARCADE, Cammy from the Bison cell, six X
    # presses (fighter, Manual, speed, then the same for the dummy), NORMAL
    # MODE (A). Then Start, Down x3 to QUIT, A. (No apostrophes in comments
    # inside this process substitution: Bash 3.2 parses them as quotes.)
    tap down; tap down; tap a 240
    # SELECT.Z is still resident from Versus, so wait for the roster state.
    printf '%s\n' 'until 1.1.2.0 2400' 'idle 60' 'cell 0A' 'idle 30'
    tap start 45; tap start 45
    printf '%s\n' snap 'read 0604F626 1'
    for _ in 1 2 3 4 5 6; do tap x 70; done
    printf '%s\n' 'until 1.2.2.0 3000' 'idle 120' snap
    tap a 120
    printf '%s\n' 'idle 600' 'read 0604F3C4 2' 'read 06062AD8 29' events snap
    tap start 60; printf '%s\n' snap
    tap down 30; printf '%s\n' snap
    tap down 30; printf '%s\n' snap
    tap down 30; printf '%s\n' snap
    # The Training Start menu: CONTINUE, BUTTON CONFIG., MENU, QUIT (no B).
    printf '%s\n' 'hold a 6' 'until 12.2.0.0 3000' snap 'hold start 6' 'until 0.1.0.0 600' snap
    printf '%s\n' events 'read 0600CC3A 1'
)
pads cammy "${steps[@]}"
grep -i 'cart' "$run/mednafen.log" | head -3

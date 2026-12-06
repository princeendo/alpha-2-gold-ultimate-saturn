#!/usr/bin/env bash
# Log the stage music of every fight in one Arcade run (CAM-004).
# usage: music_route.sh CUE EVIDENCE-DIR CART (cammy|bison) [gen-arcade]
#
# Default: the EXP-0029 cammy_route.sh clear from a cold boot (host-clock
# selection, arcade_run.py), with the observe.py "music" step. Each new
# live match prints the fighters, stage word and stream names; every stage
# music request prints its cue (hit 0601F8F2 ... R5).
#
# gen-arcade: frame-stepped pad input only. Cold boot, set Gen Music to
# Arcade in Options, enter Arcade, move to the M. Bison cell, press Start
# twice for Cammy (none for M. Bison), confirm and save fight1-active once round one is live, then
# the same logged clear. The course follows the input schedule (EXP-0024),
# so the run reports whether it contains Gen (11). GOLD_ROSTER_IDLE (frames
# on the roster before moving the cursor, default 120) changes the
# schedule. With GOLD_SELECT_ONLY=1 the run stops after fight1-active.
set -euo pipefail
if [[ $# -lt 4 ]]; then
    printf 'usage: %s CUE EVIDENCE-DIR CART FIGHTER [gen-arcade]\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
fighter=$4
mode=${5:-clear}
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
run="$evidence/route-$fighter-$cart-$mode"
GOLD_CART="$cart" bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
py() { ./invenv.sh python -B "$@"; }
pads() { py research/experiments/EXP-0028/pads.py "$run" "$@"; }
tap() { printf '%s\n' "hold $1 6" "idle ${2:-15}"; }
if [[ "$mode" == gen-arcade ]]; then
    steps=()
    while IFS= read -r line; do steps+=("$line"); done < <(
        printf '%s\n' 'idle 600' 'idle 600' 'idle 600' 'until 2.1.0.0 1200' snap
        tap start 120
        printf '%s\n' 'hold start 6' 'until 0.1.0.0 600'
        tap up; tap up; tap a 200; tap up; tap up; tap right 20  # Options, Gen Music: Arcade
        printf '%s\n' snap 'read 0600BE30 1' 'hold start 6' 'until 0.1.0.0 600'
        tap up; tap up; tap up; tap up; tap up                  # OPTIONS to ARCADE
        printf '%s\n' snap 'hold a 6' 'roster 2400' "idle ${GOLD_ROSTER_IDLE:-120}" 'cell 0A' 'idle 30'
        [[ "$fighter" == cammy ]] && { tap start 45; tap start 45; }
        printf '%s\n' snap 'read 0604F626 1'
        tap x 70; tap x 70; tap x 6
        printf '%s\n' 'until 1.2.2.1 3000' 'idle 60' 'save fight1-active' \
            'read 0604F3E5 1' 'read 0604F476 8' 'read 0600BE30 1' snap
    )
    pads select "${steps[@]}"
    [[ ${GOLD_SELECT_ONLY:-0} == 1 ]] && exit 0
else
    py research/experiments/EXP-0025/arcade_run.py "$run" select "$fighter"
fi
pads selected 'read 0604F626 1' 'read 0600BE30 1' 'read 0600CC3A 1'
py research/experiments/EXP-0026/observe.py "$run" clear 45000 'load fight1-active' \
    music win 'until 2.1.0.0'
pads end 'read 0600BE30 1'
grep -i 'cart' "$run/mednafen.log" | head -3

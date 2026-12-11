#!/usr/bin/env bash
# CAM-023 checks on one image and cart, from a halted cold boot, pad input
# only (nothing is written to RAM). Stage music requests (0x0601F8F2, R5 =
# cue), the Gen Music flag (0x0600BE30), the stage music names (0x06062AD8)
# and file loads are logged; GOLD_SOUNDRECORD=PATH records the audio.
# usage: cammy_routes.sh CUE RUN-DIR CART
#
# A. Saturn (cold default): Versus, pad 2 Up once from Ryu (Cammy), RYU
#    stage, about 100 s live (past her intro and one loop), Quit.
# B. Options: Gen Music Right (Arcade).
# C. Arcade: Versus Ryu vs Cammy on RYU, about 100 s live, Quit.
# D. Arcade: Training as Cammy (Bison cell, Start twice), NORMAL MODE, Quit.
# E. Arcade: Versus Ryu vs Gen on GEN (Gen's swap still works), Quit.
set -euo pipefail
if [[ $# != 3 ]]; then
    sed -n '6,7p' "$0" >&2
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
quit() {  # Pause (Start), menu (B), QUIT, title, Mode Select (cursor on ARCADE)
    tap start 30; tap b 20; tap down 20; tap down 20
    printf '%s\n' 'hold a 6' 'until 12.2.0.0 3000' snap 'hold start 6' 'until 0.1.0.0 600' snap
}
confirm() { tap a 20; tap 2a 120; tap a 20; tap 2a 20; tap a 20; tap 2a 20; tap a 60; }
names() { printf '%s\n' 'read 0600BE30 1' 'read 0604F3C4 2' 'read 06062AD8 29' events snap; }
live() {  # STAGE-INDEX SECONDS: pick the stage, start, idle, read names twice
    printf '%s\n' 'until 1.1.3.0 600' "stage $1" snap 'hold a 6' 'until 1.2.2.1 3000' 'idle 60'
    names
    for _ in $(seq 1 $(($2 / 10))); do printf '%s\n' 'idle 600'; done
    names
}
steps=()
while IFS= read -r line; do steps+=("$line"); done < <(
    printf '%s\n' 'pc 0601F8F2 060169FE 06016BF0' 'idle 600' 'idle 600' 'idle 600' \
        'until 2.1.0.0 1200' snap 'read 0600BE30 1'
    tap start 120
    printf '%s\n' 'hold start 6' 'until 0.1.0.0 600'
    # A. Saturn. Mode Select: Down once to VERSUS.
    tap down; tap a 240
    tap 2up 20; printf '%s\n' snap
    confirm
    live 01 100
    quit
    # B. From ARCADE: Up twice to OPTION, Gen Music is two rows up, Right.
    tap up; tap up; tap a 200; tap up; tap up; tap right 20
    printf '%s\n' snap 'read 0600BE30 1' 'hold start 6' 'until 0.1.0.0 600'
    # C. Arcade. From OPTION, Up four times to VERSUS.
    tap up; tap up; tap up; tap up; tap a 240
    printf '%s\n' 'pick 1 00' 'pick 2 1E' snap
    confirm
    live 01 100
    quit
    # D. Training: Down twice from ARCADE, Cammy from the Bison cell, six X
    # presses, NORMAL MODE (A); Start, Down x3 to QUIT, A.
    tap down; tap down; tap a 240
    printf '%s\n' 'until 1.1.2.0 2400' 'idle 60' 'cell 0A' 'idle 30'
    tap start 45; tap start 45
    printf '%s\n' snap 'read 0604F626 1'
    for _ in 1 2 3 4 5 6; do tap x 70; done
    printf '%s\n' 'until 1.2.2.0 3000' 'idle 120' snap
    tap a 120
    printf '%s\n' 'idle 600'
    names
    tap start 60; tap down 30; tap down 30; tap down 30
    printf '%s\n' 'hold a 6' 'until 12.2.0.0 3000' snap 'hold start 6' 'until 0.1.0.0 600' snap
    # E. Gen under Arcade: Versus, Ryu vs Gen, GEN stage (index 12).
    tap down; tap a 240
    printf '%s\n' 'pick 1 00' 'pick 2 11' snap
    confirm
    live 12 20
    quit
    printf '%s\n' events
)
pads cammy "${steps[@]}"
grep -i 'cart' "$run/mednafen.log" | head -3

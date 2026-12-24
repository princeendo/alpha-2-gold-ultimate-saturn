#!/usr/bin/env bash
# Sheet routes H1-H5 on one image and cart, in one cold-boot session, with
# stock menu input only (no debugger writes). Reads the Gen Music flag,
# the Versus stage word, the stage music names and the file loads.
# usage: vs_routes.sh CUE EVIDENCE-DIR CART
#
# Order: cold title and flag; Options shows Gen Music; Ryu vs Gen on GEN
# (Saturn); Options -> Arcade; Ryu vs Gen on GEN (Arcade); Zangief vs Rose
# on ADON (jab); Rose vs Zangief on BIRDIE; Rose vs Ryu on BIRDIE
# (reselect); Zangief vs Rose on BIRDIE (Rose P2, Lariat). Each match is
# chosen on the Versus list, confirmed with A on both pads (not Start), and
# its stage picked on STAGE SELECT; then paused and quit to the title.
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
here=research/experiments/EXP-0028
run="$evidence/routes-$cart"
GOLD_CART="$cart" bash "$here/launch.sh" "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
pads() { ./invenv.sh python -B "$here/pads.py" "$run" "$@"; }
tap() { printf '%s\n' "hold $1 6" "idle ${2:-15}"; }
versus() {  # P1-ID P2-ID STAGE-INDEX, from the Versus list
    printf '%s\n' events "pick 1 $1" "pick 2 $2"
    tap a 20; tap 2a 120; tap a 20; tap 2a 20; tap a 20; tap 2a 20; tap a 60
    printf '%s\n' 'until 1.1.3.0 600' "stage $3" snap 'hold a 6' 'until 1.2.2.1 3000' \
        'idle 30' 'read 0604F3C4 2' 'read 06062AD8 29' 'read 0600BE30 1' events snap
}
quit() {  # Pause (Start), menu (B), QUIT, title, Mode Select (cursor on ARCADE)
    tap start 30; tap b 20; tap down 20; tap down 20
    printf '%s\n' 'hold a 6' 'until 12.2.0.0 3000' 'hold start 6' 'until 0.1.0.0 600' snap
}
gen_option() {  # From ARCADE on Mode Select: open Options, go to Gen Music
    tap up; tap up; tap a 200; tap up; tap up
}
to_versus() {  # From OPTION; GOLD_UP=5 for Dramatic Battle's row, which needs 4 MiB (EXP-0093)
    for ((i = 0; i < ${GOLD_UP:-4}; i++)); do tap up; done
}
steps=()
while IFS= read -r line; do steps+=("$line"); done < <(
    printf '%s\n' 'idle 600' 'idle 600' 'idle 600' 'until 2.1.0.0 1200' snap \
        'read 0600BE30 1' 'pc 060169FE 06016BF0'
    tap start 120
    printf '%s\n' 'hold start 6' 'until 0.1.0.0 600' snap
    gen_option; printf '%s\n' snap 'read 0600BE30 1' 'hold start 6' 'until 0.1.0.0 600'
    to_versus; tap a 240
    versus 00 11 12; quit
    gen_option; tap right 20; printf '%s\n' snap 'read 0600BE30 1' 'hold start 6' \
        'until 0.1.0.0 600'
    to_versus; tap a 240
    versus 00 11 12; quit
    tap down; tap a 240; versus 10 09 06; quit
    tap down; tap a 240; versus 09 10 09; quit
    tap down; tap a 240; versus 09 00 09; quit
    tap down; tap a 240; versus 10 09 09; quit
)
pads route "${steps[@]}"

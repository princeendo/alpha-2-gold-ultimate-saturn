#!/usr/bin/env bash
# HW-002 sheet case G (Gen Music, BGM-003 carry-over) as the tester does it,
# from a halted cold boot with sound recorded. Pad input only.
# usage: gen_sheet.sh CUE RUN-DIR CART saturn|arcade
#
# Cold title (Gen Music flag, unlock byte); Options, GEN MUSIC (Right for
# arcade); Versus; pad 1 keeps Ryu; pad 2 presses Up once (Cammy expected)
# and Up again (Gen expected) as the sheet says; both pads confirm; GEN on
# STAGE SELECT. Round one: 600 frames, pause 300 frames, resume, then idle
# through the time-over into round two and 600 more frames of it; quit to the
# title. Stage music requests (0x0601F8F2, R5 = cue) and file loads are
# logged. The EXP-0028 launcher adds -soundrecord RUN-DIR/run.wav.
set -euo pipefail
if [[ $# != 4 ]]; then
    sed -n '2,4p' "$0" >&2
    exit 2
fi
cue=$1
run=$2
cart=$3
gen=$4
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
mkdir -p "$run/agent"
printf 'pause\n' > "$run/agent/cmd"   # halt at the first agent poll (EXP-0032)
GOLD_CART="$cart" GOLD_SOUNDRECORD="$run/run.wav" \
    bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
pads() { ./invenv.sh python -B research/experiments/EXP-0028/pads.py "$run" "$@"; }
tap() { printf '%s\n' "hold $1 6" "idle ${2:-15}"; }
case "$gen" in
    arcade) choose=$(tap right 20) ;;
    saturn) choose='idle 26' ;;
    *) printf 'GEN must be saturn or arcade\n' >&2; exit 2 ;;
esac
steps=()
while IFS= read -r line; do steps+=("$line"); done < <(
    printf '%s\n' 'pc 0601F8F2 060169FE 06016BF0' 'idle 600' 'idle 600' 'idle 600' \
        'until 2.1.0.0 1200' snap 'read 0600BE30 1' 'read 0600CC3A 1'
    tap start 120
    printf '%s\n' 'hold start 6' 'until 0.1.0.0 600'
    tap up; tap up; tap a 200; tap up; tap up
    printf '%s\n' "$choose" snap 'read 0600BE30 1' 'hold start 6' 'until 0.1.0.0 600'
    tap up; tap up; tap up; tap up; tap a 240
    printf '%s\n' snap
    tap 2up 20; printf '%s\n' snap
    tap 2up 20; printf '%s\n' snap
    tap a 20; tap 2a 120; tap a 20; tap 2a 20; tap a 20; tap 2a 20; tap a 60
    printf '%s\n' 'until 1.1.3.0 600' 'stage 12' snap 'hold a 6' 'until 1.2.2.1 3000' \
        'idle 30' 'read 0604F3C4 2' 'read 06062AD8 29' 'read 0600BE30 1' events snap
    printf '%s\n' 'idle 600' events
    tap start 30
    printf '%s\n' 'idle 300' snap events
    tap start 30
    printf '%s\n' 'idle 300' events
    for _ in 1 2 3 4 5 6 7 8 9 10 11 12; do printf '%s\n' 'idle 600'; done
    printf '%s\n' 'read 06062AD8 29' events snap 'idle 600' 'read 06062AD8 29' events snap
    tap start 30; tap b 20; tap down 20; tap down 20
    printf '%s\n' 'hold a 6' 'until 12.2.0.0 3000' 'hold start 6' 'until 0.1.0.0 600' snap events
)
pads gen "${steps[@]}"
grep -i 'cart' "$run/mednafen.log" | head -3

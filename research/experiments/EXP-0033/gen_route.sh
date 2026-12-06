#!/usr/bin/env bash
# One Gen fight with sound recorded, held live for a level check (BGM-003).
# usage: gen_route.sh CUE RUN-DIR CART GEN [LONG-FRAMES]
#   GEN   saturn or arcade: the Gen Music setting chosen in Options
#   LONG  hold round one of fight one live this many frames (default 8400)
#
# EXP-0032 capture_route.sh with FIGHTER cammy, boot idle 609 (course 0x78,
# fight one on Gen's stage) and roster IDLE 120. It stops after the long
# round instead of playing on to the clear. Up to the end of the long round
# the pad schedule is the EXP-0032 one unchanged. Set GOLD_MEDNAFEN to the
# SCSP key-on trace build and GOLD_SCSP_KEYON=1 as for EXP-0032.
set -euo pipefail
if [[ $# -lt 4 ]]; then
    sed -n '2,5p' "$0" >&2
    exit 2
fi
cue=$1
run=$2
cart=$3
fighter=cammy
gen=$4
idle=120
long=${5:-8400}
GOLD_BOOT_IDLE=609
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
# A pause command waiting in the agent directory halts the emulator at its
# first agent poll, so the pad schedule starts at the same frame every run
# (without it, about 2 s of host time ran unhalted and the course varied).
mkdir -p "$run/agent"
printf 'pause\n' > "$run/agent/cmd"
GOLD_CART="$cart" GOLD_SOUNDRECORD="$run/run.wav" \
    bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
py() { ./invenv.sh python -B "$@"; }
pads() { py research/experiments/EXP-0028/pads.py "$run" "$@"; }
tap() { printf '%s\n' "hold $1 6" "idle ${2:-15}"; }
case "$gen" in
    arcade) choose=$(tap right 20) ;;
    saturn) choose='idle 26' ;;
    *) printf 'GEN must be saturn or arcade\n' >&2; exit 2 ;;
esac
steps=()
while IFS= read -r line; do steps+=("$line"); done < <(
    printf '%s\n' 'pc 0601F8F2' "idle $GOLD_BOOT_IDLE" 'idle 600' 'idle 600' 'until 2.1.0.0 1200' snap
    tap start 120
    printf '%s\n' 'hold start 6' 'until 0.1.0.0 600'
    tap up; tap up; tap a 200; tap up; tap up
    printf '%s\n' "$choose"
    printf '%s\n' snap 'read 0600BE30 1' 'hold start 6' 'until 0.1.0.0 600'
    tap up; tap up; tap up; tap up; tap up
    printf '%s\n' snap 'hold a 6' 'roster 2400' "idle $idle" 'cell 0A' 'idle 30'
    [[ "$fighter" == cammy ]] && { tap start 45; tap start 45; }
    printf '%s\n' snap 'read 0604F626 1'
    tap x 70; tap x 70; tap x 6
    printf '%s\n' 'until 1.2.2.1 3000' 'idle 60' 'save fight1-active' \
        'read 0604F3E5 1' 'read 0604F476 8' 'read 0600BE30 1' 'read 0604F3C4 2' \
        'read 06062AD8 16' 'read 06062AEC 16' events snap
)
pads select "${steps[@]}"
py research/experiments/EXP-0032/long_round.py "$run" "$long"
pads end 'read 0600BE30 1' 'read 06062AD8 16' 'read 06062AEC 16'
grep -i 'cart' "$run/mednafen.log" | head -3

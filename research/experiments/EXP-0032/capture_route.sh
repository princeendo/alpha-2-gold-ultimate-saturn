#!/usr/bin/env bash
# One Arcade route from a cold boot with sound recorded (CAM-004 gate).
# usage: capture_route.sh CUE RUN-DIR CART FIGHTER GEN IDLE [LONG-FRAMES]
#   FIGHTER  cammy (Start twice on the M. Bison cell) or bison (no Start)
#   GEN      saturn or arcade: the Gen Music setting chosen in Options
#   IDLE     frames on the roster before the cursor moves (sets the course)
#   LONG     hold round one of fight one live this many frames (long_round.py)
#
# Frame-stepped pad input only, as EXP-0030 music_route.sh gen-arcade, but
# the stage music request breakpoint (0x0601F8F2, R5 = cue) is set before
# selection so fight one's request is logged, and "saturn" waits the same
# frames as the Right press instead of pressing it. The launch adds
# -soundrecord RUN-DIR/run.wav. Set GOLD_MEDNAFEN to the SCSP key-on trace
# build and GOLD_SCSP_KEYON=1 to log key-ons to RUN-DIR/mednafen.log.
# GOLD_SELECT_ONLY=1 stops after fight1-active and the course read.
# GOLD_BOOT_IDLE (default 600) sets the first idle after boot. With the
# halted start, it, not IDLE, decides the course.
set -euo pipefail
if [[ $# -lt 6 ]]; then
    sed -n '2,7p' "$0" >&2
    exit 2
fi
cue=$1
run=$2
cart=$3
fighter=$4
gen=$5
idle=$6
long=${7:-0}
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
    printf '%s\n' 'pc 0601F8F2' "idle ${GOLD_BOOT_IDLE:-600}" 'idle 600' 'idle 600' 'until 2.1.0.0 1200' snap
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
[[ ${GOLD_SELECT_ONLY:-0} == 1 ]] && exit 0
if (( long > 0 )); then
    py research/experiments/EXP-0032/long_round.py "$run" "$long"
fi
py research/experiments/EXP-0026/observe.py "$run" clear 60000 music win 'until 2.1.0.0'
pads end 'read 0600BE30 1'
grep -i 'cart' "$run/mednafen.log" | head -3

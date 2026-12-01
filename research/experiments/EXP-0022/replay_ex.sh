#!/usr/bin/env bash
set -euo pipefail

case "${1:-}" in
    modes|training|versus) trial=$1 ;;
    *) printf 'usage: %s {modes|training|versus}\n' "$0" >&2; exit 2 ;;
esac
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
exp="$root/research/experiments/EXP-0022"
evidence="$root/local/evidence/EXP-0022"
roms="${EX_MAME_ROMS:-$root/build/alpha2-ex-rc5/mame/us}"
mkdir -p "$evidence"
run=$(mktemp -d "$evidence/rc5-$trial.XXXXXX")
printf '%s\n' "$run"
cat "$exp/ex-console.txt" "$exp/ex-$trial.txt" > "$run/input.txt"
cd "$run"

SDL_VIDEO_DRIVER=dummy SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
    SDL_MAC_BACKGROUND_APP=1 EX_REPLAY="$run/input.txt" mame sfz2al \
    -noreadconfig -nowriteconfig -rompath "$roms;$root/local/references/arcade" \
    -video none -videodriver dummy -window -nomaximize -sound none \
    -keyboardprovider none -mouseprovider none -joystickprovider none -nothrottle \
    -seconds_to_run 66 -cfg_directory cfg -nvram_directory nvram -snapshot_directory . \
    -autoboot_delay 0 -autoboot_script "$exp/mame_replay.lua" > run.log 2>&1

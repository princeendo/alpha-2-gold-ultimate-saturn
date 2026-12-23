#!/usr/bin/env bash
# usage: xvsf_colours.sh BUTTON -> local/evidence/EXP-0086/xvsf/BUTTON
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
out=$repo/local/evidence/EXP-0086/xvsf/$1
mkdir "$out" && cd "$out"
SDL_VIDEO_DRIVER=dummy SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 \
    GOLD_BUTTON=$1 mame xmvsfu -noreadconfig -nowriteconfig \
    -rompath "$repo/local/references/arcade" -video none -videodriver dummy -window \
    -nomaximize -sound none -keyboardprovider none -mouseprovider none \
    -joystickprovider none -nothrottle -seconds_to_run 60 -cfg_directory cfg \
    -nvram_directory nvram -snapshot_directory . -autoboot_delay 0 \
    -autoboot_script "$repo/research/experiments/EXP-0086/xvsf_colours.lua" > run.log 2>&1

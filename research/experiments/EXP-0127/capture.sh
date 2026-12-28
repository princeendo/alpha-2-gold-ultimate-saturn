# usage: capture.sh NAME MOVES LAST [STEP] [FROM]   (from the checkout root)
# The set must be in build/EXP-0127/mame; see README.md.
set -eu
root=$PWD
dir=local/evidence/EXP-0127/$1
mkdir -p "$dir"
cd "$dir"
export SDL_MAC_BACKGROUND_APP=1 SDL_VIDEODRIVER=dummy
export MOVES="$2" LAST="$3" STEP="${4:-30}" FROM="${5:-0}"
mame avsp -noreadconfig -nowriteconfig -rompath "$root/build/EXP-0127/mame" -video none \
  -videodriver dummy -sound none -keyboardprovider none -mouseprovider none \
  -joystickprovider none -nothrottle -cfg_directory cfg -nvram_directory nvram \
  -snapshot_directory . -autoboot_delay 0 \
  -autoboot_script "$root/research/experiments/EXP-0127/capture.lua" -seconds_to_run 400 > log 2>&1

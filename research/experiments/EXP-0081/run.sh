set -eu
root=$PWD
dir=local/evidence/EXP-0081/$1-$2
mkdir -p "$dir"
cd "$dir"
export SDL_MAC_BACKGROUND_APP=1 SDL_VIDEODRIVER=dummy
export MOVES="$3" LAST="$4" STEP="${5:-30}"
mame "$1" -noreadconfig -nowriteconfig -rompath "$root/local/references/arcade" -video none -videodriver dummy -sound none -keyboardprovider none -mouseprovider none -joystickprovider none -nothrottle -cfg_directory cfg -nvram_directory nvram -snapshot_directory . -autoboot_delay 0 -autoboot_script "$root/research/experiments/EXP-0081/capture.lua" -seconds_to_run 300 > log 2>&1

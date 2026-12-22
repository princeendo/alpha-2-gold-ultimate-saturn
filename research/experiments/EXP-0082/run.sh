set -eu
root=$PWD
dir=local/evidence/EXP-0082/$1-$2
mkdir -p "$dir"
cd "$dir"
export SDL_MAC_BACKGROUND_APP=1 SDL_VIDEODRIVER=dummy
export LAST="$3" STEP="${4:-120}"
mame "$1" -noreadconfig -nowriteconfig -rompath "$root/local/references/arcade" -video none -videodriver dummy -sound none -keyboardprovider none -mouseprovider none -joystickprovider none -nothrottle -cfg_directory cfg -nvram_directory nvram -snapshot_directory . -autoboot_delay 0 -autoboot_script "$root/research/experiments/EXP-0082/capture.lua" -seconds_to_run 2400 > log 2>&1

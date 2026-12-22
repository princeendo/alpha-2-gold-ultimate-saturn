set -eu
root=$PWD
mkdir -p build/EXP-0078/$1-$2${ALT:+-alt}${DENSE:+-dense}
cd build/EXP-0078/$1-$2${ALT:+-alt}${DENSE:+-dense}
ID=$2 SDL_MAC_BACKGROUND_APP=1 SDL_VIDEODRIVER=dummy mame "$1" -noreadconfig -nowriteconfig -rompath "$root/local/references/arcade" -video none -videodriver dummy -sound none -nothrottle -cfg_directory cfg -nvram_directory nvram -snapshot_directory . -autoboot_delay 0 -autoboot_script "$root/research/experiments/EXP-0078/capture.lua" -seconds_to_run 160 > log 2>&1

#!/usr/bin/env bash
# Capture the VS screen and the exchanges on a build.sh image (EXP-0067).
# usage: shots.sh RUN BUILD CART CLASSIC.mc0 CLASSIC-ROW CAMMY.mc0
# RUN must not exist. BUILD is image or control. The two checkpoints are
# arcade_run.py's fight1-active of classic and of regular Cammy on that build
# and cart; CLASSIC-ROW is the course byte its select.log prints. Stops on any
# failure and always stops the emulator it started.
set -euo pipefail
[[ $# == 6 ]] || { sed -n 3p "$0" >&2; exit 2; }
mkdir -p "$(dirname -- "$1")"
mkdir "$1"
run=$(cd -- "$1" && pwd)
cp "$4" "$run/classic.mc0"
cp "$6" "$run/cammy.mc0"
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."
cue="$PWD/build/EXP-0067/$2/Street Fighter Collection (USA) (Disc 2).cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
GOLD_CART=$3 bash research/experiments/EXP-0025/launch.sh "$run" "$cue"
sleep 8
shot() { # (vs|demo) LABEL CHECKPOINT [ARG...]: the log must hold that shot
    local kind=$1
    shift
    ./invenv.sh python -B research/experiments/EXP-0067/portraits.py "$run" "$@" \
        > "$run/$1.log" 2>&1 || { tail -3 "$run/$1.log" >&2; exit 1; }
    grep -q "^shot $kind" "$run/$1.log" || { echo "no $kind shot: $1" >&2; exit 1; }
}
# The second entry of classic's course row: Cammy as the CPU's next fighter.
next=$(printf '%X' $((0x4B2EF + 0x$5 + 1)))
shot vs classic classic
shot vs cammy cammy
shot vs p2classic classic poke "$next" 1e p2mark
shot vs p2cammy classic poke "$next" 1e
# +0xE4 = 5 is one of the rival check's conditions (EXP-0043): Dhalsim is next.
shot demo rival classic poke 4F668 05
shot demo rivalcammy cammy poke 4F668 05
echo done

#!/usr/bin/env bash
# Cold-boot one image with one cart and run select_gate.py on it.
# usage: select_gate.sh CUE EVIDENCE-DIR CART LABEL --expect cammy|stock [--poke]
# With GOLD_BACKUP=FILE and GOLD_BACKUP_ID=MD5 the run boots with FILE as
# its internal backup RAM, named for the image's Mednafen ID (the hash in
# the .bkr name an empty-backup run of the same CUE creates).
set -euo pipefail
if (( $# < 6 || $# > 7 )); then
    printf 'usage: %s CUE EVIDENCE-DIR CART LABEL --expect cammy|stock [--poke]\n' "$0" >&2
    exit 2
fi
cue=$1
evidence=$2
cart=$3
label=$4
shift 4
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
run="$evidence/select-$label-$cart"
if [[ -n ${GOLD_BACKUP:-} ]]; then
    : "${GOLD_BACKUP_ID:?GOLD_BACKUP needs GOLD_BACKUP_ID}"
    mkdir -p "$run/profile/sav"
    cp "$GOLD_BACKUP" "$run/profile/sav/Street Fighter Collection (USA) (Disc 2).$GOLD_BACKUP_ID.bkr"
fi
GOLD_CART="$cart" bash research/experiments/EXP-0028/launch.sh "$run" "$cue"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 2
./invenv.sh python -B research/experiments/EXP-0029/select_gate.py "$run" "$@"
grep -i 'cart' "$run/mednafen.log" | head -3

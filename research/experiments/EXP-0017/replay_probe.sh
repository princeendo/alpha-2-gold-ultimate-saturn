#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 3 ]]; then
    printf 'usage: %s CART CUE KEY-SCHEDULE\n' "$0" >&2
    exit 2
fi
cart=$1
cue=$2
keys=$3
case "$cart" in
    extram4|extram1|none) ;;
    *) printf 'unsupported cart: %s\n' "$cart" >&2; exit 2 ;;
esac

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
root="${GOLD_REPLAY_EVIDENCE:-$repo/local/evidence/EXP-0017}"
base=research/experiments/EXP-0008
controls=research/experiments/EXP-0014
client="$repo/../night_warriors_deluxe/tools/mednafen/agent.py"
export GOLD_CAPTURE_EVIDENCE="$root" GOLD_CAPTURE_CUE="$cue" GOLD_CAPTURE_CART="$cart"

title=$(bash "$base/capture.sh" "$cart-title" - "$controls/cold-title.keys")
state=$(find "$title/profile/mcs" -name '*.mc0' -print)
test -f "$state"
export GOLD_CAPTURE_SLOT="${state##*/}"
select=$(bash "$base/capture.sh" "$cart-roster" "$state" "$controls/title-to-roster.keys")
roster="$select/profile/mcs/$GOLD_CAPTURE_SLOT"
test -f "$roster"

driver=$(mktemp -d "$root/$cart-driver.XXXXXX")
printf '%s\n' "$driver"
printf '%s\n' "$roster" > "$driver/roster.path"
mkdir "$driver/agent"
GOLD_MEDNAFEN="$root/mednafen-cart" MEDNAFEN_AGENT_DIR="$driver/agent" \
    bash "$base/capture.sh" "$cart-mixed" "$roster" "$keys" > "$driver/capture.path" &
pid=$!
trap 'kill -TERM "$pid" 2>/dev/null || true; wait "$pid" || true' EXIT
./invenv.sh python -B "$client" --dir "$driver/agent" 'bpmode log' \
    'bp pc 0600BA00-0600BA00 0600DAEE-0600DAEE 060169FE-060169FE 06016A86-06016A86 0600DC6A-0600DC6A' \
    > "$driver/agent.log"

for ((attempt=0; attempt<280; attempt++)); do
    run=$(cat "$driver/capture.path")
    if compgen -G "$run/profile/snaps/*.png" > /dev/null; then break; fi
    sleep 0.1
done
compgen -G "$run/profile/snaps/*.png" > /dev/null
reads=("read workraml 0 1048576 $driver/workraml.bin"
       "read workramh 4F35C 8 $driver/pointers.bin"
       "read workramh A2C00 115935 $driver/p1-overlay.bin"
       "read workramh BFC00 113524 $driver/p2-overlay.bin")
if [[ "$cart" != none ]]; then
    reads+=("read extram 0 4194304 $driver/cart.bin")
fi
./invenv.sh python -B "$client" --dir "$driver/agent" "${reads[@]}" status \
    >> "$driver/agent.log"
wait "$pid"
trap - EXIT

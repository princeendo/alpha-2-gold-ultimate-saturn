#!/usr/bin/env bash
# Save the first Arcade fight of a human M. Bison with a 4 MiB cartridge.
# usage: first_fight.sh NAME -> local/evidence/EXP-0092/NAME/fight1-active.mc0
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$here/../../.."
run=local/evidence/EXP-0092/$1
bash "$here/start.sh" "$1"
trap 'kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")" 2>/dev/null || true' EXIT
sleep 5
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select bison \
    > "$run/select.log" 2>&1
grep "^selected 0a" "$run/select.log"

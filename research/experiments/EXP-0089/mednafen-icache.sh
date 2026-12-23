#!/usr/bin/env bash
# The agent build with the instruction cache emulated. By default Mednafen
# 1.32.1 fetches cacheable code for free, so cartridge code would look fast.
# macOS drops DYLD_ variables when a script starts, so launch.sh's is set again.
export DYLD_INSERT_LIBRARIES=${GOLD_KEY_FIFO%/*}/live_keys.dylib
exec "$(dirname -- "$0")/../../../../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen" \
    -ss.dbg_cem "${GOLD_CACHE:-full}" "$@"

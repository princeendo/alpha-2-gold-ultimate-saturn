#!/usr/bin/env bash
# EXP-0008 capture.sh with the paced key clock (wav_replay.c).
# usage: paced_capture.sh LABEL CHECKPOINT KEY-SCHEDULE
# Uses capture.sh's variables. GOLD_MEDNAFEN, if set, names the binary to run
# behind mednafen_paced.sh. GOLD_REPLAY_PACE defaults to 0.962 and
# GOLD_REPLAY_FF_PACE to 2.3 (EXP-0027 calibration). A no-op F13 key is
# appended so capture.sh keeps recording until the last paced key fires.
# Exits 1 if any scheduled key did not fire before capture.sh stopped.
set -euo pipefail
if [[ $# != 3 ]]; then
    printf 'usage: %s LABEL CHECKPOINT KEY-SCHEDULE\n' "$0" >&2
    exit 2
fi
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
padded=$(mktemp "${TMPDIR:-/tmp}/paced-keys.XXXXXX")
trap 'rm -f "$padded"' EXIT
cp "$3" "$padded"
pace="${GOLD_REPLAY_PACE:-0.962}"
ff_pace="${GOLD_REPLAY_FF_PACE:-2.3}"
# Emulated target of the last key (as in wav_replay.c), then enough host time
# for it at 0.75 of full speed.
end=$(awk -v p="$pace" -v f="$ff_pace" '
    { acc += (ff ? f : p) * ($1 - prev); prev = $1; if ($2 == 43 && $3 == 1) ff = !ff }
    END { e = int(acc / 0.75) + 3000; if (e < prev + 1000) e = prev + 1000; print e }' "$3")
printf '%s 104 1\n%s 104 0\n' "$end" "$((end + 100))" >> "$padded"
output=$(mktemp "${TMPDIR:-/tmp}/paced-run.XXXXXX")
trap 'rm -f "$padded" "$output"' EXIT
# capture.sh prints the run directory first; pass it on at once for callers
# that watch the run while it records.
# shellcheck disable=SC2097,SC2098  # The binary comes from the caller's value.
GOLD_PACED_MEDNAFEN="${GOLD_MEDNAFEN:-mednafen}" \
    GOLD_MEDNAFEN="$repo/research/experiments/EXP-0027/mednafen_paced.sh" \
    GOLD_REPLAY_PACE="$pace" GOLD_REPLAY_FF_PACE="$ff_pace" \
    bash "$repo/research/experiments/EXP-0008/capture.sh" "$1" "$2" "$padded" | tee "$output"
run=$(head -n 1 "$output")
fired=$(grep -c '^REPLAY_KEY' "$run/mednafen.log" || true)
wanted=$(wc -l < "$3" | tr -d ' ')
if (( fired < wanted )); then
    printf 'paced_capture: %s of %s keys fired in %s\n' "$fired" "$wanted" "$run" >&2
    exit 1
fi

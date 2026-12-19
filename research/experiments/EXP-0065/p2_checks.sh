#!/usr/bin/env bash
# P2-side WINNER checks for EXP-0065 (RAM proof): one fresh launch.sh process each.
# usage: p2_checks.sh EVDIR  (after reproduce.sh has extracted build/EXP-0065/*-files)
set -euo pipefail
ev=$(cd -- "$1" && pwd)
for f in "$ev"/p2-*; do  # each leg replaces its p2-* folder; $ev is quoted, not a glob
    [[ -e $f ]] && { echo "$ev already has p2-* folders; use a fresh one" >&2; exit 1; }
done
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
unset GOLD_CART GOLD_MEDNAFEN  # launch.sh would inherit them: no cart, the default binary
# Stop unless launch.sh's default binary, profile config and BIOS are the run's.
shasum -a 256 -c --quiet - <<EOF
2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf  $repo/../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen
3a049c56ad9719464ba0c5d7a6e756d54a5c18f2be44c30075ae33db496d9f35  $repo/local/mednafen/gold-us/mednafen.cfg
96e106f740ab448cf89f0dd49dfbac7fe5391cb6bd6e14ad5e3061c13330266f  $repo/local/mednafen/gold-us/firmware/mpr-17933.bin
EOF
old="$repo/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2).cue"
new="$repo/build/EXP-0065/image/Street Fighter Collection (USA) (Disc 2).cue"
old_state=local/evidence/EXP-0061/checks/classic-none-clear/clear-vs03.mc0
[[ $(shasum -a 256 "$old_state" | cut -d' ' -f1) == \
    144b0aa457072f3e8b4e737ff122a238597088c140ea90cafd3c57229daafc39 ]] || {
    echo "unexpected $old_state" >&2; exit 1
}
# The EXP-0061 image (the control legs' program) must be the pinned build.
track61="$repo/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
sum61=$(shasum -a 256 "$track61" | cut -d' ' -f1)
[[ $sum61 == 8c6db677f61ef7485b0934b4204d69afc8b3081264d59e502b9aa949bac02140 ]] || {
    echo "unexpected EXP-0061 Track 1 $sum61" >&2; exit 1
}
# The new legs reuse the EXP-0061 state (its deciding round ends by KO; a
# P2 ID poke at round end 1.2.2.2 after a time-over round reset the game) and
# write the new image's 0.BIN runs into RAM. The cpu leg keeps P2's CPU flag,
# so the palette loader takes its VRAM-mode entry (inferred from its stock
# hook copies with mark 1), where classic Cammy keeps
# stock (the victory loader's pack on this leg is not traced).
program=(--program build/EXP-0065/control-files/0.BIN build/EXP-0065/image-files/0.BIN)
# Stop unless both booted images (cue sheets and Track 2 hashed after the run)
# and the 0.BIN files written into RAM are the run's.
shasum -a 256 -c --quiet - <<EOF
a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345  $repo/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2).cue
77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2  $repo/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2) (Track 2).bin
a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345  $repo/build/EXP-0065/image/Street Fighter Collection (USA) (Disc 2).cue
77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2  $repo/build/EXP-0065/image/Street Fighter Collection (USA) (Disc 2) (Track 2).bin
7fdb4315f12bf33fb7bac4b7b0fec34b2c723fad7754d0905fdf4258ba37b9b1  $repo/build/EXP-0065/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin
53a8c631fcd9c4d3febd62422df720a0dc9d19754880cac893af148281bd317e  $repo/build/EXP-0065/control-files/0.BIN
bffb19c5f0af18f2622a63cd2aaa7db045b2c0842c569fbf27150929e7bd3156  $repo/build/EXP-0065/image-files/0.BIN
EOF
# winner_chunk.py compares against every CDMWUS*.PAK of both folders: pin
# their names and contents (40 files) as one digest.
paks=$(cd build/EXP-0065 && shasum -a 256 image-files/CDMWUS*.PAK control-files/CDMWUS*.PAK | shasum -a 256)
[[ ${paks%% *} == bf6dec38013a039f0a22f11f6102b269f14610c842b8a4117c33d0fdcbe942da ]] || {
    echo "unexpected CDMWUS*.PAK files" >&2; exit 1
}
py() { ./invenv.sh --with pillow==13.0.0 python -B "research/experiments/EXP-0065/$1" "${@:2}"; }

leg() {  # NAME CUE STATE PROBE-ARGS... ; then the per-leg checks below
    local d=$ev/p2-$1
    current=$1
    rm -rf "$d" && mkdir -p "$d" && cp "$3" "$d/clear-vs03.mc0"
    bash research/experiments/EXP-0025/launch.sh "$d" "$2"
    sleep 4
    py winner_probe.py "$d" clear-vs03 --p2 "${@:4}" > "$d/probe.log" 2>&1
}
stop() {
    kill "$(cat "$ev/p2-$1/mednafen.pid")" "$(cat "$ev/p2-$1/fifo-holder.pid")" 2>/dev/null || true
    sleep 1
}
want() {  # FILE LINE...: stop unless each LINE (an extended regex) matches a whole line of FILE
    local f=$1 l; shift
    for l; do grep -Eqx -- "$l" "$f" || { echo "$f lacks: $l" >&2; exit 1; }; done
}
copies() {  # LOG LINE...: the distinct bank copies with a PR caller in 0x0602A900-AFFF
    # (the loader, plus the 0602AFB0 copy into bank 68 from outside it) are exactly LINES
    local f=$1; shift
    printf '%s\n' "$@" | sort | diff - <(grep -E '^bank .* PR 0602A[9A-F]' "$f" | cut -d' ' -f3- | sort -u) ||
        { echo "$f: unexpected bank copies" >&2; exit 1; }
}
current=
trap '[[ -n $current ]] && stop "$current"' EXIT  # Stop the emulator if a step fails.

leg control-charlie "$old" "$old_state"
py bank_paint.py "$ev/p2-control-charlie" winner 73 74 72 > "$ev/p2-control-charlie/paint.log" 2>&1
want "$ev/p2-control-charlie/paint.log" "winner 73 free" "winner 74 free" "winner 72 changed .*"
want "$ev/p2-control-charlie/probe.log" "banks( (0[0-9A-F]|[1-5][0-9A-F]|6[0-8]):[0-9]+)* 69:2 70:32 71:11 72:45 75:84"  # Exact from 69 up.
copies "$ev/p2-control-charlie/probe.log" \
    "R4 002F210C R5 00000007 R6 00000000 PR 0602AACC" \
    "R4 002F212C R5 00000007 R6 00000001 PR 0602AAD8" \
    "R4 002F214C R5 00000007 R6 00000002 PR 0602AAE4" \
    "R4 0604D788 R5 00000006 R6 00000008 PR 0602AFB0"
stop control-charlie; current=

leg control-cammy "$old" "$old_state" --p2-cammy 0
py bank_paint.py "$ev/p2-control-cammy" winner 73 74 72 > "$ev/p2-control-cammy/paint.log" 2>&1
want "$ev/p2-control-cammy/paint.log" "winner 73 free" "winner 74 free" "winner 72 changed .*"
want "$ev/p2-control-cammy/probe.log" "banks( (0[0-9A-F]|[1-5][0-9A-F]|6[0-8]):[0-9]+)* 69:2 70:41 71:30 72:5 75:84"
copies "$ev/p2-control-cammy/probe.log" \
    "R4 06043DA0 R5 00000007 R6 00000000 PR 0602AACC" \
    "R4 06043DC0 R5 00000007 R6 00000001 PR 0602AAD8" \
    "R4 06043DE0 R5 00000007 R6 00000002 PR 0602AAE4" \
    "R4 0604D788 R5 00000006 R6 00000008 PR 0602AFB0"
stop control-cammy; current=

for mark in 1 0; do
    leg "new-mark$mark" "$new" "$old_state" --p2-cammy "$mark" "${program[@]}"
    py winner_banks.py "$ev/p2-new-mark$mark" winner --p2 > "$ev/p2-new-mark$mark/banks.log" 2>&1
    # P1 is classic Cammy in this state: show the P2 win loads her pack's chunk.
    # Both images' packs: the state was saved on the control image.
    py winner_chunk.py "$ev/p2-new-mark$mark" build/EXP-0065/image-files,build/EXP-0065/control-files \
        prewin winner > "$ev/p2-new-mark$mark/chunk.log" 2>&1
    want "$ev/p2-new-mark$mark/chunk.log" "prewin none" "winner image-files/CDMWUS1E.PAK"
    # The banks logs are exact (classic colours for mark 1, stock for mark 0),
    # and VDP1 draws 7 sprites from 73 and 1 from 74.
    sum=$([[ $mark == 1 ]] && echo a850b65337927823d4383f756b641446969ce0268a72010b4867318ba2a8026e \
        || echo dee2fe655cd972d4a33353330e1cbc39ccef1f607d264040de8e6d9b386bd008)
    [[ $(shasum -a 256 "$ev/p2-new-mark$mark/banks.log" | cut -d' ' -f1) == "$sum" ]] || {
        echo "p2-new-mark$mark/banks.log differs" >&2; exit 1
    }
    want "$ev/p2-new-mark$mark/probe.log" "banks( (0[0-9A-F]|[1-5][0-9A-F]|6[0-8]):[0-9]+)* 69:2 70:41 71:22 72:5 73:7 74:1 75:84"
    if [[ $mark == 1 ]]; then  # mark 1: the blob for the stock banks and 73, stock bank 1 for 74; mark 0: stock bank 1
        copies "$ev/p2-new-mark1/probe.log" \
            "R4 002EBEC0 R5 00000007 R6 00000000 PR 0602AACC" \
            "R4 002EBEE0 R5 00000007 R6 00000001 PR 0602AAD8" \
            "R4 002EBF00 R5 00000007 R6 00000002 PR 0602AAE4" \
            "R4 002EBF80 R5 00000007 R6 00000003 PR 0602AAB2" \
            "R4 06043DC0 R5 00000007 R6 00000004 PR 0602AA8C" \
            "R4 0604D788 R5 00000006 R6 00000008 PR 0602AFB0"
    else
        copies "$ev/p2-new-mark0/probe.log" \
            "R4 06043DA0 R5 00000007 R6 00000000 PR 0602AACC" \
            "R4 06043DC0 R5 00000007 R6 00000001 PR 0602AAD8" \
            "R4 06043DC0 R5 00000007 R6 00000003 PR 0602AAB2" \
            "R4 06043DC0 R5 00000007 R6 00000004 PR 0602AA8C" \
            "R4 06043DE0 R5 00000007 R6 00000002 PR 0602AAE4" \
            "R4 0604D788 R5 00000006 R6 00000008 PR 0602AFB0"
    fi
    stop "new-mark$mark"; current=
done

leg cpu-mark1 "$new" "$old_state" --p2-cammy 1 --cpu-winner "${program[@]}"
py winner_banks.py "$ev/p2-cpu-mark1" winner --p2 > "$ev/p2-cpu-mark1/banks.log" 2>&1
want "$ev/p2-cpu-mark1/banks.log" "53C0C 73==71 True 74==71 True" "54C0C 73==71 True 74==71 True"
[[ $(shasum -a 256 "$ev/p2-cpu-mark1/banks.log" | cut -d' ' -f1) == \
    dee2fe655cd972d4a33353330e1cbc39ccef1f607d264040de8e6d9b386bd008 ]] || {
    echo "p2-cpu-mark1/banks.log differs" >&2; exit 1
}
want "$ev/p2-cpu-mark1/probe.log" "banks 00:3 61:9 62:36 63:47 64:24 65:7 66:5"  # As recorded: nothing from 69-7F.
copies "$ev/p2-cpu-mark1/probe.log" \
    "R4 06043DA0 R5 00000007 R6 00000000 PR 0602AACC" \
    "R4 06043DC0 R5 00000007 R6 00000001 PR 0602AAD8" \
    "R4 06043DC0 R5 00000007 R6 00000003 PR 0602AAB2" \
    "R4 06043DC0 R5 00000007 R6 00000004 PR 0602AA8C" \
    "R4 06043DE0 R5 00000007 R6 00000002 PR 0602AAE4" \
    "R4 0604D788 R5 00000006 R6 00000008 PR 0602AFB0"
stop cpu-mark1; current=

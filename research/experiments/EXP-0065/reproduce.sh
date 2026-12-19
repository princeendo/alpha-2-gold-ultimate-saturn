#!/usr/bin/env bash
# Rebuild and re-run every EXP-0065 run result into a fresh evidence folder
# (not the unit tests or the by-hand rebuild, cell-map and equivalence reruns).
# usage: reproduce.sh EVDIR   (EVDIR must not exist)
set -euo pipefail
[[ ! -e $1 ]] || { echo "use a fresh evidence folder" >&2; exit 1; }
mkdir -p "$1"
ev=$(cd -- "$1" && pwd)
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
unset GOLD_CART GOLD_MEDNAFEN  # launch.sh would inherit them: no cart, the default binary
# Stop unless launch.sh's default binary, profile config and BIOS are the run's.
shasum -a 256 -c --quiet - <<EOF
2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf  $repo/../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen
3a049c56ad9719464ba0c5d7a6e756d54a5c18f2be44c30075ae33db496d9f35  $repo/local/mednafen/gold-us/mednafen.cfg
96e106f740ab448cf89f0dd49dfbac7fe5391cb6bd6e14ad5e3061c13330266f  $repo/local/mednafen/gold-us/firmware/mpr-17933.bin
EOF
x=research/experiments/EXP-0065
disc="Street Fighter Collection (USA) (Disc 2)"
cue61="$repo/build/EXP-0061/image/$disc.cue"
img="$repo/build/EXP-0065/image/$disc.cue"
py() { ./invenv.sh --with pillow==13.0.0 python -B "$x/$1" "${@:2}"; }
# The EXP-0061 image (the control legs' program) must be the pinned build.
track61="$repo/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
sum61=$(shasum -a 256 "$track61" | cut -d' ' -f1)
[[ $sum61 == 8c6db677f61ef7485b0934b4204d69afc8b3081264d59e502b9aa949bac02140 ]] || {
    echo "unexpected EXP-0061 Track 1 $sum61" >&2; exit 1
}

current=
launch() {  # RUN-DIR CUE STATE-FILE...
    current=$1
    mkdir -p "$1" && cp "${@:3}" "$1/"
    bash research/experiments/EXP-0025/launch.sh "$1" "$2"
    sleep 4
}
stop() {
    kill "$(cat "$current/mednafen.pid")" "$(cat "$current/fifo-holder.pid")" 2>/dev/null || true
    sleep 1
    current=
}
trap '[[ -z $current ]] || stop' EXIT  # Stop the emulator if a step fails.

# Static checks and the build.
rm -rf build/EXP-0065/stock-files build/EXP-0065/control-files build/EXP-0065/image-files
./invenv.sh python -m tools.disc.iso9660 \
    "$repo/local/disc_images/saturn_gold_us/$disc (Track 1).bin" --extract build/EXP-0065/stock-files
py equivalence.py build/EXP-0065/stock-files/0.BIN > "$ev/equivalence.log"
bash "$x/build.sh" "$ev"
for name in control image; do
    ./invenv.sh python -m tools.disc.iso9660 \
        "$repo/build/EXP-0065/$name/$disc (Track 1).bin" --extract "build/EXP-0065/$name-files"
done
py changes.py build/EXP-0065/control-files build/EXP-0065/image-files \
    0.BIN CDMWUS1E.PAK PL1E0.Z PL1E1.Z > "$ev/changes.log"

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
# The control must be the EXP-0061 image and the image the recorded build.
want "$ev/tracks.sha256" \
    "8c6db677f61ef7485b0934b4204d69afc8b3081264d59e502b9aa949bac02140  build/EXP-0065/control/.*" \
    "7fdb4315f12bf33fb7bac4b7b0fec34b2c723fad7754d0905fdf4258ba37b9b1  build/EXP-0065/image/.*"
# Both booted images' cue sheets and Track 2 (hashes taken after the run).
shasum -a 256 -c --quiet - <<EOF
a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345  $repo/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2).cue
77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2  $repo/build/EXP-0061/image/Street Fighter Collection (USA) (Disc 2) (Track 2).bin
a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345  $repo/build/EXP-0065/image/Street Fighter Collection (USA) (Disc 2).cue
77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2  $repo/build/EXP-0065/image/Street Fighter Collection (USA) (Disc 2) (Track 2).bin
EOF

# P1 WINNER before the change: banks 0x6E/0x6F free of plainly drawn users (no pixel turned the pure paint colour) at one sampled frame each.
s61=local/evidence/EXP-0061/checks/classic-none-clear/clear-vs03.mc0
mm=local/evidence/EXP-0051/mirror-none-pf/M-M-live.mc0
pin() {  # FILE SHA256: stop unless FILE has that hash
    [[ $(shasum -a 256 "$1" | cut -d' ' -f1) == "$2" ]] || { echo "$1 is not $2" >&2; exit 1; }
}
pin "$s61" 144b0aa457072f3e8b4e737ff122a238597088c140ea90cafd3c57229daafc39
pin "$mm" c96d00efe5b1528ac45810493b08ac7d50c58737e6f636fa39893a907cf46493

# Static: only the loader's own branches enter the hooked blocks; the tracks differ in four sectors.
pin build/EXP-0065/stock-files/0.BIN 01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d
py entry_scan.py build/EXP-0065/stock-files/0.BIN > "$ev/entry-scan.log"
pin "$ev/entry-scan.log" d3e93878fdccbb7571d219c6b2c80e4343a8ec8d430de8ca76a806f7126f5890
py sectors.py "build/EXP-0065/control/$disc (Track 1).bin" "build/EXP-0065/image/$disc (Track 1).bin" \
    > "$ev/sectors.log"
pin "$ev/sectors.log" 2fdb26150286396ad25e6fdd974ebaa3531b87d95d0ce8246508145a529470c5
pin "$ev/changes.log" f5ee6929455cc8b1d6fcd1b50f09cf2209a6c398ddd1d981534933f6d71b27df
launch "$ev/winner" "$cue61" "$s61"
py winner_probe.py "$ev/winner" clear-vs03 > "$ev/winner/probe.log"
# Classic before the change: her portrait in 6B-6D, nothing in 6E/6F.
want "$ev/winner/probe.log" "banks( (0[0-9A-F]|[1-5][0-9A-F]|6[0-8]):[0-9]+)* 69:2 6B:41 6C:30 6D:5 75:84"  # Exact from 69 up.
copies "$ev/winner/probe.log" \
    "R4 06043DA0 R5 00000006 R6 0000000B PR 0602AACC" \
    "R4 06043DC0 R5 00000006 R6 0000000C PR 0602AAD8" \
    "R4 06043DE0 R5 00000006 R6 0000000D PR 0602AAE4" \
    "R4 0604D788 R5 00000006 R6 00000008 PR 0602AFB0"
py bank_paint.py "$ev/winner" winner 6E 6F 6C > "$ev/winner/paint.log"
py bank_paint.py "$ev/winner" winner@1.2.4.8 6E 6F 70 > "$ev/winner/paint-map.log"
# 6C (the portrait) and 70 (her map figure, D-075) are the positive controls.
want "$ev/winner/paint.log" "winner 6E free" "winner 6F free" "winner 6C changed .*"
want "$ev/winner/paint-map.log" "winner-1.2.4.8 6E free" "winner-1.2.4.8 6F free" \
    "winner-1.2.4.8 70 changed .*"
stop

# Arcade clears on the new image, their WINNER shots and CRAM banks.
d=$ev/checks
mkdir -p "$d"
c=research/experiments/EXP-0027/cammy_checks.sh
bash $c "$img" "$d" none classic > "$d/classic-none.log" 2>&1
bash $c "$img" "$d" extram4 classic > "$d/classic-4m.log" 2>&1
bash $c "$img" "$d" none cammy > "$d/cammy-none.log" 2>&1
for f in classic-none classic-4m cammy-none; do  # The run reached the title.
    want "$d/$f.log" "stop \{'frame': [0-9]+, 'main': \(2, 1, 0, 0\).*"
done
py winner_shots.py "$d/classic-none-clear" "$d/classic-none.log" \
    "$d/classic-extram4-clear" "$d/classic-4m.log" \
    "$d/cammy-none-clear" "$d/cammy-none.log" > "$ev/winner-shots.log"
# Classic: pure-red beret and green sweater; plain: at most 10 red (4 measured), blue sweater.
awk '$1 ~ /^classic/ { n[$1]++; if ($4 < 300 || $6 < 3000) bad = bad "\n" $0 }
    $1 ~ /^cammy/ { n[$1]++; if ($4 > 10 || $8 < 3000) bad = bad "\n" $0 }
    END { for (k in n) if (n[k] != 7) bad = bad "\n" k " has " n[k] " WINNER screens"
          if (length(n) != 3 || bad != "") { print "winner-shots.log:" bad; exit 1 } }' \
    "$ev/winner-shots.log"
for f in cammy classic; do
    # The course is random: take the alphabetically first opponent state.
    first=$(ls "$d/$f-none-clear/"clear-vs*.mc0 | head -1)
    launch "$ev/banks-$f" "$img" "$first"
    first=$(basename "$first" .mc0)
    py winner_probe.py "$ev/banks-$f" "$first" > "$ev/banks-$f/probe.log"
    py winner_banks.py "$ev/banks-$f" winner > "$ev/banks-$f/banks.log"
    # The CRAM banks are her palette alone, so the logs match exactly; VDP1
    # draws 7 portrait sprites from 6E and 1 from 6F.
    sum=$([[ $f == cammy ]] && echo 9c69903ab0ba1faca9c81e3b4e4d8b1e10334dd2bc84d4ce6dd5543afe0ff39d \
        || echo f856571b464933028ef539242b30d493f0c15a00edde26494bc59b4cbf0a636c)
    pin "$ev/banks-$f/banks.log" "$sum"
    want "$ev/banks-$f/probe.log" "banks( (0[0-9A-F]|[1-5][0-9A-F]|6[0-8]):[0-9]+)* 69:2 6B:41 6C:22 6D:5 6E:7 6F:1 75:84"
    # Plain Cammy copies her stock bank 1 into 6E/6F; classic reads the blob
    # for the three stock banks and 6E, and stock bank 1 for 6F.
    if [[ $f == cammy ]]; then
        copies "$ev/banks-$f/probe.log" \
            "R4 06043DA0 R5 00000006 R6 0000000B PR 0602AACC" \
            "R4 06043DC0 R5 00000006 R6 0000000C PR 0602AAD8" \
            "R4 06043DC0 R5 00000006 R6 0000000E PR 0602AAB2" \
            "R4 06043DC0 R5 00000006 R6 0000000F PR 0602AA8C" \
            "R4 06043DE0 R5 00000006 R6 0000000D PR 0602AAE4" \
            "R4 0604D788 R5 00000006 R6 00000008 PR 0602AFB0"
    else
        copies "$ev/banks-$f/probe.log" \
            "R4 002EBEC0 R5 00000006 R6 0000000B PR 0602AACC" \
            "R4 002EBEE0 R5 00000006 R6 0000000C PR 0602AAD8" \
            "R4 002EBF00 R5 00000006 R6 0000000D PR 0602AAE4" \
            "R4 002EBF80 R5 00000006 R6 0000000E PR 0602AAB2" \
            "R4 06043DC0 R5 00000006 R6 0000000F PR 0602AA8C" \
            "R4 0604D788 R5 00000006 R6 00000008 PR 0602AFB0"
    fi
    stop
done

# P2 winners, the two-player mirror state and its mask.
bash "$x/p2_checks.sh" "$ev"
launch "$ev/mask" "$cue61" "$mm" "$s61"
{
    echo "== M-M-live"; py human_mask.py "$ev/mask" M-M-live
    echo "== clear-vs03"; py human_mask.py "$ev/mask" clear-vs03
} > "$ev/mask/mask.log"
stop
launch "$ev/versus" "$cue61" "$mm"
py winner_probe.py "$ev/versus" M-M-live 1.1.1.1 > "$ev/versus/probe.log"
stop
printf '%s\n' "== M-M-live" "mask 3" "P1 human 1" "P2 human 0" \
    "== clear-vs03" "mask 1" "P1 human 1" "P2 human 0" | diff - "$ev/mask/mask.log"
# The mirror run (not image-matched) must reach no WINNER state: a lead only.
if grep -Eq "saved prewin|'main': \(1, 2, 3, " "$ev/versus/probe.log"; then
    echo "versus/probe.log reached a WINNER state" >&2; exit 1
fi

# Contact sheets: the audit (runs made before this change) and the result.
e61=local/evidence/EXP-0061
c56=local/evidence/EXP-0056/checks
r61=$e61/checks/classic-none-clear
cont=$c56/classic-none-continue
py sheets.py states "$ev/classic-states.png" \
    "$r61" "$e61/checks-classic-none.log" clear 1 \
    "$cont" "$c56/checks-classic-cont.log" over 1 \
    "$cont" "$c56/checks-classic-cont.log" cont 2
py sheets.py files "$ev/demo-bison.png" "$r61/clear-f025957.png" \
    "$r61/clear-f026377.png" "$r61/clear-f026737.png" "$r61/clear-f027097.png"
py sheets.py files "$ev/figures.png" "$cont/cont-013.png" "$cont/cont-014.png" \
    "$cont/over-014.png" "$r61/clear-145.png"
# The earlier runs' logs and frames are not pinned; the sheets built from them are.
pin "$ev/classic-states.png" 969e4e6213f9951ab05525277334bb4a9f81a4195be5e85d66adb93984b9b83f
pin "$ev/demo-bison.png" 325ee399d597ff1f3d429b37a83ba3dc68f304e0e6fd97353404172e5259626a
pin "$ev/figures.png" 3b60e53766f7ed8081fb1829e449f7ad9889dd38783283b072fe4f866b4a2dc4
py sheets.py winner "$ev/winner-new.png" "$ev/winner-zoom.png" \
    "$d/classic-none-clear" "$d/classic-none.log" \
    "$d/classic-extram4-clear" "$d/classic-4m.log" \
    "$d/cammy-none-clear" "$d/cammy-none.log"
echo "EXP-0065 reproduced in $ev"

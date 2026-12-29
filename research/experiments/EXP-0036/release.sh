#!/usr/bin/env bash
# Release candidates: 0.1.0 (REL-001, the default), 0.2.0 (REL-003, EXP-0085),
# 0.3.0 (REL-004, EXP-0087), 0.4.0 (REL-005, EXP-0097), and the test discs 0.5.0
# (REL-006, EXP-0102), 0.6.0 (REL-007, EXP-0104), 0.7.0 (REL-008, EXP-0108), 0.7.1
# (REL-010, EXP-0110), 0.7.2 (REL-011, EXP-0113), 0.7.3 (REL-012, EXP-0116), 0.7.4
# (REL-013, EXP-0118), 0.7.5 (REL-014, EXP-0120), 0.7.6 (REL-015, EXP-0122),
# 0.7.7 (REL-016, EXP-0126), 0.7.8 (REL-017, EXP-0139) and 0.7.9 (REL-018, EXP-0144). From
# 0.7.2 on, ALPHA2_TRACK1 is needed too: the path of Track 1 of the 1996 Saturn Alpha 2,
# for its pictures. The
# partner code has changed since 0.4.0 and each test disc, so their build stage works only
# from their own commits: 0.4.0 68d6ea8, 0.5.0 f5795c7, 0.6.0 79e0ecf, 0.7.0 e5c5f4b,
# 0.7.1 fd90db4, 0.7.2 a37d511, 0.7.3 673eeab, 0.7.4 1167b34, 0.7.5 9391809, 0.7.6
# and 0.7.7 6301227, 0.7.8 f060e10. EXP-0145 turned Gen's theme, so 0.1.0, 0.2.0, 0.3.0 and 0.7.9 build
# from 6796454. The other stages work from here (EXP-0109).
# usage: [RELEASE=0.4.0] release.sh [STAGE ...]
# Run stages once in order, in a fresh build tree.
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
version=${RELEASE:-0.1.0}
stem=alpha_2_gold_ultimate
case "$version" in
    0.1.0)
        exp=EXP-0036
        options=(--cammy-demo skip --start-cycle off --ending-pace stock)
        target=7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136
        zip_hash=8ef518ebf0df4f846d09133acfdda4fc17a7e5b54a6fc03c39d94bf991a52548
        ;;
    0.2.0)
        exp=EXP-0085
        options=(--cammy-demo final --colours off --start-cycle off --ending-pace stock) # colours came later (CAM-021)
        target=384e15116286a6822bd6b0a83a042266bc8141a1b841ba7e44ddeafc5a91d1b9
        zip_hash=9ba2ed7fe803183cb1539ff55b99e19cac24bd62952bcea7a9e22cda74705b46
        ;;
    0.3.0)
        exp=EXP-0087
        options=(--cammy-demo final --colours on --map-side off --start-cycle off --ending-pace stock) # CAM-038 came later
        target=2fdc8f135e07f05e98904204e07073581a5b99524051fea419d69a015a4bf8c7
        zip_hash=d009681fb49d6b3ff7e26df4c7aa503f94fb8b6548bf12bfeb83cd94dd4e4917
        ;;
    0.4.0)
        exp=EXP-0097
        options=(--cammy-demo final --colours on --dramatic on --start-cycle off --ending-pace stock)
        target=d1b778ab7b093dcd99ee566be905e88523f9db1c5cd7c4c897759f2b3b915078
        zip_hash=a538523f6274be5c422a93f16c216ef99f1234677ef3637a0272c38332e4032a
        ;;
    0.5.0)
        exp=EXP-0102
        options=(--cammy-demo final --colours on --dramatic course --start-cycle off --ending-pace stock)
        target=44795c0e07c508b7b27635a9adb1885dfe8d9b4584cc74254c5d4cd130cf85ff
        zip_hash=134c4914c410d5f105524f4ea57a5a064f9c5db00797706c5c98ae58c84dc193
        ;;
    0.6.0)
        exp=EXP-0104
        options=(--cammy-demo final --colours on --dramatic talk --start-cycle off --ending-pace stock)
        target=7ebac72ec2e340c65e3874ee2d5fb013e1786f14d09c3151c84a173384b2c1d6
        zip_hash=07f4b8e49a1b7d57cda7bf4670db648eab3cc81b90f9b0a73e91445bafb64b53
        ;;
    0.7.0)
        exp=EXP-0108
        options=(--cammy-demo final --colours on --dramatic talk)
        target=a8cbb596ccf8a337849aa8ad7b8258b1a306fb9c2d76f7c35667bf21c74e38a5
        zip_hash=1028843a3f7ec6a392d8ace575004de29178b8f67625a3d1bfd6f1575d06526e
        ;;
    0.7.1)
        exp=EXP-0110
        options=(--cammy-demo final --colours on --dramatic talk)
        target=27a035c2afa7e52d40981a2fd03a6d73d89478099df30fa52a6ae6ea68be097c
        zip_hash=PENDING # not packaged
        ;;
    0.7.2)
        exp=EXP-0113
        gallery=${ALPHA2_TRACK1:?the path of Track 1 of the 1996 Saturn Alpha 2}
        options=(--cammy-demo final --colours on --dramatic talk --gallery "$gallery")
        target=eea36dec98737f5c26756b2e0851a4199194c689be85f5d35f3a2d9ad1b75338
        zip_hash=PENDING # not packaged; a patch would carry the pictures (GAL-001)
        ;;
    0.7.3)
        exp=EXP-0116
        gallery=${ALPHA2_TRACK1:?the path of Track 1 of the 1996 Saturn Alpha 2}
        options=(--cammy-demo final --colours on --dramatic talk --gallery "$gallery")
        target=4319ef2b04d851af7b96482789ae927d1e10ffad2994ea1a00b79c98c6313730
        zip_hash=PENDING # as 0.7.2
        ;;
    0.7.4)
        exp=EXP-0118
        gallery=${ALPHA2_TRACK1:?the path of Track 1 of the 1996 Saturn Alpha 2}
        options=(--cammy-demo final --colours on --dramatic talk --gallery "$gallery")
        target=9dc24491b7a2e3ecfeeec9bea7e05977effeabb9fcba12868e14fc0a63e1cca2
        zip_hash=PENDING # as 0.7.2
        ;;
    0.7.5)
        exp=EXP-0120
        gallery=${ALPHA2_TRACK1:?the path of Track 1 of the 1996 Saturn Alpha 2}
        options=(--cammy-demo final --colours on --dramatic talk --gallery "$gallery")
        target=7bbbd33184eec0bedf023a59d7656530f0191fa16a0e21a07fcb28f420fa36dd
        zip_hash=PENDING # as 0.7.2
        ;;
    0.7.6)
        exp=EXP-0122
        gallery=${ALPHA2_TRACK1:?the path of Track 1 of the 1996 Saturn Alpha 2}
        options=(--cammy-demo final --colours on --dramatic talk --gallery "$gallery")
        target=3996a872470a5555c68ff49479c690f0c48cff9b66186e08848fabbf184519d2
        zip_hash=PENDING # as 0.7.2
        ;;
    0.7.7)
        exp=EXP-0126
        gallery=${ALPHA2_TRACK1:?the path of Track 1 of the 1996 Saturn Alpha 2}
        options=(--cammy-demo final --colours on --dramatic talk --gallery "$gallery" --branding ultimate)
        target=fed3887fa4763101b81506c8327332eb95b26631f405df42ffb3887db0decebb
        zip_hash=PENDING # as 0.7.2
        ;;
    0.7.8)
        exp=EXP-0139
        gallery=${ALPHA2_TRACK1:?the path of Track 1 of the 1996 Saturn Alpha 2}
        options=(--cammy-demo final --colours on --dramatic talk --gallery "$gallery" --branding ultimate)
        target=428830b97ea91769e4e3fab04518babc4341f0292c99d800d6aab6c38a9b3354
        zip_hash=PENDING # as 0.7.2
        ;;
    0.7.9)
        exp=EXP-0144
        gallery=${ALPHA2_TRACK1:?the path of Track 1 of the 1996 Saturn Alpha 2}
        options=(--cammy-demo final --colours on --dramatic talk --gallery "$gallery" --branding ultimate)
        target=2797e917b5f1211177b2098599b789bcf10d0b4d35abc548909bfaba401348f5
        zip_hash=PENDING # as 0.7.2
        ;;
    *) echo "Unknown release: $version" >&2; exit 2 ;;
esac
disc="Street Fighter Collection (USA) (Disc 2)"
track="$disc (Track 1).bin"
zip_source=${GOLD_SOURCE_ZIP:-$HOME/Downloads/alpha_2_base/$disc.zip}
out="$repo/build/$exp"
rel="$repo/build/release"
record="release/${stem}_v$version.json"
package="$rel/v$version/${stem}_${version}_xdelta.zip"
mkdir -p "local/evidence/$exp" "$out" "$rel"
ev=$(mktemp -d "local/evidence/$exp/run.XXXXXXXX")
echo "Logs: $ev"

verify() {
    ./invenv.sh python -B - "$1" "$2" <<'PY'
import sys
from pathlib import Path
from tools.disc.make_patch import sha256_file
path, expected = Path(sys.argv[1]), sys.argv[2]
actual = sha256_file(path)
print(actual, path)
if actual != expected:
    sys.exit(f"expected {expected}")
PY
}

build() {
    local name=$1; shift
    ./invenv.sh python -B -m research.experiments.EXP-0027.build_combined \
        local/disc_images/saturn_gold_us "$out/$name" \
        local/evidence/EXP-0003/track1-files.json \
        local/evidence/EXP-0005/final-isolated/run.wav \
        local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
        "${options[@]}" "$@" > "$ev/build-$name.log" 2>&1
}

stage_build() {
    ./invenv.sh python -B -m tools.release.check_inputs
    [[ -f ../night_warriors_deluxe/tools/sh2/asm.py ]] || {
        echo "Missing Night Warriors Deluxe assembler" >&2; return 1
    }
    [[ -f ../sor_collection_saturn/tools/disc/iso_to_bin.py ]] || {
        echo "Missing sor_collection_saturn sector encoder" >&2; return 1
    }
    [[ ! -e $out/release && ! -e $out/prototype ]] || {
        echo "Use fresh release and prototype paths" >&2; return 1
    }
    build release
    verify "$out/release/$track" "$target"
    local status=0
    build prototype --layout prototype || status=$?
    [[ $status == 1 && ! -e $out/prototype ]] || return 1  # bash 3.2 set -e skips [[ ]]
    grep -aF 'Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3' "$ev/build-prototype.log"
}

stage_patch() {
    local folder patches="$rel/v$version-patch"
    mkdir "$patches"
    ./invenv.sh python -B -m tools.disc.make_patch --built-dir "$out/release" \
        --expect "$target" --stem "$stem" --out-dir "$patches" \
        --record "$patches/generated.json"
    xdelta3 printhdr "$patches/$stem.Track1.xdelta"
    for folder in "v$version" "v$version-again"; do
        mkdir "$rel/$folder"
        ./invenv.sh python -B -m tools.release.make_zips "$version" "$rel/$folder" \
            --record "$record" --patches "$patches"
    done
    cmp "$package" "$rel/v$version-again/${package##*/}"
    verify "$package" "$zip_hash"
}

stage_fresh() {
    [[ -f $zip_source ]] || { echo "Missing source ZIP" >&2; return 1; }
    verify "$zip_source" 0f8b03f48421219441e40ca233db984470218c5f3222f74e0ad379556b455979
    mkdir "$out/fresh"
    unzip -q "$zip_source" -d "$out/fresh"
    verify "$out/fresh/$track" 75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9
    verify "$out/fresh/$disc (Track 2).bin" 77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2
    verify "$out/fresh/$disc.cue" a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345
}

stage_check() {
    verify "$package" "$zip_hash"
    ./invenv.sh python -B -m tools.release.check_zips "$version" "$rel/v$version" \
        "$out/roundtrip" --record "$record" --source-dir "$out/fresh"
    local name
    for name in "$track" "$disc (Track 2).bin" "$disc.cue"; do
        cmp "$out/release/$name" "$out/roundtrip/disc/$name"
    done
}

stage_faults() {
    verify "$package" "$zip_hash"
    ./invenv.sh python -B -m tools.release.check_faults "$out/fresh" \
        "$out/roundtrip/package/$stem.Track1.xdelta" "$out" --record "$record"
}

(( $# )) || set -- build patch fresh check faults
for stage in "$@"; do
    case "$stage" in
        build|patch|fresh|check|faults) ;;
        *) echo "Unknown stage: $stage" >&2; exit 2 ;;
    esac
    printf '== %s\n' "$stage"
    "stage_$stage" 2>&1 | tee "$ev/$stage.log"
done

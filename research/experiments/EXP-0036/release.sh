#!/usr/bin/env bash
# REL-001: build the release candidate, make the xdelta package, and apply it
# to a fresh copy of the pinned source.
#   usage: release.sh [build|patch|fresh|check|faults]...   (default: all, in order)
#   build   default image through the combined builder (must be the QA-001
#           hash) and the INT-001 design-review failure case (--layout
#           prototype: exit 1, no output)
#   patch   tools.disc.make_patch, then tools.release.make_zips twice
#   fresh   extract the original ZIP into a new folder (GOLD_SOURCE_ZIP)
#   check   tools.release.check_zips on the fresh copy, then cmp with the build
#   faults  apply the package's patch to wrong inputs; each must fail
set -uo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$repo"
version=0.1.0
stem=alpha_2_gold_ultimate
target=7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136
disc="Street Fighter Collection (USA) (Disc 2)"
zip_source=${GOLD_SOURCE_ZIP:-$HOME/Downloads/alpha_2_base/$disc.zip}
ev="$repo/local/evidence/EXP-0036"
out="$repo/build/EXP-0036"
rel="$repo/build/release"
record="release/${stem}_v$version.json"
package="$rel/v$version/${stem}_${version}_xdelta.zip"
mkdir -p "$ev"

# The release keeps the EXP-0026 demo skip (--cammy-demo skip) so the v0.1.0
# image reproduces byte for byte; an option given in "$@" comes after it.
build() {
    local name=$1; shift
    rm -rf "${out:?}/$name"
    ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
        -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
        "$out/$name" local/evidence/EXP-0003/track1-files.json \
        local/evidence/EXP-0005/final-isolated/run.wav \
        local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
        --cammy-demo skip "$@" \
        > "$ev/build-$name.log" 2>&1
    printf '%s exit %s output %s\n' "$name" "$?" \
        "$([[ -e $out/$name ]] && echo present || echo absent)"
}

stage_build() {
    build release
    build prototype --layout prototype
    grep -a '^Conflict' "$ev/build-prototype.log"
    shasum -a 256 "$out/release/"*
}

stage_patch() {
    rm -rf "$rel/v$version" "$rel/v$version-patch" "$rel/v$version-again"
    ./invenv.sh python -B -m tools.disc.make_patch --built-dir "$out/release" \
        --expect "$target" --stem "$stem" --out-dir "$rel/v$version-patch" \
        --record "$record" || return
    xdelta3 printhdr "$rel/v$version-patch/$stem.Track1.xdelta"
    for folder in "v$version" "v$version-again"; do
        ./invenv.sh python -B -m tools.release.make_zips "$version" "$rel/$folder" \
            --record "$record" --patches "$rel/v$version-patch" || return
    done
    cmp "$package" "$rel/v$version-again/${package##*/}" && echo "zip reproducible"
    rm -rf "$rel/v$version-again"
    unzip -l "$package"
}

stage_fresh() {
    shasum -a 256 "$zip_source"
    rm -rf "$out/fresh"
    mkdir -p "$out/fresh"
    unzip -q "$zip_source" -d "$out/fresh" && shasum -a 256 "$out/fresh/"*
}

stage_check() {
    ./invenv.sh python -B -m tools.release.check_zips "$version" "$rel/v$version" \
        "$out/roundtrip" --record "$record" --source-dir "$out/fresh"
    echo "check_zips exit $?"
    local name
    for name in "$out/release/"*; do
        cmp "$name" "$out/roundtrip/disc/${name##*/}" && echo "equal: ${name##*/}"
    done
    shasum -a 256 "$out/fresh/"*   # the fresh copy is unchanged
}

# Apply PATCH to SOURCE; report the exit status and any output left behind.
fault() {
    local label=$1 source=$2 patch=$3 result="$out/fault/out-$1.bin"
    rm -f "$result"
    xdelta3 -d -f -s "$source" "$patch" "$result" > "$ev/fault-$label.log" 2>&1
    printf '%s: exit %s; %s; output %s\n' "$label" "$?" \
        "$(tr '\n' ' ' < "$ev/fault-$label.log")" \
        "$([[ -e $result ]] && { wc -c < "$result" | tr -d ' '; shasum -a 256 "$result" | cut -c1-64; } | tr '\n' ' ' || echo absent)"
    rm -f "$result"
}

stage_faults() {
    local patch="$out/roundtrip/package/$stem.Track1.xdelta"
    local track="$disc (Track 1).bin"
    rm -rf "$out/fault"
    mkdir -p "$out/fault"
    # 1. The already patched Track 1 (the patch applied twice).
    fault patched-twice "$out/roundtrip/disc/$track" "$patch"
    # 2. The untouched Track 1 with one stock byte inverted (sector 100,000).
    cp "$out/fresh/$track" "$out/fault/one-byte.bin"
    python3 - "$out/fault/one-byte.bin" <<'PY'
import sys
with open(sys.argv[1], "r+b") as track:
    track.seek(100_000 * 2352 + 16)
    byte = track.read(1)
    track.seek(-1, 1)
    track.write(bytes([byte[0] ^ 0xFF]))
    print(f"one-byte: offset {track.tell() - 1} {byte.hex()} -> {byte[0] ^ 0xFF:02x}")
PY
    fault one-byte "$out/fault/one-byte.bin" "$patch"
    # 3. Track 2 as the source.
    fault track2 "$out/fresh/$disc (Track 2).bin" "$patch"
    # 4. The right source with a damaged patch (one byte inverted mid-file).
    python3 - "$patch" "$out/fault/damaged.xdelta" <<'PY'
import sys
data = bytearray(open(sys.argv[1], "rb").read())
data[len(data) // 2] ^= 0xFF
open(sys.argv[2], "wb").write(data)
print(f"damaged-patch: offset {len(data) // 2} inverted")
PY
    fault damaged-patch "$out/fresh/$track" "$out/fault/damaged.xdelta"
    rm -rf "$out/fault"
}

(( $# )) || set -- build patch fresh check faults
for stage in "$@"; do
    printf '== %s\n' "$stage"
    "stage_$stage" 2>&1 | tee "$ev/$stage.log"
done

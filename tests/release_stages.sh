#!/usr/bin/env bash
# Verify stage exit propagation against a disposable driver, without disc inputs.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
mkdir -p "$root/build"
test_dir=$(mktemp -d "$root/build/release-stages.XXXXXXXX")
script=research/experiments/EXP-0036/release.sh
mkdir -p "$test_dir/project/${script%/*}" "$test_dir/night_warriors_deluxe/tools/sh2" "$test_dir/sor_collection_saturn/tools/disc"
cp "$root/$script" "$test_dir/project/$script"
cd "$test_dir/project"
touch ../night_warriors_deluxe/tools/sh2/asm.py ../sor_collection_saturn/tools/disc/iso_to_bin.py
export GOLD_SOURCE_ZIP="$PWD/fixture.zip"
touch "$GOLD_SOURCE_ZIP"
cat > invenv.sh <<'SH'
#!/usr/bin/env bash
# The first command of any stage can fail, including the verifier in a pipeline.
if [[ $MODE == fail ]]; then exit 17; fi
if [[ "$*" == *"--layout prototype"* ]]; then
    if [[ $MODE == unrelated ]]; then echo "unrelated error"; exit 1; fi
    echo "Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3"
    if [[ $MODE == output ]]; then mkdir build/EXP-0036/prototype; fi
    if [[ $MODE == success ]]; then exit 0; fi
    exit 1
fi
exit 0
SH
chmod +x invenv.sh

for stage in build patch fresh check faults; do
    status=0
    MODE=fail bash "$script" "$stage" invalid > "$stage.log" 2>&1 || status=$?
    [[ $status == 17 ]] || { cat "$stage.log"; exit 1; }
done
MODE=conflict bash "$script" build
mv ../sor_collection_saturn ../absent
if MODE=conflict bash "$script" build > missing.log 2>&1; then
    echo "Unexpected pass without the sector encoder" >&2
    exit 1
fi
grep -F "Missing sor_collection_saturn sector encoder" missing.log
mv ../absent ../sor_collection_saturn
for mode in unrelated success output; do
    if MODE=$mode bash "$script" build; then
        echo "Unexpected pass for $mode" >&2
        exit 1
    fi
done
echo "Release stage checks passed"

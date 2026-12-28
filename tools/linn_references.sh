#!/bin/bash
# Run from the checkout root. Inputs and outputs stay local.
set -eu
out=build/linn-shore-leave-F
impact=build/linn-impact
echo "e95bf88695211b8dad40340f4561a3f7bb08f05228eeb7e94af80dfff877bbba  $impact/originals/F.png" | shasum -a 256 -c -
echo "2230b992f1cdf95f9c8871a877d50dcc291be02848090144fa685bc573a8660c  $impact/proof/F.png" | shasum -a 256 -c -
mkdir -p "$out"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
rom=local/references/arcade/avsp.zip
echo "b427b63e7878522ce065a0b5b44ad9ca72ae6e39fa803e96ddda28ed305651ea  $rom" | shasum -a 256 -c -
./invenv.sh python research/experiments/EXP-0127/avsp_decode.py "$rom" "$work"
boot=local/evidence/EXP-0127/boot
gold=build/endings/stills
pool=local/evidence/EXP-0100/kens/kens2.png
: > "$out/sources.sha256"
extract() {
    shasum -a 256 "$2" >> "$out/sources.sha256"
    ffmpeg -nostdin -loglevel error -y -i "$2" -vf "format=rgb24,$3,scale=iw*4:ih*4:flags=neighbor,format=rgb24" "$work/$1.png"
}
extract face "$boot/1900.png" crop=95:52:15:158
extract intro "$boot/1300.png" crop=104:100:220:76
extract uniform "$work/frames-00.png" crop=72:96:44:32
extract F "$impact/proof/F.png" null
extract pool "$pool" crop=150:60:105:142
extract lab "$gold/0A-M. Bison-02.png" null
extract dawn "$gold/03-Charlie-01.png" null
extract guests "$gold/01-Ken-05.png" null

sed -i '' "s|$work/|EXP-0127-decoder/|g" "$out/sources.sha256"
pack() {
    dir="$out/$1"
    shift
    mkdir -p "$dir"
    n=0
    for name in "$@"; do
        n=$((n+1))
        cp "$work/$name.png" "$dir/0$n-$name.png"
    done
    awk -v target="### ${dir##*/} " 'index($0,target)==1 {found=1} found && /^```/ {if (printing) exit; printing=1; next} printing' docs/linn_ending_prompts.md > "$dir/prompt.txt"
    test -s "$dir/prompt.txt"
}
pack 01 lab face intro uniform F
pack 03 dawn face guests uniform F
pack 04 guests face pool F

# Preserve the original generation inputs, including the original lab scale.
n=0
for name in base casing sparks lab identity; do
    n=$((n+1))
    cp "$impact/inputs/0$n.png" "$work/$name.png"
done
pack 02 base casing sparks lab identity
cmp "$impact/F.txt" "$out/02/prompt.txt"
mkdir -p "$out/selected"
cp "$impact/originals/F.png" "$out/selected/"
cp docs/linn_{art_profile,ending_prompts,arcade_script}.md "$out/"
sed -i '' 's|../build/linn-shore-leave-F/||g' "$out/linn_ending_prompts.md"
cat > "$out/README.txt" <<'EOF'
Shore Leave · F selected
Generate 01, 03 and 04 separately. Start a fresh session per picture.
Attach the numbered PNGs from one folder in order and paste its prompt.txt.
Use a single opaque landscape image at 12:7. Record model, settings and seed.
The last numbered PNG shows F at 4× native scale for likeness.
Use the first reference to judge the disc finish at 192 × 112.
02 is an optional reproduction test only. Its fourth image sets the finish.
The untouched selected artwork is in selected/F.png.
The accompanying project notes include links to local research outside this ZIP.
EOF
(cd "$out" && shasum -a 256 selected/F.png 0?/*.png 0?/prompt.txt > contents.sha256 &&
    zip -q -FS ../linn-shore-leave-F.zip selected/F.png 0?/*.png 0?/prompt.txt README.txt *.md *.sha256)

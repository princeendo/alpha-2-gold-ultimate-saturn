#!/bin/bash
# Run from the checkout root. Inputs and outputs stay local.
set -eu
out=build/linn-shore-leave-selected
impact=build/linn-impact
fourth=build/linn-04DB3
echo "440619bdaf7f05fd07da5640a654c3f4d12ee8cbdc4f9bdbed321e81c73ec2d7  $fourth/04DB3-D.png" | shasum -a 256 -c -
echo "565f2e50880243f5fe5a4c54187bbae548a0546af831d2a47dd0b30a295d657a  $fourth/proof/04DB3-D.png" | shasum -a 256 -c -
third=build/linn-03D-edit
echo "506a6d5103647df14b9e0c098239d6f91e21875b614d62ae525dcf411544eddb  $third/03D2.png" | shasum -a 256 -c -
echo "158b24fbd32ed30a0ebfdc38cfe12eb9c8648d4f2e4b7ae832ee98291e82a2eb  $third/proof/03D2.png" | shasum -a 256 -c -
edit=build/linn-01D-edit
echo "a8b829b877b046a9b43a252926a5e3224145529b2e439df57f3c756ef787198d  $edit/01D2.png" | shasum -a 256 -c -
echo "20c017ce816d21a112b1f70940564b83515b4900fa8c211eb4d4aac8c190d016  $edit/proof/01D2.png" | shasum -a 256 -c -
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
extract 01D2 "$edit/proof/01D2.png" null
extract 03D2 "$third/proof/03D2.png" null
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
pack 03 dawn face guests 01D2 F
extract 04DB3-D "$fourth/proof/04DB3-D.png" null
pack 04 guests face pool F 03D2 04DB3-D
mkdir -p "$out/04-edit"
cp "$fourth"/pass2/{01-base.png,02-fabric.png,prompt.txt} "$out/04-edit/"

# Preserve the original generation inputs, including the original lab scale.
n=0
for name in base casing sparks lab identity; do
    n=$((n+1))
    cp "$impact/inputs/0$n.png" "$work/$name.png"
done
pack 02 base casing sparks lab identity
cmp "$impact/F.txt" "$out/02/prompt.txt"
mkdir -p "$out/selected"
cp "$fourth/04DB3-D.png" "$third/03D2.png" "$edit/01D2.png" "$impact/originals/F.png" "$out/selected/"
cp docs/linn_{art_profile,ending_prompts,arcade_script}.md "$out/"
sed -i '' 's|../build/linn-shore-leave-selected/||g' "$out/linn_ending_prompts.md"
cat > "$out/README.txt" <<'EOF'
Shore Leave · Selected artwork in order: 01D2, F, 03D2, 04DB3-D.
For generator comparisons, attach the numbered PNGs from one folder in order
and paste its prompt.txt. Use a fresh session and record model, settings and seed.
01 and 04 are reconstruction briefs. 02 preserves the F run. 03 predates the Charlie edit.
04 image 6 is the approved pose. For the exact last edit use 04-edit alone.
Project notes include local research links outside this ZIP.
EOF
(cd "$out" && shasum -a 256 selected/*.png 0?/*.png 0?/prompt.txt 04-edit/* > contents.sha256 &&
    zip -q -FS ../linn-shore-leave-selected.zip selected/*.png 0?/*.png 0?/prompt.txt 04-edit/* README.txt *.md *.sha256)

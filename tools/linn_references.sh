#!/bin/bash
# Run from the checkout root. Inputs and outputs stay local.
set -eu
out=build/linn-shore-leave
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
extract blade "$work/frames-00.png" crop=160:84:1440:768
extract pool "$pool" crop=150:60:105:142
extract lab "$gold/0A-M. Bison-02.png" null
extract dawn "$gold/03-Charlie-01.png" null
extract guests "$gold/01-Ken-05.png" null
extract turn "$gold/04-Chun-Li-02.png" null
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
pack 01 lab face intro uniform
pack 02 lab face blade uniform turn
pack 03 dawn face intro uniform guests
pack 04 guests face pool
cp docs/linn_{art_profile,ending_prompts,arcade_script}.md "$out/"
(cd "$out" && shasum -a 256 0?/*.png 0?/prompt.txt > contents.sha256 && zip -q -FS ../linn-shore-leave.zip 0?/*.png 0?/prompt.txt *.md *.sha256)

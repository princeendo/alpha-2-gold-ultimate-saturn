# EXP-0067 — Classic Cammy's colours on the VS screen and in the exchanges

Tasks: CAM-032, CAM-028
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

EXP-0065's audit found classic Cammy's roster portrait in the stock blue on
the VS screen and in the pre-fight exchange, next to a green fight sprite
with a red beret. Both screens draw the EXP-0025 roster cells. Static reading
of the stock `0.BIN` (NWD `tools/sh2/disasm.py` at `876cd71`, MIT, unchanged;
the commands are in Reproduction):

- **VS screen.** The object setup `0x0602AB4C` runs once per side. It saves
  three palette banks (`0x0602A4DE`) from `0x6B` (P1) or `0x70` (P2) and copies
  the fighter's 96 bytes for the slot's variant (`+0xCC`) to the banks two
  higher, `0x6D`–`0x6F` or `0x72`–`0x74`. IDs from `0x18` read
  `0x060437A0` + a per-ID word at `0x0604F1AC`; lower ones read VDP1 VRAM.
- **Exchange.** The setup `0x06024528` copies three banks of the human's
  palettes from chunk 3 of the human's `BDMUSxx.PAK` to `0x75`–`0x77` and three of the
  opponent's to `0x78`–`0x7A`, in six written-out calls of the bank copy
  `0x0601B500` (`0x0602486A..0x060248B7`).

In both, the beret shares one palette and its indices 9–15 with the collar
(EXP-0065), so red needs a bank of its own.

Hypothesis: moving the beret cells to a free bank, and letting both loaders
pick classic's colours when the slot's classic mark (`+0x11F` = 1, EXP-0051)
is set, gives classic Cammy her green suit and red beret on both screens and
changes nothing for anyone else.

## Controlled change and prediction

One option, `build_combined.py --portrait-beret` (on by default with
`--select-cue on`), built by [portrait_beret.py](portrait_beret.py).

| Location | Original | Replacement | Purpose |
|---|---|---|---|
| `0.BIN` bus `0x0602486A..0x060248B7` (file `0x1C86A`) | `E605 2D12 E507 480B 64A2 63A2 E606 7320 E507 2A32 480B 6433 E607 62A2 6563 7220 2A22 480B 6423 E608 E507 480B 64D2 63D2 E609 7320 E507 2D32 480B 6433 E60A 62D2 E507 7220 2D22 480B 6423 A01D 0009` | `2D12 E078 01EE 9024 021C 707D 011C 64A2 6023 881E 8B0C 6013 8801 8F04 E320 E360 4300 343C 2A42 343C E60F 480B E507 64A2 EB05 66B3 480B E507 7B01 60B3 8808 8B00 64D2 880B 8BF5 A01F 0009 0009 0009` | The six copies as a loop; for ID `1E` first her beret palette to bank `0x7F` |
| `0.BIN` bus `0x0602ABC8..0x0602AC19` (file `0x22BC8`) | `904B E318 02DC 6BC3 622C 3233 8F19 7B40 9043 05DC D424 655C 4500 702A 02DC 6123 D020 4200 055D 321C 4208 4208 4200 352C D21E 655D 4501 4500 345C 420B 65B3 A008 0009 67B3 D61A 9028 D21A 05DC 655C 420B 64D3` | `904B 05DC 655C D62A E318 3533 8B19 6053 4000 D124 011D D624 361C 883C 8F11 E500 903B 707D 00DC 8801 8F03 E320 D61F E360 4300 2F66 363C 67C3 D21E 420B 64D3 66F6 E500 67C3 D21B 7740 420B 64D3 0009 0009 0009` | The same source choice; for ID `1E` first her beret palette to bank `0x6B` (P2 `0x70`) |
| `0.BIN` bus `0x0602AC74` | `0602 A4B4` | `05C5 AEB0` | Literal only the replaced code used; now the classic colours |
| `0.BIN` bus `0x0600BECC`, `0x0600BED0`, `0x0600BED8`, `0x0600BEDC`, `0x0600BEF4`, `0x0600BF08` | `0607121C`, `06071230`, `060713B4`, `060713C8`, `06071124`, `0148` | `06071228`, `0607123C`, `060713C0`, `060713D4`, `06071130`, `0154` | Six `DEMO_CAVE` literals (one byte differs in each): records and the box offset move up 12 bytes, because the exchange layout has two more 6-byte runs |
| `STDEMO.PAK` `0x2411C` | `0655 0003 000A` | `0655 0000 000A` | Portrait cells 0–10 (the beret's and four without indices 9–15) from palette 3 to 0 |
| `STDEMO.PAK` `0x246B0..0x247EF` | 320 × `FF` | `EXP-0065/winner_beret.py` `classic_blob` | Classic colours, both variants; VDP1 `0x05C5AEB0` on the VS screen |
| `BDMUS1E.PAK` chunk 3 `+0xC0..+0x1FF`, chunk 4 | EXP-0042's palettes and layout | `portrait_beret.py` `demo_colours` and `demo_cells` (first bytes of each run in `changes.log`) | The same colours after her two plain variants; the ten cells of that run in view (the seven beret cells and three without indices 9–15) on palette 10 (bank `0x7F`) |

`changes.log` lists every differing run; no other file on the disc differs.
Plain Cammy's beret bank gets a copy of her second palette, so she draws as
before. The VS copy moves three banks at a time, so for the P2 side bank
`0x71` changes too: that screen does not draw it, and it is one of the banks
the game saves first.

**The banks are free.** Painting one bank magenta at a time over the scoping
image changed no pixel for `0x6B`, `0x70`, `0x71` and `0x7F` on the VS screen
and none for `0x7F` in the exchange; the positive controls `0x6E` (VS) and
`0x76` (exchange) did show. `0x6B` is drawn in the exchange, so the exchange
does not use it. Before the next round `0x6B`, `0x7E` and `0x7F` were back to
the same values as in an unpainted run. This scoping was run by hand
on the EXP-0066 image with a poked mark; only one painted frame was kept
(`scope/tmp.png`, no per-bank results), and
`portraits.py … paint BANK` repeats it.

Prediction: green suit and red beret for a classic P1 or P2 on the VS screen
and for a classic human in the Dhalsim, Shin Akuma and Bison exchanges, with
no cart and 4 MiB; regular Cammy's two banks equal; every other ID's copies
as stock; full runs reach the title.

## Inputs, tool versions, and configuration

| Input | SHA-256 | Bytes |
|---|---|---|
| Stock Track 1 (`local/disc_images/saturn_gold_us/`) | `75207b44…211f60f9` | 472,573,248 |
| `STDEMO.PAK` on it | `a5b53a80…017b3a6e` | 309,248 |
| `0.BIN` on it | `01f65b36…bf64537d` | 291,368 |
| `EXP-0027/build_combined.py` | `09f3bf80…575d8495` | 34,804 |
| `portrait_beret.py` (as run) | `306b99af…621ccf24` | 9,627 |
| `build.sh` (as run) | `1458377f…3b59f77d` | 898 |
| `portraits.py` (as run) | `37687b46…de7ea144` | 5,134 |
| `equivalence.py` | `f5649062…872c2b9b` | 4,904 |
| `check_banks.py` | `6bbc1493…fa584923` | 3,388 |
| `changes.py` | `c425b16a…cfa976b5` | 1,283 |
| `select.sh`, `shots.sh` (as run), `legs.sh` (as run) | `61e418a1…e4a933fa`, `6c40f217…1ba57a41`, `97900f89…fb7a4125` | 809, 1,522, 1,490 |

The builder's other inputs, the BIOS, the Mednafen 1.32.1 agent build and the
emulator profile are EXP-0066's, unchanged. Reused, read-only and unchanged:
the NWD assembler, disassembler and Mednafen agent client (`876cd71`, MIT) and
`sor_collection_saturn` (`c7432fd8`, MIT). Python 3.13.13 through uv 0.11.7
(`numpy` 2.5.5, `scipy` 1.18.1, `pillow` 13.0.0), system Python 3.15.3 for the
disassembler, Apple clang 21.0.0, SDL2 2.32.74, macOS 26.7.3. Every run goes
through EXP-0025 `launch.sh`: isolated profile, dummy SDL, `-sound.volume 0`.
Run date 2026-12-21.

After the runs, review round 15 changed four scripts. `launch.sh` now fails
when Mednafen does not start, and `check_banks.py` and `changes.py` got stricter
checks (wrong marks, missing portraits, missing files); both were rerun with the same results. Round 17 made
`check_banks.py` require the beret bank on the VS screen too, and round 21 the
green sweater (hash above; rerun on the image's logs, all pass). Round 18 made `changes.py` refuse empty folders (round 22: comment only),
and `arcade_run.py` fail without a roster or with the wrong Cammy. Round 19
made `equivalence.py` check the slot that the VS copy gets (hash above; rerun, same
counts). Round 24 made `shots.sh` fail when a log lacks its VS or exchange shot (now
`0b75600d…0a78716d`, 1,696 B) and `portraits.py` refuse unknown words (now
`1212ed2e…04bff595`, 5,309 B). Round 25 corrected a byte count in the docstring of
`portrait_beret.py` (now `230ffaa2…7c95a555`, 9,627 B; same code). `shots.sh` and `portraits.py` were run once more with no cart, in `shots-r24/`
(`check_banks.py` passes) and, on the control, `shots-control-r24/`. Round 26 made
`legs.sh clear` require the ending (now `8b1459df…0f26da57`, 1,582 B; all kept clear logs show it). In
`build_combined.py` (hash above: as built) one error message now names the
option that was given.
EXP-0068 then added `--figure-colours` to the builder and `--figure-colours off`
to `build.sh` (then `f80745ec…84f72fdd`, 946 B; with EXP-0069's
`--pose-berets off` `1678cc4a…1755f75b`, 982 B; with EXP-0070's and EXP-0071's `--classic-ending off --ending-palettes off` now
`279df2b4…5ecf0307`, 1,074 B, rerun on 2026-12-22: both images reproduced); its control
build reproduces this image. `figures/` holds one screenshot, VDP1 dump and work-RAM dump each of
the continue and name-entry screens, taken by hand for EXP-0068.

## Procedure and exact commands

Commands are in [Reproduction](#reproduction).

1. `build.sh` builds the image and the control (`--portrait-beret off`).
2. `equivalence.py` runs the stock and built code in the unit tests' SH-2
   model for every ID, variant, mark and side.
3. Cold boot and select classic and regular Cammy, P1, with X; win every round
   to the title (`observe.py`, no cart: both; 4 MiB: classic).
4. `shots.sh` captures, from round one of those runs, the next VS screen, a
   poked CPU Cammy opponent with and without the classic mark, and the Dhalsim
   exchange (human `+0xE4` poked to 5); on the image with no cart and 4 MiB,
   and on the control.
5. `legs.sh final` captures classic's Shin Akuma and Bison exchanges (human
   `+0xE6` poked to 3 and 0).
6. `check_banks.py` compares the captured palette banks with the design.

As in EXP-0066, rounds are won by debugger writes of the CPU's life and the
round timer, not by play. In steps 4 and 5 the named pokes choose the next
opponent; step 3 has none.

## Observed result and evidence

- **Build.** Image Track 1 `6f7d429e…942834c1`; control
  `9426e594…45ed89b1`, the EXP-0066 image. They differ in sectors 37, 87, 99,
  3449, 200944 and 200946 (`0.BIN`, `STDEMO.PAK`, `BDMUS1E.PAK`).
- **Other fighters.** `equivalence.py`: 1,488 cases of other IDs equal, 16
  Cammy cases as designed. With stock in both places it stops at Cammy, as it
  should.
- **Colours.** `check_banks.py`: all 56 Cammy portraits in the image's logs
  match, with no cart and with 4 MiB; the control's logs fail it. It also
  fails a log with the wrong marks or without the expected portraits.
- **By eye.** Classic is green with a red beret on the VS screen as P1 and as
  P2 (`classic-vs.png`, `p2classic-vs.png`) and in the Dhalsim, Shin Akuma and
  Bison exchanges (`rival-demo1.png`, `shin-demo4.png`, `bison-demo3.png`).
  Regular Cammy is blue (`cammy-vs.png`), and green with a green beret in her
  second variant (`p2cammy-vs.png`). The control's classic is blue
  (`shots-control/classic-vs.png`).
- **Runs.** All three reached the title with no hit on the exception vectors
  `observe.py` watches: classic, no cart, `05 0d 02 01 09 04 03 0a`; regular,
  no cart, and classic, 4 MiB, both `0d 02 11 04 10 05 03 14 0a`.
- **Classic Cammy meets Shin Akuma.** Those last two runs fought him (`14`)
  before Bison with nothing poked but the round wins (every round was won with
  debugger writes). By eye, classic is green with a red beret in that run's
  Shin Akuma and Bison exchanges (`classic-extram4/clear-f021761.png`,
  `…f021821.png`, `…f025528.png`).
- The game showed no VS screen before the inserted Dhalsim and Shin Akuma
  fights.
- The poked CPU Cammy fight breaks once it is live (black screen, slot bytes
  overwritten) on the image and on the control alike, so that is not this
  change. CPU Cammy is out of scope (Colin, 2026-12-08).

| Evidence (`local/evidence/EXP-0067/`) | SHA-256 | Bytes |
|---|---|---|
| `build/build-image.log` | `3045f377…7abdeffd` | 13,673 |
| `build/build-control.log` | `101c954d…3a707aa5` | 13,584 |
| `build/tracks.sha256` | `4d7bf8fe…c1a86e18` | 286 |
| `changes.log` | `d02ec96a…be96c536` | 1,984 |
| `classic-none/observe.log` | `b0107040…7821e6fd` | 24,078 |
| `cammy-none/observe.log` | `b65ce11d…c75cc2db` | 27,171 |
| `classic-extram4/observe.log` | `7460f0de…76dc8e34` | 26,920 |
| `classic-extram4/clear-f021761.png` | `f94cb486…13e5a023` | 21,134 |
| `classic-extram4/clear-f021821.png` | `cb5963b5…f783257a` | 21,220 |
| `classic-extram4/clear-f025528.png` | `d8e9fc3c…aeb799d5` | 21,454 |
| `classic-none/select.log` | `e019999b…258256e2` | 146 |
| `classic-none/fight1-active.mc0` | `b7b59fe4…3189cf35` | 2,270,406 |
| `cammy-none/select.log` | `01b523e6…9e43df68` | 147 |
| `cammy-none/fight1-active.mc0` | `9a0f9f1d…19b3c69b` | 2,387,387 |
| `select-extram4-classic/select.log` | `b5649c29…ff933042` | 147 |
| `select-extram4-classic/fight1-active.mc0` | `f0fdf2ee…11141813` | 2,394,088 |
| `select-extram4-cammy/select.log` | `7e95721e…86ad1be7` | 147 |
| `select-extram4-cammy/fight1-active.mc0` | `e979c402…941268da` | 2,379,767 |
| `select-control-classic/select.log` | `0f9c930f…fdd9b3d4` | 147 |
| `select-control-classic/fight1-active.mc0` | `ca143bfe…0683b117` | 2,374,947 |
| `select-control-cammy/select.log` | `a25e1572…c3a934fe` | 147 |
| `select-control-cammy/fight1-active.mc0` | `ace22212…c6542401` | 2,387,514 |
| `classic-none/clear-vs03.mc0` | `d1410966…85090395` | 2,295,860 |
| `shots/classic.log` | `85ef959c…8be65a8e` | 3,434 |
| `shots/cammy.log` | `d181a36e…371c3fdc` | 3,425 |
| `shots/p2classic.log` | `bf257f1b…a98433f4` | 3,448 |
| `shots/p2cammy.log` | `b3fef0a9…6eab8032` | 3,439 |
| `shots/rival.log` | `e70e5009…790a39ad` | 15,035 |
| `shots/rivalcammy.log` | `ec5746cf…b201fc75` | 15,027 |
| `shots-extram4/classic.log` | `8c724a1f…8dcfa231` | 3,444 |
| `shots-extram4/cammy.log` | `fc86b721…cda20286` | 3,435 |
| `shots-extram4/p2classic.log` | `bc2ff4f4…d97fbd0e` | 3,476 |
| `shots-extram4/p2cammy.log` | `36edc417…470a81d8` | 3,467 |
| `shots-extram4/rival.log` | `a5dc4dab…dce719cb` | 15,027 |
| `shots-extram4/rivalcammy.log` | `15cbf89d…fad8a9b5` | 15,027 |
| `shots-control/classic.log` | `e372ce66…404ae665` | 3,424 |
| `shots-control/cammy.log` | `331aea54…c969208b` | 3,415 |
| `shots-control/p2classic.log` | `cae519d9…8163e093` | 3,429 |
| `shots-control/p2cammy.log` | `8d90e581…5032f9c5` | 3,420 |
| `shots-control/rival.log` | `c1726c84…e466645c` | 14,956 |
| `shots-control/rivalcammy.log` | `978e2e43…dcbb1b0c` | 14,956 |
| `shots/classic-vs.png` | `3b0f09b5…f39ff141` | 19,982 |
| `shots/cammy-vs.png` | `81367d71…b4cd6356` | 16,896 |
| `shots/p2classic-vs.png` | `19e421ce…dcf0064d` | 23,792 |
| `shots/p2cammy-vs.png` | `825dae15…c4bcbe63` | 24,143 |
| `shots/rival-demo1.png` | `68f14990…af97074c` | 16,908 |
| `shots/rivalcammy-demo1.png` | `c4c49708…117d14d9` | 12,152 |
| `shots-control/classic-vs.png` | `2b3582b3…ccf2df8c` | 22,479 |
| `final/shin.log` | `b604cc4f…b4e85993` | 10,058 |
| `final/bison.log` | `c868d523…2b3eb38e` | 16,761 |
| `final/shin-demo4.png` | `8361762a…5c77fecd` | 21,262 |
| `final/bison-demo3.png` | `a1d7fa6c…ff772a5d` | 21,116 |

[`evidence.tsv`](evidence.tsv) lists path, bytes and SHA-256 of every save state, memory
dump, log and sample table in that folder (written on 2026-12-22, review round 31), and of
`screenshots.tsv` there, which lists every screenshot the same way. To check them:

```sh
awk -F'\t' '{print $3 "  " $1}' research/experiments/EXP-0067/evidence.tsv |
  (cd local/evidence/EXP-0067 && shasum -a 256 -c --quiet)
```

`shots.r1/` holds a superseded first pass (its VS shots were taken during
loading) and `scope/` the scoping run.

## Conclusion and uncertainty

Classic Cammy has her own colours on the VS screen and in all three
exchanges; other fighters' palette copies are unchanged in the model.

- Eight pixels of her right eye share the collar's palette and indices (cell
  12) and turn green, as on the select screen (EXP-0056). Splitting the cell's
  run does not fit in the `STDEMO.PAK` record.
- Not covered: Versus and Training runs, a human P2's exchange (unit tests
  only), her second variant in the exchange (pack bytes only: `BDMUS1E.PAK`
  still holds her first variant's colours for both plain variants, as since
  EXP-0042), 1 MiB and other carts, and a physical Saturn.

## Reproduction

`select.sh`, `shots.sh` and `legs.sh` refuse an existing output folder. Routes
vary from boot to boot; `shots.sh` takes the course byte from `select.log`.

```sh
x=research/experiments/EXP-0067
e=local/evidence/EXP-0067-rerun
mkdir -p "$e"
bash $x/build.sh "$e/build"
for b in image control; do
  ./invenv.sh python -m tools.disc.iso9660 \
    "build/EXP-0067/$b/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
    --extract "build/EXP-0067/$b-files" > /dev/null
done
./invenv.sh python -B $x/changes.py build/EXP-0067/control-files build/EXP-0067/image-files
stock=local/scratch/EXP-0067-stock-files
./invenv.sh python -m tools.disc.iso9660 \
  "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract "$stock" > /dev/null
./invenv.sh python -B $x/equivalence.py "$stock/0.BIN" build/EXP-0067/image-files/0.BIN
for r in 0x06024528:0x060248C0 0x0602A480:0x0602A4DE 0x0602AB4C:0x0602AC94; do
  python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py "$stock/0.BIN" \
    --base 0x06008000 --start "${r%:*}" --end "${r#*:}"
done
row() { sed -n 's/.*course \(..\) route.*/\1/p' "$1/select.log"; }
for leg in "none image none" "extram4 image extram4" "control control none"; do
  read -r n build cart <<< "$leg"
  for f in classic cammy; do bash $x/select.sh "$e/select-$n-$f" $build $cart $f; done
  bash $x/shots.sh "$e/shots-$n" $build $cart "$e/select-$n-classic/fight1-active.mc0" \
    "$(row "$e/select-$n-classic")" "$e/select-$n-cammy/fight1-active.mc0"
done
for leg in "none classic" "none cammy" "extram4 classic"; do
  read -r n f <<< "$leg"
  bash $x/legs.sh clear "$e/clear-$n-$f" $n "$e/select-$n-$f/fight1-active.mc0"
done
# the checkpoint before the final: the live fight before Bison (or Shin Akuma)
before=$(ls -tr "$e"/clear-none-classic/clear-vs*.mc0 | grep -v -e vs14 -e vs0a | tail -1)
bash $x/legs.sh final "$e/final" none "$before"
./invenv.sh python -B $x/check_banks.py "$e"/shots-{none,extram4}/{classic,cammy,p2classic,p2cammy,rival,rivalcammy}.log \
  "$e"/final/{shin,bison}.log
```

The recorded no-cart runs were started by hand with the same `launch.sh`,
`arcade_run.py` and `observe.py` calls as `select.sh` and `legs.sh clear`, in
`classic-none/` and `cammy-none/`.

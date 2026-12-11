# EXP-0059 — Classic Cammy's red beret on the next-battle map (CAM-019)

Task: CAM-019
Status: DONE
Confidence: CONFIRMED in Mednafen (P1, cold-boot Arcade clears, no cart and
4 MiB). Not run on a Saturn: physical sign-off is Colin's.

Plan: [CAM023-TEST hardware plan, CAM-019](../../../docs/superpowers/plans/2026-12-11-cam023-hardware.md#cam-019--next-battle).

## Observation and hypothesis

EXP-0055 and Colin's CAM023-TEST report (D-074): on the next-battle map
classic Cammy's figure has her green suit but a green beret. D-067/D-068:
her suit and beret share colour indices 8–C, and the red beret is an extra
overlay part (EXP-0051) that only fight sprites turn red. Hypothesis: the
map figure is drawn from her own frame data through the same overlay path,
and only EXP-0051's side test keeps the overlay parts in the suit bank.

## Inputs, tool versions, and configuration

- Investigation image: EXP-0054 default, Track 1 `e946180b…ff00` (the save
  states below were taken on it). Mednafen 1.32.1 agent build through
  `EXP-0025/launch.sh` (isolated `gold-us` profile, dummy SDL drivers,
  `-sound.volume 0`), no cart.
- Checkpoints: `map-pre.mc0` = EXP-0055 `classic-none/first-vs01.mc0`
  (`ff65cb79…4dda`) and `cammy-none/first-vs09.mc0` (`b2983e5f…a7d3`), the
  fight before the first map. `EXP-0026/observe.py … 'load map-pre' win
  'until 1.2.4.8'` reaches the map; `map_draw.py save 60` saves `map.mc0`
  (classic `9b4425d4…e23aeab`, plain `b315e09c…d8b73673`).
- Scripts: [map_draw.py](map_draw.py) `04cd838b…6df491fd` (probe),
  [map_shots.py](map_shots.py) `be944646…a818f89c` (acceptance count),
  [map_beret.py](map_beret.py) `16c06e0f…8658caf9` (new dispatcher and
  builder step), `EXP-0027/build_combined.py` `518e1cb2…b7033171`
  (`--map-beret`).

## Task 1: how the map draws her (observation only)

- **Screen.** The map (main state `1.2.4.8`) shows the human's full-body
  figure at the left (`classic/map.png` `e7c13b4c…b447cac7`,
  `cammy/map.png` `eba3f43b…b25b8fe6`). The screen before it, `1.2.3.5`, is
  the WINNER screen; classic's WINNER portrait is the stock blue Cammy
  (`classic/winner.png` `c9466d8b…591a34ab`; not in CAM-019's scope).
- **Parts** (`commands.log`: classic `faad5ee7…69f059f7`, plain
  `e7ef0845…e0b4533a`): 27 normal 16×16 parts, COLR `0x6700` (bank
  `0x70`), VDP1 VRAM `0x53000..0x53F80`, x 8..72, y 97..193.
- **Builder.** A PC log on the general builder entry `0x0601193C` gives
  R4 = `0x060B3C4A`, object R7 = `0x06051134` every frame (one record, no
  animation in 120 frames). The record at `0x060B3C48` is type 4: 27 cells,
  rows `0x060B6044`, runs `068F 06AB 06B0 069D 06AC+2 06A0 0696 06AF 0697
  06AA 0699+1 050E+9 17AF 17B6 17B7`. It is in `PL1E0.Z` (offset `0x11004`
  of the EXP-0058 build), so both forms share it. The object has `+12` = 1
  (replace) and `+13` = `0x10` with colour word `0x6000`, hence bank `0x70`.
- **Colours.** Bank `0x70` is her fight bank: classic has the SUIT greens
  on 8–C (`c735 b2b1 a22c 9188 8108`), plain Cammy the stock blues
  (`fb0c e28c ca08 b184 a100`); every other index is equal.
- **The beret is already there.** Cells `17AF`, `17B6` and `17B7` are
  EXP-0051 overlay cells (≥ `0x1721`). A PC log shows EXP-0051's dispatcher
  B2 (`0x060498DC`) runs for all 27 parts and reaches its side test for the
  three overlays, with `base >> 10` = `0x22`: the map draws her from SRCA
  base `0x8800`, the human's chunk slot (D-058). B2 accepts only `0x2C`
  (P1, `0xB000`) and `0x36` (P2, `0xD800`), so the overlays keep bank `0x70`.
  On the map, bank `0x51` still holds R2 for classic (8–C =
  `801f 801a 8015 8010 800a`).

## Task 2: RAM proof

`map_draw.py poke` on `map.mc0` (`agent.bus_write`, shot 3 frames later):

- `060498E8=8822` (B2's `cmp/eq #0x2C` becomes `#0x22`): classic's beret
  turns red, 38 pixels in box (47,120)–(57,126), nothing else; plain Cammy
  0 pixels changed (`poke-b2-34.png` `e06e8be1…7d8d9d8f`: classic stock,
  classic poked, plain stock, plain poked).
- The whole new dispatcher (below): the same pixels as the one-word poke
  for both forms (`classic/poke-newb2.png` `970656df…6e5efc90`, 0 pixels
  from `poke-b2-34`; plain `1dedef52…3125f7e6`, 0 pixels from stock).
- Fights: three fresh emulator processes from EXP-0055's classic
  `fight1-active.mc0` (`b61f9afd…9fbf`), 30 shots 20 frames apart: stock
  twice and the new dispatcher once. All 30 shots are equal in all three
  passes (`fightgate/`). The same comparison inside one process drifted
  even with no poke, so only fresh-process passes count.

## Change

[map_beret.py](map_beret.py) `dispatcher()` replaces B2 in the same 64-byte
`0.BIN` cave (`0x060498DC..0x0604991B`). It adds the base `0x22` as P1. To
fit, the side is bit 4 of `base >> 10` (`0x2C`, `0x22` → 0; `0x36` → 1;
`& 0x10, >> 2, << 8` gives the `0x400` side stride), and the COLR is
written as two bytes (`(hi & 0xF8) | 0x05`, then `0x10`), which equals
EXP-0051's `(stock & 0xF800) | 0x0510`. For bases `0x2C` and `0x36` the
result is the same as EXP-0051's for every cell, mark and COLR.

- Old: `901b38028b1750f440194009882c8d03e10088368b0fe104d20860134018002c88018b0862c372e660214019c9f8cb054018cb102201000b000917210604f6a3`
- New: `901b38028b1750f440194009882c89038822890188368b0ec91040094018d207002c88018b0762c372e66020c9f8cb052200e0108021000b000917210604f6a3`

32 bytes differ. `build_combined.py --map-beret on` (the default with the
select cue, so with classic Cammy) applies `map_beret.build` to the merged
`0.BIN`; it refuses a `0.BIN` that does not hold EXP-0051's B2.

## Build

```sh
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 --with pillow==13.0.0 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  build/EXP-0059/image local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin > $ev/build-image.log
# control: same with build/EXP-0059/control ... --map-beret off > $ev/build-control.log
```

- Image: Track 1 `3db2328e71a8f41b68a77580d8b58e500d08216426cd0eb0d84a71fba8042ce4`,
  `0.BIN` `0cd7900a…aa95a45` (`build-image.log` `b39895e6…53dc4f73`).
- Control (`--map-beret off`): Track 1 `f2be4cdd…e4d6`, the EXP-0056
  default (`build-control.log` `c886ef13…02a511fb`).
- The two Track 1 files differ in 188 bytes, all in sector 161: the 32
  dispatcher bytes and that sector's EDC/ECC.

## Acceptance

`EXP-0027/cammy_checks.sh` (cold boot, P1, select, win every round to the
title, then 6,000 attract frames) on the image and on the control, six
runs in parallel: classic with no cart and 4 MiB, plain Cammy with no cart.

| Run | Image | Exceptions | Maps | Red beret pixels per map shot | Ending at frame | Log SHA-256 |
| --- | --- | ---: | ---: | --- | ---: | --- |
| Classic, no cart | new | 0 | 7 | 34 in all 42 shots | 42,704 | `33cd01b2…3c880b11` |
| Classic, 4 MiB | new | 0 | 7 | 34 in all 42 shots | 42,454 | `8d4c23d5…a7fa8501` |
| Plain Cammy, no cart | new | 0 | 7 | 0 (blue beret) | 42,392 | `6f6b83da…745fe2c2` |
| Classic, no cart | control | 0 | 7 | 0 (green beret) | 42,163 | `570374cd…1baaf63d` |
| Classic, 4 MiB | control | 0 | 7 | 0 (green beret) | 42,580 | `edcd5153…76d2389c` |
| Plain Cammy, no cart | control | 0 | 7 | 0 (blue beret) | 42,138 | `7ab8e4c1…38f113d4` |

[map_shots.py](map_shots.py) takes every `clear` shot taken while the main
state is `1.2.4.8` (six per map) and counts pixels with red > 150 and
green, blue < 80 in the head box (36,108)–(72,136) (`map-shots.log`
`35b09f29…67ed4d48`; `map-sheet.png` `61a1e63e…ff57c711`, one crop per
map, rows in table order). Every run reached the ending (main state
`2.1.0.0`) and the attract loop.

The runs are not frame-matched: `arcade_run.py` selects with wall-clock
sleeps, so the image and control drew different courses (the three image
runs share one), and the map background animates, so whole-screen diffs
between runs are not meaningful. The matched-frame evidence that only the
beret changes is Task 2's RAM proof (38 pixels, beret box only; plain
Cammy 0) and the fresh-process fight passes (600 frames equal).

## Conclusion and uncertainty

CAM-019 is done in Mednafen: on the next-battle map classic Cammy's beret is
red with the R2 shading, on every map of a full P1 Arcade clear, with no
cart and 4 MiB; plain Cammy's map figure and classic's fight sprites are
unchanged. The fix is data-free: her map figure already contained
EXP-0051's overlay cells, and only the dispatcher's base test changed.

Not covered: P2 as the human (base `0x8800` is read as P1, so a P2 classic
player would keep the green map beret, and a P2 Alpha player while P1's
mark is 1 would get the red one; the harness has no P2 Arcade route);
1 MiB and backup-RAM carts; other screens that draw from base `0x8800`
with Cammy's overlay cells (the WINNER portrait is a separate portrait
record and stays stock blue for classic, see below); a physical Saturn.
Other objects drawn from base `0x8800` change only if they use cells
≥ `0x1721` while P1's classic mark is 1.

Found on the way: classic Cammy's WINNER-screen portrait is stock blue
(suit and beret), like the select screen was before CAM-018.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0059
cue="$PWD/build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2).cue"
P=(./invenv.sh --with pillow==13.0.0 python -B research/experiments/EXP-0059/map_draw.py)
O=(./invenv.sh python -B research/experiments/EXP-0026/observe.py)
for f in classic cammy; do   # map-pre.mc0 copied in as above
  bash research/experiments/EXP-0025/launch.sh $ev/$f "$cue"
  $O $ev/$f map2 4000 'load map-pre' win 'until 1.2.4.8'
  $P $ev/$f save 60
  $P $ev/$f commands > $ev/$f/commands.log
  $P $ev/$f poke stock
  $P $ev/$f poke b2-34 060498E8=8822
  $P $ev/$f poke newb2 060498DC=$(./invenv.sh python -B research/experiments/EXP-0059/map_beret.py | awk '/^new/{print $2}')
done
# Fight passes: one fresh launch.sh process per pass in $ev/fightgate, each
#   $P $ev/fightgate shots fight1-active.mc0 LABEL 30 20 [060498DC=NEW]
```

Mednafen refuses to overwrite a screenshot, so delete an old shot of the
same name first.

Acceptance (after the build above):

```sh
c=research/experiments/EXP-0027/cammy_checks.sh
img="$PWD/build/EXP-0059/image/Street Fighter Collection (USA) (Disc 2).cue"
ctl="$PWD/build/EXP-0059/control/Street Fighter Collection (USA) (Disc 2).cue"
bash $c "$img" $ev/checks none classic > $ev/checks/classic-none.log 2>&1
bash $c "$img" $ev/checks extram4 classic > $ev/checks/classic-4m.log 2>&1
bash $c "$img" $ev/checks none cammy > $ev/checks/cammy-none.log 2>&1
# the same three with "$ctl" and $ev/checks-ctl
./invenv.sh --with pillow==13.0.0 python -B research/experiments/EXP-0059/map_shots.py \
  $ev/map-sheet.png $ev/checks/classic-none-clear $ev/checks/classic-none.log \
  $ev/checks/classic-extram4-clear $ev/checks/classic-4m.log \
  $ev/checks/cammy-none-clear $ev/checks/cammy-none.log \
  $ev/checks-ctl/classic-none-clear $ev/checks-ctl/classic-none.log \
  $ev/checks-ctl/classic-extram4-clear $ev/checks-ctl/classic-4m.log \
  $ev/checks-ctl/cammy-none-clear $ev/checks-ctl/cammy-none.log > $ev/map-shots.log
```

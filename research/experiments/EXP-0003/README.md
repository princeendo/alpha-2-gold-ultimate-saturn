# EXP-0003 — Zangief mirror and mixed animation

- Task `ANI-001`
- Status `DONE`
- Confidence `CONFIRMED` for the displayed poses and disc-file selection below.

## Hypothesis and controls

Stock Gold may select different Zangief animation resources in a mirror
match. Compare P1 Zangief versus P2 Zangief and P2 Rose in two-player
Versus. Both tests use the same China street stage (`STAGE04` in the
read trace), P1 confirm button and palette, default Versus speed, two human
players, Manual for both fighters, and the stock USA Gold disc with no cart.

The spawn-position test was unsuitable for recovery timing. The first
standing heavy punch hit P2 Zangief and missed Rose. For the measured
attacks, back P1 away while P2 stays idle, then repeat with P1 stationary
and P2 backing away. Confirm no hit or block and both life bars intact.
Screen x can differ after movement because the stage camera pans. Align
the P1 sprite horizontally when comparing artwork.

## Inputs and tools

- [Pinned USA Gold disc](../../../references/README.md#sega-saturn-patch-base),
  `T-1222H V1.000`.
- Stock Mednafen 1.32.1, isolated profiles cloned from the EXP-0001
  settings with the same North American BIOS, no cart, and
  `-sound 1 -sound.volume 0`. The timing measurements use the stock
  executable without the disc trace library.
- Mednafen QuickTime video captured at 60000/1001 frames per second.
  Used FFmpeg 9.0.1 and Python 3.13.13 to recover one copy of each native
  fight pixel from the 10560 × 480 recording grid. The 352 × 240 fight
  resolution agrees with the stock screenshot.
- Ran the Night Warriors Deluxe MIT-licensed tool `tools/disc/iso9660.py`
  at revision `876cd71192cd0c6e6df979bf402169d14db3471d` directly, read-only,
  with no changes. Its `--check` run found the expected 200,924 Mode 1
  sectors, valid sector addresses, and the Gold ISO volume ID. All listed
  file extents were readable. Verified the selected file offsets against
  their raw sectors before using the inventory for trace coverage.
- For the separate disc-read check, compiled [disc_reads.c](disc_reads.c)
  with Apple clang 21.0.0. The library logs the offsets and returned byte
  counts of macOS file reads from Track 1 and forwards the same calls.
  Both traced runs reached the intended round and showed the same stage as the
  uninstrumented runs. The trace covered the known `0.BIN` program and
  `STAGE04.PAK` extents in both tests.

## Capture procedure

Start from the [stock title save](../EXP-0001/README.md), use Return to
open Mode Select, go down once, then use J to enter Versus. In the Versus
roster list, press W twice from Ryu to wrap P1 to Zangief. On P2 use Up
twice to select Zangief or nine times to select Rose. Press J and K
respectively to confirm the fighters. Keep the default settings and
press Return at the matchup settings screen. Wait for the first round
to start and save at idle (F5).

Replay each saved round into its own fresh copy of the same isolated
profile. F7 restores the corresponding round save. After about two
seconds hold P1 left for about 360 ms. Save once the camera settles.
For the control run use P2 right for about 450 ms in place of P1 left.
Keep the other player idle after the retreat. Tap I twice at least
2.5 seconds apart, then Q twice at least 3 seconds apart. I is Saturn Z
(standing heavy punch). Q is left shoulder, which invokes the stock
three-punch action and Zangief's Double Lariat. Each tap holds the
button for 140 ms. The private input logs record the actual button times.

```sh
mednafen -force_module ss -sound 1 -sound.volume 0 \
  -ss.region_autodetect 0 -ss.region_default na -ss.cart none \
  -ss.input.port1.gamepad.a 'keyboard 0x0 13' \
  -ss.input.port1.gamepad.z 'keyboard 0x0 12' \
  -ss.input.port1.gamepad.ls 'keyboard 0x0 20' \
  -ss.input.port2.gamepad.a 'keyboard 0x0 14' \
  -ss.input.port2.gamepad.up 'keyboard 0x0 82' \
  -ss.input.port2.gamepad.right 'keyboard 0x0 79' \
  -qtrecord "$recording" "$cue"
```

Use the same command without `-qtrecord` for the disc-read check. Set
`DYLD_INSERT_LIBRARIES` to the dylib compiled below for this invocation
only. Replay each matchup from the shared Versus roster checkpoint and
take a stock screenshot (F9) when the round becomes active.

```sh
evidence=local/evidence/EXP-0003
mkdir -p "$evidence/tracing"
clang -Wall -Wextra -Werror -dynamiclib -O2 \
  -o "$evidence/tracing/disc_reads.dylib" research/experiments/EXP-0003/disc_reads.c
./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py \
  'local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin' \
  --check > "$evidence/track1-files.json"
```

## Displayed poses and timing

The five skin colors isolate P1 in the chosen crops. The checked-in
analyzer hashes the mask of each displayed frame and counts how long
it stays identical. Confirmed the visually different poses against the
full-color frames. Compare from the first non-idle pose through the
last recovery pose. The units are displayed refreshes, so a duration
measured this way excludes any delay before the first visible pose.

| Action | Distinct poses in each pairing | Pose runs in each pairing | Mirror duration | Mixed duration |
| --- | ---: | ---: | --- | --- |
| Standing idle | 8 | Repeating | 4–6 refreshes per complete hold | 4–6 per complete hold |
| Standing heavy punch, P1 retreat | 7 | 7 | 32, 32 refreshes | 33, 33 refreshes |
| Standing heavy punch, P2 retreat | 7 | 7 | 32, 33 refreshes | 32, 33 refreshes |
| Double Lariat, both retreat controls | 12 | 20 | 60 refreshes in all four trials | 60 refreshes in all four trials |

The idle masks match across pairings after aligning the cycle.
Standing heavy punch has visibly different torso placement during the
extended punch and a more upright recovery pose in the mirror. The
one-pose transition back to idle also appears in Double Lariat. It has
the same substitution in both retreat controls. The visual difference
replicates even when P1 never moves before attacking. The tested attacks
show the same number of poses and no repeatable pairing-specific duration
change. Hitbox activation and hitstop remain open.

Individual hold counts for the P1-retreat clips are in refreshes:

| Action | Mirror, first and second trial | Mixed, first and second trial |
| --- | --- | --- |
| Heavy punch | `6 3 2 3 11 5 2` · `6 4 1 3 11 5 2` | `7 3 1 4 10 5 3` · `7 3 2 3 10 5 3` |
| Double Lariat | `3 2 1 2 3 3 2 3 3 3 3 4 4 4 4 4 5 4 1 2` · `3 2 1 2 3 3 2 2 4 3 3 3 5 4 4 4 5 4 1 2` | `3 2 1 2 3 3 2 3 3 3 3 4 4 4 4 4 5 4 1 2` · `3 1 2 2 3 2 3 2 3 4 3 3 4 4 4 4 5 4 2 2` |

To reproduce the original pose counts from the captures, run the following
with `trial` set to `mirror-whiff` or `mixed-whiff`. The other window
start and frame-count pairs are `9.5 130`, `12.5 155`, and `15.5 155`.
Idle uses `39.5 125 170:155:5:65` from the initial `*-probe` captures.

```sh
./invenv.sh python research/experiments/EXP-0003/pose_runs.py \
  "local/evidence/EXP-0003/$trial/run.mov" 7 130 185:155:0:65
```

## Matchup-dependent disc files

For each file, compared its full rounded sector extent from the ISO
directory with the union of the logged Track 1 read intervals. Each
entry below has full extent coverage in the named pairing and zero
coverage in the other. Adjacent files with only read-ahead coverage are
excluded. Both runs read the same `ST04.Z` and `STAGE04.PAK` extents.

| Pairing | File | Start LBA | File bytes |
| --- | --- | ---: | ---: |
| Mirror | `PP10_CHA.BIN` | 7201 | 683076 |
| Mirror | `PL1F0.Z` | 10603 | 115935 |
| Mirror | `PL101.SET` | 24399 | 202752 |
| Mixed | `PL10_CHA.BIN` | 6109 | 592643 |
| Mixed | `PL100.Z` | 9489 | 108043 |
| Mixed | `PL100.SET` | 22630 | 104448 |
| Mixed | `PL09_CHA.BIN` | 4917 | 419803 |
| Mixed | `PL091.Z` | 8917 | 113524 |
| Mixed | `PL090.SET` | 22278 | 104448 |

Gold takes a different resource-loading path for the mirror. It reads
Zangief's larger `PP10_CHA.BIN` in the mirror and `PL10_CHA.BIN` in the
mixed matchup. The companion program and SET files also change. The
matchup-dependent pose substitution is the first target for `MEM-001`.
The exact animation table and the byte ranges used for the substituted
poses remain open. Disc file sizes do not measure peak work RAM residency.
The SET difference is a lead for Rose's separate audio test.

## Private evidence

Files are under `local/evidence/EXP-0003/`. State filenames inside
`profile/mcs/` use the same slot 0 name as EXP-0002.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `menu/profile/mcs/` Versus roster save | 1938928 | `bb7a0bccabe8a0b226e0b2989b1b100561631610b09c956b2dc29ed9b407fc17` |
| `mirror-probe/profile/mcs/` round save | 2314105 | `165200fc05d7abfbc46ccc4994f0718b8ceacfa3bd31448ae4513ca32b1a8ae8` |
| `mixed-probe/profile/mcs/` round save | 2605044 | `bfd4efe79e117b228b4161a7b13e4c31f50ff3ab4a93401b3cd7c91733ee6bc2` |
| `mirror-probe/run.mov` | 965570579 | `782938cf4bee472182eae41d3992bfa1d95333e57a6829134f61ca572553f24e` |
| `mixed-probe/run.mov` | 984167083 | `6c171d437e6274787244310f41500a29683d4cf48f3dab58bb57326a9bf80b56` |
| `mirror-whiff/run.mov` | 277597880 | `cf3a48198c20ebc029026a0f0c63b13bd58c96196ee9c26e717d9eb7d3a57a2c` |
| `mixed-whiff/run.mov` | 281049374 | `7613d46fa47ed6d8cf8f571f498f93ab3488668da3bebd6a46b49b02f258d337` |
| `mirror-p2-retreat/run.mov` | 276837232 | `cd428f166c093c62a226982f5031b5f849fbe3ceba513fb707686cde254871f9` |
| `mixed-p2-retreat/run.mov` | 287482956 | `2090bdc8b38c4d0a93ff0d1d1d3e0540579bd2882b69d3c938ed2836baee2246` |
| `mirror-trace/mednafen.log` | 54228 | `edbb425af517062949eda50e2091bf65105da0fcbea63cfade0371db89ef4e2e` |
| `mixed-trace/mednafen.log` | 56515 | `0421dba0b82cf0df4257f933671099c8123f2bb3c0a0c3d2d98018cd9c69c75d` |
| `track1-files.json` | 119217 | `6ca4a98a20b75004bdada3fbaae1391ec43db884c5f70c7b62ead6fc9d8cf04e` |

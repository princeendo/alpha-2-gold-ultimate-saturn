# EXP-0017 — Cartridge-backed Rose archive in mixed Versus

- Task `MEM-001`
- Status `DONE`
- Confidence `CONFIRMED` for the direct 4 MiB transfer, normal fight,
  stock fallbacks, and same-session reselect in the tested Versus order.

Change the stock split offset only in the traced P1 Zangief versus P2 Rose
load and only when the 4 MiB cartridge ID is present. Test whether the
normal CD loader and graphics path accept Rose's stock archive at the
cartridge base. Leave Zangief and both `.Z` files on their original paths.

## Probe image

The hook changes the split at the native allocation site identified by
[EXP-0016](../EXP-0016/README.md). It checks the ordered resource indices
`0x10, 0x09`, the saved stage-loader return address `0x0601EA30`, and the
cart ID byte at `0x24FFFFFF`. ID `0x5C` selects offset `0x22201000`, giving
P2 Rose a destination of `0x22401000`. Other paths use the original split
`0x00090B10`. The stock loader performs the read and publishes the
pointer. Zangief's archive and both fighter `.Z` files use stock locations.

The builder verifies the pinned disc components and the archive sizes and
hashes. The selected 419,803-byte file requires 419,840 bytes of whole
sectors. Its rounded extent is `0x22401000..0x22467800`, inside the
reserved `0x22401000..0x22468000` window. The first 4 KiB of the cart
provide a leading guard for the dump comparison.

The first attempt put a PC-relative load in the JSR delay slot. The
resulting R4 was `0xFFFFFFFF` at the hook, and the stock index calculation
failed before the fighter file transfer. The corrected probe places both
literal loads before JSR and executes both displaced index instructions
in the hook. R4 is `0x06044880` after return and the stock lookup produces
Zangief's file size in R2.

| CPU address | Original bytes | Replacement |
| --- | --- | --- |
| `0x0600DAE6` | `D5 13 D4 13 32 4C 62 22` | `D4 14 D5 12 45 0B 00 09` |
| `0x0600DB34` | `00 09 0B 10` | `06 00 BA 00` |
| `0x0600BA00` | 56 bytes of `FF` | `D509 E110 31C0 8B0B E109 31B0 8B08 50F3 D106 3010 8B04 D106 6010 885C 8B00 D505 324C 000B 6222 0009 0009 0B10 0601 EA30 24FF FFFF 2220 1000` |

The first attempt changed the call bytes at `0x0600DAE6` from
`D5 13 D4 13 32 4C` to `D5 13 45 0B D4 13` and used a 52-byte hook at the
same origin. The rejected image Track 1 SHA-256 is
`c7f8c5bcb9c8d7d781de0bc5f89f0ff43c396e4f83b01733caf8489f6233d0af`.
The initial hook's 52 bytes were
`D508 E110 31C0 8B0B E109 31B0 8B08 50F3 D105 3010 8B04 D105 6010 885C 8B00 D504 000B 324C 0009 0B10 0601 EA30 24FF FFFF 2220 1000`.

Only Track 1 LBAs 37 and 41 change in the corrected probe. Two independent
builds match across all three image components. The independent ISO audit
finds 443 records with identical layout, sizes, and payload hashes except
for `0.BIN`. The patched `0.BIN` hashes to
`18f713ab6602a98c4a1579742e5c8f55eed00c5c424ef15a27cace1dabc6327b`.
Track 1 has 472,573,248 bytes and SHA-256
`7510998de20964cfd8fee652a82f017731452c66e968e2c9502229268a71757a`.
The CUE and Track 2 match [the pinned source](../../../references/README.md#sega-saturn-patch-base).
The build uses the unchanged MIT SH-2 assembler and ISO validator from
Night Warriors Deluxe at `876cd71192cd0c6e6df979bf402169d14db3471d`
and the Mode 1 sector codec from Streets of Rage Saturn at `456dbdc`.
The builder verifies the regenerated sectors through the codec. Runtime
registers and payload hashes confirm the patched behavior.

## Verified memory placement

Each configuration cold boots the same corrected image with its own
profile and checkpoint. The first two stock archives come from normal
Versus selection.

| Cart | Observed ID byte | Rose destination | Rose transfer length | Rose transfer frames |
| --- | --- | --- | ---: | ---: |
| 4 MiB | `5C` | `0x22401000` | 419803 | 91 |
| 1 MiB | `5A` | `0x00290B10` | 419803 | 91 |
| None | `FF` | `0x00290B10` | 419803 | 91 |

The entire 4 MiB debugger dump has a byte-identical Rose file starting
at cart offset `0x1000` and zero bytes outside the rounded sector range.
There is no complete copy of Rose's file in low work RAM. Zangief's
complete file begins at `0x00200000` in all three runs. Both fallback
low work RAM dumps are byte-identical to [stock EXP-0015](../EXP-0015/README.md).
The 1 MiB cart window still reads all zeroes, including its mirrors.

In the 4 MiB live replay, both fighters render during a normal
Versus fight. Rose's Soul Spark renders during the fight as well.
An independent replay in stock Mednafen 1.32.1 reaches an active
Zangief versus Rose fight using the same image and 4 MiB configuration.
The 4 MiB same-session reselect from Rose to Zangief reloads
`PP10_CHA.BIN` into work RAM and publishes two stock `0x00200000`
pointers. Both Zangief sprites appear and the fight timer runs.

One late pause screenshot from the first 4 MiB replay shows a block at
Rose's position. Repeat the same stage and 4 MiB roster checkpoint in
two replays, with the cart route on in one and the ID comparison forced
to fall back in the other. The trace verifies each destination. Neither
repeat shows the block. FFmpeg RGB comparisons find the paused fight area
pixel-identical from row 52 downward. The remaining differences are in
the HUD area. The initial artifact's cause is unresolved.

This probe stages Rose's original mixed archive. Replacing Zangief's
resources and measuring animation or game speed are separate tests.
Physical Saturn behavior and wider mode and character coverage remain open.

## Reproduction

Use Mednafen 1.32.1 with the same project-local combined agent build
source and configuration as [EXP-0011](../EXP-0011/README.md#reproduction).
Apply [extram-debug.patch](extram-debug.patch) to that source and rebuild.
It adds a debugger read view over the existing expansion RAM memory map.
It changes no CPU or cartridge bus behavior. Its write handler leaves
the cartridge untouched. The read view returned the expected Track 1
bytes on a 4 MiB cart and zeroes on the 1 MiB fallback. The stock
Mednafen replay separately validates gameplay without the read view.
The instrumented binary has SHA-256
`434a08190018207e09433b3f078e237b621eed67d500c4bbf33a473b76d65661`.

From the repository root in Bash, set `mednafen_src` and `mednafen_build`
to the source and build directories for the working copy of the agent.
Save the EXP-0016 replay key schedules before launching these replays.

```sh
exp="$PWD/research/experiments/EXP-0017"
evidence="$PWD/local/evidence/EXP-0017"
mkdir -p "$evidence"
patch -d "$mednafen_src" -p1 < "$exp/extram-debug.patch"
make -C "$mednafen_build" -j 6
cp "$mednafen_build/src/mednafen" "$evidence/mednafen-cart"

output="$PWD/build/EXP-0017/repro"
catalog="$PWD/local/evidence/EXP-0003/track1-files.json"
./invenv.sh python -B -m research.experiments.EXP-0017.build_probe \
  local/disc_images/saturn_gold_us "$output" "$catalog"
cue="$output/Street Fighter Collection (USA) (Disc 2).cue"
for cart in extram4 extram1 none; do
  keys="$PWD/local/evidence/EXP-0016/mixed.keys"
  if [[ "$cart" == extram4 ]]; then keys="$PWD/local/evidence/EXP-0016/reselect.keys"; fi
  run=$(bash "$exp/replay_probe.sh" "$cart" "$cue" "$keys")
  ./invenv.sh python -B -m research.experiments.EXP-0017.verify_probe \
    "$catalog" "$run" "$cart"
done
```

For the stock emulator check, use the roster path from the 4 MiB
`roster.path` with `GOLD_CAPTURE_CART=extram4`, the same `GOLD_CAPTURE_CUE`,
and the basename as `GOLD_CAPTURE_SLOT`. Run EXP-0008 `capture.sh` with
the roster and `mixed.keys` and the stock `mednafen` executable.

For the pause comparison, run the two replays from that same 4 MiB
roster with the instrumented binary. Keep the `mixed-exit.keys`
events through 36,300 ms. In the fallback replay, after F7 and before
fighter confirmation, verify bytes `88 5C` at `0x0600BA1A`. Send
`write workramh BA1A 885A` to bypass redirection with the emulated
cart configuration still set to `extram4` in Mednafen. Check the
`0x0600DC6A` trace in each replay and compare screenshot 0003 in RGB.
The debugger write is confined to the fallback control.

| Private artifact under `local/evidence/EXP-0017/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `extram4-driver.S2qW4N/cart.bin` | 4194304 | `cef633802c9643f967fa4f46a0154322396e270f2209855a9209c5c68b3e1a85` |
| `extram4-driver.S2qW4N/workraml.bin` | 1048576 | `763dcdb612e82049d2d4c9dcb1c630b62ce4f4ce0c6ab423c05ce3babf63c8ad` |
| `extram4-driver.S2qW4N/pointers.bin` | 8 | `50e98869561e80ae16bdbd01507a5eef57a9d0ea13839ee534277fc91bb36d7f` |
| `extram4-driver.S2qW4N/agent/events.log` | 21341 | `1486e051170dff015696885387e9ac6ae6558d23999c32343826b8856352e9ee` |
| `extram1-driver.PhMvFy/cart.bin` | 4194304 | `bb9f8df61474d25e71fa00722318cd387396ca1736605e1248821cc0de3d3af8` |
| `extram1-driver.PhMvFy/agent/events.log` | 10665 | `b250eed187a2e0c0f74b8cba4fcad12f037bc3172cf43d13a1247199df35e43c` |
| `none-driver.P0T7pJ/agent/events.log` | 10665 | `af3192e6548888c6cb177194eb3644cb24814190e9e4fedab7ad12a5ceb81489` |
| both fallback `workraml.bin` dumps | 1048576 | `f402b4e2ae1dd098b423b387d8257110ff72089fa3fbcf50ae7e2a9d1854b412` |
| both fallback `pointers.bin` dumps | 8 | `820df8da5ace97747a809553461f6597f39859ee8a56815382d7e34297756d02` |
| `extram4-mixed.0RDQMP/` fight screenshot 0000 | 25415 | `09cc4887692d1b917915da800e152771400d1c793f706f505d9f8a9515bce50b` |
| `extram1-mixed.jNuCGj/` fight screenshot 0000 | 25408 | `89feaa9acf66be09218fc050a56a0633e9d7b2a96dd3ec9c6f4f1c1e8bb418cd` |
| `none-mixed.RN8hnK/` fight screenshot 0000 | 26196 | `2ddb6d5c6f76c82d4d95748df5b4d6751e181676342aceb1875046d155bbba88` |
| `stock-extram4.KmLO3P/` fight screenshot 0000 | 25620 | `e694119b5109b0e65812758130ade3895a1a2912399020805fe2f549dcc6b694` |
| `extram4-mixed.0RDQMP/` initial pause screenshot 0003 | 18248 | `4490fd07330b6afef9314c589313bd7e41a77b31715fa0546be92d1cb4ff396e` |
| `extram4-mixed.0RDQMP/` mirror screenshot 0009 | 21040 | `ddaadbec690897558c8b75bab144eaf36b49519baf3c30fc0af14c100f0a16a7` |
| `late-cart.7CI1TN/` repeat pause screenshot 0003 | 19608 | `25fed608814d87decd2275bd987a794e020376695cec728003097a42a0a017d6` |
| `late-fallback.tmtfnb/` control pause screenshot 0003 | 19624 | `d0c8075271e4fe91da2d4e42ddedc51ab032189c5b4b299440e34d0d61b6d946` |
| `late-cart-driver.L4NjyY/agent/events.log` | 5642 | `1152c398fe5a84a77ac5af5988e3fb9814c2948eef8c657e9ae29311abaca5c4` |
| `late-fallback-driver.9XkyZp/agent/events.log` | 5642 | `1b7aa1b4cb87314e1625c65a3a167d88ad05581d13947b16738c52de972a084e` |

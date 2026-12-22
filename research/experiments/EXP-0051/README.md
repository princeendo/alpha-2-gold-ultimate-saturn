# EXP-0051 — Classic Cammy's beret overlay (CAM-017)

Task: CAM-017
Status: DONE (CAM-017 done 2026-12-09/10; status line corrected 2026-12-10)
Confidence: VERIFIED in Mednafen (see the result sections below); Task 1's header text was not updated when the build landed

Plan: [CAM-017 beret sprite](../../../docs/superpowers/plans/2026-12-09-cam-017-beret-sprite.md).

## Observation and hypothesis

Colin chose the extra beret sprite in bank `510` (EXP-0050). Hypothesis: for
each stock part with beret pixels, a classic object can draw one extra part
(same command, colour bank `510`, a beret-only cell) without changing Alpha
Cammy or any other object.

## Inputs, tool versions, and configuration

- Image: CAM-015 default build `build/EXP-0048/image` (Track 1
  `d6cc93eb0a3f187080895f927b58b375e30006f6e0c716b7e4d985814bab658c`); its
  `0.BIN` (`f0756dd7…01c5`) and `PL1E_CHA.BIN` (404,000 bytes) as in EXP-0049.
- Arcade runs: EXP-0043 image and checkpoints, as EXP-0050.
- Mednafen 1.32.1 agent build via EXP-0028 `launch.sh` (`-sound.volume 0`).
- NWD (read-only): `tools/sh2/disasm.py`, `tools/memory/mcs_extract.py`.
- Tools here: `trace_pcs.py` (PC/read/write breakpoint log per frame, with
  the ASCII name at R4), `state_mem.py` (big-endian RAM/VRAM from a state),
  `facts.py` (the constants below). EXP-0050 `watch_banks.py` gained
  `w:A-B` write-watch ranges.

## Task 1: draw-path and memory facts

Commands (one run directory per state, as EXP-0050):

```bash
./invenv.sh python -B research/experiments/EXP-0051/trace_pcs.py RUN P-jump.mc0 40 pc 06013B4A 06011D64 06011A6A 060120A4
./invenv.sh python -B research/experiments/EXP-0051/trace_pcs.py RUN P-S.mc0 30 pc 06011A6A 06011B9E 06011D64 06011E9C
./invenv.sh python -B research/experiments/EXP-0050/watch_banks.py RUN fight1-active 32000 510 w:002F714A-002FF9FF
```

1. **Parts.** `0x06011050` (r4 = object) calls the part loop `0x0601193C`.
   All nine Training poses use only its variant C (cell read `0x06011D64`,
   108–222 hits per 30 frames; the other three variants: none). Per part it
   writes a 32-byte command at `r12`: CTRL (flips from `r8 >> 10 & 0x30`),
   PMOD `r10`, COLR `@(32,r15)`, SRCA = slot table `0x0606325C`[`@(28,r15)`++]
   × 16 + `@(16,r15)`, SIZE `0210`, XY, `FFFF`; then at `0x06011E6A` it
   appends `r8` (cell & `0x3FFF`) to the decode list `@(20,r15)` at index
   `@(24,r15)`++, and `r8`++ for the next cell of the run. The object is the
   caller's `r11`, saved at `r15 + 68`.
2. **Order and decode.** In a frame the part loop runs first; the decoder
   `0x06013B4A` (R4 CHA base, R5 offset table, R6 list, R7 count) runs after
   it, called through the literal `0x06010FBC`, only when the frame's cells
   are not already in VRAM (60 idle frames: no call; jump and spiral: about
   one frame in three). It writes 128 bytes per listed cell from
   `0x06005000`; `0x060134F4` then moves them to VRAM by slot. The writes
   first seen at `0x060008F0` were the interrupt dispatcher's stack.
3. **Slots and commands.** The slot table has 104 entries (blocks of eight);
   no frame needs more than 64 parts even with overlays (at most 5 beret
   cells in a frame). Commands go to `0x06056038` (count `0x06056034`, each
   object adds its part count first), DMA'd to VDP1 `0x25C00000` as
   count × 32 bytes with no limit check; the buffer runs to the decode list
   at `0x0605E074` (1,025 commands).
4. **Colour.** `0x0601B500` loads a 16-word palette into the shadow
   `0x06053C0C` and a second copy at `0x06054C0C`. No game code wrote bank
   `510` in any run, but in the `ram-*` runs its colour RAM changed at most
   opponent loads (DMA, never on screen). The beret words must be set at
   round init, after those loads.
5. **Blob home.** The planned fixed range `0x002F8000` (zero in 85 states)
   is rejected: P2 CHAs load verbatim at `0x00290B10` (30 states checked),
   and Gen's CHA (455,625 bytes) reaches `0x002FFED9`. CD loads arrive by DMA,
   so the `ram-none`/`ram-4m` write watches (32,000 frames each, nine
   opponents including Gen, no writes) cannot clear it. WRAM-H has no span
   zero in all 793 states larger than 6,944 bytes. The masks and code
   therefore go at the end of `PL1E_CHA.BIN` (offset 404,000): they load with
   Cammy's CHA into her own slot (P1 `0x00200000`, room 188 KB; P2
   `0x00290B10`, room 51,920 bytes; a mirror match shares P1's copy). The
   per-side CHA bases are `0x0604F35C` (u32 P1, P2).
6. **Loader.** CHA loads call `0x0600BC00` through literal `0x0600DC90`
   (EXP-0019's animation wrapper, owned by that component; it acts on the
   return address `0x0600DC48`). With the blob in the CHA, no loader hook is
   needed.

## Gate (Task 1 Step 7): GO

Slots, VRAM, command space and a bank are available; the masks and code fit
in Cammy's CHA slot on either side; the hook sites are the variant C append
(`0x06011E6A`, 18 bytes), the decoder literal (`0x06010FBC`) and the
round-init hook (Task 3), with two 64-byte `0.BIN` caves for guard stubs.
The plan's Step 5 hand poke was folded into Task 4's RAM proof (ruling in
the plan ledger). Risks carried to Task 6: variant D (`0x06011E9C`) frames
would show a green beret; `CLDEMOW.Z` data (`0x002F6FF8`) overlaps the tail
of Cammy's P2 slot, so a demo or winner screen could overwrite the masks
of a P2 Cammy.

Evidence: `local/evidence/EXP-0051/` (`trace-*`, `ram-*`).

## Task 2: beret masks

```bash
./invenv.sh python -B research/experiments/EXP-0051/beret_masks.py build/EXP-0048/image-files build/EXP-0051/masks
```

325 frames, 459 masked cells (of the 471 beret cells; 12 lose every pixel or
conflict), 12 conflicting cells as EXP-0049. `masks.bin` is 26,528 bytes
(5,920 u16 index entries, then 459 × 32-byte masks), SHA-256
`004db039b02ddbcfc1b0432ae5bbbd04b6ecf20f818163bbf9ad21a8533d44d2`.
`contact-R2.png` (2880 × 2992, SUIT body, masked pixels in R2) SHA-256
`c610f9f0ce74aa7afc6e0381183a5311e63e4f904b6ceaf453a45d392f03f696`.
Colin's review of the sheet is pending (Step 5); a few frames show a small
red patch at the hip to check.

## Task 3: the arcade suit and bank `510`

The PLAYER.Z round-init cave (EXP-0047 H4) had no free bytes, so its G2 copy
became a call to a new hook, H2b, in the 64 zero bytes of `0.BIN` at
`0x06049F6C` (`design_hooks.suit_cave`). For a classic object, H2b writes
SUIT (`C735 B2B1 A22C 9188 8108`) into that side's save buffer, colours 8–C.
It also writes R2 (`801F 801A 8015 8010 800A`) to bank `510`, colours 8–C,
in both the shadow (`0x0605463C`) and the second copy (`0x0605563C`). It
keeps r1, r2 and r14. `design_hooks.py` checks every hook's stock bytes
against the default image; its branch and literal scan is unchanged.
The hook list is now 14 hooks, 387 bytes, 347 of them changed.

## Task 4: the overlay parts and hooks

```bash
./invenv.sh python -B research/experiments/EXP-0051/beret_hooks.py build/EXP-0048/image-files build/EXP-0051/masks/masks.bin build/EXP-0051/grown
./invenv.sh python -B research/experiments/EXP-0051/poke_overlay.py RUN P-idle.mc0 build/EXP-0051/grown
```

The plan's blob (overlay parts added at draw time by a routine) failed its
RAM proof. A first build put the routine in the CHA tail. In `P-idle` the
beret came out red with R2 shading, but later parts were scrambled: 3,703
changed pixels in the idle snap, and a boot part out of place in the crouch.
The slot allocator `0x060135C0` sizes its blocks from the frame entry's
total before the part loop, so parts added during the loop overflow it.
The overlay parts therefore go into Cammy's frame data:

- `PL1E_CHA.BIN` gains 459 pre-masked cells (only the beret pixels of each
  beret cell) after the stock end, 11,719 bytes. They are cells 5921 to 6379
  in a grown cell table.
- `PL1E0.Z` and `PL1E1.Z` hold 376 frame entries (`0xB640`–`0xDC4C`): 336 in
  run format (flags `0004`, `0104` and `0204`) and 40 cell lists (flag
  `0000`, one word per cell, padded to 4 cells).
- Animation records are 12 bytes: a count, flags (bit 15 ends the array),
  and a signed 16-bit frame offset from `0xB640`. They lie in
  `0x5EA0`–`0xB640` and are found from absolute pointers and chaining.
  The walk found 1,040 records, including all 9 runtime samples.
- Every flag-`0004` beret entry that a record reaches gets a relocated copy
  with one single-cell run per beret cell, appended with the same flip, and
  a layout that repeats that part's position. No overlay pixel is covered
  by a later part in any of the 325 frames, so appending keeps the draw
  order. That is 265 of the 278 such entries.
- Records hold 16-bit offsets, so the copies go where the cell table was
  (`0x101F8`). The new layouts follow, then the grown table. The table
  descriptor at Z `0x5E98` (copied to `0x0600C06C` and `0x0600C16C`) is
  repointed.
- 922 records are repointed. The largest frame has 37 parts, and each Z
  file is 101,423 bytes (room `0x1D000`). The two Z files still differ
  only by the `0x1D000` rebase.
- Not covered: the 13 other flag-`0004` beret entries, the 15 in
  `0104`/`0204` entries (no record found) and the 30 in cell lists (drawn
  by variant D, which the hook does not reach). These keep the stock beret.

Hooks in `0.BIN`:

- B1, at `0x06011E6A` (50 bytes, in place): the stock decode-list append,
  a call to B2, then the stock run and part loops, rewritten shorter.
  New bytes:
  `85fc53f5300c038540017001d108410b81fc63f143102f318d027801af7c000985f420088901af680009a1060009060498dc`.
- B2, in the cave at `0x060498DC` (64 bytes). It acts only when the cell is
  5921 or later, the part's SRCA base is a fighter side (`0xB000` or
  `0xD800`), and that side's mark `+0x11F` is 1. It then sets COLR to
  `(stock & 0xF800) | 0x0510`. New bytes:
  `901b38028b1750f440194009882c8d03e10088368b0fe104d20860134018002c88018b0862c372e660214019c9f8cb054018cb102201000b000917210604f6a3`.
- Alpha Cammy (mark 0) draws the overlay parts in her own bank, which gives
  the same pixels. Each overlay costs one extra decoded and drawn part.

Outputs (SHA-256):

- `PL1E_CHA.BIN`: 415,719 bytes,
  `64af379bdeb9e0f9ef1aebb2ebcd4e046bb09bd6c54f7b804cbf79cda986e817`.
- `PL1E0.Z`: `c2b2d0637af3da681384c05db88d1f5712a5d9ceb47d6a7774559c52644d0585`.
- `PL1E1.Z`: `77de3cb42b1cb3c07abe898bc96df4a34e466b394e76acb549381269ea983b5c`.

RAM proof (no cartridge, P1 Cammy, Training; stock Mednafen through EXP-0028
with `-sound.volume 0`). `poke_overlay.py` pokes into RAM:

- the two hooks;
- the CHA tail;
- the changed Z bytes (skipping the runtime-mutable `0x533F`–`0x5356`) and
  the Z tail;
- the table pointer;
- mark 1;
- R2 in bank 510.

Results:

- `P-idle` (crouch, idle and stand-x snaps): 46, 47 and 40 pixels changed,
  each within a beret-sized box of about 12 × 6 px. The beret is red with
  R2 shading, and nothing else moves (`poke3-idle/compare.png`, SHA-256
  `33d34227b4cd4db5e6a27c452d560afff1e8cb08a38702ea342d94ba0c40bd98`).
- `P-spiral`: 0, 0, 22 and 63 pixels changed. The first two snaps reuse the
  frame cached before the poke.

Evidence: `local/evidence/EXP-0051/poke3-*`.

## Task 5: build integration

```sh
ev=local/evidence/EXP-0051
B() { name=$1; shift; ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us build/EXP-0051/$name \
  local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin "$@" > $ev/build-$name.log 2>&1; }
B image; B no-classic --classic-cammy off
T="Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
for n in image no-classic; do ./invenv.sh python -m tools.disc.iso9660 "build/EXP-0051/$n/$T" \
  --extract build/EXP-0051/$n-files > build/EXP-0051/$n-track1.json; done
./invenv.sh python -B research/experiments/EXP-0048/static_gate.py build/EXP-0051/no-classic-files build/EXP-0051/image-files
```

- `classic.classic_hooks()` now ends with B1 and B2: 16 hooks, 501 bytes,
  448 of them changed.
- `classic.classic_files()` runs the census on the build's own `PL1E0.Z`
  and `PL1E_CHA.BIN` and grows the three files. The builder calls it after
  the merge, because the merge refuses length changes.
- The grown files do not fit their stock extents. `append_files` writes
  them after the added files and repoints their own directory records, and
  the stock sectors are left unused. This replaces the plan's
  `CAMBRT.BIN`, which went away with the blob.
- Image (exit 0): `PL1E0.Z` at LBA 204496, `PL1E1.Z` at 204546 and
  `PL1E_CHA.BIN` at 204596, with the same SHA-256 values as Task 4.
- Control (`--classic-cammy off`, exit 0): Track 1 SHA-256
  `b39f1bc24e7e6e1d454262f8e3db38de38fac9477cae4bf4e58e074d43304853`, the
  same as EXP-0045.
- Static gate against the control: PASS. 448 bytes differ, every one inside
  a hook, and the three grown files equal `classic_files` of the control's
  files.
- All 204,949 Track 1 sectors pass `tools.disc.sector.is_valid`.

### Fix: the frame-entry base stays put (Task 6)

The first Task 5 image reset the console to the BIOS CD player about 23
frames after round init in every Cammy Training fight, Alpha and classic, at
both cart settings. The causes ruled out, one test each:

- the relocation itself: an image that relocates the unchanged files plays
  normally;
- the load: all five fight files match the disc in RAM before round init;
- the records: putting all 1,824 repointed record bytes back to stock in RAM
  before round init does not help.

The cause: `grow_z` also repointed every absolute long equal to a moved
entry's address. The only such long was `PL1E0.Z` `0x5E9C`, the frame-entry
base `0x060AE240` (copied to `0x0600C070`) that every record's 16-bit offset
is added to. The first entry (`0xB640`) moved, so the base moved to the old
table position and every frame resolved to the wrong bytes. That pass is
removed (`test_grow_z_relocates_a_referenced_entry` now also pins a frame-base
long). After the fix, classic and Alpha Training fights go live in a cold
boot (`fight_state.py`, no cart), the static gate passes and all 204,949
sectors are valid. The new Z hashes are above; the CHA is unchanged.
`fight_state.py` is the cold-boot load watcher used to find this.

### Fix: beret masks pick the topmost hair-touching component (Task 6)

With the base fixed, the beret was red in crouch and jump but stayed green in
part of the idle loop. Stepping idle frame by frame (60 frames, VDP1 dump and
screenshot per frame) showed the overlay parts always drawn on their stock
parts, but on some frames the masked cells were a collar or thigh-camo cell
and the head cells had no mask. Cause: Task 2 labelled the beret with
EXP-0049's `sc.beret` (the 8–C component with the largest share of
hair-adjacent pixels). Cammy's braids hang beside her collar and thighs, so in
some frames a stripe out-scored the beret. The stripe's pixels then became
"beret" (red patches), and the real beret's pixels became "other" in that
frame, which `masks()` subtracts from every frame (green beret).

`beret_masks.top_beret` picks the topmost hair-touching component instead;
`repaint_cost.census_rows` takes it as an optional argument (default
unchanged, so EXP-0049 still reproduces). Contact sheets of the 57 frames
whose masks change (`build/EXP-0051/rule/`, old rule above new) show red berets
where the old rule left green berets and red stripes. Test:
`test_top_beret_picks_the_highest_component_touching_hair`.

New outputs: 442 masked cells, 36 conflicting cells; `masks.bin` 25,984
bytes, SHA-256 `fd1818ef…3718`; `contact-R2.png` 2880 × 2992,
`f19bfebb…d773`. Grown files: `PL1E_CHA.BIN` 415,954 bytes `1739ef92…fb3d`,
`PL1E0.Z` 101,756 bytes `4c62d474…480c`, `PL1E1.Z` `8c82f457…eed3`.
Image Track 1 (classic on) `33d78c8c…ce8e`: 204,950 sectors, all valid;
static gate PASS. The two Z hashes in the Fix above are superseded.

## Task 6: emulator acceptance

Mednafen 1.32.1 agent build (EXP-0028 `launch.sh`, `-sound.volume 0`),
`build/EXP-0051/image` above, no cart and 4 MiB.

- **Poses** (EXP-0049 `parts_leg.py`, `beret2-{none,4m,alpha}`; baselines from
  the CAM-015 image, `cam015-*`; `pose_diff.py`). Classic: all nine poses show
  the red beret on the head and no red elsewhere, on both carts
  (`build/EXP-0051/beret2-poses.png`, `beret2-none-zoom.png`). Idle differs
  from CAM-015 in 760 px, all inside Cammy (suit greens and beret); the later
  poses drift in timing (the whole screen differs), so they were judged by
  eye. Idle, frame by frame for 60 frames: the overlay is on the head in every
  frame (43–45 red px). Alpha: idle, crouch, stand-x, stand-c, block are
  pixel-identical to CAM-015; the rest differ over the whole screen or only
  the bottom HUD (timing).
- **CAM-015 legs** (EXP-0048 `legs.txt`, `LEG_EXP=EXP-0051`): every count
  equals EXP-0048 — main 156/156 and control 135/135, training 52 and 48,
  versus 40 and 37, challenger 37 and 34, mirror 34 and 30, watch 52, both
  carts; refill 24/27 in built and control alike (EXP-0048's known Training
  dummy expectation). `built_legs.py` now checks the arcade SUIT in place of
  CAM-015's G2 (Task 3 replaced it; bank `700` colours 8–C read
  `C735 B2B1 A22C 9188 8108`, every other bank equal to EXP-0048).
- **Long runs.** The main leg's arcade rounds (Dan, Sodom, then Bison vs
  Sodom) and the classic mirror match (both sides) show the red beret in
  round 1 and round 2 and after each scene change; Bison and Sodom keep
  their colours (`build/EXP-0051/long-runs.png`). No part missing: at most 5
  overlays per frame (`MAX_BERET_CELLS`) within `CMD_CAPACITY` (facts test).
- **Speed.** Mirror leg, same script: live to round 1 is 622 frames and round
  1 to round 2 545 frames on both carts, as EXP-0048 no cart (622, 545;
  EXP-0048's own 4 MiB run took 911 for round 1 and 545 for round 2). The
  fight goes live 65 frames later than EXP-0048 (the grown files load from
  the end of the disc).

- **P2's own CHA slot** (final review). A mirror shares one CHA, and the
  loader (`0x0600DAE6`) puts the larger of the two CHAs at `0x00200000`, so
  Cammy uses `0x00290B10` only against a bigger CHA (fighters 08, 09, 0D, 10,
  11, 15; none lies between her stock 404,000 and grown 415,954 bytes). Leg
  `p2slot` (`built_legs.py`, `legs-p2.txt`): Versus, P1 fighter 09 (Rose), P2
  classic Cammy, a two-round match P2 wins. Her CHA base is `0x00290B10` and
  RAM equals the image's `PL1E_CHA.BIN` (415,954 bytes; control 404,000);
  21/21 checks with no cart and 4 MiB, control 18/18; red beret on P2 in
  both rounds, Rose unchanged (`build/EXP-0051/p2slot.png`).
- `beret_hooks.room` now rejects a grown CHA over the P2 slot (455,920
  bytes) or a Z over `Z_ROOM` inside `grow()`, so the build path checks it.

Not covered: the 13 other flag-`0004`, 15 flag-`0104`/`0204` and 30 cell-list
beret entries keep the green beret (Task 4); Versus/Survival long runs;
continues; half-transparent Cammy effects with overlays; the HUD face.
Physical Saturn: Colin.

## Follow-up: where the green beret still shows

Question (Colin, 2026-12-09): which moves show the frames the build leaves
green? Tools: `uncovered.py` (beret entries without an overlay, how they
are reached, a contact sheet) and `frame_watch.py` (Versus, P1 classic
Cammy against fighter 09; per frame, P1's animation record at object
`+0x18` names the frame entry, so each scenario counts covered, uncovered
and other stock frames).

```bash
./invenv.sh python -B research/experiments/EXP-0051/uncovered.py build/EXP-0048/image-files build/EXP-0051/masks/masks.bin build/EXP-0051/uncovered
GOLD_CART=none bash research/experiments/EXP-0028/launch.sh "$R" "$CUE"   # build/EXP-0051/image
./invenv.sh python -B research/experiments/EXP-0051/frame_watch.py "$R" F
```

With the 442-cell masks, 48 entries hold masked cells but get no overlay:
27 cell lists (`0000`, 13 reached by a record), 13 `0104`/`0204` (named
from a table at Z `0x5694`–`0x591C`; these draw Bison and other cutscene
figures, not Cammy, so their masks are false and leaving them is right) and
8 `0004` entries in 12-byte arrays at `0x6ACC`–`0x6D9C` that the record walk
missed (`build/EXP-0051/uncovered/uncovered.png`).

`frame_watch` (no cart, runs `fwatch*-none`): idle, Cammy's spiral, spike,
SDS, throws, sweep, jump and crouch block, and her round-win pose stay on
covered entries throughout. Seen green:

| When | Entries | Frames | Why green |
| --- | --- | --- | --- |
| Knocked down (sweep or heavy kick) and the kip-up | cell lists #19–23, #27 | about 20 per knockdown, beret mostly in the dust cloud or upside down (`sweep-uncovered.png`) | variant D, not hooked |
| KO, lying | `D5A8` (cell list) | 252 | variant D, and not in the census (no masks) |
| KO fall | `D4F8 D504 D530 D564` (`0004`, covered) | 58 | masks dropped: the same cell pixels are "other" in another frame |
| Hit stagger | `CBE4` | 3 | as KO fall (cells 4119/4120, shared with `D5A8`) |
| A standing pose | `BE2C` | 6 | beret touches the suit: one 529 px green blob, above `MAX_BERET` |

Not reached by the script (P2's throws and jump-ins whiffed): being
thrown, air hits, dizzy, time-over loss, intros and taunts; the unseen
uncovered entries (the upside-down frames #8–15 look like being thrown)
probably belong there.

## Per-frame masks

Question (Colin, 2026-12-09, "Per-frame masks"): the per-cell masks drop a
cell's beret pixels when the same cell is "other" in another frame (KO fall,
`CBE4`). Each relocated frame now gets overlays from its own beret pixels.

- `beret_masks.frame_masks(cells, pos, tiles, beret)` assembles the frame
  (later parts cover earlier ones), labels the beret and returns, per part,
  a 32-byte mask in cell space (flip undone). `beret_hooks.plan` runs it on
  every record-reached `0004` entry in both Z files; overlay tiles are keyed
  by (cell, mask) and shared. There is no `masks.bin` or census step.
  `classic.classic_files` calls `grow(cha, zs, tiles)`.
- Beret rule: `top_beret` (topmost hair-touching component) is right on
  upright frames but marked a suit patch on the inverted KO fall frames.
  A head-direction rule and a solid-hair rule each got 22–43 frames wrong
  (braids mislead both). Ruling: a hand list `HAIR_SHARE` of 7 entries
  (`BC64 C608 C728 CC18 D4F8 D504 D530`, the same offsets in both Z files)
  uses EXP-0049's largest-hair-share label; all 16 disputed frames checked by
  eye (`build/EXP-0051/uncovered/rule-3way-3x.png`, `perframe-check-3x.png`).
- Static: 417 overlay tiles (was 442 cells), 273 entries with overlays and
  531 overlay parts per Z (was 265 entries).

Build (Task 5 command): `PL1E0.Z` 101,957 bytes `c1f442ee…7c88`, `PL1E1.Z`
101,957 bytes `e75f61e6…320b`, `PL1E_CHA.BIN` 414,975 bytes
`92093df7…ae4a`; image Track 1 `f93892b5…c707`; static gate PASS. Kept for
comparison: `build/EXP-0051/image-cellmasks` (per-cell) and `image-topfail`
(per-frame without `HAIR_SHARE`).

Emulator (Mednafen 1.32.1 agent build, `-sound.volume 0`, runs `*-pf` and
`beret3-*`):

- `frame_watch` (no cart, `fwatch-pf-none`): 0 failures. The KO fall
  (`D4F8 D504 D530 D564`) and `CBE4` are now covered. Still green: the cell
  lists (knockdowns, kip-up) and `D5A8`; `BE2C` was not reached this run.
- Poses (`beret3-{none,4m,alpha}` against `beret2-*`, `pose_diff.py`): idle,
  crouch and jump pixel-identical on no cart; the rest drift in timing and
  show the red beret on the head and no red elsewhere on both carts
  (`build/EXP-0051/beret3-poses-zoom.png`).
- Legs: every count equals EXP-0048 on both carts (main, training, versus,
  challenger, mirror, watch, P2 slot: 0 failures; refill 3 failures, the
  known Training dummy expectation).

## Cell lists

Question (Colin, 2026-12-10, "Let's finish the beret"): cover the cell-list
frames (knockdowns, kip-up, KO lying `D5A8`).

- Correction: cell lists (flag low byte `00`) are drawn by the part loop's
  first variant (`0x06011A04`), not variant D (`0x06011E9C`, flag `06`). The
  "variant D" labels above (Gate risks, Task 4, the green-beret table) mean
  this variant. It walks the same layout as variant C (`r4`, `x @r14`,
  `y @r13`, x step `-16` with bit `0x10`) and emits the same commands (CTRL
  flips, PMOD, COLR, SRCA from `0x0606325C`, SIZE `0210`), so a cell list
  rewritten as one-cell runs draws identically through the hooked variant.
- `beret_hooks.new_entry` rewrites a relocated cell list as a run entry
  (flag `0004`, one run per cell) with the overlay runs at the end; `plan`
  now covers every record-reached entry, not only `0004` ones. No hook code
  changed.
- Rulings (checked by eye, `build/EXP-0051/uncovered/celllist-*.png`):
  `D2FC` joins `HAIR_SHARE` (upside down; `top_beret` marks the suit).
  `D2CC` (face down) gets no overlay: the beret is hidden and both rules
  mark a suit strip; hand list `NO_BERET`.
- Static: 418 overlay tiles, 286 entries with overlays and 551 overlay parts
  per Z; 13 of them are cell lists (`B99C B9DC BA1C C984 C9C4 D29C D2FC D364
  D3D4 D438 D460 D570 D5A8`).

Build (Task 5 command): `PL1E0.Z` 103,668 bytes `3bd8500f…c0f1`, `PL1E1.Z`
103,668 bytes `91887893…b0e9`, `PL1E_CHA.BIN` 415,016 bytes `b4cb85fc…973a`;
image Track 1 `39f6045d…c870`; static gate PASS. Kept: `image-perframe`.

Emulator (Mednafen 1.32.1 agent build, `-sound.volume 0`, runs `*-cl` and
`beret4-*`):

- `frame_watch` (no cart, `fwatch-cl-none`): 0 failures. The KO now stays
  on covered entries (786 frames) and `D5A8` is gone from the stock list.
  Uncovered: only `D2CC`, 3–4 frames per knockdown, no green on screen.
  Stock entries still seen (no overlay; the beret rules find no beret, not
  checked by eye): `BE2C CA78 CA84 CBBC CC30 CC58 D16C D18C D32C D39C D4D0
  D4DC D548`.
- Poses (`beret4-*` against `beret3-*`): idle unchanged on no cart; the rest
  drift in timing as before and show the red beret only on the head on both
  carts (`build/EXP-0051/beret4-poses-zoom.png`).
- Legs: every count equals EXP-0048 on both carts (0 failures; refill the
  known 3).

## Hand-boxed berets

Question (Colin, 2026-12-10, "Finish the beret"): check by eye the 13 seen
entries left stock after "Cell lists".

- Rendered with the SUIT palette (`build/EXP-0051/uncovered/stock-*.png`,
  `grid-*.png`, `head-*.png`). Green beret visible in six: `BE2C` (standing;
  beret, arm and suit one 529 px blob), `D4D0`, `D4DC`, `D548` (KO; beret
  merged into the suit), `D16C` (sitting; a 7 px cap, under `MIN_BERET`) and
  `CBBC` (bridge; touches skin, not hair). Head hidden: `CA78 CA84 CC58 D18C
  D39C`. Unclear, left stock: `CC30 D32C` (head-down roll).
- Ruling: hand list `BERET_BOX` of frame-space boxes; `beret_hooks.boxed`
  takes the 8-C pixels inside as the beret (9-50 px each). Checked in red at
  8x, no suit pixel inside (`build/EXP-0051/uncovered/boxed-8x.png`).

Build (Task 5 command): `PL1E0.Z` 104,077 bytes `d609cad3…db14`, `PL1E1.Z`
104,077 bytes `a10c3f8e…bacd`, `PL1E_CHA.BIN` 415,190 bytes `e324b062…da56`;
image Track 1 `fce0813b…2b37`; static gate PASS. Kept: `image-celllist`.

Emulator (Mednafen 1.32.1 agent build, `-sound.volume 0`, runs `*-box` and
`beret5-*`):

- `frame_watch` (no cart, `fwatch-box-none`): 0 failures. The KO stays
  covered for 906 frames (was 786). Stock entries seen: `CA78 CA84 CC30 CC58
  D18C D32C D39C` only; uncovered: `D2CC`.
- Poses (`beret5-*` against `beret4-*`): idle unchanged; the rest drift in
  timing and show the red beret only on the head on both carts
  (`build/EXP-0051/beret5-poses-zoom.png`).
- Legs: mirror and P2 slot, no cart and 4 MiB, 0 failures. The other legs
  were not rerun (overlay data only, as in "Cell lists").

## Gate re-measure (final image)

Question (Colin, 2026-12-10): an adversarial gate review found four claims
the final image (`fce0813b…2b37`) had not measured: the 25 legs, speed, the
VDP1 command peak, and Alpha and other-fighter identity. It also found the
"Speed" bullet above compared unmatched fights (classic against an Alpha
control; the 622/911 frames are poke-driven round ends, not speed). Alpha
idle in Task 6 differed from CAM-015 by 229 HUD pixels, not zero.

Mednafen 1.32.1 agent build (EXP-0028 `launch.sh`, `-sound.volume 0`).

```sh
LEG_EXP=EXP-0051 xargs -P 6 -L 1 bash research/experiments/EXP-0048/run_leg.sh < local/evidence/EXP-0051/legs-final.txt
xargs -P 4 -L 1 bash research/experiments/EXP-0051/run_perf.sh < local/evidence/EXP-0051/perf.txt
./invenv.sh python -B research/experiments/EXP-0051/perf_compare.py local/evidence/EXP-0051/perf-alpha-none-c015 local/evidence/EXP-0051/perf-alpha-none
```

`legs-final.txt` is the 14 built-image lines of `legs.txt` and `legs-p2.txt`
with `-final` run directories. `perf_leg.py` plays a Versus fight from the
live frame for 1,800 frames with the same scripted inputs on both pads
(walk, Spiral Arrow and Cannon Spike motions, punch, crouch kick, jump; P2
mirrored half a 150-frame cycle later) and logs per frame the round timer,
both life words, the drawn VDP1 commands (`frame_parts.walk` on VDP1 VRAM)
and SHA-256 of the commands and of all VDP1 VRAM. Each pair ran on
`build/EXP-0048/image` (CAM-015, `-c015`) and the final image, no cart and
4 MiB.

- **Legs** (`*-final`): every count equals EXP-0048 on both carts — main
  156, training 52, versus 40, challenger 37, mirror 34, watch 52, P2 slot
  21; refill 24/27 (the known dummy expectation). 0 other failures.
- **Speed.** Classic mirror: the round timer steps at the same 37 relative
  frames (99 to 62, 47–48 frames a step) on CAM-015 and the final image, and
  both life words are equal in all 1,800 frames, on both carts. A repeat of
  the final no-cart run is identical in every column (VRAM included), so the
  runs are deterministic. The fight goes live 65 frames later (4779 against
  4714; the grown files load from the end of the disc).
- **Carts.** Final image, no cart against 4 MiB: all VDP1 VRAM equal in all
  1,800 frames for every pair.
- **Other fighters.** Ryu (P1) against Bison (P2): all VDP1 VRAM equal to
  CAM-015 in all 1,800 frames on both carts, screenshots 0 px.
- **Alpha** (P1 variant 1, P2 variant 0): VRAM differs every frame, as
  designed (D-068): Alpha draws the overlay parts in her own bank, 1–8 more
  commands a frame, the same spread as classic. Screens equal CAM-015 at
  300, 600, …, 1800 (0 px) on both carts; the live shot differs in 994 px,
  all in the drifting cloud by the moon (x 122–351, y 50–77), the 65-frame
  offset; both fighters equal. Timer and life equal in all frames.
- **Command peak.** Most drawn in one frame: 292 (Ryu–Bison, both builds),
  206 Alpha mirror, 204 classic mirror (199 on CAM-015). `CMD_CAPACITY` is
  1,025, so `PEAK_COMMANDS` (292) plus 10 overlays fits; `facts.py` and its
  test now carry it. No super was drawn (classic has no meter; the scripted
  Alpha fight raised none).

Not covered: supers, continues, arcade scene changes on the final image
(Task 6 build only), Alpha single-pose pixel diffs (the fight replaces them),
P2 `Z_ROOM` past `0x060DB774` and slot sharing between the two fighters
(static review, open), physical Saturn.

Follow-up (2026-12-21, [EXP-0069](../EXP-0069/README.md)): the record scan above
skipped one 74-record array (its limit is 64), the thrown poses, and sixteen
overlays here lie on a sleeve, a thigh stripe or the suit, or miss part of the
beret. `CA78 CA84 CC30 CC58 D2CC D32C D39C`, and `C590`, left stock here, do show
some of it.
`--pose-berets on` corrects all of these.

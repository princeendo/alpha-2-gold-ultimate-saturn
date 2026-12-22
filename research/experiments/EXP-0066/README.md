# EXP-0066 — Cammy meets Shin Akuma

Task: CAM-010
Status: DONE
Confidence: SUPPORTED

## Observation and hypothesis

Before each Arcade fight `0x0601EA10` calls the `0x0601EABC` literal with
the stock Shin Akuma check `0x060243A6` in `r3` (in the built images, after
EXP-0026's rewrite of that caller; the stock code calls both checks
directly). Since CAM-009 that literal is
`challenger_guard` in `DEMO_CAVE2` (EXP-0042 `build_demo.py`), which sends
ID `1E` in either slot to the rival check `0x0602431C` alone, so a Cammy run
never meets Shin Akuma (`14`). EXP-0026 saw an exception (vector
`0x06036EC4`, `PR=0x060112CC`) as Shin Akuma walked in for Cammy on the
EXP-0025 image, before any demo lookup had a `1E` entry. Two `1E` faults on
that path are recorded: the BDMUS name pointer `0x00014000` (D-033), since
answered by CAM-008's loader hook `0x0600E2E2`, and the box-offset table
`0x0604EDF4` read past its end, which EXP-0042 traced to the same vector and
return address and which `box_lookup` now answers.

Static reading of the stock `0.BIN` (NWD `tools/sh2/disasm.py` at `876cd71`,
MIT, run unchanged; listings not kept, re-run with the commands in
Reproduction):

- The caller runs both checks only when game `+0x2F`, `+0x30` and `+0xA1`
  are 0 (`0x0601E9F4..0x0601EA0A`; Versus, Training and the challenger
  flag, EXP-0041). The Shin Akuma check reads the game state (`r4`) and the
  human's slot. It returns when `+0x1B` = 3 (two humans,
  `0x060243BA..BE`) or human `+0xE9` is set (`0x060243CE..D4`), and needs
  the Shin Akuma bit `0x00100000` clear in the beaten mask `+0x50`
  (`0x060243D6..DE`). With `+0x8C` set he is chosen at once; otherwise it
  needs `+0x1C` = 0, human `+0xD3` = 0 (no round lost and no continue:
  `0x0601FB20..0x0601FB2C` stores `FF` there when the human loses a round,
  and EXP-0044 saw it stay for the rest of the run), (human `+0xCC` & 1) =
  human `+0xA1` (0 for P1, so P1 must confirm the fighter with X, Y or Z:
  `+0xCC` is 0 or even then and odd after A, B or C, from `0x06016910`;
  EXP-0047 logged 0 and 1 for Cammy; every leg here used X, so a Cammy in
  the A/B/C colours was not run; the rule is stock and holds for every
  fighter), `+0x54` = 7 (it stays 7 after Shin
  Akuma and after a continue, observed; it is the index of the first
  course opponent not yet beaten, `0x06023454..0x06023496`, so all seven
  course opponents before the final are beaten: the eighth fight, or the
  ninth if the rival, who is in none of Cammy's course rows, D-061, was
  fought before it; static reading, no leg fought the rival) and human `+0xE6` ≥ 3
  (`0x0602444C..0x0602447C`), as EXP-0041 lists. Its only per-ID input is the human's ID
  (`+0xA2`) as a bit index into the code masks `0x30042210` (`+0x8C` ≠ 0
  path) and `0x70042210` (`+0x8C` = 0 path) (`0x0603347C` returns
  `1 << ID`): if the bit is set, `+0x8B` becomes `2B` instead of `2A`. ID
  `1E`'s bit is set only in `0x70042210`, so on the normal path Cammy gets
  `2B`, as stock `04`, `09`, `0D`, `12`, `1C` and `1D` do, while the Bison
  control gets `2A`. For `1E` the helper takes the byte table at
  `0x0603345C` to `0x06033508` (`and #3,r0` and two `rotr`: `1 << 30`).
- The demo setup's Shin Akuma branch (`+0x8B >= 0x2A`, `0x060246CC..0x06024712`; the literals `0x0600C0A4` and
  `0x0600C1A4` and the `#0x2A` are loaded at `0x060246CC..D0`)
  takes the record list from the human's overlay (`@0x0600C0A4` or
  `@0x0600C1A4`, `+0x80`) and the fixed speaker string `0x0604B68E`; the
  pack, layout, box and frame lookups (k = 3) it reaches already have `1E`
  entries (D-058, D-059; only the portrait/layout hook is listed in
  Reproduction, the pack, box and frame hooks rest on those records).
  `PL1E0.Z` holds the generic Shin Akuma exchange (D-057).
- The rival check `0x0602431C` runs after the Shin Akuma check and does not
  read what it wrote (EXP-0041): when its own gates hold (one human and
  human `+0xE9` clear, as for the Shin Akuma check, and the rival's bit
  clear in `+0x50`, human `+0xE4` ≥ 5, `+0x1C` = 0, human `+0xD3` = 0,
  `0x06024332..0x06024382`) it overwrites the choice (`0x06024384..9C`).
  For Cammy that is Dhalsim (`0x0604B5CE` = `0F` in the built image,
  CAM-009; Reproduction dumps the byte) at the same check. The legs won on time, which leaves `+0xE4`
  at 0 (D-060), so they never exercise this.

Hypothesis: letting `1E` reach the Shin Akuma check is the only change a
Cammy run needs to meet Shin Akuma under the stock conditions (the Shin
Akuma check's, with the rival check not firing at the same check, as for
stock fighters), with the
pre-fight exchange and no exception.

## Controlled change and prediction

One change, behind a new `build_combined.py` option `--cammy-shin` (on by
default with `--cammy-demo final`): in `challenger_guard` two `nop` replace
`cmp/eq #0x1E,r0` and its `bt` to the rival check, so every ID up to `1E` runs
both checks in stock order and IDs `1F` and above still run neither. Both
forms are the same length, so no label or literal moves. `build_demo`'s
`cave2_assembler`, `assemble_cave` and `patch_program` take `shin` as a
required argument; EXP-0065's `build.sh` now passes `--cammy-shin off` so its
recorded hashes should still hold (its image hash `7fdb4315…ba37b9b1` equals
this run's control, built through EXP-0066's `build.sh` with the same
builder inputs and `--cammy-shin off`, so with the new builder and another
output folder; EXP-0065's updated `build.sh`, rerun on 2026-12-22, gives it too).

| Location | Original | Replacement | Purpose |
|---|---|---|---|
| `0.BIN` bus `0x0600BCD0` (file `0x3CD0`) | `881E 8903` | `0009 0009` | Let `1E` fall through to the Shin Akuma call |

Track 1 of the image differs from the control's in 60 bytes, all in one
2,352-byte sector (index 37, counting from 0): those 4 bytes and 56 bytes of
that sector's EDC/ECC (counted with the Python one-off in Reproduction).

Prediction: when the stock conditions above hold (in these runs: one
human, every round won (forced, see Procedure), no continue, human `+0xE6` ≥ 3 once the seven
course opponents are beaten, human `+0xE4` < 5 so the rival check does not fire), Cammy's next fight
(her eighth in these runs) is Shin Akuma after the generic three-line exchange, with no SH-2 exception, then
Bison's demo and final and the title, with no cart and with 4 MiB; when
`+0xE6` < 3 the check runs and declines; on the
control it is not called; stock Bison's Shin Akuma route is
unchanged.

## Inputs, tool versions, and configuration

| Input | SHA-256 | Bytes |
|---|---|---|
| Stock Track 1 `local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin` | `75207b44…211f60f9` | 472,573,248 |
| `local/evidence/EXP-0003/track1-files.json` | `6ca4a98a…9d8cf04e` | 119,217 |
| `local/evidence/EXP-0005/final-isolated/run.wav` | `dfb503d4…957cff59` | 29,568,048 |
| `local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin` | `8cc6166c…d7a3105e` | 9,728 |
| `local/mednafen/gold-us/mednafen.cfg` | `3a049c56…496d9f35` | 652,750 |
| BIOS `local/mednafen/gold-us/firmware/mpr-17933.bin` | `96e106f7…3330266f` | 524,288 |
| Mednafen 1.32.1 agent build, sibling `cyberbots_saturn_en_translation` at `bac6fde`, `vendor/mednafen/build-agent/src/mednafen` (GPL, its own agent patches, not changed here) | `2fc3d547…8b0aeaaf` | 21,378,040 |

Every run uses `EXP-0025/launch.sh` (isolated `gold-us` profile, dummy SDL,
`-sound.volume 0`, `GOLD_MEDNAFEN` unset so the binary above is used).
Each leg's `mednafen.log` names its cart (table below). Builds go through
`build_combined.py` as EXP-0065's, with `numpy==2.5.5`, `scipy==1.18.1` and
`pillow==13.0.0`, the sibling `sor_collection_saturn` at `c7432fd8`
(`tools/disc/iso_to_bin.py`, MIT, read-only) and the NWD assembler at
`876cd71` (`tools/sh2/asm.py`, MIT, run unchanged). Python 3.13.13 through
uv 0.11.7 (`./invenv.sh`), Apple clang 21.0.0 and SDL2 2.32.74
(Homebrew `pkg-config` 3.0.10; `sdl2-compat`) for `live_keys.dylib` (the versions of 2026-12-19,
the day of the runs); system `python3` 3.14.4 (`/opt/homebrew/bin/python3`) for
`disasm.py` (3.15.3 from 2026-12-21, when the `+0x54` and `+0xD3` readings
were added); `xxd` 2025-08-24; `/bin/bash` 3.2.57, `shasum` 6.02 (for
`tracks.sha256`), `/usr/bin/grep` 2.6.0-FreeBSD, `/usr/bin/awk`
20200816, and the system `cmp`, `sed`, `tr`, `tail`, `head`, `cat`, `ls`,
`tee`, `cp`, `rm`, `ln`, `mkdir`, `mkfifo`, `basename`, `dirname`, `sleep`
and `kill` of macOS 26.7.3. The harness (`EXP-0025/drive.py`, through
`arcade_run.py`, `observe.py`, `demo_trace.py` and `fight.py`) imports
`night_warriors_deluxe/tools/mednafen` (same checkout, `876cd71`; MIT,
read-only, not changed). Builder as run (file
times before the builds): `EXP-0027/build_combined.py` `c53e7c9a…4e26c060`
(32,867 B; commit `044312e`; its docstring changed on 2026-12-21, after review round 12) and `EXP-0042/build_demo.py` `5640f4c7…9311dc6e` (12,495 B). No
input was changed. Run date 2026-12-19; the `+0xE6` replays `e6-*/`: 2026-12-21.

## Procedure and exact commands

1. `build.sh EV` builds the image (default options at the time; now also
   `--portrait-beret off --figure-colours off --pose-berets off --classic-ending off
   --ending-palettes off`, see EXP-0067 to EXP-0071) and the control (`--cammy-shin off`) into `build/EXP-0066/`, replacing them, and writes
   its logs into `EV`.
2. `shin.sh clear RUN CART FIGHTER [image|control]`: cold boot, select the
   fighter on P1, win every round on time from `fight1-active` to the title
   (`observe.py ... win 'until 2.1.0.0'`, which stops on any SH-2 exception
   vector hit), then trace the demos before `clear-vs14` and `clear-vs0a`
   with `demo_trace.py` from the checkpoint saved before each.
3. `shin.sh cont SRC RUN CART`: from Cammy's `clear-vs14.mc0` lose to the
   continue screen, continue, reselect Cammy, trace the next pre-fight demo,
   then win to the title.

Every round was decided by debugger writes, not played: in each new live
round `win` (`observe.py` and `demo_trace.py`) sets the CPU's actual and
displayed life words (`0x0604F9E0`, 4 bytes) and the round timer
(`0x0604F3CD`) to 1, and `lose` does the same to P1's life
(`0x0604F5E0`), so the round ends on time. No field that either challenger
check reads was written; the rounds won this way still feed the game's own
counters such as `+0xE6`.

`shin.sh` refuses a RUN folder that holds files and exits non-zero if any
step fails, `select.log` shows the wrong fighter ID (`1e` or `0a`) or
`arcade_run.py` finds the wrong classic mark, a `demo_trace.py` log does not end
on its demo against the right fighter (`end`; it
prints `budget` and exits 0 when it runs out of frames), the retry trace
is not Cammy's (`id=1E`), or a run does not stop on the title state
(`2.1.0.0`). The trace-end and retry checks (round-6 review) and the
selected-ID check (round 7) were added after the runs, as were the mark and the
demo's fighter (round 18); the others were in
the version run. All nine cited trace logs end on `end`, both retry logs show
`id=1E`, and the `select.log` files show `selected 1e` for the Cammy legs
and `0a` for `bison-none`.

```sh
unset GOLD_CART GOLD_MEDNAFEN
e="$PWD/local/evidence/EXP-0066"
s=research/experiments/EXP-0066/shin.sh
bash research/experiments/EXP-0066/build.sh "$e"
bash $s clear "$e/cammy-none" none cammy
bash $s clear "$e/cammy-extram4" extram4 cammy
bash $s clear "$e/bison-none" none bison
bash $s clear "$e/cammy-none-control" none cammy control
bash $s cont "$e/cammy-extram4" "$e/cammy-extram4-cont" extram4
bash $s clear "$e/cammy-none-2" none cammy
bash $s cont "$e/cammy-none-2" "$e/cammy-none-2-cont" none
```

The first four `clear` legs ran in parallel and ended between 16:17 and
16:22 (file times). A `cont`
leg from `cammy-none` started with `cammy-extram4-cont` at 16:22 and
stopped at once (that run never reached `clear-vs14`; the leg left an empty
folder, removed); `cammy-extram4-cont` ran 16:22–16:31. `cammy-none-2`
(16:32–16:56) was then run to get a no-cart image run that met the
conditions, and `cammy-none-2-cont` followed (16:56–17:06) (file times).
An earlier run with a first version of `shin.sh` (which swallowed step
failures), of the legs `cammy-none`, `cammy-extram4`, `bison-none`,
`cammy-none-cont` and `cammy-extram4-cont` (no control leg), is superseded
and not cited; its files are kept in `local/evidence/EXP-0066.r1/`, and its builds were byte-identical
(`tracks.sha256` equal).

## Observed result and evidence

Builds: control Track 1 `7fdb4315…ba37b9b1` (482,670,384 bytes), equal to
the EXP-0065 image (the default build before this change); image Track 1
`9426e594…45ed89b1` (482,670,384 bytes) (`tracks.sha256`). Both builds'
cue sheet `a5f0d6fd…19671345` (250 B) and Track 2 `77f50b84…7bcb5ae2`
(8,662,416 B) equal the stock files (hashed by hand, not in
`tracks.sha256`). Each Cammy leg's `selected.png` shows regular (blue)
Cammy, not classic, by eye: `cammy-none` and `cammy-none-control`
`d979e38a…3ce9dfe7` (38,582 B), `cammy-none-2` and `cammy-extram4`
`c7376058…696c29dc` (38,580 B); `bison-none` `456c3288…c9da468b`
(36,495 B). The `cont` legs' reselection was checked by `id=1E` only.

`E6` is human `+0xE6` in the first `demo_trace.py` fields line with
`+0x54` = 7 in `shin.log` where the route has `14`, otherwise in
`final.log` (both just after the eighth-fight checks), and in `retry.log`
for the `cont` legs (`+0x54` stays 7 at the ninth-fight and post-continue
checks); check calls are traced only by `demo_trace.py` (the eighth-
and ninth-fight checks and the post-continue check), not by `observe.py`; routes are the `route`
lines of each `driver.log`.

| Leg (build, cart) | Route (opponent IDs) | `E6` | At the eighth-fight checks | After |
|---|---|---|---|---|
| `cammy-none` (image, none) | `0e 07 10 05 01 09 03 0a` | `02` | `shin-check` (`PR 0600BCDA`), then `rival-check`; no challenger (every other listed condition holds in the logged fields, so `E6` < 3 is why, by static reading) | Bison demo (five draws), Bison, title at frame 41,898 |
| `cammy-none-2` (image, none) | `10 01 0c 0b 0e 07 03 14 0a` | `03` | `shin-check`, then `rival-check` (did not fire); Shin Akuma, `+0x8B` = `2B`; `BDMUS1E.PAK`; three draws, speakers `00 01 01`, records `060A8004/18/2C` (her overlay), "Who are you?!" and the two generic replies | Bison demo (five draws, records `0607123C..0607128C`, as CAM-008), Bison, title at 45,079 |
| `cammy-extram4` (image, 4 MiB) | `0e 07 10 05 01 09 03 14 0a` | `0A` | as `cammy-none-2` | as `cammy-none-2`, title at 46,171 |
| `cammy-none-control` (control, none) | `09 05 02 10 07 08 03 0a` | `06` | `rival-check` only: no `shin-check` hit at the traced eighth-fight checks although `E6` ≥ 3 | Bison demo (five draws), Bison, title at 42,561 |
| `bison-none` (image, none; stock) | `0d 02 11 04 10 05 09 14 00` | `07` | `shin-check`, then `rival-check` (did not fire); Shin Akuma, `+0x8B` = `2A`; `BDMUS0A.PAK`; speakers `00 01 01`, records `060A7534/48/5C` and lines as EXP-0041 `shin` (cross-run: EXP-0041's stock-disc run from an EXP-0039 checkpoint, compared with its README text; its log is archived) | Ryu (`00`) after Shin Akuma as in EXP-0041, title at 45,254 |
| `cammy-none-2-cont` (image, none) | lost to `14`, continued | `03` | next check: `shin-check`, `rival-check`, neither chose; `+0x1C` = `01` and human `+0xD3` = `01` there | Bison demo (five draws), Bison, title at frame 19,681 of the leg |
| `cammy-extram4-cont` (image, 4 MiB) | lost to `14`, continued | `0A` | as `cammy-none-2-cont` | as `cammy-none-2-cont`, title at 19,592 |

`mednafen.log` reads `Cart: None` in `cammy-none`, `cammy-none-2`,
`cammy-none-control`, `bison-none` and `cammy-none-2-cont`, and
`Cart: 4MiB Extended RAM` in `cammy-extram4` and `cammy-extram4-cont`.
`cammy-none-2/shin-m01.png` and `shin-m02.png` show Cammy's portrait in the
upper box with "Who are you?!" and Shin Akuma's in the lower box with his
reply (looked at by eye). No file under `local/evidence/EXP-0066/` has a hit
on the four exception entries `0x06036EB4`/`BC`/`C4`/`CC` that `observe.py`
watches (the `grep` in Reproduction).

| Evidence (`local/evidence/EXP-0066/`) | SHA-256 | Bytes |
|---|---|---|
| `tracks.sha256` | `d676352a…81fc01c2` | 286 |
| `build-image.log` | `d8040444…3e79624c` | 13,582 |
| `build-control.log` | `903e9f8f…2c7dcee3` | 13,584 |
| `bison-none/driver.log` | `d93f59d2…0490bb0b` | 6,579 |
| `cammy-extram4-cont/driver.log` | `54f2735c…b8d09ef4` | 2,662 |
| `cammy-extram4/driver.log` | `3cff08be…69a6b5b3` | 7,656 |
| `cammy-none-2-cont/driver.log` | `3c268978…843439c7` | 2,646 |
| `cammy-none-2/driver.log` | `c23ca02b…fe1df621` | 7,601 |
| `cammy-none-control/driver.log` | `cab5c136…9fca2a19` | 6,566 |
| `cammy-none/driver.log` | `c482f8f2…65e00602` | 6,228 |
| `bison-none/mednafen.log` | `8c52a296…8a15058c` | 4,157 |
| `cammy-extram4-cont/mednafen.log` | `d8951ceb…a343f293` | 3,998 |
| `cammy-extram4/mednafen.log` | `6fb33e5f…aee62b67` | 4,274 |
| `cammy-none-2-cont/mednafen.log` | `1f9b2b5c…47a1fd4e` | 3,977 |
| `cammy-none-2/mednafen.log` | `7866918a…ca9cd49a` | 4,253 |
| `cammy-none-control/mednafen.log` | `774df41b…5dd4f1f0` | 4,307 |
| `cammy-none/mednafen.log` | `30a0747d…84692223` | 4,237 |
| `bison-none/observe.log` | `344bf3fc…8aeadb4d` | 27,337 |
| `cammy-extram4/observe.log` | `f1cad1a8…2b76986c` | 27,175 |
| `cammy-none-2/observe.log` | `5190576d…5724dde7` | 26,628 |
| `cammy-none-control/observe.log` | `d40b599b…3c27f57f` | 24,249 |
| `cammy-none/observe.log` | `c4577961…f4bd6dcc` | 24,288 |
| `bison-none/shin.log` | `4c4a7592…312d0d05` | 2,976 |
| `cammy-extram4/shin.log` | `a3974076…e923e385` | 2,976 |
| `cammy-none-2/shin.log` | `4e711f29…2207cc6d` | 2,976 |
| `cammy-extram4/final.log` | `9379c6f7…31a39e1b` | 3,569 |
| `cammy-none-2/final.log` | `aef6ce9b…2ba0f4dd` | 3,569 |
| `cammy-none-control/final.log` | `08d3cd0d…f1117b3a` | 3,499 |
| `cammy-none/final.log` | `8307ab4e…8c6ec962` | 3,566 |
| `cammy-extram4-cont/cont.log` | `f73d7ea3…95857d78` | 2,918 |
| `cammy-none-2-cont/cont.log` | `050515ad…eb5406c6` | 3,017 |
| `cammy-extram4-cont/retry.log` | `5e816213…148449b2` | 3,190 |
| `cammy-none-2-cont/retry.log` | `b748da21…6b5b5db3` | 3,190 |
| `cammy-extram4-cont/after.log` | `0e1bdf27…51f74cb4` | 6,042 |
| `cammy-none-2-cont/after.log` | `ce1754b7…3d2559f6` | 5,877 |
| `cammy-none-2/shin-m01.png` | `23601e20…2f388a8d` | 20,197 |
| `cammy-none-2/shin-m02.png` | `16d2bdc9…c2183b60` | 20,922 |
| `e6-67-vs04/e6.log` | `1c052487…e9297af3` | 3,347 |
| `e6-r18-vs0e/e6.log` | `ea7d1beb…bd36af3f` | 3,342 |
| `cammy-none/select.log` | `8b8352ff…e28809a0` | 147 |
| `cammy-none-2/select.log` | `900912f5…d097aa87` | 147 |
| `cammy-extram4/select.log` | `9c221afe…068e41a9` | 147 |
| `cammy-none-control/select.log` | `65f19fe1…b68568de` | 146 |
| `bison-none/select.log` | `9ec29ae0…f5b47f66` | 147 |

[`evidence.tsv`](evidence.tsv) lists path, bytes and SHA-256 of every save state, memory
dump, log and sample table in that folder (written on 2026-12-22, review round 31), and of
`screenshots.tsv` there, which lists every screenshot the same way. To check them:

```sh
awk -F'\t' '{print $3 "  " $1}' research/experiments/EXP-0066/evidence.tsv |
  (cd local/evidence/EXP-0066 && shasum -a 256 -c --quiet)
```

Starting checkpoints (`local/evidence/EXP-0066/`; each `clear` leg starts
from its own `fight1-active.mc0`, saved by `arcade_run.py select` after a
cold boot; the traces start from the checkpoint before `clear-vs14` or
`clear-vs0a`, the `cont` legs from a copy of `clear-vs14.mc0`, equal to the
source leg's, and the retry trace from `reselect-s001.mc0`). Opponent order
and `+0xE6` vary between cold boots, so these, not the commands, fix each
leg's route:

| Checkpoint | SHA-256 | Bytes |
|---|---|---|
| `cammy-none/fight1-active.mc0` | `767d5e79…d1702537` | 2,373,870 |
| `cammy-none-2/fight1-active.mc0` | `6ec1a990…620af7f8` | 2,448,793 |
| `cammy-extram4/fight1-active.mc0` | `9499d456…f13e5187` | 2,379,164 |
| `bison-none/fight1-active.mc0` | `a826e035…97aa3e79` | 2,300,861 |
| `cammy-none-control/fight1-active.mc0` | `87eaee15…877c3a77` | 2,407,190 |
| `cammy-none/clear-vs03.mc0` | `3ff2d0d2…e76b0df6` | 2,421,601 |
| `cammy-none-control/clear-vs03.mc0` | `b6ea6d13…a722f506` | 2,427,044 |
| `cammy-none-2/clear-vs03.mc0` | `854d2bf1…7a95348a` | 2,338,348 |
| `cammy-extram4/clear-vs03.mc0` | `400e7b6c…0d14e2ad` | 2,434,461 |
| `bison-none/clear-vs09.mc0` | `2c889c45…ea42515a` | 2,412,717 |
| `cammy-none-2/clear-vs14.mc0` | `5077cdf4…e2a88d26` | 2,410,253 |
| `cammy-extram4/clear-vs14.mc0` | `ad2da7cb…e5934eca` | 2,415,233 |
| `cammy-none-2-cont/reselect-s001.mc0` | `93d35d2d…1d8a3667` | 2,438,592 |
| `cammy-extram4-cont/reselect-s001.mc0` | `86e35a13…96cd89bb` | 2,442,414 |

Scripts: `build.sh` as run `dad01c9c…e5d538fc` (890 B; commit `044312e`); on
2026-12-21 EXP-0067 added its new option's `off` value to both builds, so they stay as
recorded: then `4669f56a…e55642ac`, and with EXP-0068's `--figure-colours off` `87f4b3a8…3daab530` (1,064 B), and with EXP-0069's `--pose-berets off` `3e602fe4…0f4fdc69` (1,100 B), and with
EXP-0070's and EXP-0071's `--classic-ending off --ending-palettes off` now `d0f593e2…23d8c717` (1,198 B), rerun on 2026-12-22:
both images reproduced; `shin.sh` as run
`de87be0f…bf1b597f` (4,189 B; that version not kept); since the run it changed only in its header comment, in taking a
relative RUN or SRC from the caller's folder, in its EXIT trap reading
the pid files through a variable (round-2 review) and in finding its own
file for the usage text (round 3) and in checking that each trace reaches
its demo and the retry is Cammy's (round 6), in checking the selected ID
and printing its usage without fixed line numbers (round 7), none of which changes
the recorded runs (absolute paths without quotes): then `af020011…470a2028` (5,188 B).
Round 18 made it check the fighter in each demo and set its trap before the launch: now
`8d2cc444…02b14f17` (5,251 B; since review round 26 `082fdb52…8dbed310`, 5,355 B, which also requires the
ending before the title; all kept clear logs show it; since round 35 `3356522f…32dcafc5`, 5,359 B, whose
trace check no longer takes a life value for the opponent's ID; all kept trace logs pass it), run once as `clear … none cammy` (`cammy-none-r18/`, 2026-12-21).
She met Shin Akuma again there (route `01 09 08 0E 04 0B 03 14 0A`), then Bison and the title: `observe.log` `bf1d7dea…2dfcf46c` (26,862 B), `shin.log` `2db2f01b…27ae65ea` (2,976 B), `final.log` `bb2663b3…a1f50c56` (3,569 B).

## Conclusion and uncertainty

Supported in Mednafen, in the builder's default image (`--cammy-demo final`), not the v0.1.0 release (`--cammy-demo skip` keeps the skip; builder reading, not rebuilt): with `--cammy-shin on`, the Shin Akuma check runs for
a P1 Cammy Arcade run (traced at the eighth- and ninth-fight checks and after
a continue; before every fight by static reading of `challenger_guard`). When it held its stock conditions
(`cammy-none-2`, no cart; `cammy-extram4`, 4 MiB) she met Shin Akuma after
her seventh opponent, saw the generic Shin Akuma exchange from her own
overlay, fought him with no SH-2 exception, then got the Bison demo, Bison
and the title; when `+0xE6` was 2 (`cammy-none`) the check ran and declined
(that `+0xE6` < 3 is why is a static reading against the logged fields; no
stock fighter with `+0xE6` < 3 was run).
On the control it was not called at the traced eighth-fight checks, even
with `+0xE6` = 6. `+0xE6`
is raised in two places, by a static reading of the battle code in a saved state:
the KO win routine `0x0607B0B4` (write `0x0607B0DE`) and the time-over one
`0x0607B7E2` (write `0x0607B818`). Each adds 1 when the winner's life word `+0x5C`
is `0x90` (144); [EXP-0044](../EXP-0044/README.md) logged both. In the five first `clear` legs it
equals the number of the first 14 rounds (seven fights) that ended with P1 life
still 144 (2, 3, 10, 6 and 7, counted from `observe.log` by the last command in
Reproduction). Some later runs read one higher, such as `cammy-none-r18` (7 against
6, from its `clear-vs14.mc0`; the replay in `shin.log` reached 8), EXP-0067 `cammy-none` (9 against 8), EXP-0068 `classic-none` (6 against 5)
and EXP-0069 `seventh/over-cammy` (7 against 6).
A replay of the EXP-0067 fight where it rose by 3, from its checkpoint
`clear-vs04` with writes to `+0xE6` logged (`e6-67-vs04/e6.log`), shows why there:
the time-over routine ran twice in the second round (frames 1066 and 1095), with
life 144 both times. A replay of the `cammy-none-r18` fight (`e6-r18-vs0e/`) went
differently and did not raise it. So it can exceed the number of perfect rounds.
Why the routine runs twice, whether that needs the win-on-time writes, and
whether there are other writers is open. The win-on-time method (debugger writes, see Procedure) left it
between 2 and 10. After a loss to Shin Akuma and a continue she
went on to the Bison demo and Bison, and Shin Akuma was not offered again;
both `+0x1C` = `01` and human `+0xD3` = `01` were observed at that check,
and which of those conditions declines it is a static reading. On the `+0x8C` = 0 path (every leg) Cammy runs with `+0x8B` = `2B` (observed), which the Bison control
does not exercise; the demo treated it as the Shin Akuma scene (EXP-0041
reads `2A` and `2B` alike there), and other readers of `+0x8B` are not
traced. Stock Bison's Shin Akuma exchange and the Shin Akuma-then-Ryu tail of his
route match EXP-0041 in the one leg run (no cart); that is a cross-run,
cross-build comparison against EXP-0041's README text, not a matched
control leg. Why EXP-0026's exception no longer occurs is inferred:
both recorded `1E` faults on that path (D-033's BDMUS name, EXP-0042's
`0x0604EDF4` over-read) are now answered, and neither was re-traced alone.

Not covered: Cammy as P2 or a challenger joining (`arcade_run.py` selects
P1 only), classic Cammy (same ID; she has since met him with 4 MiB, EXP-0067, and
with no cart, EXP-0068 `classic-none` and EXP-0069 `over-none`), a stock
fighter's continue after losing to Shin Akuma, a run where the rival check
fires at the eighth fight, the `+0x8C` path (Shin Akuma chosen at once at
any fight's check, with mask `0x30042210`, so Cammy would get `+0x8B` =
`2A`; no leg set `+0x8C`), 1 MiB and other cartridges,
audio, the stand-in poke (stopped after the image was built; not kept), and
a physical Saturn.

## Reproduction

Use a fresh evidence folder (for example `e="$PWD/local/scratch/EXP-0066"`)
in the Procedure block, so the cited logs are not overwritten; `shin.sh`
refuses a non-empty RUN folder, but `build.sh` overwrites its three files in
`EV` and replaces `build/EXP-0066/`. Opponent order and `+0xE6` vary from
run to run; repeat any leg that feeds a `cont` leg (`cammy-none-N` and
`cammy-extram4`) until its route has `14`, or its `cont` leg stops at the
missing `clear-vs14.mc0`. Replaying a cited leg's exact route from its kept
checkpoint is not scripted; `shin.sh clear` always cold-boots and selects.

Static listings of the stock `0.BIN`, then of the guard, its caller with its
gates and literals, the portrait/layout hook and the demo setup's Shin
Akuma branch in the built image and control:

```sh
files=local/scratch/EXP-0066-stock-files
./invenv.sh python -m tools.disc.iso9660 \
  "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract "$files" > /dev/null
for r in 0x0601E9F4:0x0601EA18 0x0602431C:0x060243A6 0x060243A6:0x06024518 0x060246CC:0x06024714 0x0603345C:0x0603351A \
  0x06023440:0x060234A4 0x0601FB18:0x0601FB30 0x06016910:0x06016980; do
  python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py "$files/0.BIN" \
    --base 0x06008000 --start "${r%:*}" --end "${r#*:}"
done
for b in image control; do
  out="local/scratch/EXP-0066-$b-files"
  ./invenv.sh python -m tools.disc.iso9660 \
    "build/EXP-0066/$b/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
    --extract "$out" > /dev/null
  for r in 0x0600BCBC:0x0600BCF8 0x0601E9F4:0x0601EA18 0x0601EAB8:0x0601EAC0 \
    0x0602431C:0x06024518 0x0603345C:0x0603351A \
    0x0602457C:0x06024586 0x060245F4:0x060245F8 0x060246CC:0x06024714; do
    python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py "$out/0.BIN" \
      --base 0x06008000 --start "${r%:*}" --end "${r#*:}"
  done
  xxd -s $((0x0604B5CE - 0x06008000)) -l 1 "$out/0.BIN"  # Cammy's rival: 0F
  # against stock, the checks and helper differ only in the CAM-009
  # rival-scene literal at 0x06024440 (060234DE -> 0600B990; cmp prints
  # 1-based decimal offsets and octal bytes: 115778-115780):
  cmp -l "$files/0.BIN" "$out/0.BIN" |
    awk '$1 > 115484 && $1 <= 115992 || $1 > 177244 && $1 <= 177434'
done
```

The byte count of the Track 1 difference, and the exception-vector search:

```sh
./invenv.sh python -I -c 'import sys
a, b = (open(p, "rb").read() for p in sys.argv[1:])
d = [i for i in range(len(a)) if a[i] != b[i]]
print(len(d), sorted({i // 2352 for i in d}))' \
  "build/EXP-0066/control/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  "build/EXP-0066/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
# -D skip: each leg's keys.fifo would block a plain recursive grep
/usr/bin/grep -D skip -rlE '06036E(B4|BC|C4|CC)' local/evidence/EXP-0066 || echo none
```

The two `+0xE6` replays (EXP-0066 `e6_trace.sh`; the first runs used a copy of it
without the argument check, and round 23 made it work from any folder; run again
as `EXP-0069/e6-try/`, two frames earlier with the same double count, and as
`EXP-0069/e6-r32/`, `e6-r33/`, `e6-r33-damaged/` and `e6-r35/` with the same writes while review
rounds 32 to 35 gave it a check of its log. `e6_check.awk` now requires a won match and, for each
round that ended with P1's life full, a write by `0x0607B818`; all these logs pass it, and
`e6-r33-broken/`, with the watch on `0604F66C`, fails):

```sh
x=research/experiments/EXP-0066/e6_trace.sh
bash $x local/evidence/EXP-0066/e6-67-vs04 EXP-0067 local/evidence/EXP-0067/cammy-none clear-vs04
bash $x local/evidence/EXP-0066/e6-r18-vs0e EXP-0066 local/evidence/EXP-0066/cammy-none-r18 clear-vs0e
```

Perfect rounds among the first 14 rounds of each `clear` leg (state
`1.2.2.3` with P1 life 144), to compare with the `E6` values above:

```sh
for leg in cammy-none cammy-none-2 cammy-extram4 cammy-none-control bison-none; do
  printf '%s ' "$leg"
  grep -E "^state .*'main': \(1, 2, 2, 3\)" "local/evidence/EXP-0066/$leg/observe.log" |
    head -14 | grep -c "'life': (144,"
done
```

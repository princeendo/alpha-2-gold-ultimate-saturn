# EXP-0035 — QA-001 release-candidate coverage

- Task `QA-001`
- Status `IN_PROGRESS` (the gate waits on Colin's release-scope decision;
  see [Gate result](#gate-result))
- Confidence `CONFIRMED` in Mednafen 1.32.1 for the rebuild, the failure
  case and the route and feature checks below. Physical results are
  copied from HW-001 and HW-002 and are `REPORTED` (by eye and ear, no
  recording).

## Question and controls

QA-001 asks for a coverage table for the release build, with emulator and
physical results kept apart, no cart and 4 MiB exercised, and known
exceptions listed. Its start condition is a named release scope, and Colin
has not named one. This record takes the only candidate the ledger
supports, the builder's default image that HW-002 ran, and asks three
questions that do not depend on the decision:

1. Does the normal entry point (the combined builder with no options)
   still produce the HW-002 image byte for byte, so the HW-001/HW-002 and
   EXP-0029 to EXP-0034 results apply to this hash? Does the INT-001
   design-review failure case (`--layout prototype`) still exit 1 and
   write nothing?
2. Do the fighter-order cases the open questions list as untested (Cammy
   as P2 in Versus, and a Cammy mirror) work on this image with no cart and
   4 MiB?
3. Do the jab pose counts and Rose's Soul Spark samples, last measured on
   the EXP-0027 combined image, hold on this image? EXP-0029 to EXP-0033
   changed the image after EXP-0027, and EXP-0034 checked only that the H4
   to H6 routes load the same files.

The controls are the EXP-0033/EXP-0034 hashes and catalog, the EXP-0034
Versus route for P1 Cammy (cue `3C`, stage `0000`), the EXP-0027 jab and
Rose tables, and the EXP-0019 control movies and EXP-0027 Rose traces
restored from the homelab archives.

## Inputs and tools

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Stock Track 1 (`local/disc_images/saturn_gold_us`) | 472,573,248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| Stock Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| Stock CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| EXP-0003 `track1-files.json` | 119,217 | `6ca4a98a20b75004bdada3fbaae1391ec43db884c5f70c7b62ead6fc9d8cf04e` |
| EXP-0005 `final-isolated/run.wav` | 29,568,048 | `dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59` |
| EXP-0025 `portrait-stock/cammy-portrait.bin` | 9,728 | `8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e` |

- The combined builder `research.experiments.EXP-0027.build_combined`
  (the normal entry point) at this commit, through [build.sh](build.sh).
  Python 3.13.13, NumPy 2.5.5, SciPy 1.18.1 through `./invenv.sh`.
- `night_warriors_deluxe/tools/disc/iso9660.py --check` at
  `876cd71192cd0c6e6df979bf402169d14db3471d`, unchanged.
- Mednafen 1.32.1 agent build (`2fc3d547…eaaf`) for the Versus routes,
  the EXP-0017 cart-debugger build (`mednafen-cart`) for the jab's stage checkpoint, and the SCSP key-on
  trace build `aud-002-build` (`c1da9f15…c41e`) for Rose, as in EXP-0027
  and EXP-0034. Every run uses the EXP-0028 or EXP-0008 launchers: SDL
  dummy video and audio, background app, `-sound.volume 0`, and a copy
  of the isolated `local/mednafen/gold-us` profile.
- New: [build.sh](build.sh), [versus_p2.sh](versus_p2.sh) and
  [feature_checks.sh](feature_checks.sh). Changed: EXP-0008
  `schedule.py` gains `--extra-up N` (default 0) and EXP-0027
  `rose_checks.sh` passes `GOLD_VERSUS_EXTRA_UP` (default 0) to it; with
  the defaults both print the same schedules as before, checked by
  diffing the `p2-mixed` roster schedule against the committed version.

## Release candidate and failure case

`bash research/experiments/EXP-0035/build.sh`:

| Build | Arguments | Exit | Output |
| --- | --- | ---: | --- |
| release | none (builder defaults: `--unlock default`, `--gen-gain 10.41` with the limiter) | 0 | Track 1 `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` (481,282,704 bytes), Track 2 `77f50b84…5ae2` and CUE `a5f0d6fd…1345` (stock) |
| prototype | `--layout prototype` (INT-001 design-review failure case) | 1 | none. `Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3` |

The release Track 1 equals the EXP-0033 `limited` image and the HW-002
card image. Its catalog (`release-files.json`) reports 204,627 sectors
with no sync, mode or address errors and is identical to the EXP-0034
`image-files.json` except for the track path. So every HW-002 result and
every EXP-0033/EXP-0034 emulator result applies to this hash unchanged.

## Cammy as P2 and the Cammy mirror

[versus_p2.sh](versus_p2.sh) from a halted cold boot, pad input only, no
RAM writes, with no cart and 4 MiB:

| Step | No cart | 4 MiB |
| --- | --- | --- |
| Unlock byte at the title | `00` | `00` |
| Match A: pad 2 Up once from Ryu | P2 `1E`. P1 Ryu `00`. RYU stage, stage word `0000` | same |
| Match A loads and music | `PL00_CHA.BIN` at `0x00290B10`, `PL1E_CHA.BIN` at `0x00200000`, `PL000.Z`, `PL1E1.Z`, `ST00.Z`, `PL000.SET`, `PL1E0.SET`. One request, cue `3C` (frame 3937), `S3C0`/`S3C1` (her theme, as P1 Cammy in EXP-0034) | same frames |
| Match A round transition | Live at frame 3951 (timer 99). Pad 2 presses X and C four times each. Time-over at timer 0 (frame 8707), round two at timer 95 by frame 9307 with the same stream names and no new request | same |
| Match A Quit | `(12,2,0,0)` then Mode Select | same |
| Match B: both cursors to `1E` by fighter byte | P1 `1E`, P2 `1E`. RYU stage, `0000` | same |
| Match B loads and music | `PL1E_CHA.BIN` once (shared archive), `PL1E0.Z`, `PL1E1.Z`, `ST00.Z`, `PL1E1.SET`. Cue `3C`, `S3C0`/`S3C1` | same frames |
| Match B round, Quit | Live (timer 99 at frame 15186), both pads attack, Quit to Mode Select. Screenshot: P2 Cammy in her alternate (blue) palette | same |
| Unlock byte at the end | `00` | `00` |

The two logs are identical except for the `Cart:` line (`p2-none.log`
`1d6512a7…f70b`, `p2-extram4.log` `adfeffd4…19cb`). The fighters never
touched (life `144` throughout), so this checks selection, loading, music,
the round transition and Quit, not combat between them.

The first no-cart run (`fault/p2-none.log`, `f5f14b43…308e`) moved both
cursors with Up presses for match B and got Cammy against Gen (`1E`,
`11`): each pad's Versus cursor keeps its last row, so pad 2 started on
Cammy. Match A in that run read the same as above. The script now uses
`pick`.

## Jab on the release image

[feature_checks.sh](feature_checks.sh) `anim` runs EXP-0027
`anim_checks.sh` unchanged with an EXP-0035 roster key file. P1 Zangief
versus P2 Rose in Versus, `ST05.Z` forced by stage word `0005`, paced
replay at 0.962 with the 83 ms jab offset.

| Cart | P1 archive, overlay | P2 Rose archive | Jab poses | Refreshes | Starts | Timer steps | Block frames |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| 4 MiB | `PP10_CHA.BIN`, `PL1F0.Z` | `PL09_CHA.BIN` at `0x02401000` (cart) | 6, 6, 6 | 18, 19, 19 | 486, 601, 716 | 13 steps of 48 (one 47) | 0 |
| 1 MiB | `PL10_CHA.BIN`, `PL100.Z` | `PL09_CHA.BIN` at `0x00290B10` | 5, 5, 5 | 19, 19, 18 | 486, 601, 716 | 12 steps of 48 (one 47) | 0 |
| None | `PL10_CHA.BIN`, `PL100.Z` | `PL09_CHA.BIN` at `0x00290B10` | 5, 5, 5 | 19, 19, 18 | 486, 601, 716 | 12 steps of 48 (one 47) | 0 |

Every figure equals the EXP-0027 combined-image table, including the
13/12 timer-step counts. EXP-0027 `jab_compare.py` against the EXP-0019
matched control movie for the same cart, restored from the 2026-12-03
archive (`matched-extram4.ac5xuE` `edeb8b05…c5c5`, `matched-extram1.7u8Ian`
`cc4f4d3a…0f46`, `matched-none.NxuT58` `80e53d89…1003`, each equal to its
manifest hash), reports the same ordered attack-pose masks for all nine
jabs (`jab-compare-*.txt`). The release movies are `149bccf3…b1e8`
(4 MiB), `ba34b922…0303` (1 MiB) and `07b32593…d64b` (none).

**Replay fault.** The first runs used the EXP-0016 `mixed.keys`
unchanged and failed in `jab_measure.py` ("expected a complete
uncontaminated standing idle cycle", one idle pose). The probe named no
known archive, and the staging probe hit with both fighter registers
`0x11` (Gen). The stock replay reaches Zangief with pad 1 Up ×2 and Rose
with pad 2 Up ×9, wrapping up from Ryu. The default image's Versus list
ends GEN, CAMMY (D-049), so each count now stops one row short. The
EXP-0035 roster file adds pad 1 Up at 4290 ms and pad 2 Up at 6180 ms
(the schedule's 270 ms step), giving Up ×3 and Up ×10. With it the probe
names the expected archives above. The failed runs are under
`fault/anim-stock-keys`. This is a fault in replaying old keys on the new
list, not in the image: EXP-0034's routes pick fighters by byte.

## Rose on the release image

[feature_checks.sh](feature_checks.sh) `rose` runs EXP-0027
`rose_checks.sh` with `GOLD_VERSUS_EXTRA_UP=1` (Rose Up ×10 and Zangief
Up ×3 for the CAMMY row), stage word `0008` (`S091.MUS`), the SCSP
key-on trace build, and fast-forward pace 3.21 for the fights.

**No cart, both orders.** The first attempt
(`fault/load/rose-none.log` `ab674354…967e`) fired all 94 keys of the P1
and P2 traces, and the rerun below gave the same figures:

| Order | Call, projectile | Pitch | Pan | Call r | BGM L/R | EXP-0027 |
| --- | --- | --- | --- | --- | --- | --- |
| Rose P1 | `0x4CF54`, `0x45AF6` (`8a9cb188…`, `4d676b43…`, from `PL091.SET`) | `7156`, `7000` | `15` | 0.817, 0.568 | 0.23/0.32, 0.15/0.22 | same samples, pitch, pan; r 0.798, 0.585 |
| Rose P2 | `0x642B8`, `0x5CE5A` | `7156`, `7000` | `07` | 0.824, 0.604 | 0.32/0.23, 0.22/0.13 | same samples, pitch, pan; r 0.824, 0.624 |

Projectiles follow their calls by 0.236 and 0.254 s (P1) and 0.236 and
0.253 s (P2), against 0.235 and 0.253 s in EXP-0027. Both check_mix runs
passed. EXP-0027 `compare_traces.py` stops at key-on 5 or 6 because these
traces hold 75 key-ons against EXP-0027's 73 (`none-p1-trace.56wwDb`
`f55c55be…682d`, `none-p2-trace.Ky60Qf` `79925b22…8b98`, restored from the
2026-12-05 archive with their manifest hashes). [align_traces.py](align_traces.py)
aligns the sequences without times. In both orders every difference is
before the fight: the two extra cursor key-ons (sample `fef447c3…`, one
per pad's added Up press, panned to that pad's side) and the next three
selection sounds keyed in rotated SCSP slots. All 55 key-ons after control
index 18, which include both Rose calls and projectiles and the Lariat,
equal EXP-0027 in slot, start, length, sample hash and all 32 registers,
within 56 (P1) and 90 (P2) samples of time. Traces: `none-p1-trace.LfUGwz`
`ed5c0abb…bf67`, `none-p2-trace.K322BM` `047b6a8c…9776`.

**Both carts with the reselect (load-gated rerun).** The first attempts
missed their host-time deadline (`capture.sh` stopped the emulator with
keys still withheld) while other sessions held the one-minute load average
at 42–240 on 12 cores: the no-cart reselect fired 124 of 158 keys, the
4 MiB roster 12 of 18, and a rerun 4 of 18 at the title (`fault/load`,
`fault/load2`). No image fault is implied. The rerun that counts waited
until the load average stayed below 14 for two minutes (it started at
22:10:50 with a load of 6.49) and fired every key in every capture (94
per fight trace, 158 per reselect).

| Trace | Rose samples | Call r | Key-ons (EXP-0027) | Alignment with EXP-0027 |
| --- | --- | --- | --- | --- |
| None, Rose P1 | Mirror `0x4CF54`/`0x45AF6`, pan `15` | 0.817, 0.568 | 75 (73) | 55 fight key-ons equal, ≤56 samples |
| None, Rose P2 | Mirror `0x642B8`/`0x5CE5A`, pan `07` | 0.824, 0.604 | 75 (73) | 55 equal, ≤90 samples |
| 4 MiB, Rose P1 | Mirror, as no cart | 0.817, 0.568 | 75 (73) | 55 equal, ≤56 samples |
| 4 MiB, Rose P2 (mirror Zangief, cart archive) | Mirror, projectiles 0.256 s after each call | 0.519, 0.705 | 74 (72) | 54 equal, ≤13 samples |
| None, reselect to Rose vs Ryu | Mirror, then stock mixed `0x4CA68` (`69D1`) and `0x462DE` (`6800`) | | 117 (114) | 28 Ryu-fight key-ons equal, ≤31 samples |
| 4 MiB, reselect | As no cart | | 117 (114) | 28 equal, ≤11 samples |

The 4 MiB P2 trace again has one key-on fewer than the others. Its fight
equals the EXP-0027 4 MiB P2 trace (one of Zangief's two Lariat streams
short), so the timing-dependent Lariat count (exception 3) reproduces
rather than changes. Every non-equal block is selection audio: the two
extra Up-press cursor key-ons (`fef447c3…`, panned to the pressing pad's
side) and the next three selection sounds in rotated SCSP slots. In each
reselect, the second selection adds one more: P2's third Down press back
to Ryu, then the same five selection sounds at the same times (within 3
samples) in rotated slots. check_mix passed for all four fight traces
(`align-*.txt`; `rose-none.log` `d74772e9…91f6`, `rose-extram4.log`
`e40e4bd8…0ebe`).

| Log | SHA-256 |
| --- | --- |
| `rose/none-p1-trace.r4t5R9/mednafen.log` | `9a57005b876962541f405103643daa204a3b24d0e3fd8f82ca352d7eca74b1c8` |
| `rose/none-p2-trace.V1qn8Y/mednafen.log` | `29d4e8b637cd87d40c50a13eb79fba46f94a296f82935ed4338fbf60174c6612` |
| `rose/none-reselect.1BSI7a/mednafen.log` | `81b1abf87a2d1fd3538ed45b95b84d0088a4ddf2c7df64a89f8b14d1bcbba1f2` |
| `rose/extram4-p1-trace.pJO0Ir/mednafen.log` | `9c2548c97ee2d20c5aab3d96a8a62db383f43221a41be710f30fa16ccbfbf692` |
| `rose/extram4-p2-trace.cYy7mP/mednafen.log` | `a9e87676e5ebd1d07d23de9def126489fb863663eb4a5576c55ffcd3e410fefd` |
| `rose/extram4-reselect.PWOinl/mednafen.log` | `7c247ddf15de7a68b490aad99d16d017a10156aa366ce571ce4d1b7273515fc0` |

The EXP-0027 controls are `none-reselect.KmcpAI` `0dfdfe35…339e`,
`extram4-p1-trace.4tf404` `c9eb758e…0bdd`, `extram4-p2-trace.1ojJpW`
`369c4a50…9c6b` and `extram4-reselect.HoC2lF` `de33a09c…229b`, restored
from the 2026-12-05 archive with their manifest hashes.

## Coverage table

Release candidate: the builder's default image, Track 1
`7671b4fd…c8136`. **Emulator** is Mednafen 1.32.1 (`CONFIRMED`).
**Physical** is an NTSC-J Saturn with a Satiator, by eye and ear, with
no recording (`REPORTED`): HW-001 ran the combined image `D-040`, which
shares every feature except the default unlock, stage music and Gen
level; HW-002 ran this exact hash.

| Feature | Settings and modes | Fighter order and event | Transitions | Old saves | Cart: emulator | Physical (HW-002 unless noted) |
| --- | --- | --- | --- | --- | --- | --- |
| Gen Music | Options SATURN (cold default) and ARCADE; Gen's stage in Versus and Arcade | Ryu vs Gen both slots; nine non-music events matched (EXP-0021); effects key-on for key-on with the theme image (EXP-0032) | Intro, loop, pause, round two, Quit; level +0.00/+0.26 LU after resume and in round two (EXP-0034) | Stock save loads; the choice is session-only and a cold boot returns SATURN (EXP-0021) | None, 4 MiB (EXP-0021, 0027, 0033, 0034) | Pass: level, pause, round two, loop by ear (case G). HW-001 both settings |
| Zangief jab (4 MiB) | Versus | P1 Zangief vs P2 Rose, standing jab whiff | Round start; same-session mirror reselect (EXP-0017) | Not applicable | 4 MiB six poses, 1 MiB and none five, on this hash (this record) | Pass (H4) by eye; pose count not judged or captured |
| Rose Soul Spark | Versus | Light Soul Spark, Rose P1 and P2 against Zangief; overlapping Lariat and BGM | Reselect to Rose vs Ryu restores stock samples | Not applicable | None and 4 MiB, both orders and the reselect, on this hash (fight key-ons equal EXP-0027) | Pass (H5, H6) by ear; samples not captured |
| Cammy default unlock | Arcade and Training (Bison cell, Start twice), Versus row; Survival and Akuma stock | Cammy P1 (all modes), P2 and mirror in Versus (this record) | Quit from each mode; Arcade clears and continue (EXP-0029) | Empty backup and a stock-disc save (EXP-0029) | None, 1 MiB (selection gate), 4 MiB | Pass from a cold boot in Arcade, Versus, Training (C1–C3); backup state not recorded |
| Cammy Arcade | Arcade | Her full course, continue, game over; stock Bison route regressed | Every fight, credits, ranking, title (EXP-0026, 0027, 0032) | Not tested with an existing ranking | None, 4 MiB | HW-001: clear with 4 MiB (earned unlock) |
| Cammy stage music | Arcade (stage stream); Versus and Training (her theme) | All 16 stages her courses draw; a fight after an Arcade Gen fight | One stream through intro, body and loop seam; the others identified over about 15 s each (EXP-0032) | Not applicable | None, 4 MiB | Pass over three fights (C2); opponents and cart not recorded |

## Known exceptions

These are not failures of a tested case. Each is either untested or a
documented limit. They come from [known unknowns](../../../docs/known_unknowns.md)
and the records above.

1. Physical results are reports by eye and ear. No capture confirms the
   six-pose jab (H4) or the Rose mirror samples (H5) on hardware, and
   HW-002 did not record the console, cart, backup state or C2 stages.
2. 1 MiB was run for the jab and the selection gate only. No other cart
   type was tested.
3. The Lariat's two interleaved key-on streams give 14, 15 or 16 key-ons
   depending on replay timing (EXP-0027); whether a missing one is
   audible is open.
4. `OPENING.Z` has an unpatched copy of the stage-overlay race window,
   which every Arcade clear loads; `ST12` is patched but untested.
5. A save with the Versus bits at saved bytes `0x2A`/`0x2B` set, and any
   hardware boot with an existing save, are untested.
6. Cammy has no ending story, secret challengers or pre-final boss demo;
   her clears use the stock credits and ranking.
7. Gen Music covers Gen's stage only; other stages keep the Saturn cue.
   The arcade intro is 0.25 LU under the Saturn intro offline.
8. Cammy P2 and mirror matches were checked without contact between the
   fighters.
9. Root-directory capacity is unmeasured (449 records fit).

## Gate result

**Not passed; QA-001 stays open on one decision.** The finish criterion
is a coverage table for *the selected* release scope, and the start
criterion, a scope named by Colin, is not met. This record supplies the
table for the only candidate the ledger supports, and nothing in it shows
that the design needs revision:

- The normal entry point reproduces the HW-002 image byte for byte, and
  the design-review failure case still refuses to build.
- Every emulator check on this hash passed with no cart and 4 MiB:
  - Cammy as P2 and in the mirror, through round two and Quit.
  - The jab with 4 MiB, 1 MiB and no cart, with pose masks equal to the
    EXP-0019 controls.
  - Rose in both orders and the reselect to Rose versus Ryu, equal to
    EXP-0027 key-on for key-on through every fight.
- The faults were in the test harness, not the image: stock key replays
  select the wrong fighters past the CAMMY row, and paced replays miss
  their host-time deadline on an overloaded host.

**Smallest decision needed (Colin):** is the release scope the builder's
default image, Track 1 `7671b4fd…c8136`, with the nine
[known exceptions](#known-exceptions) published as exceptions? A yes
closes QA-001 with this table, and REL-001 can start from this hash.
Naming any exception as release-blocking instead turns it into its own
bounded task before QA-001 can close. Physical sign-off of the release
remains Colin's; this record adds no physical result.

## Reproduction

From the repository root in Bash, with the builder inputs above:

```sh
exp=research/experiments/EXP-0035
ev="$PWD/local/evidence/EXP-0035"
bash "$exp/build.sh"     # release exit 0; prototype exit 1, no output
cue="$PWD/build/EXP-0035/release/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py \
  "build/EXP-0035/release/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --check > "$ev/release-files.json"
for cart in none extram4; do
  bash "$exp/versus_p2.sh" "$cue" "$ev/p2-$cart" "$cart" > "$ev/p2-$cart.log" 2>&1
done
for cart in extram4 extram1 none; do
  bash "$exp/feature_checks.sh" "$cue" "$ev/anim" anim "$cart" > "$ev/anim-$cart.log" 2>&1
done
for cart in none extram4; do   # needs a quiet host (load average below ~14)
  bash "$exp/feature_checks.sh" "$cue" "$ev/rose" rose "$cart" > "$ev/rose-$cart.log" 2>&1
done
for cart in extram4:ac5xuE extram1:7u8Ian none:NxuT58; do   # restored controls
  ./invenv.sh --with numpy==2.5.5 python -B -m research.experiments.EXP-0027.jab_compare \
    "local/evidence/EXP-0019/matched-${cart%%:*}.${cart##*:}/run.mov" \
    "$ev"/anim/matched-"${cart%%:*}".*/run.mov
done
c=local/evidence/EXP-0027/rose   # restored traces
for t in none-p1-trace:56wwDb none-p2-trace:Ky60Qf extram4-p1-trace:4tf404 \
         extram4-p2-trace:1ojJpW none-reselect:KmcpAI extram4-reselect:HoC2lF; do
  ./invenv.sh python -B "$exp/align_traces.py" "$c/${t%%:*}.${t##*:}/mednafen.log" \
    "$ev"/rose/"${t%%:*}".*/mednafen.log > "$ev/align-${t%%:*}.txt"
done
```

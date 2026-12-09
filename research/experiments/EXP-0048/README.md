# EXP-0048 — Classic Cammy built into the default image

Task: CAM-015
Status: DONE
Confidence: CONFIRMED (static gate; Mednafen 1.32.1 emulator gate with no cart and 4 MiB
against matched controls). Nothing was run on a physical Saturn: sign-off is Colin's.

Plan: [CAM-015](../../../docs/superpowers/plans/2026-12-09-cam-015-classic-cammy-build.md).
Spec: the CAM-015 row in [TASKS.md](../../../TASKS.md) and EXP-0047 Parts 4,
4b and 5.

## Observation and hypothesis

EXP-0047 proved classic Cammy by RAM pokes: 13 hooks (H1a ×3, H1b, H1c, H2,
H4, H3a, H3b in `design_hooks.py`; V1, V1b, V2, V3 in `versus_hooks.py`),
323 bytes rewritten, 291 differing. Hypothesis: the same bytes, written into
the disc by the builder inside the `cammy` component, give the same
behaviour with no pokes, change nothing else in the default image, and leave
the `off`, release and prototype builds as they were.

## Controlled change and prediction

One builder option, `--classic-cammy {on,off}` (default `on` with
`--cammy-demo final`, `off` with `skip`; `on` with `skip` is refused with
exit 2). With it on, `build_combined.cammy` applies the hook list last,
after the unlock and music patches, and claims the hooks' `0.BIN` blocks.
With `--cammy-demo final` the component now claims only the 20 bytes of the
CAM-008 guard at `0x0600B990` (its padding is stock `FF`), so the V3 cave
can own `0x0600B9A4..0x0600B9C3`. Prediction: exactly the 291 hook bytes
differ from EXP-0045's default image, in `0.BIN`, `SELECT.Z` and `PLAYER.Z`.

## Inputs, tool versions, and configuration

- Source: SRC-001 (`local/disc_images/saturn_gold_us`), catalog
  `local/evidence/EXP-0003/track1-files.json`, the EXP-0005 recording and the
  EXP-0025 portrait, as in EXP-0045's `B` function.
- Reference image: EXP-0045 default, Track 1
  `b39f1bc24e7e6e1d454262f8e3db38de38fac9477cae4bf4e58e074d43304853`,
  extracted to `build/EXP-0045/image-files`.
- Python 3.13.13 through `./invenv.sh` (`numpy==2.5.5`, `scipy==1.18.1` for
  the build). NWD assembler `../night_warriors_deluxe/tools/sh2` at `876cd71`
  (read-only).
- Mednafen 1.32.1 agent build (`2fc3d547…aeaaf`) through EXP-0028
  `launch.sh` (`33a9db71…6a81`; `-sound.volume 0`, SDL dummy video).
- New code: `classic.py` (apply the hook list; `0.BIN` blocks),
  `static_gate.py`, `built_legs.py` (the Part 5 legs on a built image with
  load checks in place of pokes, plus legs R, M and W), `run_leg.sh` (one
  leg: launch, run, stop). Tests `tests/unit/test_cam015_*.py`.
- Changed: `design_hooks.py` gains `REFILL_STOCK` and `code_hooks()` (the
  hook list from constants; `hooks()` now checks a file against it);
  `versus_hooks.py` gains `all_hooks()`; `classic_poke.py` gains a `press`
  keyword on `versus_pick`, `leg_c` and `chain_main` (default: old
  behaviour). Before/after outputs of `design_hooks.py` and
  `versus_hooks.py` are identical (`task1-design-before.txt`,
  `task1-versus-before.txt`); the golden hook digests are in
  `task1-golden.txt` (new `a2cd8d8f…35f9`, stock `16c101fb…5c28`).

## Binary change (default image against EXP-0045's)

| Hook | File | Address | File offset | Bytes | Differ | Purpose |
| --- | --- | --- | --- | --- | --- | --- |
| H1a grid bytes | `SELECT.Z` | `060829C5` | `0x1C9C5` | 1 | 1 | Bison cell, grids 3–5: `0A 18 1E` → `9E 0A 18` (third press = classic mark `9E`) |
| H1a grid bytes | `SELECT.Z` | `060829D9` | `0x1C9D9` | 1 | 1 | Bison cell, grids 3–5: `0A 18 1E` → `9E 0A 18` (third press = classic mark `9E`) |
| H1a grid bytes | `SELECT.Z` | `060829ED` | `0x1C9ED` | 1 | 1 | Bison cell, grids 3–5: `0A 18 1E` → `9E 0A 18` (third press = classic mark `9E`) |
| H1b chooser branches | `SELECT.Z` | `06068FE8` | `0x2FE8` | 8 | 2 | chooser branches to the join |
| H1c chooser join | `SELECT.Z` | `06068FF0` | `0x2FF0` | 30 | 29 | chooser join: 9E → 1E, writes mark +0x11F |
| H2 round-init hook | `PLAYER.Z` | `060763B4` | `0x7B4` | 22 | 22 | round init → cave |
| H4 refill + round-init cave | `PLAYER.Z` | `06076522` | `0x922` | 144 | 129 | refill rewritten (+0xD2=2 skip) + round-init cave (green, +0xD2=2, mark clear) |
| H3a gain entry | `PLAYER.Z` | `060807AC` | `0xABAC` | 12 | 10 | gain entry → H3b |
| H3b gain cave | `0.BIN` | `0600BBA0` | `0x3BA0` | 32 | 32 | gain cave: skip when +0xD2=2 |
| V1 CAMMY row | `0.BIN` | `06047B8C` | `0x3FB8C` | 4 | 2 | Versus CAMMY row 1E 5E FF FF |
| V1b CAMMY row, alternate table | `0.BIN` | `06047BD8` | `0x3FBD8` | 4 | 2 | alternate-table CAMMY row |
| V2 join | `0.BIN` | `060155D2` | `0xD5D2` | 32 | 28 | Versus join → V3 |
| V3 cave | `0.BIN` | `0600B9A4` | `0x39A4` | 32 | 32 | Versus cave: 5E → 1E, mark |

<details><summary>Stock and new bytes</summary>

```text
H1a grid bytes SELECT.Z 060829C5
  stock 0A
  new   9E
H1a grid bytes SELECT.Z 060829D9
  stock 18
  new   0A
H1a grid bytes SELECT.Z 060829ED
  stock 1E
  new   18
H1b chooser branches SELECT.Z 06068FE8
  stock A00D0009A00B6543
  new   A0020009A0006543
H1c chooser join SELECT.Z 06068FF0
  stock 00090009000900090009000900090009000900090009606C005C000B6EF6
  new   606C005CD1086112889E02298B00E01E9303313C2120000B6EF6011F0009
H2 round-init hook PLAYER.Z 060763B4
  stock D235420B64E364E3904F034CD033633C023C904B0424
  new   905303ECD035633C023CD133A0B16033000900090009
H4 refill + round-init cave PLAYER.Z 06076522
  stock 640324488B14906602EC22288B1084E6600C8808890C905F00EC20088B08905CE23003ED33238903905701ED71010E15604388018B14904E00EC20088B1084E6600C8808890C904700EC20088B089044E26003ED33238903903F01ED71010E15604388028B14903600EC20088B1084E6600C8808890C902F00EC20088B08902C03ED922B33238903902701ED71010E15
  new   A0266403881E0629901907EC27690E742778890D906400ECD50A20088D01E2027560C708E7056605471025618FFB75022F26410B64E362F69002AF350E24011F00D20609F2B2AB08A2869A0491828900E1023416891C903E00EC20088B1884E6600C88088914903701EC21188B10705200EC8802890C903003ED6243720161234200321C420842083323890173010E35
H3a gain entry PLAYER.Z 060807AC
  stock 2FE6E0746E4300EC20088B4E
  new   2FE6D001402B6E430600BBA0
H3b gain cave 0.BIN 0600BBA0
  stock FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
  new   E07401EC2118D2048B04705E00EC88028900D202422B000906080856060807B8
V1 CAMMY row 0.BIN 06047B8C
  stock 9E9EFFFF
  new   1E5EFFFF
V1b CAMMY row, alternate table 0.BIN 06047BD8
  stock 9E9EFFFF
  new   1E5EFFFF
V2 join 0.BIN 060155D2
  stock 677C27788908900BE5026CF604EC6DF6644CD309432B6EF66CF66DF6000B6EF6
  new   D301432BE0510600B9A404EC6CF66DF627788D036EF6D308432BE502000B0009
V3 cave 0.BIN 0600B9A4
  stock FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
  new   400001ECE25E312002298B00E11E0E14707D0E24D101412B70820009060155DC
```

</details>

## Build results (Task 3)

| Build | Options | Exit | Track 1 SHA-256 |
| --- | --- | --- | --- |
| `image` | defaults (classic on) | 0 | `d6cc93eb0a3f187080895f927b58b375e30006f6e0c716b7e4d985814bab658c` |
| `no-classic` | `--classic-cammy off` | 0 | `b39f1bc24e7e6e1d454262f8e3db38de38fac9477cae4bf4e58e074d43304853` (= EXP-0045) |
| `release` | `--cammy-demo skip` | 0 | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` (= v0.1.0 release) |
| `prototype` | `--cammy-demo skip --layout prototype` | 1 | none written; `Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3` (as EXP-0045) |
| `refused` | `--cammy-demo skip --classic-cammy on` | 2 | none written; `error: classic Cammy needs --cammy-demo final` |

All three images share Track 2 `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2`
and CUE `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345`.
`image` Track 1 is 481,327,392 bytes. Its build log lists the `cammy` blocks
`0x0600b990 20`, `0x0600b9a4 32`, `0x0600bba0 32`, `0x06047b8c 4`,
`0x06047bd8 4`, `0x060155d2 32`, and `patched PLAYER.Z 169632
6e575ba6…e7c3`, `patched SELECT.Z 152232 fe79968d…8436`, `patched 0.BIN
291368 f0756dd7…01c5`.

Static checks on `image`:

- `static_gate.py build/EXP-0045/image-files build/EXP-0048/image-files`:
  PASS, 291 differing bytes, each inside a hook and equal to its `new` byte;
  no other file changes (`static-gate.log`).
- Track 1 against EXP-0045's: 9 sectors differ (3 in each of `0.BIN`,
  `SELECT.Z`, `PLAYER.Z`), every one with valid EDC/ECC
  (`tools.disc.sector.is_valid`; `sector-check.log`).
- Rescan (`design_hooks.scan`, `versus_hooks.scan_blobs`) of the new files
  against EXP-0045's: the only new hits lie inside a hook's own range
  (`rescan.log`): H2's `bra` to the cave (`060763C0` → `06076526`), H3a's
  cave literal (`PLAYER.Z` `060807B4` = `0600BBA0`), the `0x011F` `mov.w`
  literals in H4 (`0607652A`) and H1c (`06069000`), V3's internal branch
  (`0600B9AE` → `0600B9B2`) and its `back` literal (`0600B9C0` =
  `060155DC`), and V2's cave literal (`060155D8` = `0600B9A4`).

## Procedure and exact commands

```sh
ev=local/evidence/EXP-0048
B() { name=$1; shift; ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us build/EXP-0048/$name \
  local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin "$@" > $ev/build-$name.log 2>&1; }
B image; B no-classic --classic-cammy off; B release --cammy-demo skip
B prototype --cammy-demo skip --layout prototype; B refused --cammy-demo skip --classic-cammy on
./invenv.sh python -m tools.disc.iso9660 "build/EXP-0048/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract build/EXP-0048/image-files > build/EXP-0048/image-track1.json
./invenv.sh python -B research/experiments/EXP-0048/static_gate.py build/EXP-0045/image-files build/EXP-0048/image-files
# Emulator legs (Task 4): one line of $ev/legs.txt per run, six at a time
xargs -P 6 -L 1 bash research/experiments/EXP-0048/run_leg.sh < $ev/legs.txt
```

The sector check and rescan were short scratch scripts; their outputs are
`sector-check.log` and `rescan.log`.

## Observed result and evidence

### Emulator gate (Task 4)

Every run is a cold boot of `build/EXP-0048/image` (built) or
`build/EXP-0048/no-classic` (control, = EXP-0045's default image), except leg
F, which restores the same run's own `E-fight1-live` state. Nothing is poked
into code. At each point where EXP-0047 poked (the title for `0.BIN`, each
roster before its first press for `SELECT.Z`, each live round for
`PLAYER.Z`), a `load` CHECK reads every hook target: `new` on the built
image, `stock` on the control. Classic picks are real presses: three on the
Bison cell, and one P2 Start press on the Versus CAMMY row in leg C (V1–V3,
not EXP-0047's Form A mark poke). Controls make the same inputs (two Bison
presses plus the third press's frames; the same CAMMY-row press, which the
stock row ignores). Route pokes (life and timer to end rounds, meters to 0
before a refill window, P1's life to full before the Alpha Counter phase) are
logged as `route poke`. `cart.txt` in each run directory holds the
`mednafen.log` cart line.

| Leg | Runs (built / control) | Checks (built; control) | Result |
| --- | --- | --- | --- |
| main: E, E+, A, D, A2, C (real P2 press), Alpha Counter, T2, S, T3, K, mode entries | `main-none`, `main-4m` / `main-none-ctl`, `main-4m-ctl` | 156/156 each; 135/135 each; 24 `load` checks each | pass |
| training (B with 4 MiB): A and D at GAUGE LEVEL2, 3, 1 | `training-{none,4m}` / `-ctl` | 52/52; 48/48 | pass |
| versus (C+) | `versus-{none,4m}` / `-ctl` | 40/40; 37/37 | pass |
| challenger (G) | `challenger-{none,4m}` / `-ctl` | 37/37; 34/34 | pass |
| attract (F) | `attract-{none,4m}` / `-ctl` | 0 failures in all four | pass |
| refill (R, new) | `refill-{none,4m}` / `-ctl` | 24/27 in all four (the same 3 fail in built and control: see below) | pass against the control; plan expectation for P2 wrong |
| mirror (M, new) | `mirror-{none,4m}` / `-ctl` | 34/34; 30/30 | pass |
| write watch (W, new, 4 MiB built only) | `watch-4m` | 52/52 | pass |

Key observations (built image; the control's in brackets):

- Leg C: one P2 press on the CAMMY row gives `1E` with mark `01` (V3); live,
  P2 mark `01`, `+0xD2` `02`, G2 at shadow `0xD70`, `0000` in 213 samples
  (212 with 4 MiB); P1 Alpha, blue, meter `0037`. Alpha Counter: 0 of 2,
  P2 meter `0000`, P1 life unchanged [fires 2 of 2, P2 meter `0090` →
  `0048` → `0000`].
- Leg M: both sides one press on the CAMMY row: both mark `01`, `+0xD2` `02`,
  G2 for P1 at `0xE10` and for P2 elsewhere, CRAM equal to the shadow, both
  meters `0000` in every sample (248 in the fight) through 5 hits each and a
  two-round match [two blue Alpha Cammys, meters `002D` and `0014`].
- Leg R (P1 Ryu `00`, dummy Ken `01`): P1's meter, sampled every 30 frames
  after both meters were set to 0, is identical in all four runs: LEVEL2
  `1e 3c 5a 60 60 60 60 60`, LEVEL3 `1e 3c 5a 78 90 90 90 90`, LEVEL1
  `1e 30 30 30 30 30 30 30`. P2 stays `0` in all four runs; the refill entry
  `0x06076522` ran about 240 times a window, always with R14 = P1. So stock
  never refills the Training dummy, and H4 does not change that. The plan's
  expectation "both sides reach the stock cap" was wrong for stock; the three
  P2 checks fail identically on the control image.
- Leg W (4 MiB, `Cart: 4MiB Extended RAM`): a logging write watch on
  `0x0600B98C..0x0600BFFF`, armed at the title (frame 1970), saw no write
  through a Training classic pick, live round, hits and Quit, and a Versus
  classic mirror match (every phase's check passes). The same watch command
  logged the meter and mark writes, so it was live.
- Leg F: at game over P1's mark was `01` (the round-init cave keeps it in a
  `1E` round: `0x06076530` stored `01`); the game-over slot clear zeroed both.
  No attract round init ran in 20,000 frames (as in EXP-0047), so leg F is
  closed by the same invariant.

### Harness fix during the runs

The first `main-4m-ctl` run derailed: the control's Alpha Counter KO'd P1
(life `0002` → `FFFF`), the round ended, the pause-menu Quit missed, and the
chain stopped at T2 (`cursor never reached 0a`). It is EXP-0047's recorded
hazard and is not a hook fault: the built runs never counter. `built_legs.py`
now fills P1's life (route poke `00900090`) before the counter phase, in
built and control runs alike, and all four main runs were repeated with it
(first runs kept under `local/evidence/EXP-0048/superseded/`, not used).

### Evidence

`local/evidence/EXP-0048/task4-hashes.sha256` (103,036 bytes,
`4220b47a051aa3b6ae846bd2abb3b3fb161489de42da8e860b8acf18bdc19a40`) lists the
SHA-256 of all 1,036 logs, screenshots, states, meter tables and cart lines
of the gate runs (the superseded runs and emulator profiles excluded).
Run lines: `legs.txt` (first matrix) and `legs-r2.txt` (main re-runs); the
attract legs ran as `run_leg.sh IMAGE CART attract-… LABEL attract
[--control] --from DIR/from-E-fight1-live.mc0`, each with a copy of its own
main run's `E-fight1-live.mc0`.

## Conclusion and uncertainty

CAM-015's acceptance holds in Mednafen. The builder's default image
(Track 1 `d6cc93eb…658c`) carries classic Cammy: exactly the 291 hook bytes
(323 rewritten) differ from EXP-0045's default, in `0.BIN`, `SELECT.Z` and
`PLAYER.Z`; `--classic-cammy off` reproduces `b39f1bc2…4853`, the release
reproduces `7671b4fd…8136`, the prototype layout still exits 1, and classic
with `skip` is refused. With no cart and with 4 MiB, on the built image with
no pokes, every Part 5 leg and C+ pass against matched controls on the `off`
image, legs M and R pass against their controls, and nothing writes
`0x0600B98C..0x0600BFFF` after boot in leg W.

Design review answers: Alpha Cammy and the other picks behave as on the
control (legs D, C+, G, S, K and every control); H4's shared refill gives Ryu
on P1 the stock caps sample for sample, and stock never refills the Training
dummy, so H4 cannot differ there; classic against classic in Versus works
(both green, no gauge, meter `0000`).

Not covered: other cartridges (1 MiB and others), a P2 refill for a human
side (Training has only a dummy), a challenger who wins the mirror, the
Alpha Counter's own refusal check (counters fail because the meter is 0), an
attract fight (none staged in 20,000 frames), and the physical Saturn, which
is Colin's. The open mirror-colour note (a kick-button Alpha Cammy is also
green) stays with Colin and CAM-016.

## Reproduction

See "Procedure and exact commands". Evidence is in `local/evidence/EXP-0048/`,
images in `build/EXP-0048/`.

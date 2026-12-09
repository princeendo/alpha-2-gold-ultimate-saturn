# EXP-0046 — How stock alternate forms work (EX Cammy survey)

Task: CAM-012
Status: IN_PROGRESS
Confidence: HYPOTHESIS

Plan: [CAM-012](../../../docs/superpowers/plans/2026-12-08-cam-012-ex-cammy-forms.md).
No image byte is changed in this experiment.

## Observation and hypothesis

Colin's lead (2026-12-08): every SFII character in the game has a classic
form except Akuma. EXP-0029 saw `0A 18` on the M. Bison cell. Before EX
Cammy is designed, we need to know whether a form is a new fighter ID that
reuses the base fighter's data, or new code, and which IDs are free.

## Inputs, tool versions, and configuration

- Stock image: SRC-001 Track 1
  `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9`, stock
  `0.BIN` and files extracted in `build/EXP-0041/files/` (`0.BIN`
  `01f65b36…537d`).
- Default image (Task 1 comparison only): EXP-0045 `build/EXP-0045/image`,
  Track 1 `b39f1bc2…4853`.
- Mednafen 1.32.1 agent build (`2fc3d547…`) through EXP-0028 `launch.sh`
  (EXP-0025's command line plus port-2 bindings; `-sound.volume 0`), no
  cart (`Cart: None` in each `mednafen.log`), cold boot, empty save.
- New tools: `form_map.py` (Task 1; imports EXP-0029 `select_gate.py`
  unchanged for the boot, mode entry and checks), `form_trace.py`
  (Task 2; EXP-0028 `pads.py` and the EXP-0044 `e4_trace.py` move timings).
  Tests: `tests/unit/test_exp0046_form_map.py` (4 synthetic tests, written
  first and seen to fail).

## Task 1: the form map (stock, Arcade and Training, P1; Bison cell on P2)

Each distinct cell of a 48-move roster walk was restored from the saved
roster, and Start was pressed four times on it (6 frames, then 45 idle),
reading the fighter byte (`0x0604F626`, P2 `0x0604FA26`) after each press.

| Cell (fighter) | Bytes after 0–4 presses | Forms |
| --- | --- | --- |
| `00` Ryu | `00 1B 17 00 1B` | `1B`, `17` |
| `01` Ken | `01 1A 01 1A 01` | `1A` |
| `04` Chun-Li | `04 12 1C 04 12` | `12`, `1C` |
| `0A` M. Bison | `0A 18 0A 18 0A` | `18` |
| `0B` Sagat | `0B 19 0B 19 0B` | `19` |
| `0F` Dhalsim | `0F 16 0F 16 0F` | `16` |
| `10` Zangief | `10 15 10 15 10` | `15` |
| `02` Akuma, `03`, `05` Adon, `06`, `07`, `08`, `09`, `0C`, `0D`, `0E`, `11` | unchanged | none |

- Arcade and Training give the same table.
- On P2 (Arcade), the Bison cell gives `0A 18 0A 18 0A`, the same as P1.
  So the table is not per side. In Training, P2's Start does not join.
- Every cycle wraps after its last form. Ryu and Chun-Li have two forms.
- Colin's lead holds on the stock roster: all seven SFII fighters have a
  form, and Akuma (`02`) has none.
- The default image differs only on the Bison cell (`0A 18 1E 0A 18`,
  Cammy's `1E`), as in EXP-0029.
- Each form changes the roster portrait or the small sprite. `1B`, `18`
  and `1C` show SFII-style sprites; `17` is a dark-gi Ryu; `12` is
  Chun-Li in a blue qipao. The cells with no form only animate between
  presses: every screenshot differs, because the roster is animated, but
  no fighter changes. Screenshots are hashed in `shots.sha256`.
- Two walk positions on the last row (moves 27 and 31) read differently
  between runs, but the cells and table did not change. This is probably
  a random-select position; it was not investigated.

**IDs `12`–`1F`:** `12 15 16 17 18 19 1A 1B 1C` are roster forms. `13` was
seen as Gen's second style mid-fight (EXP-0045), `14` is the stock Shin
Akuma challenger, and `1E` is Cammy. `1D` and `1F` are not seen as forms.
The disc still has `PL1D0.Z` and `PL1F0.Z` (Task 3). "Not seen" is not
"free". Task 3 settles which IDs have table entries.

## Task 2: what loads for `0A` against `18` (stock, Training, matched)

There was one checkpoint: the Training roster with P1's cursor on the
Bison cell (`t2-checkpoint/bison-cell.mc0`). Run A pressed Start 0 times
(`0A`); run B pressed it once (`18`). Both confirmed as EXP-0029's Training
leg does, chose NORMAL MODE, and waited for P1 control (`1.2.2.1`). The
dummy is Ken (`01`) in both.

**Files loaded (pack loader `0x06016BF0`/`0x060169FE`).** They are
identical except one:

- `0A`: `… PL0A_CHA.BIN PL01_CHA.BIN PL0A0.Z PL011.Z PLAYER.Z STAGE01.PAK ST01.Z PL0A0.SET PL010.SET`
- `18`: `… PL0A_CHA.BIN PL01_CHA.BIN PL180.Z PL011.Z PLAYER.Z STAGE01.PAK ST01.Z PL0A0.SET PL010.SET`

So `18` uses Bison's character graphics (`PL0A_CHA.BIN`) and set
(`PL0A0.SET`), and its own `PL180.Z` in place of `PL0A0.Z`.

**RAM (work RAM H, 1 MiB, at the live round).** Each fighter's `.Z` file
is in RAM verbatim at `0x060A2C00`: `PL0A0.Z` (75,847 bytes) in A and
`PL180.Z` (62,287 bytes) in B. Both begin with SH-2 code (`2FE6 6E43 …`,
`mov.l r14,@-r15`). This region (`0x060A2C05`–`0x060B5446`) holds 67,509 of
the 70,185 differing bytes. The P1 slot differs in 30 bytes:
- the ID at `+0xA2` and a second copy at `+0x110` (`0A`/`18`);
- pointer-like words at `+0x01A`, `+0x06E`, `+0x08A`, `+0x08E` and
  `+0x132`…`+0x143`, which point into the overlay;
- a few state bytes.

Two ~5 KB runs at `0x060562E0` and `0x06057741`, and 66 bytes at
`0x0606396A`, also differ. They were not identified, and the two dumps
are 23 frames apart.

**Inputs (same timings, facing the dummy).**

| Input | `0A` | `18` |
| --- | --- | --- |
| Charge away 70, toward + HP (Psycho Shot) | Psycho Shot fireball (`0A-special-f20.png`) | **A different move**: a Psycho Crusher-style rush (`18-special-f20.png`), his SFII move on that input |
| Meter `0x90`, away 70, toward 6, away 6, toward + HP (Psycho Crusher super) | **Super**: the screen darkens (mean brightness 88 → 22–23 on frames 12–42) | **No super**: no darkening (89–91 throughout), the same rush again; no level gauge shown for P1 |

**Decision (plan Task 2):** a form is **new code** in its own fighter
overlay (`PLxx0.Z`, here `PL180.Z`). It is loaded in place of the base
fighter's. It shares the base fighter's graphics and set files, and the
same input gives a different move, with no super on this input. Task 3
finds which tables map `18` to Bison's graphics, and whether code branches
on the ID.

## Evidence (`local/evidence/EXP-0046/` unless the path says otherwise)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `shots.sha256` | 59438 | `03f4fce3bed91c8249100b24cf74d4c1f13cfc94854cc48d775d849e07486cec` |
| `stock-p1/form_map.log` | 4743 | `425a622633fde08721e432c469da63574cdf2e5d16bff787743f459856dd6562` |
| `stock-p2/form_map.log` | 757 | `e435650eb728bf19ada5018c6d04b37a1c734e99bc7d78661f30f01567216f87` |
| `default-p1/form_map.log` | 4761 | `6d46f87046cf82cd9ccabe67a14658b9b8995d3bf828811f327c3f5a37d34686` |
| `stock-p1-first/form_map.log` | 3447 | `fff432f02fc169b615a1d66bd7665765e882b0fbd47bc6a0bef3c8ff5b3c9347` |
| `default-p1-first/form_map.log` | 3465 | `a7152f8f24a9337b1e7c4e5c3305277a0149df9a0a1f91ea544653e93f80419d` |
| `probe-p2/probe-01.png` | 35774 | `01718400bcd95dae1dc9ff3c2e03e8c380131580ecc41b94b8f405eb6c753400` |
| `probe-p2/probe-02.png` | 36647 | `5e6843ab173cbb5b19ca3d34fccc2eea75ab70e97276a21baf85d79fc8ab2647` |
| `probe-p2/probe-03.png` | 35286 | `384ef33545d3ce8c51868bbc1069e271aeddbe60dbbcb02dbfeaddfb011f3687` |
| `t2-checkpoint/checkpoint.log` | 785 | `9c79cf9c93500f24f1c550b47da89b812d2826bfb5a116a1548883e6f2a3d7a0` |
| `t2-checkpoint/bison-cell.mc0` | 2030163 | `7593ebd72f71a86c9652ff164de8c2d00c98e81f8eada897603893f18ab3e510` |
| `stock-p1/roster-arcade.mc0` | 2005208 | `b4a6cff0142096e717064e80f4a54266261eb7723e3070402af7e365477de68d` |
| `stock-p1/roster-training.mc0` | 2001286 | `d2b9a26a2d56ab5c1a6036f7d7f11f47fce6349f957be25affb543b4f28e983f` |
| `t2-0A/trace.log` | 1699 | `0b25ccd1854c9621da8912fc95c36a99c1c51cd9091c01d5ef67ae1870604b7b` |
| `t2-18/trace.log` | 1699 | `1b6f700414a3bd735d948c874d5cadc4070b7234727e3156d7990a25c0c9a9d8` |
| `t2-0A-intro/trace.log` | 1699 | `f585048bcdf63f94310738c8ccf30a3dd4f4ba42b167ad608da55c46807eb058` |
| `t2-18-intro/trace.log` | 1699 | `98bb97283c43eeaf6267d541a35b0fc4857bc225e0f79b43c93ce22da7d28154` |
| `build/EXP-0046/ram-0A.bin` | 1048576 | `b1313e2bea72ddf63c276e80b08668fa3d2a9b7f72fc8ace6d8b5e8217eccb8a` |
| `build/EXP-0046/ram-18.bin` | 1048576 | `dbd8efba89b355c41909c78a98ec34defa84f12a7edc2d4bb71899d4272462ea` |
| `build/EXP-0041/files/PL0A0.Z` | 75847 | `b7435b396844021f1b54ee31a588957a16a94154d70458b6a7c6e89ebbc617b6` |
| `build/EXP-0041/files/PL180.Z` | 62287 | `1a457eb32f9df69f8937e4ec5099feb0adc6f25643895234da8b70b474da2dbe` |
| `build/EXP-0041/files/PL0A_CHA.BIN` | 310166 | `61eea1b8da13880a70e869efe2174bcc66714d718e309f12bb5158ba6a5dd7bd` |
| `build/EXP-0041/files/PL0A0.SET` | 104448 | `4c108b52201b4c264bddbf124bfe33a2f9fd97111f0a5bd2bd6f75a0ed777864` |
| `stock-p1-first/roster-training.mc0` | 2001268 | `2a43198736f2aa8c58c007547d609e56f11e0189464071a26ddb68ffc9d39363` |

`stock-p1-first`, `default-p1-first`, `t2-0A-intro`, `t2-18-intro` and
`stock-p2/first/` are the first runs, kept as records. The P1 tables
equal the reruns. The intro traces entered the moves during the FIGHT!
intro, so nothing happened. The first P2 legs walked the wrong path, then
crashed on a shadowed name and on an existing screenshot.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0046
stock="$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
def="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
f="./invenv.sh python -B research/experiments/EXP-0046/form_map.py"
t="./invenv.sh python -B research/experiments/EXP-0046/form_trace.py"
# each run: mkdir -p RUN; bash research/experiments/EXP-0028/launch.sh RUN CUE; sleep 2; ...;
# kill "$(cat RUN/mednafen.pid)" "$(cat RUN/fifo-holder.pid)"
$f $ev/stock-p1 --mode arcade --mode training > $ev/stock-p1/form_map.log     # stock CUE
$f $ev/stock-p2 --mode arcade --side 2 > $ev/stock-p2/form_map.log            # stock CUE
$f $ev/default-p1 --mode arcade --mode training > $ev/default-p1/form_map.log # default CUE
cp $ev/stock-p1-first/roster-training.mc0 $ev/t2-checkpoint/                   # stock CUE
./invenv.sh python -B research/experiments/EXP-0028/pads.py $ev/t2-checkpoint ck "load roster-training" \
  "idle 2" "cell 0a" "idle 30" "read 0604F626 1" "save bison-cell" snap > $ev/t2-checkpoint/checkpoint.log
cp $ev/t2-checkpoint/bison-cell.mc0 $ev/t2-0A/; cp $ev/t2-checkpoint/bison-cell.mc0 $ev/t2-18/
$t $ev/t2-0A 0A bison-cell 0 > $ev/t2-0A/trace.log                             # stock CUE
$t $ev/t2-18 18 bison-cell 1 > $ev/t2-18/trace.log                             # stock CUE
```

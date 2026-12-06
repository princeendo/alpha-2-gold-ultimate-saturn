# EXP-0029 — Cammy selectable from a cold boot

- Task `CAM-005`
- Status `DONE`
- Confidence `CONFIRMED` in Mednafen 1.32.1 with no cart, 1 MiB, and
  4 MiB, with an empty backup RAM and with a stock-disc save. The
  physical check is HW-002 and is reserved for Colin.

## Observation and hypothesis

On hardware the stock `CAM` unlock worked, but Cammy was not selectable
after a power cycle ([EXP-0028](../EXP-0028/README.md#physical-results-2026-12-04)).
Colin decided that she should be unlocked by default. The unlock is one
byte, `0x0600CC3A`, in work RAM (EXP-0023, EXP-0024). Hypothesis: few
code sites read it, and the ones that decide selection can be made to
ignore it.

## Readers and writers of the unlock byte

A scan of every Track 1 file under 2 MB (not `.MUS` or `.SET`) for the
big-endian literals `0600CC30..3F` found these users of `0600CC3A`.
[scan_literals.py](scan_literals.py) repeats the scan (see
[Gate review follow-up](#gate-review-follow-up-2026-12-05)).

| File and address | Access | Effect |
| --- | --- | --- |
| `0.BIN` `0x0600E94C..E956` | Write | Boot clears `0x0600C000..CFFF` to zero. The file holds `FF` there. |
| `SELECT.Z` `0x06068FC8` | Read | Roster-table chooser. A clear byte branches (`bt/s` at `0x06068FCE`) to the stock-table exit `0x06068FEC`. A set byte continues into the EXP-0025 mode gate. |
| `0.BIN` `0x06014D6C` | Read | Versus list setup. A clear byte branches (`bt` at `0x06014D70`) and stores zero in the list flags `0x060635A5`. A set byte stores `F0`, which adds the CAMMY row, then ORs bits 0 and 1 from bytes `0x2A` and `0x2B` of the saved block at `0x060462E6`. |
| `0.BIN` `0x0601FC5A` | Read | After a match. With the byte set, a sum of two counters of 99 or more stores a value in `0x0600CC39`. That byte's use was not traced. |
| `0.BIN` `0x060324BC` | Write | The stock score-entry unlock stores `FF` (EXP-0023). |
| `BACKUP.Z` `0x06067318` | Read | Save: copies the byte into the backup record. |
| `BACKUP.Z` `0x060674AA` | Write | Load: copies record byte `0x195` back. |

[trace_flag.sh](trace_flag.sh) logged every CPU read and write of
`0x0600CC35..CC3F` on the EXP-0027 image from power-on, with no cart. To
Mode Select the only accesses were three BIOS writes (`0x00002F06`) and
the boot clear. The unlock byte read `00`. `BACKUP.Z` is loaded during
boot, but with an empty backup RAM nothing wrote the byte back. On the
Arcade and Training rosters every access was the chooser read (53 hits).
Entering Versus gave one read at `0x06014D6C` and the mode-setup writes
of `0x0600CC36` and `0x0600CC37` at `0x0602766A..C`. The runtime readers
are therefore the static ones.

With the stock value `FF` written at Mode Select on the EXP-0027 image,
the Versus list gained a CAMMY row after GEN (fighter `1E`, flags `F0`).

## Decision

The byte is read in two places that decide selection, so the smallest
change is to remove those two branches. Nothing is added, and the byte,
its writer, and its save and load keep their stock behaviour.

- Setting the byte during boot was rejected. It needs new code after the
  boot clear. A backup load would also store a saved `00` over it
  (`0x060674AA`), which would lock Cammy again for anyone with an older
  save. It would also open the `0x0600CC39` rule at `0x0601FC5A`, which is
  not part of this task.
- The other modes follow the stock unlocked behaviour. Versus lists
  Cammy and Training offers her on the M. Bison cell, as stock does once
  the unlock is earned. Arcade offers her through the EXP-0025 gate.
  Survival and Akuma keep the stock table, as they do with the unlock set.
  Colin accepted this rule on 2026-12-05.
- The `0x0600CC39` rule still needs the earned byte. Entering `CAM` after
  a Bison clear still sets it.

## Binary changes

[build_unlock.py](build_unlock.py) checks the original bytes and the
EXP-0025 gate before each edit.

| File and CPU address | File offset | Original | Replacement | Purpose |
| --- | --- | --- | --- | --- |
| `SELECT.Z` `0x06068FCE` | `0x2FCE` | `8D0D` (`bt/s 0x06068FEC`) | `0009` (`nop`) | The chooser ignores the unlock byte. Its delay slot `072C` (`mov.b @(r0,r2),r7`) now runs in line, then the EXP-0025 gate at `0x06068FD2`. |
| `0.BIN` `0x06014D70` | `0xCD70` | `8946` (`bt 0x06014E00`) | `0009` (`nop`) | The Versus list setup ignores the unlock byte and stores `F0`. |

The [combined builder](../EXP-0027/build_combined.py) applies both in
its Cammy component. `--unlock default` is the default. `--unlock earned`
omits them and reproduces the EXP-0027 image.

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Pinned Track 1 (`T-1222H V1.000`) | 481,282,704 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| Pinned Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| Pinned CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| Catalog `local/evidence/EXP-0003/track1-files.json` | 119,217 | `6ca4a98a20b75004bdada3fbaae1391ec43db884c5f70c7b62ead6fc9d8cf04e` |
| EXP-0005 `final-isolated/run.wav` | 29,568,048 | `dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59` |
| EXP-0025 `portrait-stock/cammy-portrait.bin` | 9,728 | `8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e` |

- Mednafen 1.32.1 agent build (Cyberbots `build-agent`), SHA-256
  `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`,
  with the isolated `gold-us` profile, SDL dummy video and audio,
  `SDL_MAC_BACKGROUND_APP=1`, and `-sound.volume 0`, through the EXP-0025
  and EXP-0028 launchers.
- Night Warriors Deluxe agent client, SH-2 disassembler, and ISO
  validator at `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT), unchanged.
- EXP-0025 `arcade_run.py`, EXP-0026 `observe.py`, and EXP-0028
  `pads.py`, unchanged.
- Python 3.13 through `./invenv.sh`, NumPy 2.5.5, SciPy 1.18.1.

## Failure case and builds

The INT-001 design-review failure case, the Rose/animation byte
collision, was repeated on the changed builder. With `--layout prototype`
it stops before creating its output directory:

```text
Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3
```

It exited with status 1 and `build/EXP-0029` did not exist afterwards.

| Build | Track 1 SHA-256 | `0.BIN` | `SELECT.Z` |
| --- | --- | --- | --- |
| `--unlock earned` (control) | `775037cc1517d23402b4577e1511f7c65beb412768a90467a9e627673b7cc494` | `db65c40d…6b0f` | `685d3acc…d7bd` |
| Default (candidate) | `0742fa980ee489e80cd57f820665934c3e3b48cf6634c08a4259d5acdce47da5` | `dd62030d03a6aa08e2b805c0c9be1cf4034eb481de3cabadb4bafd4755abfaa4` | `32733960c0472c4b7383d5fa7f1db5abfbb0080855d88da1e4124f165b1242f6` |

The control equals the EXP-0027 image, so the option leaves the verified
build reproducible. Both tracks are 481,282,704 bytes. Track 2
(`77f50b84…5ae2`) and the CUE (`a5f0d6fd…1345`) are the pinned
originals in both builds. A sector-by-sector comparison of the two
Track 1 files found two differing sectors: sector 55 (`0.BIN` offsets
`0xCD70..CD71`, `8946` → `0009`) and sector 1935 (`SELECT.Z` offsets
`0x2FCE..2FCF`, `8D0D` → `0009`). No other user byte differs.

The EXP-0027 [audit](../EXP-0027/audit.py) passed on both builds. For
the candidate it reports 1,316 `0.BIN` bytes changed from stock (the
control has 1,314), each claimed by one component, with Cammy at 399.
Every prototype `0.BIN` is still reproduced. The Night Warriors Deluxe
ISO validator read 449 root entries on the candidate without errors.

## Selection gate

[select_gate.sh](select_gate.sh) cold-boots one image and runs
[select_gate.py](select_gate.py). It saves a Mode Select checkpoint, then
enters each mode from it with pad input only. No run on the candidate
writes the unlock byte, except the `default-set` case, which writes the
stock value `FF` to stand for an earned or loaded unlock. A roster leg
reads P1's fighter byte `0x0604F626` on a fixed walk of 24 cells, then on
the M. Bison cell after zero, one, and two Start presses. Logging
breakpoints cover the unlock byte, the two file loaders, and the four
SH-2 exception vectors.

| Run | Image, cart | Unlock byte | Arcade Bison cell | Versus list, flags | Training Bison cell | Survival, Akuma Bison cell |
| --- | --- | --- | --- | --- | --- | --- |
| `default` | Candidate, none | `00` | `0A 18 1E` | 19 rows, `1E` after `11`; `F0` | `0A 18 1E` | `0A 18 0A` |
| `default` | Candidate, 4 MiB | `00` | `0A 18 1E` | 19 rows, `1E` after `11`; `F0` | `0A 18 1E` | `0A 18 0A` |
| `default-set` | Candidate, none | `FF` written | `0A 18 1E` | 19 rows; `F0` | `0A 18 1E` | `0A 18 0A` |
| `earned-set` | Control, none | `FF` written | `0A 18 1E` | 19 rows; `F0` | `0A 18 1E` | `0A 18 0A` |
| `earned-clear` | Control, none | `00` | `0A 18 0A` | 18 rows; `00` | `0A 18 0A` | `0A 18 0A` |

- **Cold boot.** At the title and at Mode Select the candidate's unlock
  byte read `00` with both carts (`Cart: None` and `Cart: 4MiB Extended
  RAM` in the emulator logs). It stayed `00` in every leg.
- **Arcade.** Two Start presses on the M. Bison cell selected `1E` and
  showed Cammy's portrait and name. X, X, X then gave a live round one
  (`(1,2,2,1)`) with `1E` against a random first opponent (`0E` with no
  cart, `04` with 4 MiB). The loader opened `PL1E_CHA.BIN`, `PL1E0.Z`, and
  `PL1E0.SET`.
- **Versus.** The list flags `0x060635A5` read `F0`, and the list had a
  CAMMY row after GEN. Cammy against Ryu on the RYU stage (stage word
  `0000`) reached a live round with `1E` and `00`.
- **Training.** The M. Bison cell gave `1E`. After the fighter and dummy
  prompts and NORMAL MODE, round one started with `1E` against Ken and
  both life words at 144. Training keeps main state `(1,2,2,0)`.
- **Survival and Akuma.** Two Start presses returned to `0A`, as on the
  control with the byte set. These modes keep the stock table.
- **Stock selection.** The 24-cell walk read `00 05 04 07 01 00 05 04 0D
  0E 10 0F 11 0D 0E 10 0B 03 08 09 06 0B 03 08` in all 20 roster legs of
  the five runs. The first Start press on the Bison cell gave `18` in
  every leg. The first 18 Versus rows are `00..11` in every run.
- **Readers.** The only PCs that read the byte were `0x06068FC8` on the
  rosters and `0x06014D6C` on entering Versus. Nothing wrote it after the
  boot clear. No exception vector fired.

Apart from the unlock byte, the first Arcade opponent, and one BIOS
write address during boot, the two `default` logs and the `default-set`
and `earned-set` logs are identical line for line.

## Arcade route

[cammy_route.sh](cammy_route.sh) repeats the EXP-0026 acceptance runs
(EXP-0027 `cammy_checks.sh`) on the candidate from a cold boot. It omits
the `--unlock` write. Each run read the unlock byte as `00` after
selection and again at the end. `observe.py` logged no read or write of
the byte and no exception vector during the steps it observed. Its
breakpoints start after selection, so the first roster visit and the
continue reselection (`arcade_run.py`) ran without them; the selection
gate covers the roster reads.

| Run | Cart | Observation |
| --- | --- | --- |
| Cammy, no-continue clear | None | `selected 1e`. Opponents `0D 02 11 04 10 05 03 0A`. Sixteen round wins and seven `CDMWUS1E.PAK` loads. The challenger guard skipped seven times and the boss-demo routine took its skip path once. The ending routine passed `0A`, loading `ENDING0A.PAK` and `PLEND.SET`, then `CONGRA.PAK`, `CONT.PAK`, and `OPENING.BIN`. Title at frame 38,063, then 6,000 attract frames. |
| Cammy, no-continue clear | 4 MiB | `selected 1e`. Opponents `0F 05 02 10 07 08 03 0A`. The same hooks and loads. Title at frame 37,919. |
| Cammy, game over and continue | None | A loss to Rolento loaded `CDMLUS0E.PAK`, then GAME OVER and the title at frame 8,292. From the checkpoint, a second loss and a continue at `(1,3,1,6)` opened the roster on M. Bison (`0A`). Two Start presses reselected Cammy with the byte clear. She cleared through Charlie and Bison. `ENDING0A.PAK`, `CONT.PAK`, and `OPENING.BIN` followed, with no CONGRATULATIONS, as in EXP-0026. Title at frame 43,899. |
| Stock M. Bison clear | None | `selected 0a` with no Start press. Opponents `05 0D 08 0F 07 11 09`, the challenger `14`, then `00`. Eight `CDMWUS0A.PAK` loads, two `BDMUS0A.PAK` loads, `ENDING0A.PAK` with `r4=0A`, `CONGRA.PAK`, and the title at frame 44,685. |

These match the EXP-0027 Cammy table in hooks, loads, and end states.
The opponents differ because the course follows selection timing. The
no-cart clear logs 17 round lines because Gen changes actor between
rounds.

## Driver faults

- The first `select_gate.py` stepped 1,800 frames in one call and hit
  the agent's 30-second halt timeout. It now steps 600 at a time.
- Its Training leg first waited for main state `(1,2,2,1)`. Training
  stays at `(1,2,2,0)`, so the leg now checks the life words after
  NORMAL MODE.
- With nine emulators running at once, one `earned-set` control run read
  `0A 19 0C` in Survival. A key event arrived late and moved the cursor
  one cell after the check. The driver now rechecks the cell 30 frames
  later. The five reported gate runs were made two at a time after that
  change. Key events reach the emulator through a FIFO and are not tied
  to the frame step.
- The first `trace_flag.sh` Training leg did not wait for the roster,
  which takes about 700 frames to load. The retained trace is the rerun.
- These faults were in the drivers, not the image.

## Gate review follow-up (2026-12-05)

Two read-only reviews checked commit `a311d56` against the CAM-005 gate.
They confirmed the address arithmetic, the four changed bytes, the disc
layout, and the Mednafen results, and raised these gaps. Each is closed
here or left open below.

| Gap | Change or run | Result |
| --- | --- | --- |
| `select_gate.py` printed the Bison cell and the Versus list but did not check them, so a run that never offered Cammy still printed `all checks passed`. | `select_gate.py` now needs `--expect cammy` or `--expect stock`. It fails the run unless the Arcade and Training Bison cell gives `0A 18 1E` (cammy) or `0A 18 0A` (stock), the Versus flags carry `F0` and a `1E` row (cammy) or neither (stock), Survival and Akuma give `0A 18 0A`, every walk equals the 24 recorded cells, the first 18 Versus rows are `00..11`, and, without `--poke`, the unlock byte is `00` at the title and on entering each mode. | The `earned-clear` control run with `--expect cammy` failed on exactly `arcade bison cell cammy; versus list flags; versus cammy row present; training bison cell cammy` (exit 1). Every other run passed. |
| 1 MiB was not run, although INT-001 tested it. | `default` on the candidate with `extram1`. | `Cart: 1MiB Extended RAM`. All checks passed: Arcade `1E` against `0E`, Versus `1E` against `00`, Training `1E` against `01` with both life words at 144. |
| No boot with an existing save. After the Versus edit, the list setup ORs bits from the saved block without the earned unlock. | `select_gate.sh` takes `GOLD_BACKUP` and `GOLD_BACKUP_ID` and installs the file as the internal backup RAM. The file is the stock-disc save from EXP-0021 (`old-save`, 32,768 bytes, `0c5e8cf8aa863e047c4e1bbb78910feec6a919b38d56a79711015cab2f1e4b0e`, record `SF_COLLE_03`). | In all four save runs the boot logged the `BACKUP.Z` load writing the byte (`0x060674AA`), which the empty-backup runs never show, and the byte read `00` at the title. The candidate with no cart and with 4 MiB passed `--expect cammy`. Its Versus flags read `F0` and its list matched the `earned-set` control with the same save. The `earned-clear` control with the save passed `--expect stock`. The backup file was unchanged after each run. |
| The literal scan was not in the repository. | [scan_literals.py](scan_literals.py) on the candidate Track 1 and the EXP-0029 `image-files.json`. | 295 files scanned. Direct `0x0600CC3A` literals are at `0.BIN` `0xCDF8`, `0x17D1C`, and `0x2A518`, `BACKUP.Z` `0x13E0` and `0x158C`, and `SELECT.Z` `0x3034`: one for each site in the reader table. With `--all` (449 files) there are no more direct literals; the extra hits are unaligned bytes in `.MUS` files. |

Rerun results with the asserting script:

| Run | Image, cart, backup | Arcade, Training Bison cell | Versus flags, `1E` row | Result |
| --- | --- | --- | --- | --- |
| `default` | Candidate, none, empty | `0A 18 1E` | `F0`, yes | pass |
| `default` | Candidate, 4 MiB, empty | `0A 18 1E` | `F0`, yes | pass |
| `default` | Candidate, 1 MiB, empty | `0A 18 1E` | `F0`, yes | pass |
| `earned-set` (`--poke`) | Control, none, empty | `0A 18 1E` | `F0`, yes | pass |
| `earned-clear` | Control, none, empty | `0A 18 0A` | `00`, no | pass (`stock`) |
| `earned-clear-wrong` | Control, none, empty | `0A 18 0A` | `00`, no | fail as intended (`--expect cammy`) |
| `save-default` | Candidate, none, stock save | `0A 18 1E` | `F0`, yes | pass |
| `save-default` | Candidate, 4 MiB, stock save | `0A 18 1E` | `F0`, yes | pass |
| `save-earned-set` (`--poke`) | Control, none, stock save | `0A 18 1E` | `F0`, yes | pass |
| `save-earned-clear` | Control, none, stock save | `0A 18 0A` | `00`, no | pass (`stock`) |

Every run read the same 24-cell walk in all five roster legs, and
Survival and Akuma gave `0A 18 0A`. The only readers of the byte were
`0x06068FC8` and `0x06014D6C`. Only the BIOS (`0x00002F06`), the boot
clear (`0x0600E952`), and, in the save runs, the backup load wrote it.
The `--poke` writes come from the debugger and are not logged. The runs
went two at a time.

Colin accepted the other-mode rule (Versus and Training follow Arcade;
Survival and Akuma keep the stock table) on 2026-12-05.

Still open after the follow-up:

- The save used has bits 0 and 1 of saved bytes `0x2A` and `0x2B` clear,
  so the OR into the Versus flags added nothing. A save with those bits
  set was not tested. The candidate and the earned control behave the
  same with the save that was tested.
- The scan prints `0x0600CC00` base literals in `BACKUP.Z` and in
  `PL00`, `PL01`, `PL06`, `PL17`, `PL1A`, and `PL1B` (`.Z`), and in some
  `_CHA.BIN` files at unaligned offsets. A base plus displacement could
  reach `0x0600CC3A`. The data breakpoints saw no such read in the
  roster, Versus, Training, and Arcade route runs, which fought
  `00`–`05`, `07`–`0A`, `0D`–`11`, and `14`. Fighters `06`, `17`, `1A`,
  and `1B` were not fought with breakpoints on.
- The stock-selection check reads P1's highlighted fighter only. The
  Akuma and Dan cells, P2 selection, and Cammy as P2 in Versus were not
  run.

## Conclusion and uncertainty

The gate passes. From a cold boot with no cart and with 4 MiB, the
candidate offers Cammy on the Arcade M. Bison cell after two Start
presses, with no clear and no initials. Versus and Training offer her as
the stock game does once the unlock is earned, and Survival and Akuma
keep the stock table. Stock fighters' cells are unchanged, and the
EXP-0026 route checks pass without an unlock write. Evidence tier:
Mednafen 1.32.1 agent build, no cart and 4 MiB, emulator only. The
physical check is HW-002 and is Colin's to record.

- The first gate runs used an empty backup RAM. The follow-up booted
  with a stock-disc save: the backup load at `0x060674AA` ran and stored
  the saved `00`, and Cammy was still offered. A save with the Versus
  bits at `0x2A` and `0x2B` set was not tested.
- Versus and Training with Cammy were taken only to a live round, against
  Ryu and Ken. Cammy with the Rose hook, the 4 MiB mirror archive, or as
  P2 was not run.
- 1 MiB was first left out; the follow-up passed the selection gate with
  it. The Arcade route checks were not repeated with 1 MiB.
- The post-match rule at `0x0601FC5A` and the byte `0x0600CC39` were not
  traced. They keep their stock dependence on the earned byte. No Arcade
  run reached that read.
- Screenshots from halted runs can show an older frame (EXP-0027), so
  the results rest on RAM reads and loader logs.

## Reproduction

Since [EXP-0033](../EXP-0033/README.md) the builder defaults to the BGM-003
arcade Gen level (`--gen-gain 10.41` with the peak limiter). Add
`--gen-gain 0` to every image build below to reproduce this record's images.

From the repository root in Bash, with the EXP-0003, EXP-0005, and
EXP-0025 inputs named in [EXP-0027](../EXP-0027/README.md#inputs-and-tools).

```sh
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
args=(local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav
      local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin)
src=local/disc_images/saturn_gold_us
ev="$PWD/local/evidence/EXP-0029"
build() { py -m research.experiments.EXP-0027.build_combined "$src" "$@"; }
build "$PWD/build/EXP-0029/prototype" "${args[@]}" --layout prototype   # exits 1
build "$PWD/build/EXP-0029/earned" "${args[@]}" --unlock earned
build "$PWD/build/EXP-0029/image" "${args[@]}"
shasum -a 256 build/EXP-0029/earned/* build/EXP-0029/image/*
name='Street Fighter Collection (USA) (Disc 2)'
py -m research.experiments.EXP-0027.audit "build/EXP-0029/image/$name (Track 1).bin" "${args[@]}"
py -m research.experiments.EXP-0027.audit "build/EXP-0029/earned/$name (Track 1).bin" \
  "${args[@]}" earned
new="$PWD/build/EXP-0029/image/$name.cue"
old="$PWD/build/EXP-0029/earned/$name.cue"
exp=research/experiments/EXP-0029
bash "$exp/trace_flag.sh" "$old" "$ev" none
for cart in none extram4; do bash "$exp/select_gate.sh" "$new" "$ev" "$cart" default --expect cammy; done
bash "$exp/select_gate.sh" "$new" "$ev" none default-set --expect cammy --poke
bash "$exp/select_gate.sh" "$old" "$ev" none earned-set --expect cammy --poke
bash "$exp/select_gate.sh" "$old" "$ev" none earned-clear --expect stock
for cart in none extram4; do bash "$exp/cammy_route.sh" "$new" "$ev/cammy" "$cart" cammy; done
bash "$exp/cammy_route.sh" "$new" "$ev/cammy" none cammy continue
bash "$exp/cammy_route.sh" "$new" "$ev/cammy" none bison
./invenv.sh pytest -q
```

The gate review follow-up, two runs at a time (the first gate runs
above were made before `--expect` existed and printed the same values):

```sh
rv="$ev/review"
save="$PWD/local/evidence/EXP-0021/old-save.ZKirXN/profile/sav/$name.18cdb5effbcf57b5bd4cb162ac0403f8.bkr"
gate() { local cue=$1 cart=$2 label=$3; shift 3
  bash "$exp/select_gate.sh" "$cue" "$rv" "$cart" "$label" "$@" > "$rv/select-$label-$cart.log" 2>&1
  echo "exit $?" >> "$rv/select-$label-$cart.log"; }
gate "$new" none default --expect cammy & gate "$new" extram4 default --expect cammy & wait
gate "$new" extram1 default --expect cammy & gate "$old" none earned-clear --expect stock & wait
gate "$old" none earned-set --expect cammy --poke & gate "$old" none earned-clear-wrong --expect cammy & wait
for cart in none extram4; do
  GOLD_BACKUP="$save" GOLD_BACKUP_ID=9b7c34984e6bd412f221cfb2ea942e0c gate "$new" "$cart" save-default --expect cammy &
done; wait
GOLD_BACKUP="$save" GOLD_BACKUP_ID=8b9374c364346f47df528a86d6e6e565 gate "$old" none save-earned-clear --expect stock &
GOLD_BACKUP="$save" GOLD_BACKUP_ID=8b9374c364346f47df528a86d6e6e565 gate "$old" none save-earned-set --expect cammy --poke & wait
track="build/EXP-0029/image/$name (Track 1).bin"
py "$exp/scan_literals.py" "$track" "$ev/image-files.json" > "$rv/scan-literals.log"
py "$exp/scan_literals.py" "$track" "$ev/image-files.json" --all > "$rv/scan-literals-all.log"
```

`GOLD_BACKUP_ID` is the Mednafen ID in the `.bkr` name that an
empty-backup run of the same CUE creates (`9b7c3498…` for the candidate,
`8b9374c3…` for the control).

The route runs select the fighter on the host clock (`arcade_run.py`),
then step frames. Run the selection gates one or two at a time: nine
emulators at once delayed one key event in a control run (see Driver
faults).

## Retained evidence

Paths are relative to `local/evidence/EXP-0029/`. Each run directory
also keeps its screenshots, checkpoints, and emulator log.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `prototype-layout.log` | 11,201 | `5b4abd5c90d1cdc5cc239a063bbf1abb7c7d16dbad5885d5b9979cdb434040c2` |
| `build-earned.log` | 11,603 | `ac4acf208a787dbf38a4ccdfeabdbfe6e7064008d7a504faf8a3492bcf97d91e` |
| `build-image.log` | 11,602 | `f3226e0e6c09f478571d31ad22b9d4a42337336eb0da3b61d30afb8d54b2224a` |
| `audit.log` | 22,007 | `84bcd8e75970948cf42bdb32821ddaaec560f6f3848c868807cee88b2fc96e74` |
| `audit-earned.log` | 22,007 | `8c74e4f4f7826fad5fb86f92f53ab50a1eda54f2a1869fb2d2e6982976c8601c` |
| `image-files.json` (ISO validator, 449 root entries) | 120,821 | `b8d3b5026d151ed82ffe1d7a9a0db0e7630260524916dfe9453002ee97615672` |
| `trace-none.log` | 24,429 | `aa3a376d6dfb9f45db391a15da736816879e175c683a97865b7cce39f7d95aa2` |
| `select-default-none.log` | 2,519 | `690f60f2a9cc26d6a5b16bd156ea19019807bc2aae6643bba846cebdd88482e2` |
| `select-default-extram4.log` | 2,532 | `cfe3e8fd3fd34cc79dd21f4194a0596ec844f47d1a002876f97a68568dcb0916` |
| `select-default-set-none.log` | 2,531 | `0b775371547f1858f5e9a6c4dc9e81115258232935ba217288c71ba022abfccf` |
| `select-earned-set-none.log` | 2,519 | `eef4bb797a6a77c0b6561aa52adcf242c4cee36dd1e87f149642a2f46b3d05f0` |
| `select-earned-clear-none.log` | 1,808 | `6a5127db3765b575b3af43008800aac8313cf5e27fad02b8cbfdb8409bb6f85f` |
| `cammy/cammy-none-clear.log` | 25,356 | `5c8810e64768c270a15792ed55407974dfb9627cebf65cf3646c562beab18802` |
| `cammy/cammy-extram4-clear.log` | 25,437 | `7e82328940bcae0c9f082bc6bb78f9941877cdfa870b93e11e91b8b13ed2435e` |
| `cammy/cammy-none-continue.log` | 34,235 | `89e816b569b991b88597b1d910d2405f6f7392f4f50f93f749a504bb51dfbb2a` |
| `cammy/bison-none-clear.log` | 29,229 | `c983e26620cf92812cedd4fc11bbf914b8e96a570cf6e93038eab0cd61e0a54f` |
| `select-default-none/arcade-bison-cell.png` | 38,574 | `58a4a707d484f66573d7fae9249267bca3ce572a7dc274fc711574e4537befca` |
| `select-default-none/versus-cammy.png` | 16,649 | `ea4a0cd14285912ff8b67530a7ddaf7ff55c5e5dddd9a7924eab54b06ff47eda` |
| `select-default-none/training-live.png` | 32,116 | `e12673ac219f0bef40c72fd63fc8855af9614fb3ae068faa0f1183510cc5e228` |
| `select-default-extram4/arcade-live.png` | 26,550 | `2ec0927641e84c3016e049feb1800b3b332f95d39bd096d7edd06a95fe131f9a` |
| `review/select-default-none.log` | 3,116 | `7a1d8903605758b06bb0718a99c50b9adbd3a25cd4afb77ef85e46cb6372a4f9` |
| `review/select-default-extram4.log` | 3,129 | `e6f099200ddcf851a548c942ebc8b675766ff557219479ec89565a53ce6344e7` |
| `review/select-default-extram1.log` | 3,129 | `9d62bb5e2dd1a49321731c8d0e06fa2ec25936b17c1ccc366562798a841e2198` |
| `review/select-earned-set-none.log` | 2,893 | `e4a7f01f5409289ed829e78a31c4fab871c05a3d10d51854f9fdcc616c5f9acc` |
| `review/select-earned-clear-none.log` | 2,404 | `927a9176b61072c72a6e73763bf972590199046ebfe0e96140604110ccf4d10e` |
| `review/select-earned-clear-wrong-none.log` | 2,478 | `3358c3d08a344ec88f8de2830efeaf96239c90a96b997f9e4f82263b869593bb` |
| `review/select-save-default-none.log` | 3,128 | `c353aa198c2084b792f0ce298712084e5a6254e3410ab94a70418a22c8debaa1` |
| `review/select-save-default-extram4.log` | 3,141 | `b9f428ee271f4c92fb08675851b59abc8877d8c88c2f80c1509f2459f282200c` |
| `review/select-save-earned-set-none.log` | 2,905 | `a458cebc6c2fe4d640daa7f4cd1110ec44261164fb4015402c4ddf7d10702774` |
| `review/select-save-earned-clear-none.log` | 2,416 | `de092b5365e8cb7c658bf277814b5d5f6e43534985b474e1c46568d27b3dc341` |
| `review/scan-literals.log` | 2,080 | `06c033dd406e9b50b1ad4d3dab6b9fb4032cc1f4720700701e7a0d69b14b68cf` |
| `review/scan-literals-all.log` | 4,720 | `26105a19d95e0bff109a2871495e19136823c2464779a43916163ca1c739ea9e` |

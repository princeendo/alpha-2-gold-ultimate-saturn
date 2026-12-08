# EXP-0042 — Cammy's Bison pre-final demo (CAM-008)

Task: CAM-008
Status: IN_PROGRESS
Confidence: SUPPORTED (Part 1 gate failure and its cause)

Evidence tier: static disassembly of the v0.1.0 default image, plus
Mednafen runs from a Cammy checkpoint on that image with no cart. Part 1
used RAM-only data pokes. No disc byte changed. No physical Saturn result.

## Observation and hypothesis

The stock pre-fight demo ([EXP-0041](../EXP-0041/README.md)) reads four
per-ID lookups for the human: the BDMUS pack name (`0x06046064`), its
transfer list (`0x060458D8`), the portrait layout (`0x0604B6B0`) and the
final scene index (`0x0604B472`). None is valid for Cammy (`1E`), and the
release image skips her demo (EXP-0026 literal `0x0601EC3C`).
Hypothesis for Part 1: with those four lookups valid, the stock demo runs
for human `1E`, shows Bison as the opponent, and reads its records, speakers
and layout from one `DEMO_DATA` blob at `0x06070000` through all five
messages. Rose's pack (ID `09`, final opponent Bison) stands in for
Cammy's. Her portrait chunk is only `0x3000` bytes, so `0x06070000`+ is
outside it.

## Controlled change and prediction

Part 1 changes only RAM data, applied by EXP-0041 `demo_trace.py` right
after loading the pre-final checkpoint. [standin.py](standin.py) prints the
pokes and first checks that the image holds the stock values they replace
(it also checks Rose's tables and Cammy's list pointer). Offsets are from
`0x06000000`:

| Offset | Stock (default image) | Poke | Purpose |
| --- | --- | --- | --- |
| `0x70000` | (RAM, not in a pack chunk for Rose) | 476 bytes: `demo_data(0x06070000, rose)` (`0x1D0` bytes) then `06042280 06045658 06070198` | Records, speakers, text, Rose's layout copy at `0x06070198`; Rose's name, transfer and layout words at `0x060701D0..DB` |
| `0x1EC3C` | `0600B990` (EXP-0026 skip) | `060234DE` | Stock scene routine for this run |
| `0x4B490` | `1E` | `09` | Scene index for `1E` |
| `0x4B5FD` | `00 01 00 01 FF 00` | `01 00 01 00 01 FF` | Scene 09 speakers (overwrites scene 0A's first byte) |
| `0x0E3D8` | `06046064` | `06070158` | Names table so that `[1E]` = `0x060701D0` |
| `0x0E3D4` | `060458D8` | `0607015C` | Transfer table so that `[1E]` = `0x060701D4` |
| `0x245F4` | `0604B6B0` | `06070160` | Layout table so that `[1E]` = `0x060701D8` |
| `0xA80B0` | Cammy list +`0x70..0x80` | `06070020 06070034 06070048 0607005C 06070070` | Five record pointers |

Prediction (plan Task 1): the control replay has no `demo-setup` hit and
goes live against `0A`. The stand-in loads `BDMUS09.PAK`, draws five
messages with speakers `01 00 01 00 01`, records `0x06070020 + 20k` and the
`TURNS` text; Rose's portrait is identical in all five shots, Bison's
portrait is lower right on `01` messages, the text is inside the boxes, and
the final goes live after the demo with no exception.

Rewrapped wording (`TURNS` in [demo_data.py](demo_data.py), 32 characters,
one record per turn): 3, 2, 2, 1 and 2 lines.

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Release Track 1 (`build/EXP-0036/release/`) | 481,282,704 | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` |
| Release Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| Release CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| `0.BIN` (extracted) | 291,368 | `58415866a17c4f74b468955ba9b4c5fcb88ca1c5652531cb7aa7472308e728b4` |
| `BDMUS09.PAK` | 34,816 | `0543c39689113297b2218727761414196d0380e3da59a9689dee5b59440b2383` |
| `PL1E0.Z` (Cammy, P1 overlay) | 83,803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |
| `build/EXP-0042/default-track1.json` | 120,642 | `36903aa102c929da53a61be246e60c789affd77cc63560321452b282b1ebcce7` |

- Mednafen 1.32.1 agent build `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`,
  started by the EXP-0025 `launch.sh` (SDL dummy video and audio,
  `-sound.volume 0`, `-ss.cart none`, isolated profile from
  `local/mednafen/gold-us`).
- Python 3.13.13, pytest 9.2.0, ruff 0.17.6 through `./invenv.sh`.
- Night Warriors Deluxe at `876cd71192cd0c6e6df979bf402169d14db3471d`
  (MIT), read-only: `tools/sh2/disasm.py` run in place with `python3 -I`,
  validated in EXP-0041. Unchanged.
- Scripts here: [constants.py](constants.py), [demo_data.py](demo_data.py),
  [standin.py](standin.py); tests in `tests/unit/test_exp0042_data.py`.

## Procedure and exact commands

See Reproduction. The control and stand-in commands are the plan's, run
under Bash. The fault then got three diagnostic steps, one question each:
a repeat with logged write watchpoints on the blob and on the portrait
globals (`watchd`), a static read of the faulting routines, and a repeat
with a write watchpoint on the frame word the fault used (`watchf`).

## Observed result and evidence

### Checkpoint

The Cammy run selected `1E`, course `10`, route `04 0C 11 08 05 10 03 0A`.
`observe.py` saved `clear-vs04` … `clear-vs03`, then `clear-vs0a` (the
final). A `clear-vs13` checkpoint was also saved between `vs11` and `vs08`;
it is not used. `clear-vs03` is the pre-final checkpoint.

### Control (`control.log`, 12,000 frames)

No `bdmus-load` or `demo-setup` hit. `CDMWUS1E.PAK`, `NEXTUS0A.PAK`,
`STDEMO.PAK`, `STAGE0A.PAK` and `PL0A0.SET` loaded, and the final went live
against `0A` (its two rounds started at frames 29,037 and 29,567 and were won on time). The run then went on
to `ENDING0A.PAK` until the budget. Matches the prediction.

### Stand-in (`standin.log`) — gate FAILED

| Expectation | Observed |
| --- | --- |
| `pack` R4 = `BDMUS09.PAK` | Yes: `bdmus-load` at frame 40,364, then `pack R4 06042280 R5 06045658 BDMUS09.PAK` |
| Demo setup runs for `1E` | Yes: `demo-setup` at 40,906, `message` at 40,907 |
| Five draws, speakers `01 00 01 00 01`, records `0x06070020 + 20k`, `TURNS` text | **Only one.** m01: speaker `01`, record `06070020`, flag `03`, the three `TURNS[0]` lines exactly |
| m01..m05 shots: Rose portrait, Bison portrait, text in boxes | **None taken.** No demo frame was displayed; `standin-exception.png` (5 frames later) still shows the stage |
| `live after demo` against `0A`, no exception | **No.** CPU address error (vector 9, handler `0x06036EC4`) in the same frame as m01 |

Exception registers: `R4=0607079B R9=0607079D R5=R11=R14=06050B04
R1=0605E060 R2=FA400000 R6=00008800 PR=060112CC`. The stacked PC
(`0x06009F48`) is `0x06012BD0`.

### Cause of the fault

- **Faulting read.** `0x06012BCC mov.w @r9+,r0` in the routine at
  `0x06012BAC`, with r9 = r4 = `0x0607079B` (odd). That routine reads
  layout words (`count`, …).
- **Caller.** The portrait object `0x06050B04` is dispatched through
  `0x0604655C[obj+0x7F]` (= 8) to `0x06011642`, which computes
  r4 = `[0x0605E064]` + the signed word at `[obj+0x18]+4`, and
  r6 = (`[0x0605E060]` + `0xFA400000`) >> 3 = `0x8800` (matches R6).
  `PR=0x060112CC` is the return from `bsr 0x06011340` at `0x060112C8`.
- **Base.** The demo setup stores `0x0604B6B0[ID]` to `0x0605E064` and
  `0x05C44000` to `0x0605E060` (`0x0602457C..0x0602458E`). In `watchd`
  that store is `R1=06070198`, the stand-in layout copy.
- **Offset.** `[obj+0x18]` = `0x0604EDDC`, so the word is at `0x0604EDE0`.
  0.BIN holds `0000` there; in RAM it was `0603`. `watchf` caught the one
  write, at frame 46,308 inside the demo setup: `0x06031FBC
  mov.w @(r0,r2),r3` with r0 = `0x0604EDF4`, r2 = `2*ID` = `0x3C`, r3 =
  `0x0603`, stored by `0x06031FBE` to `0x0604EDE0`.
- **The fifth per-ID table.** `0x0604EDF4` is 30 halfwords, an offset from
  the layout pointer per ID (`09`: `0x0070`, `0A`: `0x00CC`; values
  `0x0070..0x00F0`). Index `1E` reads `0x0603`, the high half of the
  pointer `0x06031F50` that follows at `0x0604EE30`. Its only literal is
  `0x06032038`. The object's frame entry at `0x0604EDDC` also gets a
  second word at `+4`; the stride `12*` the object's byte `+3` suggests one
  entry per side.
- **Second portrait record.** At Rose's layout + `0x70` (`0x06071FF4`)
  chunk 4 holds a second record: `0058 1D00 060720FA`, then words `0057`,
  `0058`, … Bison's layout + `0xCC` has the same shape (`0058 1D00
  060722E2`). Part 1 copied only the first record, so even a valid offset
  would have pointed into the blob's tail. Its format was not decoded.

Nothing else wrote into the blob between the pokes and the fault. `watchd`
logged three blob writes, all from the draw routine `0x0601B1AA` (PCs
`0x0601B1C4`, `0x0601B1EC`, `0x0601B1F0`), which fills a record's x, y
and colour fields (EXP-0041). The
other three lookups and the records worked: the right pack loaded, and the
first record and speaker were read from `DEMO_DATA`.

## Conclusion and uncertainty

Part 1's gate fails. The stand-in reached the first draw from `DEMO_DATA`
and then faulted, because the demo uses a fifth per-ID lookup the plan did
not list: the halfword table `0x0604EDF4[ID]` (offset of a second portrait
record from the layout pointer, one literal at `0x06032038`), and the
portrait object draws that second record too. EXP-0026's exception
`0x06036EC4` (`PR=0x060112CC`, D-033) is the same vector and return
address. Whether that earlier fault was this read was not checked.

Decision this forces (Colin's or the controller's): before Task 2, the plan
needs a `1E` value for `0x0604EDF4` and a copy of the second portrait record
in `DEMO_DATA`. Like the other tables it has no room in place
(`0x0604EE30` follows), so it needs a literal redirect or a hook. The
smallest next check is to rerun Part 1 with that one addition, no other
changes. It was not run, because the plan says to stop here.

Not established: the second record's format and whether it is the
mouth or talk animation; Bison's portrait (never shown); messages 2–5;
P2 as the human; 4 MiB.

## Reproduction

From the repository root in Bash.

```sh
rel="build/EXP-0036/release/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
./invenv.sh python -m tools.disc.iso9660 "$rel" --extract build/EXP-0042/default-files > build/EXP-0042/default-track1.json
run="$PWD/local/evidence/EXP-0042/standin"
bash research/experiments/EXP-0025/launch.sh "$run" "$PWD/build/EXP-0036/release/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select cammy > "$run/select.log" 2>&1
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 60000 'load fight1-active' win > "$run/observe.log" 2>&1
# Stopped once clear-vs0a.mc0 was saved; clear-vs03 is the pre-final checkpoint.
./invenv.sh python -B research/experiments/EXP-0042/standin.py build/EXP-0042/default-files > "$run/pokes.txt"
t="./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py $run"
$t control clear-vs03 12000 win | tee "$run/control.log"
$t standin clear-vs03 12000 win $(cat "$run/pokes.txt") | tee "$run/standin.log"
$t watchd clear-vs03 12000 win $(cat "$run/pokes.txt") \
  watch 06070000-060701DB watch 0605E058-0605E067 | tee "$run/watchd.log"
$t watchf clear-vs03 12000 win $(cat "$run/pokes.txt") watch 0604EDE0-0604EDE1 | tee "$run/watchf.log"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
d=../night_warriors_deluxe/tools/sh2/disasm.py; bin=build/EXP-0042/default-files/0.BIN
python3 -I $d $bin --base 0x06008000 --start 0x06012BAC --end 0x06012BE0
python3 -I $d $bin --base 0x06008000 --start 0x06011642 --end 0x06011664
python3 -I $d $bin --base 0x06008000 --start 0x06024560 --end 0x06024592
python3 -I $d $bin --base 0x06008000 --start 0x06031F8C --end 0x06031FD6
```

The vector number, stacked PC and the object's `+0x18` pointer were read
with the agent's `bus_read` right after the `standin` and `watchd` runs
stopped (paused one frame after the exception): vector table
`0x06000000..0x060000FF` (entry 9 = `0x06036EC4`), stack `0x06009F40`,
object `0x06050B04` and its frame entry at `0x0604EDDC`.

### Evidence (`local/evidence/EXP-0042/standin/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `select.log` | 146 | `167075de2e756f7485f2d7c1167ee6fa3bd6e2d79b16acc726782ea4246bdd45` |
| `observe.log` | 20,305 | `166201610720367680364609690a2221da58c7c5c4c892f31652c653428005f7` |
| `pokes.txt` | 1,132 | `9cb7d5a15d3e248524ddd6e792e9adb72f255f000d669b8b435b2dbe97d006fb` |
| `control.log` | 1,484 | `0f3b97d4967a1e945d5b53d268b1b6bf159257840b8825de9021c5484d6ef690` |
| `standin.log` | 3,511 | `4bc2ce9fd8e3a4874c6bc2673e4469651fe4f885f074589649fdabd61d700eeb` |
| `watchd.log` | 7,425 | `2fed77ba3aa667bd976883bb2e8f60dcd7074183ec04458969532ee294e123b0` |
| `watchf.log` | 3,717 | `c4fa957af89b1e11bdfb7e9cf33f1c4b3d514c959f7ba0be4fd22835d1a33fbc` |
| `standin-exception.png` | 26,140 | `e40b6189eada345b1d45ffe9b8041cc937202ad6e797b5612da8eb7021172592` |
| `fight1-active.mc0` | 2,301,681 | `492e4e4f02852715f57d37725e2ccb53db333532b1afa39dcb8c3e8576cd765a` |
| `clear-vs03.mc0` (pre-final) | 2,424,515 | `e53b1597efa8ea680b822df840c1080e1af5e65df4596df91bd8c3bf7a233f06` |
| `clear-vs0a.mc0` (final live) | 2,400,194 | `3322d7fb97cfb3bdd57b49c0bbae9ae6bba544fac425faf37fd5bdf387c4201b` |
| `mednafen.log` | 4,219 | `06f3e89d54d88cb7278517e4029e333b6af15fb9c2e45253d5099ec53a0634f8` |

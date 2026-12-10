# EXP-0052 — Where a 31st ending would be read (CAM-006)

Task: CAM-006
Status: DONE
Confidence: CONFIRMED (static read and stock Mednafen trace, no cart; no image byte changed)

## Observation and hypothesis

CAM-006 has no committed plan, gate or design review. The ledger's open
design point is how a Cammy ending (ID `1E`) can get a 31st routine, pack
and sound entry, given that the stock tables stop at `1D` (D-028). The
ledger names the next check: Bison's script routine `0x060699CC`.
Hypothesis: every per-fighter ending table is read directly at `ID*size`
by a fixed code site, so entry `1E` falls on adjacent data, and a Cammy
ending needs those reader sites redirected rather than an appended entry.

## Controlled change and prediction

No change. A static scan of the stock `0.BIN` and `ENDING.Z` for PC-relative
loads of each table address. Then a stock Bison clear checkpoint replayed
with log-mode PC breakpoints on the reader sites. Prediction: each site
fires once the ending starts, and its index register holds Bison's ID `0A`
scaled by the entry size.

## Inputs, tool versions, and configuration

- Pinned Track 1 `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9`
  (SRC-001), files as extracted for EXP-0041 (`build/EXP-0041/files/`):
  `0.BIN` 291,368 bytes `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d`,
  `ENDING.Z` 107,608 bytes `ed33b131b77005efe624968edc94c9ebeae852aa75a768f2d8a8f6c4dc1a1b20`
  (both as in EXP-0039).
- Checkpoint `clear-s155.mc0` from EXP-0039 (stock Bison Arcade clear, no
  cart), 2,329,154 bytes, `9d71f5addedaa622e22bf827da9e79caacf84e8a5ed69c28355900cb3d5d4816`.
- Mednafen 1.32.1 agent build as in EXP-0040, started by
  `EXP-0025/launch.sh`: isolated `local/mednafen/gold-us` profile, SDL dummy
  video and audio, `-sound.volume 0`, no cart.
- Disassembly for reading only: the Night Warriors Deluxe SH-2 decoder
  (`../night_warriors_deluxe/tools/sh2/disasm.py`, read-only, revision
  `876cd71`), as in EXP-0044. [tables.py](tables.py) needs no decoder.

## Procedure and exact commands

See Reproduction. `tables.py` prints each table's entry `1E` and every
`mov.l @(disp,PC)` that loads the table address, and asserts the result.
[trace_readers.py](trace_readers.py) logs the reader PCs for 1,800 frames.

## Observed result and evidence

**Static.** Five 30-entry tables are indexed by the fighter ID. Each is
loaded by one literal, so one code site per table (two for the sound):

| Table | Entry | Use | Loaded at | Entry `1E` reads |
| --- | --- | --- | --- | --- |
| `0x060461B4` | long | pack loader argument | `0600E460` (read `0600E46A`) | `06074D68`, the first entry of `0x0604622C` |
| `0x06045CB0` | long | pack transfer list (D-055) | `0600E472` (read `0600E474`) | `0000C580` |
| `0x0604622C` | long | pack loader, stored at `0x0605E058` | `0600E480` (read `0600E482`) | `CA42DBDE` |
| `0x0604EBF4` | long | scene routine (D-055) | `0602F9B4` (`jmp` at `0602F9BE`) | `00200022`, the first entries of `0x0604EC6C` |
| `0x0604EC6C` | word | ending sound | `0602F980`, `0602FC68` | `0FFF` |

The routine dispatch reads the ID byte at `0x0604F3F4`; the first sound
read takes it from byte `+0x70` of the object in R14. So a Cammy clear
that reached these sites would jump to `0x00200022`.

Bison's routine `0x060699CC` is a step machine, not a script interpreter:
it jumps through `0x06079FA8[word 0x0604F36A]` and, inside a step, through
`0x06079FB0[word 0x0604F36C]`. Both tables are in `ENDING.Z`. Its steps
call `0x0601C13A` (five times), `0x060301BE` (three), `0x0602FC80` (two)
and `0x0601C2F4`, `0x06010654`, `0x0602FD4E`, `0x0603015C` and
`0x06079F9C` once each. Those callees were not decoded.

**Mednafen.** From `clear-s155.mc0` each reader fired with ID `0A` (frame
numbers from the agent log): the three pack-loader reads at frames 270 and
320 (R4 = `0000000A` at `0600E46A`), the first sound read at 384 (R1 =
`0A`, R4 = `0014`), and the routine dispatch with Bison's step dispatch
every frame from 414 (R3 = `00000028`). The second sound read
(`0602FC70`) did not fire in the 1,800 frames. The byte at `0x0604F3F4`
held `0A` throughout, and the step words `0x0604F364..0x0604F36D` went
`0001 0005 0000 0001 0000` → `0001 0005 0001 0001 0001`. The agent's event
list stopped at 52 hits per site, so the trace shows when each site first
fired, not a count.

| File (`local/evidence/EXP-0052/`) | Bytes | SHA-256 |
| --- | ---: | --- |
| `tables.txt` | 522 | `eeb33e284202026980b802d9e0b1081de6a287735a022f0c96c8ddf6d78122de` |
| `bison-none/trace.txt` | 121,584 | `f44020741618798385a2e03ef00a441c9204081eb7341d9a798499550994a779` |

## Conclusion and uncertainty

Confirmed: the per-fighter ending data are five tables of 30 entries, read
at `ID*4` or `ID*2` by six fixed sites in `0.BIN`, and entry `1E` lands on
adjacent data. Appending a 31st entry is not possible in place. A Cammy
ending design must choose how ID `1E` reaches its own entries. The smallest
option found is to copy the five tables, each one entry longer, to free
RAM and repoint their six literals (`0600E534`, `0600E540`, `0600E54C`,
`0602FA48`, and the two sound literals `0602FA24` and `0602FD00`), 560
bytes in all. The other option is a branch at each reader that sends ID
`1E` to new data. Which free RAM to use is not established.

Not established: readers that use a computed or register-held base (the
scan finds literal loads only); what the second sound site does; the
callees of Bison's steps, and so how a step picks a picture, page and
message and times fades; the free space in `ENDING.Z` and its load region
for a 31st routine; what a Cammy clear does today before these sites
(CAM-003 skips her ending). No cart only. No hardware result.

## Reproduction

```sh
exp=research/experiments/EXP-0052
mkdir -p local/evidence/EXP-0052
./invenv.sh python -I "$exp/tables.py" build/EXP-0041/files > local/evidence/EXP-0052/tables.txt

run="$PWD/local/evidence/EXP-0052/bison-none"
mkdir -p "$run" && cp local/evidence/EXP-0039/bison-none/clear-s155.mc0 "$run/"
bash research/experiments/EXP-0025/launch.sh "$run" \
  "$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B "$exp/trace_readers.py" "$run" clear-s155.mc0 1800 > "$run/trace.txt"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
```

`build/EXP-0041/files` is the `tools.disc.iso9660 --extract` output of the
pinned Track 1 (EXP-0039 Reproduction).

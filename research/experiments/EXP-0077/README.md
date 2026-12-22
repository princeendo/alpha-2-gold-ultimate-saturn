# EXP-0077 — Every stock ending run from its own code on the disc

Task: ART-007
Status: DONE
Confidence: SUPPORTED (all 86 stills equal pixel for pixel and all 45,154 frames equal in registers and changed palette banks, from disc code with zeroed RAM; three inputs are measured, not computed; emulator only)

## Observation and hypothesis

[EXP-0076](../EXP-0076/README.md) drew every still from disc art plus the
game's state, but 16 of the 18 scene routines were unread, so their scrolls,
objects and palettes came from emulator RAM. The routines and object
handlers are about 12,000 lines of SH-2 code. Reading them by hand is slow
and each reading can be wrong. They are code on the disc, so running them
reads them exactly. Hypothesis: the ending's code from `0.BIN` and
`ENDING.Z`, run in a small SH-2 interpreter that starts with zeroed work
RAM, leaves the same register shadow, palette buffer and objects as the
game does. Then every scene draws from disc data alone. Classic Cammy's
project-added ending stays out (Colin, 2026-12-22).

## Controlled change and prediction

One change against EXP-0076: the state that `compose.py` draws comes from
the interpreter's memory, not from RAM dumps of the emulator. Prediction:
the 86 stills are equal pixel for pixel, and the interpreter's state equals
the game's wherever the two can be compared (the register shadow and the
changed palette banks on every frame of the trace logs; the shadow, the
object slots and the palette buffer at the dumped frames).

## Inputs, tool versions, and configuration

- `0.BIN` (291,368 bytes, `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d`),
  `ENDING.Z` (107,608 bytes, `ed33b131b77005efe624968edc94c9ebeae852aa75a768f2d8a8f6c4dc1a1b20`)
  and `ENDING00.PAK`–`ENDING11.PAK` as extracted in EXP-0073.
- The 86 stills and `index.csv` of EXP-0072; `compose.py` of EXP-0076,
  unchanged; `trace.py` of EXP-0074, unchanged, with the core, firmware and
  checkpoint of EXP-0072.
- [sh2.py](sh2.py): an SH-2 interpreter written here (the integer
  instruction set, delayed branches, no MAC, no exceptions). High work RAM,
  low work RAM and VDP2 VRAM are plain memory; any other address stops the
  run. It runs a synthetic check on start (a loop with a call and delay
  slots, and a division). What validates it for game code is the result
  below.
- [clock.py](clock.py): instrumentation written here. It runs an ending as
  `trace.py` does and logs two work RAM bytes per frame. Reason: the
  interpreter does not run the sound driver, so it cannot know on which
  frames the game waits for it. Validation: a second run of Rolento's log
  was byte-identical, and with the logs every frame agrees (below).
- SH-2 disassembler from the read-only Night Warriors Deluxe checkout
  (`tools/sh2/disasm.py`, revision `876cd71`, MIT, unchanged), for reading.
- Python through `./invenv.sh` with `pillow==13.0.0` and `numpy==2.5.5`.
- Evidence: the 18 clock logs, 18 trace logs and 207 RAM dumps used are
  listed in [evidence.tsv](evidence.tsv). RAM is read from the running core
  and was not checked against a stock debugger dump.

## Procedure and exact commands

```sh
export ENDINGS_EVIDENCE=local/evidence/EXP-0072
py="./invenv.sh --with pillow==13.0.0 --with numpy==2.5.5 python"
mkdir -p build/EXP-0077/seedlogs

# One line per ending: its ID and the frame before its routine starts.
./invenv.sh python -I - > build/EXP-0077/jobs.txt <<'EOF'
import glob, os
for path in sorted(glob.glob("local/evidence/EXP-0072/trace-*.log")):
    fighter = int(os.path.basename(path)[6:8], 16)
    for line in open(path):
        f, kind, *rest = line.split()
        if kind == "state":
            b = bytes.fromhex(rest[0])
            if (b[4], b[6]) == (1, 1): print(fighter, int(f) - 1); break
EOF

# Save work RAM at that frame, and log the two counters (sound is off in
# the core's options; no window opens).
while read -r line; do
  id=${line%% *}; hex=$(printf %02X "$id")
  $py -u research/experiments/EXP-0074/trace.py $line 2>&1 |
    grep -E '^[0-9]+ |^end' > "build/EXP-0077/seedlogs/trace-$hex.log"
  $py -u research/experiments/EXP-0077/clock.py "$id" 2>&1 |
    grep -E '^[0-9]+ |^end' > "local/evidence/EXP-0072/clock-$hex.log"
done < build/EXP-0077/jobs.txt
for f in local/evidence/EXP-0072/trace-*.log; do
  cmp -s "$f" "build/EXP-0077/seedlogs/$(basename "$f")" || echo "differs: $f"
done

$py -B research/experiments/EXP-0077/run.py build/EXP-0073/files \
  local/evidence/EXP-0072 build/endings/stills build/endings/index.csv \
  build/endings
```

The emulator runs went four at a time. The RAM dumps at frames F − 2 and
F − 1 of each still are those of EXP-0076.

`run.py` loads the two program files into zeroed RAM, sets the fighter byte
`0x0604F3F4`, and calls the display set-up `0x0601C654`, the ending mode's
set-up `0x0602F750` and its loading step `0x0602F93C`. It then calls the
fighter's scene routine (`0x0604EBF4[ID]`) once a frame up to the last
still. The routine, the 22 object handlers, the object runner, the palette
loader, the random number routine and the fades run as they are on the
disc. The engine's task calls (`0x0600F0D6` start, `0x0600F158` stop,
`0x0600F0F8` wait, `0x0600F10C` end) are done in Python as coroutines, so
the fades, which are task 3, run their own code a pass at a time.

Stubbed, because they reach hardware, the disc or code not needed for the
state: the text service (`0x0603015C`, `0x060301BE`), sound and music
requests (`0x0602FC78`, `0x060193D6`, `0x0601746C`, `0x0601AC84`), the
sprite list builder `0x06010654`, the program loader `0x0600DDA8`, four
set-up services (`0x0600FAAC`, `0x0600E4B2`, `0x06010548`, `0x060104CC`),
the pack loader `0x0600E430` (the stub copies the pack's palette chunk to
the palette buffer), the draw queue `0x0601B964` (the stub sets object
byte 1), and the SH-2 DMA copies `0x06037DAC` and `0x06037E34` (the stub
copies the bytes; `0x06037F54` reports the DMA idle).

Three inputs are measured, not computed:

1. **Six bytes of work RAM** as the game left them before the ending, from
   the dump of the frame before the routine starts: the main loop's pass
   counter `0x0604F37C`, the main task's call counter `0x0604F37D`, the
   random number word `0x0604F3A2` (`578E` in all 18 runs, which share a
   checkpoint) and the colour offset enable word of the shadow (+`110`,
   `007F`).
2. **The clock.** Byte `0x0604F37C` advances once per pass of the main loop
   (`0x0600EC90`) and byte `0x0604F37D` once per call of the game mode by
   the main task (`0x0601E09C`). A frame on which the first does not
   advance is a frame the loop did not pass: nothing runs. A frame on which
   the second does not advance is one where the scene code is still inside
   a wait: the music request `0x0601AC84` calls wait(1) until the sound
   driver is ready (`0x0601A676`). The stub suspends the scene code there
   and resumes it on the last pass before the next call.
3. **When each scene's text ends.** The text service sets word
   `0x06063F20` negative when it is finished. The stub sets it in the call
   that the trace shows leaving its step.

On every frame `run.py` compares the register shadow (all words except ten
the ending never writes, below) and the set of palette banks that changed
with the trace. At frames F − 2 and F − 1 of each still it draws the screen
with `compose.screen` and compares the shadow, object bytes 0–`1F` and
+`7C` of all 40 slots, and all 128 palette banks with the RAM dump.

## Observed result and evidence

`run.py`: "86 stills; equal 100%: 86 ; not reached: 0". All 86 rows of
`disc.csv` have 0 state differences. No frame of any ending differs from
its trace.

| Output (ignored, under `build/endings/`) | Bytes | SHA-256 |
| --- | ---: | --- |
| `disc.csv` | 2,393 | `9dd4337a7533052977a450508562c00173002f4ad44628b6fbbd6245ff2097f9` |
| `disc/` (86 screens, 352x224, and 18 empty `frames-<ID>.txt`) | | |

| Ending | Frames run | Loop did not pass | Scene code waiting | Frames differing |
| --- | ---: | ---: | ---: | ---: |
| `00` Ryu | 3,137 | 7 | 10 | 0 |
| `01` Ken | 2,788 | 0 | 0 | 0 |
| `02` Akuma | 2,802 | 10 | 10 | 0 |
| `03` Charlie | 2,122 | 1 | 0 | 0 |
| `04` Chun-Li | 2,771 | 0 | 0 | 0 |
| `05` Adon | 3,092 | 2 | 10 | 0 |
| `06` Sodom | 2,821 | 0 | 0 | 0 |
| `07` Guy | 2,184 | 0 | 0 | 0 |
| `08` Birdie | 1,424 | 0 | 0 | 0 |
| `09` Rose | 2,276 | 0 | 0 | 0 |
| `0A` M. Bison | 3,064 | 0 | 0 | 0 |
| `0B` Sagat | 3,192 | 0 | 0 | 0 |
| `0C` Dan | 1,212 | 0 | 0 | 0 |
| `0D` Sakura | 3,514 | 1 | 10 | 0 |
| `0E` Rolento | 2,492 | 0 | 0 | 0 |
| `0F` Dhalsim | 2,048 | 0 | 0 | 0 |
| `10` Zangief | 2,119 | 9 | 10 | 0 |
| `11` Gen | 2,096 | 6 | 10 | 0 |
| Total | 45,154 | 36 | 60 | 0 |

The one palette difference at a still: banks `3A` and `3B` at Zangief's
fourth. Both sides hold stack contents there (below); no pixel uses them.

How the result was reached, one cause at a time:

1. **First run: 48 of 86 equal, 22 not reached.** Fades were stubs and the
   only timing was the trace's step changes. Four endings stopped: Akuma
   wrote to VDP2 VRAM, Zangief reached the SH-2 DMA registers, and Ryu and
   Gen left a step before the trace did.
2. **81 of 86.** The fades were run as tasks, the DMA copies and VRAM were
   added, the random number word was taken from a dump, and a frame was
   skipped whenever the routine left a step before the trace did.
3. **86 of 86, every frame equal.** The skip rule was wrong: it missed
   waits that do not show in the step number. The clock replaced it. The
   pass counter was also needed by Rolento's second scene, and the fade
   that the loading step starts takes its first step on the loading's last
   frame.

What the code does, read or seen on the way:

- **Display set-up.** `0x0601C654` writes the registers EXP-0076 found the
  same in all endings: character sizes +`28` = `0101`, plane sizes +`3A` =
  `001F`, maps +`40`–`4E` = `1818 1818 1410 1410 0202 0202 0707 0707`,
  scroll control +`9A` = 2, line scroll table +`A0` = `12F3F800`, and the
  cycle patterns from `0x06049570`. `0x0602F750` writes the sprite
  priorities (+`F0`–`F6` = `0507 0602 0303 0104`) and the layer priorities
  from `0x0604EAD0[ID]`.
- **Ten shadow words are set before the ending** and never written by it:
  +`00`, +`0E`, +`78`, +`7C`, +`88`, +`8C`, +`9C`, +`9E`, +`E0`, +`EA`
  (`8001 1300 0001 0001 0001 0001 12F3 8000 0025 0040` on every frame of
  the four traces checked for this: Akuma, Adon, Rose, Rolento).
- **Fades.** `0x0602FC80` (out) and `0x0602FD4E` (in) set the busy word
  `0x06053702` and the level word `0x06053704` and start task 3. The task
  moves the six colour offset words (+`114`–`11E`) by 15 a pass, calls
  `0x0601B00C` at the end and clears the busy word. The scene code waits on
  the busy word. The loading step's fade (`0x0601ACF2`, loop `0x0601AD5A`)
  works the same way.
- **Main loop and main task.** Each pass of the loop ends in
  `0x0600EC3C`, which waits for the vertical blank and advances
  `0x0604F37C`. The code at `0x0601E08E` waits one pass, advances
  `0x0604F37D` and calls the game mode (`0x0601E0B8`). One music change in
  each of six endings (Ryu, Akuma, Adon, Sakura, Zangief, Gen) holds the
  scene code for 10 frames.
- **Random numbers.** `0x0601B6E0` keeps its state in word `0x0604F3A2`.
  With zero there, Sodom's type `2E` and Birdie's type `2D` objects were
  in other places than in the game.
- **Rolento's ending** (seen at his second still) switches between two
  sets of NBG0 and NBG1 scrolls on passes that `0x0606AF14` picks from
  `0x0604F37C` and a mask table at `0x0607A9A4`.
- **Akuma** writes NBG0's line scroll table in VRAM at `0x25E7F000`
  (`0x06067062`, `0x06067132`, `0x060671AC`) and moves the table address
  (+`A2`) during step 2 of his routine. No still shows it.
- **The scene of Zangief's fourth still** (`0x0606B8B4`) copies `0x340` bytes of palette
  from `0x060732BC` to a buffer on the stack and then `0x400` bytes from
  that buffer to bank `20` onward. Banks `3A`–`3F` therefore receive
  whatever lies above the buffer on the stack. This is in the stock game.
- **Zangief's bank `40`** in his first still, which EXP-0076 found in
  neither file, is written by the bank copier `0x06028548` on 192 frames;
  the interpreter's bank equals the game's.
- **The stored trace of Akuma was defective.** `trace-02.log` lacked 17
  lines that two later runs of the same command both print. The two runs
  are identical, and RAM dumps at two of the 17 frames (408 and 1745) show
  the values the missing lines give. It was
  replaced and its row in EXP-0076's `evidence.tsv` updated. The other 17
  logs were identical on the re-run. No EXP-0076 result reads the logs.

## Conclusion and uncertainty

The hypothesis holds. Every scene of the 18 stock endings is produced by
disc code alone, up to the three measured inputs, and the motion between
stills now matches the game in registers and palette timing on every frame.
The unread routines and object handlers no longer leave values that only
emulator RAM can supply.

Limits:

- The three measured inputs come from the emulator. The clock stands in for
  the sound driver, the text timing for the text service. They were not
  derived from disc data.
- Emulator only. RAM comes from the libretro core and was not checked
  against a stock debugger dump.
- Between stills, only the register shadow and *which* palette banks
  changed are compared with the game. Palette colours and objects are
  compared at 172 dumped frames only.
- The run ends at the last still of each ending; what follows was not run.
- Akuma's line scroll table is written to memory that nothing here reads
  or compares, and `compose.py` does not draw line scroll.
- The sprite list builder is stubbed, so the drawing rules of EXP-0076 that
  were measured (the 2 and 1 frame delays, 784, draw list 7 first, the
  black back screen) are still measured. NBG3 (the text) is not drawn.
- `sh2.py` implements what this code uses and stops on anything else. It
  is not a general SH-2 emulator.
- The routines were executed, not annotated: no per-scene listing of what
  each routine writes was made.

## Reproduction

Run the commands above after EXP-0073's extraction, EXP-0072's captures and
stills, and EXP-0076's traces and dumps. `run.py` runs the interpreter's
synthetic check first and stops on any address or instruction it does not
know.

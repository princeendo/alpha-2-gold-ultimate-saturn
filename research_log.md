# Research Log

This chronological log preserves substantial work, including inconclusive
and rejected hypotheses. Put durable game findings in
[docs/discoveries.md](docs/discoveries.md).

## 2026-12-07 — Cammy ending artwork selection

Colin set aside the pixelated candidates below: the clean cel art from
before the pixel-art revision passes reads better, and the women's faces
should follow the stock Rose panel. He supplied four files in ignored
`build/cammy-art-20261207/redraw/` and ordered the panels jolt,
programmed, ready. `panel-1.png` comes from a different generator;
`panel-2a.png`, `panel-2b.png` and `panel-3.png` are outputs of the
built-in generator. He chose `panel-2b.png` for panel 2.

Panel 2b set the palette. `recolour.py` moved `panel-2a.png` and
`panel-3.png` onto it with a table of key colours (`map-2a.json`,
`map-3.json`). Each output pixel depends
only on that pixel's input colour, so no outline can move. Panel 1 (all
blue by design) and panel 2b are unchanged. Bison's reds, cape and
near-black darks in panel 3 were left alone. `edges.py` finds
98.45% (2a) and 99.88% (3) of the source edge pixels still on an edge.

`preview.py` previewed the set at 192x112 in RGB555 with 15
colours per 16x16 tile and 27 shared palettes. The 27 is the number of
palettes one stock scene was seen to use in EXP-0040, not an established
limit. Against the unlimited downscale the panels score 31.2, 32.0 and
31.1 dB PSNR. This is a preview, not the packer: the quantizer left
palettes unused on two panels, and no tile or palette chunk was built.

The selected set is `selected/cammy-1.png`, `cammy-2.png` and
`cammy-3.png`. These are selected source art, not approved game assets.
Open points: panel 1 draws its sparks and monitor as soft glows, and
panel 3 uses near-black for the cape lining and cap visor. No
binary changed and no emulator test ran. CAM-006 remains blocked on the
placement-table grammar and the script routine.

At Colin's request the three selected panels were then added to the
repository, byte for byte, as
[assets/cammy_ending](assets/cammy_ending/README.md). The recolour,
edge and preview scripts and the panel 3 table followed, tidied, under
`assets/cammy_ending/scripts/`; they reproduce `cammy-3.png` and the
three previews byte for byte. The other iterations, the panel 3 source
and the unused `map-2a.json` stay in the ignored build folder.

SHA-256 for the selected panels 1 to 3, then the unused `panel-2a.png`
and the `panel-3.png` source before recolouring:

```text
18aa9cc8a03d8352f19215d4ef04b39388319772dbb760789105cd65bfbca2fb
16ca30b54cdd2dd9019f9515252b1ec4b9b06706ef95414667e6f2e7da41f18d
96127f5eac94becbc7cb770cb0e46691f66714f04934ab7a696ed9a5e94a0eb7
ede711207c794af527bd2ef430a418aae3cd6487341cb7b845e292b1729e60da
eb20ca2faa348e9ce3d7a33722a662e2e3918266c24d86db2de88ccfc6c364a1
```

## 2026-12-07 — Cammy ending artwork candidates

Generated three separate panels from Colin's supplied art brief using the
built-in image generator: shock, implant, and weapon. Two revision passes
targeted gradients and the arcade pixel-art style. The selected PNGs and
initial/final prompts are in ignored `build/cammy-art-20261207/`.
`sips -z 896 1536` normalized each output to the requested 12:7 aspect ratio;
`sips -g pixelWidth -g pixelHeight` verified all three at 1536x896.
Visual inspection found large faces and no text, but residual tonal variation
remains. These are candidates, not approved or palette-validated game assets.
No binary changed and no emulator test ran. CAM-006 remains blocked.

SHA-256 for `cammy-1.png`, `cammy-2.png`, and `cammy-3.png`, respectively:

```text
e9fa66d04a072da6f37239e9abe85378c06a2f81c5b00ae7d252781e60a24b49
12f1185379b526acfcf64daf3d3fa2ac869a4c8ecf737abbc6b8180ee1cfe762
f9722523bcdae09b784c73cc73dc9c6fd1a7d68cf27af53a1b52a06fe990b285
```

## 2026-12-07 — Ending picture format

Colin chose the stock framed layout for Cammy's ending and asked whether
our own images can be packed. A ten-frame trace of stock Bison's ending
caught 71 VDP1 sprites of 16x16 pixels, and rendering them with the pack
palette reproduced the panel's foreground. Static searches for the tile
palette order failed until a write watchpoint led to run-length palette
tables in `ENDING.Z`. EXP-0039's "thumbnails" in the pattern pages are
16x16-character backdrops. See
[EXP-0040](research/experiments/EXP-0040/README.md).

## 2026-12-07 — Stock ending survey for a Cammy ending

Colin asked for a Cammy ending built from a transcript in a supplied
endings video. YouTube refused automated playback, so Colin supplied the
file. The stock endings share one framed layout; the video's Cammy section
is a full-screen scroll over a tall illustration. A stock Bison clear in
Mednafen rendered the framed layout on Saturn. The ending packs split by
the program's transfer lists into cells, five pattern pages, a palette, a
picture chunk and shared credits graphics; the text is plain ASCII in
`ENDING.Z`. A first guess that the pictures were VDP2 tile pages was wrong:
the pages hold only the frame and text box. The picture chunk's layout and
the script routines are not decoded. No game byte changed. See
[EXP-0039](research/experiments/EXP-0039/README.md).

## 2026-12-07 — SSP hardware test report

Colin reported zero errors on the SSP-rebuilt image with no cart and 4 MiB,
and confirmed that Cammy selection and Gen stage music in both settings
passed in both configurations. Individual selection modes and hardware
details were not reported. The specified Mednafen ship gate remains open.
[EXP-0037](research/experiments/EXP-0037/README.md#physical-results-2026-12-07).

## 2026-12-07 — SSP hardware test image prepared

Copied the SSP-rebuilt CUE and BIN to `SFA2G-SSP-TEST` on the Satiator SD
card, verified both SHA-256 hashes, and ejected it. Windows reported the
volume dirty; a read-only scan reported no filesystem problems but also
printed `Access is denied.` No repair or physical test was performed. See
[EXP-0037](research/experiments/EXP-0037/README.md#satiator-card-preparation-2026-12-07).

## 2026-12-07 — Windows controller input investigation

Explicitly mapping port 1 Start to Space did not visibly advance the SSP
image, and the F1 help shortcut also showed no visible response to automated
keypresses, even after focusing the display. The cause remains unproven;
the selection and audio gates are still open. See
[EXP-0037](research/experiments/EXP-0037/README.md#windows-input-investigation-2026-12-07).

## 2026-12-07 — REL-002 stock Mednafen boot

The SSP-rebuilt image reached the title sequence with no cart and 4 MiB;
the no-cart run also showed the Ryu–Ken attract sequence. Keyboard attempts
did not reach the menus. Selection, music, and hardware remain untested;
REL-002 remains blocked. Logs, identities, commands and limits are in
[EXP-0037](research/experiments/EXP-0037/README.md#stock-mednafen-boot-observations-2026-12-07).

## 2026-12-07 — REL-002 Windows patcher check

The official Sega Saturn Patcher rebuilt the SSP and a no-patch control on
Windows. The patched disc passed inspection against the independently
reconstructed release: all 449 file hashes, audio, disc header and length
passed. All files moved, so runtime behavior is still unverified. The
existing automated selection and audio harness is Mac-specific; REL-002
remains blocked on the Mednafen checks. Commands, identities and results
are recorded in [EXP-0037](research/experiments/EXP-0037/README.md#windows-run-2026-12-07).

## 2026-11-29 — SESSION-0001 — Repository setup

Task `ENV-001` established the documentation, source catalog, task ledger,
experiment records, ignore rules, and Python tooling. The scaffold follows
Night Warriors Deluxe and the related Saturn projects. The inherited hash
utility is the starting tool for cataloging input media.

The initial feature scope is a selectable arcade soundtrack and additional
character animation frames with 4 MiB expansion RAM. The first game tasks
are identifying the Saturn patch base and arcade music reference.

Verification passed with `./setup_venv.sh`, `uv lock --check`, and
`./invenv.sh` for `pytest -q` (4 tests), `ruff check .`,
`ruff format --check .`, and `mypy`. The hash CLI returned the expected
filenames, sizes, and SHA-256 values for a synthetic two-component fixture.
Relative Markdown links resolved, and `git check-ignore` matched sample
disc, firmware, capture, patch, and local guidance paths.

## 2026-11-29 — SESSION-0002 — Source intake and Alpha 2 EX

`SRC-001`, `SRC-002`, `REF-EX-001`. Listed the supplied Saturn 7z and PS2 ZIP
without changing them. Streamed the standalone Saturn data track through a
SHA-1 calculation and read the Mode 1 sector header. The product code,
revision, and Track 1 hash match Redump disc 5833. The supplied folder lacks
the *Street Fighter Collection* Disc 2 Gold image, so `SRC-001` is blocked.
The catalog records the exact candidate and supplied media hashes.

Stock MAME 0.289 identified the Asia `sfz2al` and Japan `sfz2alj` sets.
The first audit reported the shared QSound device ROM missing. The existing
`qsound.zip` contains the required file. Exposed it as `qsound_hle.zip` in
the ignored project ROM path alongside links to the original game sets.
Both sets passed the audit and the parent reached attract mode in a muted
headless smoke run. The snapshot records a boot outcome. Repeated captures
landed on different frames, so this is unsuitable for frame comparisons.

```sh
mame -noreadconfig -rompath local/references/arcade -verifyroms sfz2al sfz2alj
mame sfz2al -noreadconfig -nowriteconfig -rompath local/references/arcade \
  -video none -sound none -nothrottle -seconds_to_run 30 \
  -cfg_directory local/mame/cfg -nvram_directory local/mame/nvram \
  -input_directory local/mame/input -snapshot_directory local/evidence/arcade-smoke \
  -snapname sfz2al -verbose > local/logs/sfz2al-headless.log 2>&1
```

The retained `local/evidence/arcade-smoke/sfz2al.png` has SHA-256
`ae7f0f08003b8e0998fe9fe6c5a5707358d9ea727ded3834c2ede9d0c8acc3ca`.
Music capture and Saturn cue matching remain in `BGM-001`.

Downloaded EX rc5 into ignored storage and verified the published checksum.
Read its media and ROM manifests directly from the verified kit. The USA
anthology ISO member and all specified ROM members for both arcade sets
match the kit's SHA-256 requirements. No EX build was run. The [reference
notes](references/alpha2_ex.md) and `EX-001` capture the Saturn comparisons,
starting with access to existing modes and fighter forms.

## 2026-11-29 — SESSION-0003 — Saturn Gold intake

`SRC-001`. Extracted the supplied *Street Fighter Collection* (USA), Disc 2,
ZIP into ignored `local/disc_images/saturn_gold_us/`. The header identifies
`T-1222H V1.000`, area `U`, `19971001`, disc 2 of 2. The SHA-1 values for
the CUE and both tracks agree with the independent Disc 2 report. The
[source catalog](references/README.md#sega-saturn-patch-base) records the
SHA-256 hashes and track layout. Selected this image as the patch base.
The input hashes were rechecked after the emulator run.

`EMU-001`. Booted the untouched CUE in an isolated stock Mednafen 1.32.1
profile, with North America selected and no cartridge. Restored the title,
Ryu selection, and Arcade round checkpoints. The first Start input landed
before mode access was confirmed. Loading the title checkpoint and pressing
Start opened the stock menu. Confirmed Ryu versus Gen on the China stage and
captured Ryu's standing light punch after the round intro. The recording
contains match audio while speaker output stayed muted. Commands, scope,
and evidence hashes are in [EXP-0001](research/experiments/EXP-0001/README.md).
All four tooling tests passed.

## 2026-11-29 — Playtester enhancement plan

Recorded the reported mirror-match animation and audio differences as hypotheses.
The [enhancement plan](docs/enhancement_plan.md) specifies stock Zangief and Rose
comparisons, cartridge feasibility, arcade music selection, and EX-style QoL
priorities. This session added planning and task criteria. Both playtester
observations await controlled tests on Gold.

## 2026-11-29 — Cammy in Arcade

Colin prioritized player-selectable Cammy in Saturn Gold Arcade and deferred
the ending design. Added tasks for stock feasibility, a first Arcade match,
and full-run verification. The proposed prototype tests a stock post-clear
transition before any ending design work.

## 2026-11-29 — IMG-001 no-op control build

Built the pinned CUE and two tracks into separate directories twice.
All sizes and SHA-256 values matched the source. In stock Mednafen
1.32.1 with no cart, the derived CUE matched the TOC and stock title,
fighter selection, and Ryu-versus-Gen round checkpoints. Both recordings
contain match audio with speaker output muted. Retried an incomplete
stock replay after a macOS foreground failure. Commands and evidence
are in [EXP-0002](research/experiments/EXP-0002/README.md).

## 2026-11-29 — ANI-001 stock Zangief matchup comparison

Compared idle, standing heavy punch, and Double Lariat in two-player
Versus on the China stage with no cart. The first punch at spawn hit
Zangief and missed Rose, so repeated both attacks at whiff range with
each player taking a turn retreating. The mirror uses different poses
in the heavy punch and the transition back to idle, with the same
pose counts for the tested moves. Heavy-punch durations overlapped on
repeat and Double Lariat took 60 displayed refreshes each time.

Traced the larger `PP10_CHA.BIN` and companion `PL1F0.Z` and
`PL101.SET` reads in the mirror. Against Rose, the corresponding
files were `PL10_CHA.BIN`, `PL100.Z`, and `PL100.SET`.
This identifies the stock resource path for `MEM-001`. The exact
animation table and peak RAM footprint remain open. [EXP-0003](research/experiments/EXP-0003/README.md)

## 2026-11-30 — BGM-001 stock stage music streams

Started `BGM-001` with two WAV captures and Track 1 traces in muted
Mednafen. The street stage loads `S050.MUS` followed by `S051.MUS`.
The latter loops at about 59.45 seconds and continues at the expected
phase after the first-round timeout. Gen's alley uses `S120.MUS`
followed by `S121.MUS`. A first Arcade replay stayed in the speed
panel. Repeated the confirmation and verified the Gen fight on retry.
The files match each game's recorded stereo waveforms when decoded
as big-endian 16-bit PCM with 2,048 samples per channel in each block
at approximately 32 kHz. The pinned CUE and tracks retained their hashes.

An initial `sfz2al` replay stopped at the title. A later start reached
P2 selection and produced a non-silent WAV, which leaves the matched
arcade cue and transitions open. The Saturn request routine also remains
open. [EXP-0004](research/experiments/EXP-0004/README.md)

## 2026-11-30 — BGM-001 completed on Gen’s alley

Traced Saturn stage `0x11` to cue `0x12`, its two `.MUS` files, and the
native PCM start command. Eight live sound-RAM blocks match the disc.
Observed the S121 loop at 51.96 seconds and continuity into round two.
Matched the same Ryu/Gen Arcade fight on `sfz2al`. Service code `0010`
matches the fight audio. The service test fades the cue early, so the
sustained run replayed its full observed QSound packet. A partial packet
stayed silent. The isolated cue repeats at about 50.47 seconds. The
arcade match carries the same phase through the round transition.

A foreground input replay interrupted desktop work. Replaced it with
Mednafen SDL dummy video and an emulator-local input schedule. MAME
uses dummy video and the SDL macOS background hint. All three final
arcade runs logged zero foreground activations. Media identities and
reproduction commands are in [EXP-0005](research/experiments/EXP-0005/README.md).
`BGM-002` is ready for the selectable prototype.

## 2026-11-30 — BGM-002 arcade cue playback trial

Started `BGM-002` with a private image using a 32 kHz encode of Gen's
isolated CPS-II cue. Only `S120.MUS`, `S121.MUS`, and their ISO lengths
changed. The first cold replay stayed in the opening sequence. Revised
replays reached Arcade with varying opponents. Used a derived-image
Ryu/Charlie checkpoint and a temporary SH-2 cue override to exercise
`0x12` in the normal driver. The CD trace and offline WAV show the intro,
continuity into round two, and a body repeat at about 50.49 seconds.
The selectable option and matched voice and effect checks remain open.
[EXP-0006](research/experiments/EXP-0006/README.md) records the exact test.

## 2026-11-30 — Dual-cue image and first hardware batch

Appended Gen's arcade cue before the Track 1 padding and verified that all
443 stock ISO entries match. A Ryu/Gen checkpoint from the derived image
reaches the normal cue request. Substituting each name at its own lookup
still sought the original body. Substituting both before the first lookup
played the two appended streams. Matched captures confirm both soundtrack
pairs from the same image. The in-game selector remains open.
[EXP-0007](research/experiments/EXP-0007/README.md).

Colin asked to group physical Saturn testing. Continue individual and
combined checks in Mednafen, then group the first physical checks around
several playable changes in one build.

## 2026-11-30 — AUD-001 Rose's Soul Spark samples

Completed matched stock Versus replays for Rose versus Rose and both slot
orders against Zangief. The quarter-circle pilot produced a normal punch.
A half-circle produced Soul Spark, and delaying the opponent's jump gave
two no-contact shots in each final replay. Same-checkpoint controls remove
the music phase before comparing the two shots in the stock recordings.

SCSP key-on traces and byte matches to Track 1 show that the call and
projectile effect use the larger, higher-rate `PL091.SET` samples in the
mirror. Both mixed sides use the `PL090.SET` variants. Direct send level,
envelope settings, and same-side pan match. Both traced samples also
match the stock waveform in both trials per pairing. The source image
hashes match the pinned catalog. `AUD-002` can now target the two confirmed
sounds and measure sound-RAM residency. [EXP-0008](research/experiments/EXP-0008/README.md).

## 2026-11-30 — AUD-002 stock sound-RAM budget

Started with live sound-RAM reads from both mixed slot orders and the
mirror. Verified each fighter bank against Track 1 and matched all
32 KiB of the active music ring to the China street body. The 4,432 bytes
of aggregate space between the common bank and the music ring fall
5,207 bytes short of the extra PCM required for both exact mirror
samples. This rejects a repack within the stock fighter-bank area while
retaining its other data. [EXP-0009](research/experiments/EXP-0009/README.md).

## 2026-11-30 — AUD-002 packed audio playback

Traced low sound RAM from mixed Versus selection through Quit in both
player orders. The fight-only gap at `0x0A100` narrows after exit.
Two remaining windows fit 5,341 bytes of stock Zangief PCM.
[EXP-0010](research/experiments/EXP-0010/README.md).

Repacked both fighter banks and applied the map through the debugger.
The first relocation let address carry change an 8-bit tone to 16-bit.
The corrected full-word offset restored both relocated Zangief digests.
Both player orders played Rose's exact mirror call and effect with
Lariat and the China street music, and Quit reached the title.
[EXP-0011](research/experiments/EXP-0011/README.md).

The normal Versus code calls the same SET loader for both mixed slots.
Both returns precede stage PCM setup. The traced filename and
transfer-list pointers give the native integration point.
[EXP-0012](research/experiments/EXP-0012/README.md).

Extended the stock transfer list with two auxiliary destinations.
The 51-sector file ended before both probes. A 93-sector input
filled the targets and stalled after encountering the end of the
list. The 53-sector fixture filled both targets and returned to
gameplay with the resident stock banks and scratch restored.
[EXP-0013](research/experiments/EXP-0013/README.md).

## 2026-11-30 — AUD-002 native SET build

Built three packed SET files and a stock-path hook. An assets-only
control preserved all 443 original ISO file entries. The native
build changes the 416-byte hook span and the call literal in
`0.BIN` and adds the three new files. Two independent images agree
byte for byte.

Both Rose versus Zangief orders reach normal Versus playback with the
exact mirror call and effect, stock Lariat, and the existing stage
music. The native reads add 87 emulated frames in the traced load.
The first reselect attempted to navigate from Ryu, but the game had
retained both fighter cursors. Corrected inputs confirmed that Rose
versus Ryu reloads the stock audio in the same session. Rose's mirror
also plays from the stock map. A forced missing second SET recovered
both stock fighter banks. Confirmed the restored mixed sounds with
an emulated 4 MiB cart in Rose P1. Grouped physical verification
remains in QA-001. [EXP-0014](research/experiments/EXP-0014/README.md).

## 2026-12-01 — MEM-001 stock Zangief residency

Compared direct work RAM and video RAM reads from the stock Versus roster,
Zangief mirror, and Zangief versus Rose checkpoints. Each complete archive
matched its Track 1 payload in low work RAM. The matching `.Z` files reside
in high work RAM. The full mirror archive plus Rose's stock mixed archive
exceed low work RAM by 54,303 bytes before alignment. The next experiment
will follow the native loads to measure peak memory, transfer boundaries,
and reuse on opponent change. [EXP-0015](research/experiments/EXP-0015/README.md).

## 2026-12-01 — MEM-001 native loader and 4 MiB staging

The stock loader applies a fixed split and publishes the two fighter
archive pointers. In the Zangief–Rose control the low work RAM span
reaches 1,012,459 bytes. On reselect to the Zangief mirror the loader
publishes two references to one archive at the low work RAM base.
[EXP-0016](research/experiments/EXP-0016/README.md).

The corrected cart probe gates the split on the ordered matchup, the
stage loader, and the 4 MiB ID. The first trampoline failed because a
PC-relative load occupied a JSR delay slot. The revised image loads the
full Rose archive into a bounded cart window during normal Versus.
Both fallback configurations match the stock low work RAM dump and
the 4 MiB replay can quit and reselect a stock mirror. An initial
pause screenshot showed a transient block. Repeating that stage with
both placements showed identical paused fight graphics below the HUD.
Marked MEM-001 done in Mednafen and made ANI-002 ready. Physical Saturn
coverage remains in QA-001. [EXP-0017](research/experiments/EXP-0017/README.md).

## 2026-12-01 — ANI-002 native mirror jab with 4 MiB

The debugger trial loaded both Zangief mirror resources into the
mixed Versus match with Rose staged in cartridge RAM. The extended
jab split into two visible poses. The cache-through cartridge address
produced a repeatable block on Rose in both Zangief resource variants.
The cached alias removed the block in the measured control.
[EXP-0018](research/experiments/EXP-0018/README.md).

The native image gates the two file lookups on the ordered matchup,
published cart pointer, and cart ID. Fresh profiles reached the
normal fight in all three cart settings. Three matched whiffs show
six poses with 4 MiB and five with 1 MiB or no cart, over 18–19
displayed refreshes in every configuration. The measured HUD timer
intervals match within one refresh, and the first extended jab matches
all six stock mirror pose masks. The same 4 MiB session can reselect a
stock mirror. Hardware, collision timing, and wider coverage remain in
QA-001. [EXP-0019](research/experiments/EXP-0019/README.md).

## 2026-12-01 — BGM-002 native Gen Music choice

The stock Options overlay has a blank row between BGM Test and Button
Config. The prototype uses that row, stock cursor navigation, and
the stock binary toggle. The corrected ordering selects Arcade with
Right and Saturn with Left. One gated formatter routes both Gen
filenames while the stream setup keeps its original cue number.
[EXP-0020](research/experiments/EXP-0020/README.md).

Both soundtrack settings passed matched stereo and CD checks in
Mednafen with no cart and 4 MiB. Long replays measured complete body
repeats after pause and resume. The shorter time limit exposed round
two without a second setup, and both choices exited to title. Nine
non-music events match in the sampled Ryu–Gen round and projectile-hit
sequence. The game loaded an original backup, then saved and reloaded
a new one. Gen Music defaults to Saturn after power-on and the choice
lives in the current session. The integrated hardware batch and
coverage beyond Gen remain open. [EXP-0021](research/experiments/EXP-0021/README.md).

## 2026-12-01 — EX-001 stock Saturn and Alpha 2 EX rc5

Reconstructed the USA 4 MB EX rc5 reference and verified Console mode,
Dramatic Battle in the title choices, Cammy and Random roster cells, and
Human/Computer setup before Versus selection in stock MAME. Training starts
directly in practice and its pause menu shows Restart. The stage stayed
dim while navigating into its settings, with no visible submenu text in the
captured MAME frames. The detailed settings list comes from the rc5 kit.

Stock Saturn Training records and replays movement and hits and already has
three dummy actions. Stock Versus returns to selection with a per-side tally.
Its global Options can set the second side to COM. Both controllers confirmed
the pairing and setup in that trial before the CPU took over in the fight.
Ranked a same-pair rematch first, visible alternate forms second, and a direct
Training restart third. Cammy's stock unlock and Arcade route are the next
ledger task. [EXP-0022](research/experiments/EXP-0022/README.md).

## 2026-12-03 — CAM-001 stock Cammy and Arcade route

The clean Training profile kept Bison on repeated Start presses. Setting
the stock unlock byte to `FF` made the second press show Cammy (`1E`).
Her original character data loaded against Ken, and a punch connected in
no-cart Training. The same flag and inputs in Arcade kept Bison.
[EXP-0023](research/experiments/EXP-0023/README.md).

Traced Bison's eight-match Arcade run using a shortened clock and reduced
CPU life. The native result path reached Ryu, Bison's ending, the credits,
and first-place initials. Stock Mednafen accepted `CAM`, and the game set
the same unlock flag on returning to title. The direct read after
submission confirmed the first ranking row. The player-indexed route
table already has 16 Cammy rows, all with Charlie followed by Bison.
The normal ending tables stop at `1D`, so Cammy needs a branch before
ending resource lookup. CAM-002 is ready for the first Arcade fight and
opponent transition. [EXP-0024](research/experiments/EXP-0024/README.md).

## 2026-12-03 — Task handoff and integration review

CAM-002 remains the next gameplay task. The [ledger](TASKS.md) now gives
the combined emulator build (INT-001) and the first physical test batch
(HW-001) separate completion criteria. The [Rose audio hook](research/experiments/EXP-0014/README.md#native-load)
occupies part of the same program space as the [animation wrapper](research/experiments/EXP-0019/README.md#native-load-gate).
Reconciling those locations is the first integration check. The review
used existing experiment records and adds no gameplay or hardware results.

## 2026-12-03 — CAM-002 Cammy's first Arcade win

Arcade, Versus, Training, Survival, and Akuma each set a different mode
byte. A RAM test opened Cammy's roster table in Arcade, and she reached a
live fight against Chun-Li. The first disc build survived two wins
against Dan. Then the victory loader read past its 30 fighter entries,
took a DMA address error, and reset to the BIOS. A stopgap sent her wins
to the stock skip-demo exit. A review found that it skipped the WINNER
screen required by the task, and the Spiral Arrow call was still
unattributed. Entering the map directly also reset, so that variant was
rejected.

Colin chose a WINNER screen built from her roster art and supplied four
X-Men vs. Street Fighter quotes. Bison's victory and roster portraits
matched pixel for pixel after a fixed offset. Stock data already holds her
victory palette and object script. Her script reads the layout `0x198`
bytes past its pointer. The first layout trial drew garbage until that
offset was found. The final build appends `CDMWUS1E.PAK`, hooks two
lookups, and repoints her quote records. On a cold boot with no cart,
Cammy beat Dan, showed her WINNER portrait and a supplied quote, and
reached the map and Sodom. All four quotes rendered. Throws, specials,
and voice calls were attributed on the final image, and stock Bison was
unchanged. [EXP-0025](research/experiments/EXP-0025/README.md).

## 2026-12-03 — CAM-002 gate review and map wipe colour

Two read-only reviews checked the candidate against the original CAM-002
gate. The memory review found no ownership defect in the `0.BIN` cave,
the hook literals, the low-RAM data chunk, the appended pack, or the
archive slots. No linker map exists; the review used byte diffs, the
disassembler, and savestate RAM. The visible-result review supported
selection, the WINNER screen, throws, the route row, and the opponent-two
fight. It noted that the record covers only two specials and the throws,
that the audio evidence is key-on traces with an idle control, and that
no P2-side or two-player run exists.

The review also saw a pink wipe after Cammy's WINNER screen and a green
one after Bison's. The hypothesis that the colour came from a fighter
table ending at `1D` was rejected. `CLDEMOW.Z` picks one of four wipe
palettes with the stock random routine. Changing only the random word
turned Cammy's wipe from orange to pink, and stock Bison also showed the
pink wipe. [EXP-0025](research/experiments/EXP-0025/README.md#map-wipe-colour).

## 2026-12-03 — Checkout cleanup

Colin asked to pare down the checkout because the Mac was low on space.
Archived the ignored experiment images, older evidence, and spare
Mednafen trees from `32c23e3` to `Alpha2GoldUltimate-Saturn-2026-12-03-cleanup`
on the homelab. The checkout went from 30 GB to 950 MB.
`local_agent_guidance.md` has the archive path and the restore command.

| Bundle | Entries | File bytes | Tar SHA-256 |
| --- | ---: | ---: | --- |
| `research-evidence.tar.zst` | 8,750 | 20,949,046,553 | in archive `SHA256SUMS` |
| `experiment-builds.tar.zst` | 92 | 10,148,078,514 | in archive `SHA256SUMS` |
| `emulator-sources.tar.zst` | 7,165 | 264,207,176 | in archive `SHA256SUMS` |

`research-evidence` holds `local/evidence/` for `arcade-smoke` and
EXP-0001 through EXP-0024. `experiment-builds` holds every `build/EXP-*`
image. `emulator-sources` holds the Mednafen source package and trees and
the `aud-001` build. The archive `SHA256SUMS` has SHA-256
`4975eef09d4b444d74e8ee8e1a1351336d3aa7a180758a96a9775d2a110f595c`.

The method follows the Night Warriors Deluxe 2026-11-29 maintenance
archive and reuses its `verify_archive.py` unchanged (SHA-256
`448499cd…25d8`). Bundles were packed with macOS tar
(`--no-xattrs --no-mac-metadata --no-fflags`) and Zstandard 1.5.7
(`-T0 -3`) and streamed to the server. On the homelab, `sha256sum -c`
passed and the verifier matched every path, size, SHA-256, and symlink
target against the checkout manifests. Before deletion, a source recheck
found no changes and a sample restore matched with `cmp` and `diff -r`.
Twelve empty `keys.fifo` pipes were removed first. EXP-0025 `launch.sh`
recreates its pipe.

The checkout keeps the pinned source image, the Mednafen profile, the
instrumented `aud-002-build` debugger, all EXP-0025 evidence, and the
`build/alpha2-ex-rc5` kit. It also keeps the builder and replay inputs
`EXP-0003/track1-files.json`, `EXP-0005/final-isolated/run.wav`,
`EXP-0016/*.keys`, `EXP-0017/mednafen-cart`, and
`EXP-0001/arcade/title.mc0` under `local/evidence/`. Removed without
archiving: `local/mednafen-build/unused-sibling-venv`, an empty build
folder, and the Python tool caches.

After cleanup, the EXP-0025 builder reproduced the archived
`build/EXP-0025/image` CUE and both tracks byte for byte. The EXP-0014
builder reproduced Track 1 `0ea083f2…158d` from its README. The debugger
binary still starts. `./invenv.sh pytest -q -p no:cacheprovider` passed
9 tests. Ruff lint and format checks, mypy, and `git diff --check` passed.
Restore the EXP-0014, EXP-0019, and EXP-0021 evidence before reusing those
checkpoints as INT-001 controls.

## 2026-12-03 — CAM-003 Cammy's continue, game over, and clear

Rebuilt the EXP-0025 image from its archived inputs (Track 1 matched).
A Cammy loss reads only the winner's `CDMLUS` pack, and her continue,
reselection, and game over worked on every candidate.

The blueprint expected one remaining fault, the ending tables after
Bison. A Cammy clear failed earlier than that. On the EXP-0025 image,
time-over wins met the stock Shin Akuma condition after Charlie. The
pre-fight boss demo then read `BDMUS` entry `1E` as the name
`0x00014000`, and exception `0x06036EC4` reset the console. A watchpoint
replay from the Charlie checkpoint reproduced it. A guard that skips the
secret-challenger checks for `1E` kept Bison as the final opponent, but
every ordinary final also requests a boss demo and failed the same way. A
routine that clears that request for `1E` let her beat Bison.

Skipping the per-fighter ending exposed two more dependencies. Without an
`ENDINGxx.PAK` the credits lacked graphics. With Bison's pack as a
stand-in they still rendered black, and the game stalled before
CONGRATULATIONS with the fade state stuck at 1. A matched dump of stock
Bison's credits showed `000F` in the display shadow words `0x060539E0`
and `0x06053B00`, against `0008` for Cammy. Both values come from the
skipped script. RAM trials on one checkpoint confirmed both causes: no
init fade-in let the return reach title, and adding the `000F` writes
made the credits render.

The final image (Track 1 `249d9fe0…9335`) has five routines in 199
`0.BIN` bytes. In cold-boot Mednafen runs with no cart and 4 MiB, Cammy
cleared through Charlie and Bison with and without a continue. Each run
returned through credits, CONGRATULATIONS or GAME OVER, ranking, and
title. The ranking and attract loop drew her first-place row. Stock
Bison's route and ending are unchanged. Cammy gets no ending story,
secret challengers, or boss demo. Those are content decisions for later.
[EXP-0026](research/experiments/EXP-0026/README.md).

## 2026-12-03 — CAM-003 gate review of `c6d773c`

Two read-only reviewers checked the EXP-0026 commit against the CAM-003
gate. They found no address, encoding, or overlap error. They traced
each gate item to the final-image logs and screenshots. A rebuild
reproduced Track 1 `249d9fe0…9335`. Every new routine replaces `FF` that
is unused in stock and EXP-0025. The ending routine's six chunks
(200,864 bytes) fit `ENDING0A.PAK`, and credits timing matched stock
Bison within 15 frames per segment.

The review found two record gaps, now fixed. The README routine rows
lacked replacement bytes, and INT-001 lacked the EXP-0026 ranges. The
new [routine bytes](research/experiments/EXP-0026/README.md#routine-bytes)
come from the final `0.BIN` and match the builder constants.

Open items, with the two-player and header questions added to
`docs/known_unknowns.md`:
- Two-player and P2-side Arcade.
- The `0.BIN` header word at `0x06008004`, which holds `0x0600B98C`.
- Credits audio, which no run captured.
- Any ending ID other than Bison's `0A` passing through the ending
  routine.
- 1 MiB.
- KO finishes, since wins used time-over writes.

## 2026-12-04 — INT-001 combined image

Built one image from the pinned base with the Rose audio fix, the 4 MiB
Zangief animation, the Gen Music option, and Cammy's Arcade run. Each
component patches stock files through its own builder, so each keeps its
original-byte checks. A merge gives every changed byte, and every byte of
each assembled block, to exactly one component. At the prototype
addresses the merge stops on the conflict the integration review
predicted. The Rose hook and the animation probe and wrapper share
`0x0600BA00..BA37` and `0x0600BA40..BAB3`. Moving only the probe and
wrapper, to `0x0600BBC0` and `0x0600BC00`, leaves no shared byte. Two
builds gave Track 1 `775037cc…c494`. Each component, built at its own
addresses, reproduces its prototype's recorded `0.BIN`. The ISO audit
finds every stock extent in place and six added files with their
prototype payloads.

The first gate runs failed for host reasons. Mednafen ran at 0.88 of host
time against 0.95 for the controls, even idle on the stock disc. For part
of the session another workload also loaded the host above 100. The
host-clock key schedules then landed late, and the music verifier's fixed
windows missed. Holding an `NSProcessInfo` activity did not help, so App
Nap was ruled out. A new injector keys each input to the length of the
recorded WAV, and its pace and fast-forward pace come from the control
runs. The emulator never fast-forwards under it. Screenshots from these
runs showed old frames, so checkpoints were checked by reading RAM in the
agent build.

The paced method reproduced the controls on rebuilt EXP-0021 and EXP-0014
images. Two wrappers were needed. The music check now finds the nine
control events by digest, because the SCSP counter it windows on does not
follow the replay clock. The jab measure now takes the idle poses from a
wider window, because a different idle phase left one pose outside the
original. Both wrappers print the published results on the control
recordings.

On the combined image, both Gen settings pass with no cart and 4 MiB. The
jab shows six poses with 4 MiB and five with 1 MiB or none, and its attack
poses match the EXP-0019 movies. Rose's two sounds pass in both orders
with both carts, and reselection to Ryu restores the mixed samples. Cammy
cleared with no cart and with 4 MiB, and her game over and continue path
held. The traces match the control images key-on for key-on, apart from
the 4 MiB Rose P2 run. There, with both features active, Zangief's second
Lariat drops one of its key-ons. Neither the EXP-0019 image nor the
no-cart combined run shows that. It is recorded as an open question for
HW-001. [EXP-0027](research/experiments/EXP-0027/README.md).

## 2026-12-04 — INT-001 gate review of `26448f1`

Two read-only reviewers checked the EXP-0027 commit and `0374351`
against the INT-001 gate. One tried to break memory and resource
ownership from the layout table, pack sizes, and address arithmetic. The
other tried to break the user-visible results from the two-player
replays, presentation timing, and audio traces. The reviews found no
ownership or memory collision, and every gate case held in Mednafen.
The `0.BIN` extracted from Track 1 hashes to `db65c40d…`. Every changed
byte has one owner, the moved animation blocks are position-independent,
and only the animation probe uses the cartridge (Rose's sprite archive at
`0x02401000..0x02467800`). All 38 retained-evidence hashes match.

The review corrected the EXP-0027 record:
- The Lariat attribution was wrong. The EXP-0014 Rose-only image, with
  no cart and host-clock replay, has the same 72-key-on P2 trace as the
  combined 4 MiB run (`compare_traces.py`: identical apart from time).
  The discarded no-cart runs at FF paces 2.3 and 2.68 give 14 Lariat
  key-ons on both images. The count follows replay timing, not the
  feature combination. TASKS.md, HW-001, and `docs/known_unknowns.md`
  now say so. The 2026-12-04 INT-001 entry above keeps the original
  wording.
- The stock `FF` run continues to `0x0600CFFF`; `0x0600C000` is the
  usable limit because stock data lives above it.
- The four claimed-byte figures add up to 1,323. Nine are stock `FF`
  inside blocks, so 1,314 bytes change.
- The 4 MiB and no-cart Gen traces differ by up to 704 samples, not 87;
  87 is the limit against the paced controls. The Arcade round-two phase
  of −2.12 ms is outside EXP-0021's 2.0 ms, as is the paced control's.
- The no-cart jab control starts at frames 483, 599, and 714.
- The Rose reselection traces differ in time by up to 700 samples.
- Cammy's no-cart opponent order is `01 0F 08 0E 04 0B 03 0A`, and the
  4 MiB list starts with `10`.

Open items, recorded in the EXP-0027 README (the `FF` run and root
directory also in `docs/known_unknowns.md`):
- Whether the `FF` run at `0x0600B98C..BFFF` is written at runtime in
  untested modes.
- The jab round checkpoints are not phase-matched to the controls, and
  the `state_check.py` output was not retained.
- The root directory has 230 free bytes.
- The merge does not claim the unchanged bytes of a partly changed
  literal. No component writes one.

## 2026-12-04 — HW-001 sheet and stock routes

The EXP-0027 gate reached its stages by writing the Versus stage word
from the debugger, and it unlocked Cammy by writing `FF`. A console
tester can do neither, so the HW-001 sheet needed menu routes. The
EXP-0027 builder rebuilt Track 1 `775037cc…c494` from the pinned inputs.
With `--layout prototype` it again stopped on the Rose/animation
collision and wrote nothing.

A write breakpoint on `0x0604F3C4` showed that Start on the Versus
MODE/SPEED screen leaves the player's stage byte at zero. The game then
draws from a 32-entry random table, in which Gen's stage has two
entries. The handler table at `0x06047B10` has a fourth select handler,
`0x06015D38`, whose strings are AUTO and the fighter names. Pressing
Start together with each other button reached nothing. Confirming every
row with A on both pads opened the stock STAGE SELECT. GEN, ADON, and
BIRDIE give the three stage words that the gate forced (D-038).

Two driver faults were fixed and are not image faults. The pause menu
needs B after Start, and the first Quit without B left the run paused.
The Arcade roster cursor stays on Bison after a Bison clear, so fixed
moves from Ryu landed on Charlie. Both scripts now drive by RAM state,
and the sheet describes what the tester sees.

With no cart and 4 MiB, the menu-only routes reached every Versus case
with the gate's stage, music, fighter archives, and packed SETs. A no-cart
Bison clear, `CAM` at the first-place prompt, and two Start presses on
the Bison cell selected Cammy with no unlock write (D-039). The 4 MiB run
gave the same result after a Bash 3.2 empty-array fix in its driver. HW-001 stays
open for Colin's physical run.
[EXP-0028](research/experiments/EXP-0028/README.md).

## 2026-12-04 — HW-001 Satiator card

The EXP-0027 CUE and both tracks were copied into `SFA2G-HW-001` on
Colin's Satiator SD card with a `SHA256SUMS` file. After the card was
unmounted and mounted again, all three hashes matched the build. Then
the card was ejected. The stock Disc 2 entry was not changed. The
Satiator leaves the cartridge slot free, which settles the boot-method
question. HW-001 waits for Colin's run of the sheet.
[EXP-0028](research/experiments/EXP-0028/README.md).

## 2026-12-04 — HW-001 physical results

Colin ran the printed HW-001 sheet on an NTSC-J Saturn (no mod, Satiator
beta firmware 157, RAD2X cable, empty backup RAM, no recording). H1–H6
passed with no cart and with an Action Replay 4 MiB cart. Colin cut H7 to
the 4 MiB session, where the stock `CAM` unlock and a Cammy Arcade clear
passed. Three differences were reported. Cammy was not selectable after
a power cycle. Her fights played her music on every stage instead of the
opponent's. The arcade Gen arrangement sounded a little quieter than the
Saturn one. The H4 pose count could not be judged by eye, and the H5
mirror samples could not be confirmed by ear. Colin decided that Cammy
should be unlocked by default. HW-001 is done. CAM-005, CAM-004, BGM-003,
and HW-002 are open. The scan is kept under `local/evidence/EXP-0028/hardware/`
(`d7360b76…4c87`).
[EXP-0028](research/experiments/EXP-0028/README.md#physical-results-2026-12-04).

## 2026-12-04 — CAM-005 default Cammy unlock

A literal scan and a power-on read/write trace found three stock readers
of the unlock byte `0x0600CC3A`: the `SELECT.Z` roster chooser, the
Versus list setup, and a post-match rule that can set `0x0600CC39`.
`BACKUP.Z` saves and loads the byte. Setting the byte at boot was
rejected: it needs new code, a backup load could clear it again, and it
would open the `0x0600CC39` rule. Instead the two branches that decide
selection became `nop` (`SELECT.Z` `0x06068FCE`, `0.BIN` `0x06014D70`).
The combined builder applies them by default, and `--unlock earned`
reproduces the EXP-0027 Track 1 (`775037cc…c494`). The candidate Track 1
is `0742fa98…7da5` and differs from it in four user bytes. The
design-review failure case (`--layout prototype`) still exits 1 and
writes nothing.

In Mednafen, from a cold boot with the byte clear, with no cart and with
4 MiB, Arcade and Training select Cammy from the M. Bison cell and Versus
lists her. Each reaches a live round. Survival and Akuma keep the stock
table. The walked roster cells match the earned-unlock control with the
byte set. Cammy's clears with each cart, a game over and continue, and a
stock Bison clear reached the title with no unlock write and no SH-2
exception. Under a host load of nine emulators, one control run moved the
roster cursor one cell on a late key event. The driver now rechecks the
cell, and the gates were rerun two at a time. CAM-005 is done. The
hardware check is HW-002.
[EXP-0029](research/experiments/EXP-0029/README.md).

## 2026-12-05 — CAM-005 gate review follow-up

Two read-only reviews of `a311d56` confirmed the four changed bytes, their
addresses, the unchanged disc layout, and the Mednafen results. They found
that `select_gate.py` printed but never checked the Bison cell and the
Versus list, that 1 MiB and a boot with an existing save were not run, and
that the literal scan was not in the repository. The gate script now needs
`--expect cammy|stock` and fails a run with the wrong result. The
earned-clear control run with `--expect cammy` failed on the four Cammy
checks, as intended. The candidate passed with no cart, 1 MiB, and 4 MiB,
and with the EXP-0021 stock-disc save, whose boot load wrote the byte
`00`. `scan_literals.py` reproduces the scan: six direct literals, one per
known site. Still open: Colin's confirmation of the other-mode rule, a
save with the Versus bits set, the `0x0600CC00` base literals in some
fighter files, and P2 selection.
[EXP-0029](research/experiments/EXP-0029/README.md#gate-review-follow-up-2026-12-05).

## 2026-12-05 — CAM-005 other-mode rule accepted

Colin accepted the EXP-0029 mode rule for the default unlock: Versus and
Training offer Cammy as Arcade does, and Survival and Akuma keep the stock
table. No image changed. TASKS.md, D-042, the known unknowns, and the
EXP-0029 record now show the rule as decided.
[EXP-0029](research/experiments/EXP-0029/README.md#gate-review-follow-up-2026-12-05).

## 2026-12-05 — Checkout cleanup

The Mac had 17 GiB free (96% full). Colin approved a second homelab pass.
Archived the evidence and images of the finished CAM-002, CAM-003,
INT-001, HW-001, and CAM-005 experiments from `743fe00` to
`Alpha2GoldUltimate-Saturn-2026-12-05-cleanup` on the homelab. Removed
local copies already in the 2026-12-03 archive. The Mac now has 33 GiB
free, and `local/` plus `build/` went from 15.5 GiB to 2.2 GiB.
`local_agent_guidance.md` has the archive path and the restore command.

| Bundle | Entries | File bytes | Tar SHA-256 |
| --- | ---: | ---: | --- |
| `research-evidence.tar.zst` | 29,083 | 7,715,042,622 | `d4cd6646…ed27` |
| `experiment-builds.tar.zst` | 26 | 2,931,313,212 | `2ff5d206…2a8e` |

`research-evidence` holds `local/evidence/` for EXP-0025 through
EXP-0029. `experiment-builds` holds `build/EXP-0026`,
`build/EXP-0027/image` and `repro`, `build/EXP-0028/image` (the image
Colin ran on hardware for HW-001), and `build/EXP-0029`. Four of these
images are identical (Track 1 `775037cc…c494`): EXP-0027 `image` and
`repro`, EXP-0028 `image`, and EXP-0029 `earned`. Each keeps its own path
so restores work unchanged. The archive `SHA256SUMS` has SHA-256
`87f7825f…125e`.

The method repeats the 2026-12-03 cleanup with the same
`verify_archive.py` (SHA-256 `448499cd…25d8`). Bundles were packed with
bsdtar 3.5.3 (`--no-xattrs --no-mac-metadata`) and Zstandard 1.5.7
(`-T0 -9`) and streamed to the server. As `filebrowser` on the homelab,
`sha256sum -c` passed and the verifier matched every path, size, SHA-256,
and symlink target against the checkout manifests. Before deletion, a
source recheck found no changes. A restore of `local/evidence/EXP-0028`
and `build/EXP-0028/image` matched with `diff -r` and `cmp`. The 59 empty
`keys.fifo` pipes were removed first; the launch scripts recreate them.
The `profile/firmware` symlinks were archived as links, without firmware.

These were already in the 2026-12-03 archive. Their SHA-256 hashes were
checked against its manifests before removal:
`local/evidence/EXP-0014`, `EXP-0017` (except `mednafen-cart`, which
stays for the EXP-0027 scripts), `EXP-0019`, and `build/EXP-0025`. The
rebuilt `build/EXP-0014/control`, `EXP-0019/control`, and
`EXP-0021/control` images match archived members byte for byte.

The checkout keeps all EXP-0030 evidence and images for CAM-004, the
EXP-0021 evidence that BGM-003 starts from, `build/EXP-0027/wav_replay.dylib`
for the paced replays, the HW-001 sheet PDF, and everything the 2026-12-03
cleanup kept. `./invenv.sh pytest -q -p no:cacheprovider` passed 51 tests
afterwards.

## 2026-12-06 — EXP-0030 — Cammy's Arcade stage music (CAM-004)

`CAM-004`. The stock stage music request chooses Cammy's theme by fighter
ID in every mode (D-043), which explains the HW-001 observation; the
control image reproduced it in Mednafen (all fights `S3C0`/`S3C1`). A
58-byte `0.BIN` edit, `--cammy-music stage`, uses the stage word in
Arcade only. The design-review failure case (the Rose/animation collision
under `--layout prototype`) still stops the builder before output. Mode
gates and six Cammy routes played each stage's cue with no cart and
4 MiB; Bison's cues and the Gen choice were unchanged.

The gate failed. One 4 MiB route with Gen Music on Arcade faulted
within three frames of the music request for the fight after Gen
(Dhalsim's stage). A checkpoint reproduces it.
Write watches and a handler trace found a stock race in `ST07.Z` (D-044):
the main-loop routine updates the dispatcher list in two steps with
interrupts open, and in the overrunning request frame the VBlank-IN
dispatcher cleared the count between them. Timing sweeps from the
checkpoint: cue `08` faulted at 18 of 24 offsets, her theme at 0 of 24,
and Bison's matching checkpoint with cue `08` at 0 of 24. Why only her
4 MiB state reaches the window is open.

Rejected for now: the edit cannot be the default while a reproducible
4 MiB fault follows it. The builder default went back to `theme`
(Track 1 `0742fa98…7da5`, the EXP-0029 image), and `stage` stays opt-in
(`e07da2e7…462f`). CAM-004 is blocked on Colin's decision between fixing
the stock race and keeping her theme.

Process notes: a queued sweep waited on `grep`, which this shell aliases
to `ugrep --ignore-files`, so it skipped the ignored `local/` logs and
stalled; a restart then ran on the same run directories, so the 48-offset
Bison sweep was discarded and rerun under new names. The EXP-0025
portrait input was restored from the 2026-12-05 archive to rebuild both
images. `pytest` passed 51 tests; ruff passed on the changed files (the
committed EXP-0028 and EXP-0029 scripts carry older lint findings).

## 2026-12-06 — EXP-0031 — Close the stage-overlay race (CAM-004)

`CAM-004`. Colin chose to patch the EXP-0030 race rather than keep
Cammy's theme. A scan of the stage overlays found the D-044 routine in ten
of them, not five, with the same 126-byte window in each (`ST0E` and
`ST12` reorder later instructions). `build_race.py` rewrites each window in
place: it saves SR and masks interrupts at the start, replaces two
recomputations of the same index with single shifts to make room, and
restores SR after the list store. `--cammy-music stage` applies it with
the EXP-0030 `0.BIN` edit; `0.BIN` is unchanged and the overlays keep
their sizes and LBAs.

From the EXP-0030 checkpoint, which loads `ST07.Z` from disc at the
transition, the cue `08` sweep passed all 24 offsets (18 faulted before).
The first two sweep emulators stopped answering together for 30 s after
three offsets each; the rest were rerun. An SR trace showed both steps
masked, and a state comparison with cue `3C` matched the unfixed image at
all 300 samples. Cold-boot routes then passed with no cart, 1 MiB and
4 MiB, including the course that faulted, and both mode gates passed.
Five emulators ran at once at the end without agent timeouts.

The builder default is `stage` again, and the default build equals the
tested image (Track 1 `183f12e6…4037`). CAM-004 is done in Mednafen;
HW-002 holds the physical check. `pytest` passed 60 tests and ruff passed
on the changed files.

## 2026-12-06 — EXP-0031 gate review — CAM-004 reopened

`CAM-004`. Two read-only reviews tested `ed4e6e1` against the CAM-004
gate. One checked memory and file ownership from the built image; the
other checked the user-visible result from the logs. No emulator ran.

The code holds up. The ten overlay windows differ from stock only inside
the window, the SH-2 branch and literal arithmetic and the SR save and
restore are correct, the sweep results reproduce (EXP-0030 18 faults,
EXP-0031 none over D = 0–23 from the same checkpoint), every logged
request was its stage's cue, and the default build is the tested image.

The gate is not met, so CAM-004 is `READY` again. There is no audio
capture: the evidence is request breakpoints and RAM name buffers, and
rounds were ended about 1.5 s after going live, so no loop ran and sound
effects and voices were not checked. On the default image no route
reached stage `01`; the no-cart routes missed `0D` and `0F`, and the 4 MiB
routes missed `04` and `0D`. Stock fighters have no matched control.

Four statements in the EXP-0031 record were wrong or overstated and are
corrected there. The trace counts were 455/1,112 from the first ST07
window (284/692 from the request), not 282/688. One VBlank-IN entry at
the request frame had R15 `0x06009F50`, taken right after the SR restore
inside the routine; it was not "always" the idle stack. The state
comparison samples every 15 frames, not every frame. The count has
users outside `0.BIN` and `ST*.Z`: `OPENING.Z` holds an eleventh copy of
the race window at file offset `0x6702`, unpatched. Whether that path
can fault is a known unknown.


## 2026-12-06 — EXP-0032 — Hear Cammy's Arcade stage music (CAM-004 done)

`CAM-004`. This closes the gaps the EXP-0031 gate review found, on the
unchanged default image (Track 1 `183f12e6…4037`, rebuilt byte for byte).
The `theme` image (`0742fa98…7da5`) is the control. The INT-001 failure
case still exits 1 with the Rose/animation conflict.

The first exploratory routes showed that the "frame-stepped" EXP-0030
schedule was not repeatable. About 2 s of host time ran before the first
pad step paused the emulator, and one roster idle drew courses `0x18`,
`0x60` and `0x50` in different runs. Writing `pause` into the agent command
file before launch halts the emulator at frame 1. After that the roster
idle no longer moves the course, and the first boot idle chooses it
(600 → `0x50`, 601 → `0x20`, 605 → `0x40`, 609 → `0x78`). Those four
courses cover all 16 stages Cammy can draw.

Fourteen routes ran on the key-on trace build with `-soundrecord`, which
the EXP-0028 launcher now offers as an opt-in. They were four Cammy
courses with each cart, the matched `theme` long round with each cart,
and M. Bison on both images with each cart. Each Cammy fight was
identified offline among the image's 46 stream pairs as the pair named in
RAM. That covered every stage `01`–`08` and `0A`–`11` with each cart.
Stage `06`'s stream ran through a 140 s held round into its body and
looped at 65.5315 s against a 65.5360 s file. With no cart, the `theme`
round started the same 389 bank samples in the same order (402 before the
gate review corrected the key-on clock), including her
voices. Bison's cues were the same on both images, and Gen Music gave
`S3D` on Arcade and `S12` on Saturn.

A first verifier searched each excerpt on its own with a 0.40 floor.
Noise peaks won, and the quiet Arcade Gen stream scored 0.15. It was
replaced by scoring six excerpts at one onset, with a rank-and-margin
rule, before the acceptance runs. That change is recorded in the README.
The no-cart and 4 MiB recordings of the four default-image courses were
byte-identical. The `theme` and Bison pairs were not, because
`observe.py` checkpoint saves let the emulator run briefly unhalted.
`build/EXP-0031/default`, an untracked copy of the EXP-0031 image with
the same hash, was deleted by mistake while cleaning up. The builder
reproduces it. `pytest` passed 60 with 1 skipped. The new verifier tests
pass with NumPy and SciPy (3).

## 2026-12-06 — EXP-0032 gate review — key-on clock corrected

Two read-only reviews of `1250729` tried to disprove the CAM-004 result:
one from the builder's claims, file sizes and address arithmetic, one from
the replays, timing and recordings. Both supported the four finish
criteria with no cart and 4 MiB. The cart was applied in every run, and
identical recordings across carts are determinism.

The review found that the key-on window was 21.13 s early. The trace
prints the SCSP sample counter, which Mednafen zeroes on the SMPC clock
change early in boot (`SOUND_Reset(false)` in `smpc.cpp`), so it is not
on the recording's power-on clock. `verify_capture.py` now measures the
offset per run by correlating decoded bank samples with the recording
(21.1276 s in all four long rounds), and `compare_keyons.py` compares two
rounds. The no-cart default and `theme` rounds start the same 389 bank
samples in the same order (402 before), including Cammy's 12 voices. All
14 captures still pass. Only the four long-round reports changed; the
first ones are kept in `accept/v1/`.

The review also corrected the `theme` hash abbreviation, a `TASKS.md`
claim that every stage was looped (only `S07` was), and EXP-0031's
placement of `OPENING.Z` (it loads on the Arcade clear path too). The
verifier's onset rule cannot show that music started at the request,
because a mid-body position also passes. The onsets match the stock Bison
runs instead. The EXP-0031 review's items 4 and 5 (Cammy as P2,
routine-space writes) were gate conditions in that review, but EXP-0032
moved them out. Colin kept them outside CAM-004 on 2026-12-06; they stay
in the known unknowns.

## 2026-12-06 — EXP-0033 — Arcade Gen music level (BGM-003)

`BGM-003`. BS.1770 loudness of one loop body puts the arcade Gen
arrangement 10.41 LU below the Saturn one (-23.00 against -12.59 LKFS).
FFmpeg `ebur128` agrees. The tolerance is ±1 LU. The combined builder
gained `--gen-gain DB`, which scales the arcade PCM before encoding and
refuses a gain that would clip. The default 0 reproduces the EXP-0032
image (`183f12e6…4037`). The design-review failure case
(`--layout prototype`) and the matching gain (`--gen-gain 10.41`, 9
clipped samples) both exit 1 and write nothing. The +8.7 dB candidate
(Track 1 `ce5f40d0…8549`) changes only the two arcade extents, keeps
their sizes and LBAs, and has no sample at the limit. It is still
1.71 LU short offline.

Matched Mednafen captures (course `0x78`, Cammy against Gen, a 140 s
held round) put it 1.70 LU short with no cart and 1.58 LU with 4 MiB. The
stock control is 10.38 LU short. A least-squares fit first suggested
that the mixer played the arcade stream about 3.5 dB lower. It was a
correlation bias: a power ratio over music-only stretches between
key-ons gives the same mixer gain for both streams (-1.53 to -1.67 dB).
The EXP-0032 single-excerpt loop probe is ambiguous on the arcade body,
because repeated bars score higher under fight sound. It placed the
control worse than the candidate. A joint twelve-excerpt search gives
period 50.4924–50.4925 s and the same handoff for control and candidate.
Arcade-path runs entered the long round at frames 5252–5257, so their
sound effects could not be compared key-on for key-on. The Saturn-path
recordings were byte-identical across carts.

The gate fails on level alone, and the design needs revision. BGM-003
is blocked on Colin's choice: a short peak limiter at five places
(under 0.2 ms each, up to 1.65 dB), a ±2 LU tolerance with +8.7 dB, or
the stock level. `pytest` passed 70 tests. Ruff passed on the changed
files.
[EXP-0033](research/experiments/EXP-0033/README.md).

## 2026-12-06 — EXP-0033 — Gen level with a peak limiter (BGM-003 done)

Colin chose the peak limiter. `render()` gained a linked-stereo limiter
with a -0.1 dBFS ceiling. It holds the minimum needed gain over ±2 ms and
smooths with a Hann window, which cannot overshoot the need. The builder
default is now `--gen-gain 10.41` with `--gen-limiter`. The default
Track 1 is `7671b4fd…c8136`, and `--gen-gain 0` still reproduces the
EXP-0032 image. `--layout prototype` and `--gen-gain 10.41
--no-gen-limiter` exit 1 and write nothing.

The offline gate passes: body -0.00 LU, intro -0.25 LU, sample peaks
-0.10 dBFS, and the limiter acts on seven spans of 5–8 ms. Every departure
from control times gain lies within the limiter's reach and moves towards
zero, and sizes and LBAs are unchanged. FFmpeg agrees (-12.6 against
-12.6 LUFS). Matched captures give +0.08 LU with no cart and +0.09 LU
with 4 MiB (+0.09 LU with a 1.5 s guard). No recorded sample is at the
limit, and the period and handoff equal the control's. The capture loop
rule now checks period, handoff and repeat strength, and prints the
EXP-0032 excerpt rule for information. The unchanged stock arcade stream
failed that rule (13/20), so it cannot judge "unchanged". This was changed
after the control result. A no-cart Saturn run drifted four frames into
the long round, so the drift is not specific to the Arcade path. The
EXP-0027 to EXP-0032 reproduction sections now say to add `--gen-gain 0`.
`pytest` passed 73 tests. BGM-003 is done; HW-002 is ready.
[EXP-0033](research/experiments/EXP-0033/README.md#second-gate-gain-and-peak-limiter-passed).

## 2026-12-06 — EXP-0033 — BGM-003 gate review

Two read-only reviews of `23bd72c` found nothing that refutes the level,
clipping or ownership claims. Only sectors 201081–204476 (the two arcade
extents) differ from control, with valid EDC/ECC. The music claims do not
depend on the gain. An independent decoder and FFmpeg confirm -12.6
against -12.6 LUFS. The capture levels and recording hashes reproduce.
The limiter ceiling in the README was corrected to 32,391.9. Pause and
round-two transitions, sound effects after a soundtrack switch, the loop
seam in capture, and the limiter by ear were not tested. Colin moved them
to HW-002 rather than reopening BGM-003.
[EXP-0033](research/experiments/EXP-0033/README.md#gate-review-2026-12-06).

## 2026-12-06 — EXP-0034 — HW-002 sheet and route checks

The [HW-002 sheet](research/experiments/EXP-0034/sheet.md) covers Cammy
from a cold boot in Arcade, Versus and Training, her stage music over
three Arcade fights, the Gen Music levels with the BGM-003 carry-over,
and an H4–H6 regression. It asks for a recording. The default image
rebuilt to the EXP-0033 hashes and is on the Satiator card as
`SFA2G-HW-002`, checked after a remount. Every sheet route passed in
Mednafen with no cart and 4 MiB: the EXP-0029 selection gate, the
unchanged EXP-0028 H1–H6 routes (same reads and loads), the sheet's own
Arcade, Versus and Training steps, Gen through a pause and round two,
and the EXP-0032 course `0x20` with Arcade Gen Music (`RESULT PASS`,
stage `01` heard right after the Gen fight with 4 MiB). Two HW-001
instructions changed. The Versus list now ends GEN, CAMMY, so Gen is Up
twice from Ryu. Training's Start menu has QUIT without B. With idle
fighters the arcade Gen stream measured +0.00 LU after a resume and
+0.26 LU in round two against Saturn. Four script faults (a 30 s agent
wait, a dropped Quit, a stale roster check, a Bash 3.2 quote parse) were
fixed and rerun; none was in the image. HW-002 now waits on Colin's run.
[EXP-0034](research/experiments/EXP-0034/README.md).

## 2026-12-06 — EXP-0034 — HW-002 physical result

Colin reported that every case on the HW-002 sheet passed on hardware
with the default image: Cammy from a cold boot, her Arcade stage music,
her theme in Versus and Training, the Gen level through pause and round
two, and H4–H6. The report was one line. No scan, setup table or
recording came back, so the console, cartridge, backup state and C2
stages are not recorded, and the H4 pose count and H5 mirror samples
remain unconfirmed by capture. No difference was reported, so no task
was opened. HW-002 is done; QA-001 waits on Colin's release scope.
[EXP-0034](research/experiments/EXP-0034/README.md#physical-results-2026-12-06).

## 2026-12-06 — EXP-0035 — QA-001 release-candidate coverage

The combined builder with no options rebuilt the HW-002 image byte for
byte (Track 1 `7671b4fd…c8136`, same catalog), and `--layout prototype`
still exits 1 with the Rose/animation conflict and writes nothing. Cammy
as P2 against Ryu and a Cammy mirror reached live rounds with her theme
(cue `3C`), round two and Quit with no cart and 4 MiB. The two logs were
identical except for the cart line. The jab measured 6/6/6 poses with
4 MiB and 5/5/5 with 1 MiB and no cart. The pose masks equal the EXP-0019
control movies, which were restored from the 2026-12-03 archive. Rose
with no cart matched the restored EXP-0027 traces key-on for key-on
through the fight in both orders.

Two harness faults were recorded. The stock key replays reach Zangief and
Rose by wrapping Up from Ryu, so they stopped one row short at the CAMMY
row and selected Gen. One extra Up press per pad fixes this
(`schedule.py --extra-up`, opt-in). The paced Rose captures then missed
their host-time deadline because other sessions held the load average at
42–231, so the Rose checks were rerun once the load average stayed below 14.
With 4 MiB and no cart, in both orders and through the reselect to Rose
versus Ryu, every fight's key-ons equal EXP-0027. The 4 MiB P2 trace is
again one Lariat key-on short, as in EXP-0027. QA-001 is blocked only on
Colin's release-scope decision.
[EXP-0035](research/experiments/EXP-0035/README.md).

## 2026-12-06 — EXP-0035 — QA-001 release scope

Colin chose the release scope: the builder's default image, Track 1
`7671b4fd…c8136` (the HW-002 image), with the nine EXP-0035 known
exceptions published as exceptions. No exception blocks release. QA-001
is done, and REL-001 is ready to build the xdelta package to that hash.
The open questions that QA-001 owned now carry the release-exception
tag. [EXP-0035](research/experiments/EXP-0035/README.md#gate-result).

## 2026-12-07 — EXP-0036 — REL-001 release patch round trip

The combined builder with no options rebuilt the release image (Track 1
`7671b4fd…c8136`), and `--layout prototype` still exits 1 with the
Rose/animation conflict and writes nothing. `tools.disc.make_patch`,
adapted from Night Warriors Deluxe at `876cd71`, made the Track 1 patch
(8,316,849 bytes, `df25ab05…d35f`): two encodes were identical, the
decode equalled the build, and every one of its 29 VCDIFF windows carries
an Adler-32 checksum with no secondary compression. `make_zips` packed it
with a `README.txt` into a reproducible zip (8,044,289 bytes,
`8ef518eb…2548`). `check_zips` applied that zip to a fresh extraction of
the original ZIP (`0f8b03f4…5979`): Track 1, Track 2 and the CUE matched
the record and the build byte for byte, and the fresh copy was unchanged.

The patch's own failure case was defined here, since REL-001 had no design
review: xdelta3 3.2.2 exited 1 on the patched track, a source with one
byte changed, Track 2, and a patch with one byte inverted. In the
one-byte and damaged-patch cases it left an incomplete output of 14 and
28 whole windows, so the guide and the package `README.txt` require the
SHA-256 check. One harness fault: the first `faults` run deleted its own
one-byte source and was rerun with a separate output name.

The patched copy then passed the EXP-0029 selection gate from a cold boot
in Mednafen with no cart and 4 MiB (`all checks passed`, 33 checks
each), on the quiet profile. Its no-cart log equals the EXP-0034 log for
the directly built image; the 4 MiB log differs only in the first Arcade
opponent, which follows selection timing. `pytest` passed 89 tests (16 new, synthetic); ruff and
mypy passed on the new files. The release guide now gives the hashes,
the instructions, the coverage and the limits. REL-001 is done. Other
patchers are untested, nothing is published, and the physical sign-off
of the package is Colin's.
[EXP-0036](research/experiments/EXP-0036/README.md).

## 2026-12-07 — REL-002 — An optional SSP patch

Colin asked whether an SSP patch would work here, then asked for the task
("Add the task"). The release image edits five files at their stock
positions and sizes and adds six files to the root directory (EXP-0027),
the same shape Cyberbots shipped with `make_ssp --add-new` (Cyberbots
REL-004, EXP-0086). The open-source `saturn-patcher-egui` ignores `._NEW`
entries, so only the official patcher could apply it. Cyberbots withdrew
its `.ssp` because the official patcher 1.91 merged its 62 tracks into a
single BIN of about 99 minutes (Cyberbots EXP-0087). This disc has two
tracks, so a merged image would be about 490 MB, which fits a CD. Whether
Track 2 stays CD audio after that rebuild, and whether the result boots,
is unknown. The patch would be about the size of the xdelta, since
`S3D1.MUS` alone is 6.4 MB stored whole. REL-002 is `READY`; nothing has
been built.

## 2026-12-07 — EXP-0037 — REL-002 SSP built and checked on the Mac

Colin: "Start REL-002". Copied Cyberbots' `iso9660`, `sector` and
`make_ssp` (MIT, `bac6fde`). The copied `make_ssp` refused this disc by
design: the release Track 1 is 3,703 sectors longer than the source and its
PVD volume size changes, and Cyberbots required equal lengths. The adapted
tool compares the source as if extended with blank sectors and allows a
PVD change in bytes 80–87 only. The REL-002 row had counted five changed
files from the EXP-0027 audit; the tool found 15, because the EXP-0031
race fix changed ten stage overlays after that audit.

The `.ssp` (`1e498125…2764`, 7,003,510 bytes) builds identically twice and
`rebuild_check` reproduces the release Track 1. `/usr/bin/bspatch`
reproduced all 15 changed files and the 6 `._NEW` members have their
hashes. The copied EDC/ECC code matched every stored sector of both
tracks. A wrong `--expect` exits 2 and writes nothing. The new
`inspect_output.py` passes the release build and fails the stock image.
109 tests pass (20 new). No patcher has applied the `.ssp`; REL-002 is
`BLOCKED` on the official patcher run on Colin's Windows machine.
[EXP-0037](research/experiments/EXP-0037/README.md).


## 2026-12-07 — EMU-002

Windows stock Mednafen initialized the pinned disc through an isolated,
muted bounded launcher. The initial redirected log was empty because the GUI
build writes beside its executable; a private runtime copy retained its log.
A live process is not a gameplay assertion. See [EXP-0038](research/experiments/EXP-0038/README.md).

## 2026-12-07 — Windows patching tool availability

The existing xdelta3 3.2.2 Windows archive matched EXP-0037's hash but its
executable was not on PATH. Installed bsdiff-win 4.3 locally and added both
executable directories to the Windows user PATH. With both present, 28 focused
synthetic tests passed without skips, including the independent `bspatch`
check against the project's BSDIFF40 output. Sources, hashes, setup and
reproduction are in [the patching tools guide](docs/patching_tools.md). This
adds no SSP runtime evidence; REL-002 remains blocked on its game checks.


## 2026-12-07 — CAM-006 artwork review iterations

Generated and visually reviewed separate panels with the built-in image tool,
using the supplied Alpha 2 references and `alpha2-art-brief-v2.md`. Colin
rejected pointed chins and a surprised shock expression, preferred the original
chair panel, requested a simpler expression of pain, and corrected Bison
likeness and Cammy gauntlets. Latest review candidates and exact prompt history
are in ignored `build/cammy-art-20261207/review-v2/`: `cammy-1.png` is the
simplified pain panel, `cammy-2.png` preserves `ref-style-target.png` byte for
byte, and `cammy-3.png` uses the original Bison lab/body and Cammy costume
references to correct the face and solid red forearm guards. Earlier outputs
were preserved. All three saved PNGs are 1642x958, close to but not exactly
12:7. Soft tonal variation remains despite flat-fill prompts; no palette or
192x112 conversion is claimed. Final art approval and exact-size/palette
preparation remain outstanding. No binary changes or emulator runs.


## 2026-12-07 — Cammy arcade content chosen

Colin chose the content the "Cammy content" question had left open: a
Dhalsim mid-boss under the stock conditions, a pre-fight exchange with
M. Bison, a Shin Akuma fight with the generic exchange, and the
three-panel ending. He supplied the mid-boss, Bison and ending texts,
now in [docs/cammy_arcade_scripts.md](docs/cammy_arcade_scripts.md) with
the wording decisions. The ledger gains CAM-007 (decode the `BDMUS`
pre-fight demo, research only) and CAM-008 to CAM-010 behind it; Colin
put CAM-007 first, ahead of CAM-006. No binary changes or emulator runs.


## 2026-12-07 — EXP-0041 — CAM-007 boss demo decoded

Decoded the stock pre-fight demo statically (`0.BIN` with the Night
Warriors Deluxe SH-2 disassembler, validated against EXP-0026's hand
decode), then traced it in Mednafen on stock M. Bison checkpoints with no
cart. The pack holds no text: the dialogue is ASCII in the human's own
overlay, chosen by speaker tables and fixed record-list offsets. The
traced Shin Akuma and final demos and a forced mid-boss demo matched every
predicted record and speaker byte. RAM-only checks measured 32 characters
per line and three lines per record, and showed a fifth message reading
the Shin Akuma slot. A newline 4th line falls outside the box (rejected as
a way to fit longer messages). The first slot check had a typo, seven
bytes instead of six, and played six messages; it was rerun as intended.
VDP1 write watchpoints did not catch the opponent portrait's writer, so its
source stays open. With the wording kept, the supplied Bison and Dhalsim
exchanges need five records against four slots. That decision is Colin's
and blocks CAM-008. The INT-001 design-review failure case still exits 1.
No disc byte changed. [EXP-0041](research/experiments/EXP-0041/README.md).


## 2026-12-07 — CAM-008 slot decision

Colin allowed a code change so Cammy's pre-fight scenes can use more than
the four stock record slots, keeping the supplied Bison and Dhalsim
wording (five records each at 32 characters, EXP-0041). CAM-008 is
unblocked. Recorded in [the scripts](docs/cammy_arcade_scripts.md#decisions-2026-12-07)
and the ledger. No binary changes or emulator runs.


## 2026-12-07 — EXP-0042 — CAM-008 stand-in gate failed (Part 1)

Wrote the CAM-008 data builder (`constants.py`, `demo_data.py`, unit
tests), then replayed Cammy's final on the v0.1.0 default image
(`7671b4fd…`) from a fresh `clear-vs03` checkpoint, using only RAM data
pokes and with Rose's `BDMUS09.PAK` standing in for Cammy's. The control
replay skipped the demo and went live against Bison as expected. The
stand-in loaded `BDMUS09.PAK`, ran the demo setup and drew message 1 from
`DEMO_DATA` (speaker `01`, record `0x06070020`, the supplied three lines).
In the same frame it took a CPU address error (vector 9, `0x06036EC4`,
`PR=0x060112CC`). No demo frame was displayed.

Two watchpoint repeats and a static read found the cause. The portrait
object adds a per-ID halfword from `0x0604EDF4` (30 entries) to the layout
pointer and parses a second layout record there. For `1E` the table reads
`0x0603`, past its end, and `0x06070198 + 0x603` is odd. Nothing else wrote
into the blob. The plan's four lookups are not enough: a fifth one
(`0x0604EDF4`, literal `0x06032038`) and a copy of the second record
(Rose's layout + `0x70`) are needed. That is the decision before Task 2.
The smallest next check is the same stand-in with only that addition.
CAM-008 stays open and Task 2 did not start. No disc byte changed.
[EXP-0042](research/experiments/EXP-0042/README.md).

## 2026-12-07 — EXP-0042 — CAM-008 Part 1b: fifth lookup added, gate still fails

Following the controller's ruling, Part 1 was extended with only the fifth
lookup. The second portrait record at layout + `0x0604EDF4[ID]` was decoded
statically, consistent across all 30 stock IDs. It is a mode-0 record:
count, op `0x1D00`, an absolute pointer to an 18-byte placement stream,
then 88 cell words. That makes a 22 by 4 frame from five tiles, the
dialogue box. `demo_data.py` now carries it relocated (`CellBlock`,
`DemoData.second`, `DemoData.offset`), and the stand-in redirects
`0x06032038` to a halfword holding the offset.

The rerun from `clear-vs03` drew all five messages from `DEMO_DATA` with
the right speakers, records and text, with no exception. The final went
live against Bison and was won. The visuals failed:

- No Bison portrait. A sixth per-ID table, `0x0604ECC0[4*ID + k]` (literal
  `0x06031F2C`), picks the opponent's portrait record from the human's
  layout block. For `1E` it reads past the table to a garbage offset whose
  op draws nothing.
- No box frames. The box objects emit their 88 cells every frame past the
  clip, but none reach VDP1 VRAM. Pointing at Rose's own in-RAM record
  gave the same result. The drop point was not found.
- Rose's portrait appears on her first line (m02), as stock portraits do,
  and changes pose at m05 for an untraced reason.

CAM-008 stays open. The next checks are the `0x0604ECC0` redirect with
Rose's portrait records, and a watch on the box commands' path to VDP1.
[EXP-0042](research/experiments/EXP-0042/README.md#part-1b--the-fifth-lookup-2026-12-07).

## 2026-12-07 — EXP-0042 — CAM-008 Part 1c: all per-ID tables found, stand-in gate passes

Following the controller's ruling, the remaining lookups were found in one
scan. The scan combined a read watch on the human ID, opponent ID and
scene-type bytes (stand-in against control) with a static listing of
every slot and ID literal in the demo's state functions, its portrait
(`0x7F`) and box (`0x9A`) objects, handler 8 and the layout interpreter.
On the P1 final path (the only one run), the demo reads six tables
indexed by the human's ID: pack name,
transfer list, layout block, scene index, box offset (`0x0604EDF4`) and
portrait offsets (`0x0604ECC0`, four halfwords per ID, literal
`0x06031F2C`). Only the last was new. It reads no table indexed by the
opponent. Bison's portrait is the final-opponent record (k = 1) in the
human's own layout block.

`standin3` added only a `0x06031F2C` redirect to four halfwords that
select copies of Rose's `+0x1C` and `+0x44` records carried in
`DEMO_DATA`. The full gate passed: five draws with exact text and
speakers, Rose stable on her turns, Bison lower right on his, both box
frames (176 sprites, the stock shape), live against `0A`, and no
exception through the ending. The box frames came back with that redirect
alone. The VDP1 lists suggest why: the draw-nothing return of the bad
opponent record skips the record-end command, leaving 2 such commands
where stock and `standin3` have 5. How that dropped the boxes was not
traced. Part 1b's "pose change" at m05 is the animated stage seen through
the mesh box.
[EXP-0042](research/experiments/EXP-0042/README.md#part-1c--every-per-id-table-one-redirect-run-2026-12-07).

## 2026-12-08 — EXP-0042 — CAM-008 done: Cammy's Bison pre-final demo

The built image (`--cammy-demo final`, Track 1 `100866a5…`) passes the
emulator gate, no cart and 4 MiB, P1 only. Runs A and B play the five
supplied turns with her cropped portrait, Bison and both boxes, go live
against Bison and clear to the title. In C a loss and continue at the final
replays the demo for Cammy and for Rose alike. In D stock Bison's demo
draws equal EXP-0041's, with no `BDMUS1E` load. `--cammy-demo skip` still
reproduces `7671b4fd…`; pytest 319 passed; `PL1E0.Z` and `PL1E1.Z` are unchanged. Recorded in
D-058. Not covered: P2 as the human, 1 MiB and other cartridges, the rival
and Shin Akuma scenes, audio, and a physical Saturn (Colin's sign-off, not
done). Rose's retry logs show `shin-check` and `rival-check` where
Cammy's do not (inferred: the challenger guard; not traced).

Harness bug found: `cammy_checks.sh ... bison` aborts under `/bin/bash`
3.2 (an empty array under `set -u`); `checks_bison.sh` is the workaround.
Recorded in known_unknowns. EXP-0042 is DONE.
[EXP-0042](research/experiments/EXP-0042/README.md#part-3--acceptance-gate-2026-12-08).


## 2026-12-08 — EXP-0027 — `cammy_checks.sh` bison mode fixed for bash 3.2

`research/experiments/EXP-0027/cammy_checks.sh` line 27 now passes
`${unlock[@]+"${unlock[@]}"}` instead of `"${unlock[@]}"`, so an empty
`unlock` array no longer aborts under `set -u` on macOS `/bin/bash` 3.2.57.
Checked without the emulator: under `/bin/bash` 3.2.57 the old form prints
`unlock[@]: unbound variable`; the new form gives `select bison` with no
extra argument and `select cammy --unlock`; `bash -n` passes. The bison argv
now equals the one `research/experiments/EXP-0042/checks_bison.sh` ran for
gate D. The full `cammy_checks.sh … bison` emulator run was not repeated.
The known_unknowns row is removed.

## 2026-12-08 — EXP-0043 — CAM-009 done: Cammy's Dhalsim mid-boss

The built image (Track 1 `effdbe1f…907f`) passes the emulator gate, P1 only.
Runs A and B covered no cart and 4 MiB; C (loss and continue) and D (no poke)
ran with no cart only. With human `+0xE4` poked to 5, Cammy's rival check picks
Dhalsim (in run A the course opponent `0E` became `0F`; in B it was already
`0F`), loads `BDMUS1E.PAK`, plays the five supplied records with both portraits
and boxes, goes live and goes on to the unchanged CAM-008 final. After a rival
win Dhalsim's later course slot is dropped (8 fights, Dhalsim not fought
twice). Without the poke she gets no Dhalsim scene. After a loss and continue
neither Cammy's nor stock Bison's rival demo replays, and no rival appeared in
the fights traced afterwards (the continue sets `+0x1C` and `+0xD3`). In the
20,000-frame retry (`gate-c-long`) Cammy fought the course's `0F` slot
(`NEXTUS0F`, rival check chose nothing, no scene, no `BDMUS` load), won both
rounds, and then the Bison final demo played (five draws, speakers
`01 00 01 00 01`). Stock Bison's rival draws equal EXP-0041.
The release is unchanged (`7671b4fd…`). Recorded in D-059.

Not covered: P2, 1 MiB and other cartridges, Shin Akuma (CAM-010, still
blocked), what raises `+0xE4` in play, audio, and a physical Saturn (Colin's
sign-off, not done). The caves are nearly full, so CAM-010 needs space
elsewhere. EXP-0043 is DONE.
[EXP-0043](research/experiments/EXP-0043/README.md#conclusion-part-3).

## 2026-12-08 — EXP-0043 Part 4 — CAM-009 loss and continue with 4 MiB

A two-reviewer gate review of CAM-009 found that loss and continue (run C)
had run with no cart only, although TASKS.md asks for win, loss and continue
with no cart and 4 MiB; plan Task 4 Step 3 had narrowed C to no cart with no
recorded reason. Part 4 repeated C and its stock Bison control with the
4 MiB cartridge, the only changed variable. `midboss.sh` `rival` and `cont`
gained an optional cartridge (and `cont` an optional retry budget); the
defaults reproduce Part 3.

Cammy (`gate-c-4m`, from run B's live Dhalsim fight) lost, continued and
reselected `1E`. The rival check ran and chose nothing; she met Dhalsim's
course slot with no scene and no `BDMUS` load, cleared the course and reached
the Bison final, whose draws and five shots equal run B's (same SHA-256s).
The 4 MiB Bison control (new clear, rival from `clear-vs09`, continue from
`after-vs03`) gave rival and final draws equal to EXP-0041 and no rival
replay. Cammy matches the control: PASS. CAM-009 stays DONE, now with C under
both cartridges. D (no poke) is still no cart only.

The review also noted, without changing the result: run B's rival fight was
Dhalsim's own course slot, so only A shows the swap (README B row corrected);
the unpoked runs win on time, which EXP-0041 saw leave `+0xE4` at `00`, so D
shows only that `+0xE4` = `00` gives no scene; the merge test's `spans()`
list leaves out EXP-0030's `0x0600BC80` cave and `0x0601F8CC` hook; and no
P2, CPU-Cammy or audio run exists.
[EXP-0043 Part 4](research/experiments/EXP-0043/README.md#part-4-loss-and-continue-with-4-mib-2026-12-08).

The merge test's span list now includes EXP-0030's cave and branch hook,
read from `EXP-0030/build_music.py` (`tests/unit/test_int001_merge.py`). A
probe that moves `DEMO_CAVE2` to `0x0600BCA0` produced no overlap before the
change and reports `('cammy stage music', 'cammy demo lookups')` after it.
No image byte changed. The suite passes (382).

Ruling (Colin, 2026-12-08): Cammy as a CPU opponent is out of scope for
CAM-009 and its follow-ups. As far as he can tell the game has no CPU AI for
her, and no observed Arcade course includes `1E`, so a CPU-Cammy run would
first need AI work, a separate and much larger project. This is not
verified; a later investigation may reopen it, starting with whether any
course table or AI routine covers `1E`. The `1E`-in-P2 branch of
`challenger_guard` stays open for a human P2, including a challenger joining
an Arcade run as Cammy. See known_unknowns (`CAM-009` follow-up).

Tooling (2026-12-08): the `visual-explainer` skill (v0.20.0) is now in
`.claude/skills/visual-explainer/` for richer local HTML visualizations. The
folder is ignored by Git; its `PROVENANCE.md` has the source, revision,
license and hashes. AGENTS.md rule 9 and
[docs/visualizations.md](docs/visualizations.md) require local files only,
with no Claude artifacts. The renderer was not run: `node` does not start on
this Mac (Homebrew `libllhttp` mismatch). No game finding depends on it.

## 2026-12-08 — EX Cammy candidate — Colin: classic forms for every SFII character

Colin reports that the game has a classic (SFII) form of every SFII character in its roster, except Akuma, who was only in Super Turbo. This is a lead, not verified here. EXP-0022 and EXP-0023 saw only Ryu's two alternates and Bison's (`18`). The EX Cammy candidate in TASKS.md now starts by mapping the forms to IDs `12`–`1D` from the select screen, then tracing Bison `0A` against `18`.

## 2026-12-08 — CAM-011 — what raises the rival counter `+0xE4` (EXP-0044)

Static read of stock `0.BIN` (`01f65b36…`): one increment writer of a slot's
`+0xE4`, `0x06028C50` in `0x06028C10`, called from the round-result
function `0x0601FD48` only while `G+0x64` is non-zero. The KO block of the
battle code (`0x06085C4C` in RAM) arms `G+0x64` through `0x06028AE8` for a
super-combo KO. The other literal-`0xE4` store, `0x060230FC`, writes
`rand & 3` to `G+0xE4`, not a slot (watched).

Rejected finishes on the stock image (Bison vs Ken, EXP-0039 checkpoint,
Mednafen with write watchpoints on both counters): time over (both rounds
perfect), a standing HP KO (perfect first round, match won 2–0) and a
Psycho Shot projectile KO all leave `+0xE4` at `00`, so perfect rounds and
2–0 matches are not the trigger either. A Psycho Crusher super KO raises it
by 1 per round (`00` → `01` → `02`); the watchpoint logs `PC=06028C50`,
`R1=1`, `R4=0604F584`.

Colin's lead (five matches won without losing a round, at least five super
combo wins) was tested: the super count matches `+0xE4` ≥ 5. A lost round
sets the loser's `+0xD3` = `FF` (`0x0601FB2C`), which stays set and blocks
the rival check; it does not reset `+0xE4`. The check reads no match
number, so five counted super finishes (at least three matches) are what
the code needs.

Partly unexplained: some super KOs do not count. When the battle flag
`0x060A18B6` is non-zero at the KO, the alternate KO handler writes finish
type `0x0B` and `0x06028C10` returns before the increment. It happened on
Gen in two Cammy runs; what sets the flag in play was not established (it is
cleared per hit at `0x0608514C` and incremented at `0x060854C0`).

Harness notes: a write watchpoint did not log when the storing instruction
also had a logged PC breakpoint; the agent refuses to overwrite an existing
savestate or screenshot.

Task 4 (default image, no poke of the counter): EXP-0043's no-cart route
has Dhalsim 4th, and a new 4 MiB selection gave the same route. Cammy's
super-finished rounds raised `+0xE4` to 5 before his slot. The rival check
then chose him (`+0x8B` = `1D`), `BDMUS1E.PAK` loaded and the five
Dhalsim draws equal to EXP-0043 played, with no cart and 4 MiB. Rejected
4 MiB attempts (`cammy-4m`, `cammy-4m-b`): CPU life 1 let blocked supers
chip-KO (finish `0B`, uncounted), so `+0xE4` was 4 at the check and
Dhalsim was fought in his course slot with no scene. The passing 4 MiB run
used CPU life 20, so only clean supers could KO. Control (no cart): fight 3
won on time, `+0xE4` = 3, no scene. With `+0xE4` = 5 after Dhalsim was
beaten, no scene either. INT-001's design-review failure case still exits
1 and writes nothing. CAM-011 is done; physical sign-off is Colin's.

## 2026-12-08 — CAM-011 gate review of `9f59812` (EXP-0044)

Two read-only reviewers tried to disprove the CAM-011 record: one on
ownership (disassembly, scan, hashes, pokes), one on the user-visible
result (replays, Cammy runs, timing, audio). No emulator ran. The
acceptance claims held: the increment `0x06028C50` and its super-combo
gate, the matched stock control by value, and the Dhalsim scene with no
cart and 4 MiB.

Rejected statement: "one slot writer". `scan_e4.py` matches only a literal
`0x00E4`. Tracking `r0` through `add #imm` chains finds `0x0601E3F8`
(clears `+0xE4`, `+0xD3` and `+0xE9` on both human slots) and `0x0601D2F2`
(clears `+0xE4`), triggers not traced. Other corrections: the timer poke is
`G+0x49`; `timeover.log` never printed `G+0x64`; the rule omitted `+0xE9` = 0
and `G+0x1B` ≠ 3; `cammy-4m-c` re-poked CPU life and meter when Gen's ID
changed.

Inconclusive: the negative stock runs logged no watch hit at all, even for
`+0xE6`, which lies in the watched long and changed. So "no write" there is
not shown, only "ends at `00`". The fight after an unpoked scene, a rival
that replaces a course opponent, and the 4 MiB one-variable control remain
open ([gate review](research/experiments/EXP-0044/README.md#gate-review-2026-12-08)).

## 2026-12-08 — CAM-011 gate review follow-up: negative controls rerun (EXP-0044)

Hypothesis: the early stock negative runs logged no watch hit because the
watch was not live, not because nothing was written. One stock session
(no cart) reran `timeover` and `ko2` from the EXP-0039 checkpoint with the
final `e4_trace.py` and `nopc 06028C50`, and added `super` with the same
instrumentation as the positive control for the counter. The watch on the
aligned long logged `+0xE6` in both negative runs (`0607B818` on time-over
rounds, `0607B0DE` on the KO round) and the increment `06028C50` (`R1` 1,
2) in the super run. Neither negative run stored to `+0xE4`, and the
counter ended at `00` in both. Three match-end `mov.l` stores to
`+0xE0`–`+0xE3` (`0602121A`, `06021222`, `06021298`) fall inside the
watched range but do not reach `+0xE4`. The special-move KO was not
rerun. Why the early runs logged nothing is still unknown: their watch
range was not recorded.

## 2026-12-08 — CAM-011 follow-up: the fight after the unpoked scene (EXP-0044)

From each Task 4 `pre-rival.mc0` (no cart, 4 MiB), `e4_trace.py ... timeover
through liveshot` ran past the Dhalsim scene: the rival check (`E4=05`) set
`G+8B=1D`, and the next rounds went live with ids `(1E,0F)` and were won on
time. Dhalsim's bit was then set and the next opponent was `08`, with no
exception. A course-fight control from `control-pre` (`E4=03`, no scene)
shows the same stage, including the background figure in a sari, so that
figure is part of the stage, not a scene leftover.

While reviewing this, a static check found that no stock fighter's 16
course rows contain its rival, but Cammy's stock rows hold Dhalsim (her
rival since CAM-009) in 10 of 16, three of them before the rival can
trigger. Colin proposed removing him from her courses (2026-12-08). Not
done; it needs a plan and a gate.

## 2026-12-08 — CAM-013 — Dhalsim off Cammy's course rows (EXP-0045)

Colin asked for Dhalsim to be removed from Cammy's course rows, because no
stock fighter's course holds its own rival. A static read showed why this
is safe. The next opponent is the first unbeaten entry of the row
(`0x06023408`), so an inserted rival takes no course slot. The default
image now has `09` (Rose) in place of the ten `0F` bytes. The release image
is unchanged. In Mednafen, with no cart (row `00`) and 4 MiB (row `38`),
the unpoked runs behaved as follows:

- five super finishes inserted Dhalsim, and the course then resumed at the
  next entry;
- an all-time-over run never met him;
- a loss and continue on him resumed at the displaced entry.

The selection gate and stock Bison's Charlie rival pass. Gen's second
round showed ids `(1E,13)` (presumably his other style); this was noted
and not investigated. Emulator only.

## 2026-12-08 — CAM-012 — How stock alternate forms work (EXP-0046)

The survey for EX Cammy. On a cold-booted stock image, Start presses gave
forms on seven cells (`00`, `01`, `04`, `0A`, `0B`, `0F`, `10`) and none on
the rest, including Akuma. This matches Colin's lead for the stock roster.
P2 matched P1 on Bison's cell. A matched Training trace showed that
Bison's `18` loads its own `PL180.Z` code overlay on his sprites and set.
The same charge input gives a different move, and the super input gave no
super. A static scan found the 19-row form table, the `12`–`1D` range
check and the form-to-base map, and found no free ID up to `21`.

The first trace attempts entered the moves during the FIGHT! intro, so
nothing happened. They are kept as `t2-*-intro`. The first P2 legs walked
the wrong path and then crashed twice; these are kept under
`stock-p2/first/`. Not explained: the gate on `02 → 14` and `0D → 1D`.
Emulator and static only, no cart. Colin now chooses the EX Cammy design.

## 2026-12-08 — CAM-014 Task 1 — The press count (EXP-0047 Part 1)

The plan's lead held. On the default image's Training roster, P1's select
state is at `0x06051134`, and `state+0x64` counts Start presses: 1 to 5,
then 0, and a cursor move resets it. The Bison cell gave
`0A 18 1E 0A 18 1E 0A` over presses 0–6. On the stock image a fifth press
gave `14` on the Akuma cell and `1D` on cell `0D`, so EXP-0046's "gated"
reading was wrong: its survey stopped at four presses. EXP-0046, D-062 and
the CAM-012 unknowns row are corrected.

Rejected hypothesis: the count (or the grid number) reaches the fight.
Three matched legs selected `1E` from 2, 5 and 8 presses and ran to the
live round. The select screen cleared the count at main state `1.1.6.4`,
and no work RAM H byte held 2/5 or the grid offsets. So `CARRY` is none,
and the classic mark must be made at selection time.

Review correction (same day): the first record said `0x060494A7` rose
"+1 per Start press". The 2/5/8-press legs could not separate presses
from time (each press is 52 frames), so a control leg made 2 presses in
p5's time (`--rest 123`). `0x060494A7`/`A8` matched p2 (`10`), so they
follow presses, while `0x0604F37C`, `0x0606441D` and five other bytes
matched p5 (time). A write watch then showed `0x060494A7`/`A8` are the
read and write indices of a 32-entry sound-command ring at `0x06062984`:
each Start press queues one sound, and so do X presses, the Training menu
and fight voices (15 requests from the checkpoint to the live round). They
count sound requests modulo 32, not Start presses, so they do not carry
the count. The first record's frame-parity remark also used a wrong
figure: legs differ by 156 frames per 3 presses, not 153.

Process notes: a single `idle 1800` step exceeded the agent's 30 s step
timeout, so the checkpoint boot was redone in three `idle 600` steps. A
read-watch check was started while an earlier background command was
about to kill the same emulator; it hung and was rerun in a fresh launch.
Emulator and static only, no cart, no RAM poke.

## 2026-12-08 — CAM-014 Task 2 — the forms' no-meter switch (EXP-0047)

- **H1 (`+0x0D2 = 01` removes gauge, meter gain and supers): partly
  rejected.** It removes the gauge only (runs B and C against A). Meter
  gain and the `0A` super and custom combo continue.
- **"`18` gains no meter": rejected.** Stock `18`'s `+0xBE` rises
  `0x30` → `0x90` in Training, the same as `0A` (run D). Only the display
  is missing.
- **`+0x039 = 03`, `+0x03A = 80`, `+0x07D = 20` (the `18` values) on
  `0A`, poked at the live round: no effect on meter gain, the super or the
  custom combo, and the gauge bar kept updating (E, F, H).** The gauge
  frame is drawn once at round start (`0x060256D0`), before a live poke,
  so whether these bytes could hide it was not tested. They look like
  per-move state: P2 (Ken in both runs) also differs at `+0x077` and
  `+0x07D` between the EXP-0046 dumps.
- **`+0x077 = 02` on `0A`: rejected, crashes** (SH-2 exception
  `0x06036EB4` at the poke frame, run G).
- **Custom combo input X+Y+A and X+A+B: no activation** on `0A` with a
  full meter; Y+Z+C activated it (`task2-cc-explore`). L, R and L+R did
  nothing. So X+Y+A is not a custom combo input here.
- **`0x06079EEC` (`+0xD2` reader) is the custom-combo gate: rejected**:
  the custom combo works on `0A` with `+0xD2 = 01`.
- **Cammy inputs with 2-frame steps, or with the kick pressed together
  with the last direction right after a neutral frame: no special** (a
  standing kick). Holding the last direction 4 frames first works
  (`task2-move-explore`; first K/L runs).


## 2026-12-08 — CAM-014 Task 3 — Cammy's fight palette and green candidates (EXP-0047)

- Rejected: the agent's `physical` space reads VDP2 colour RAM. It returns
  zeros for 0x05F00000 and every other address tried.
- Rejected: `0x06043DA0`/`0x06043E00` (the ID ≥ `0x18` table) is Cammy's
  fight palette. Those blocks are not in live CRAM. The fight bank comes
  from `PL1E0.Z` `0x5B2C`/`0x5C8C`.
- Rejected: each of the six confirm buttons gives its own colour. Punches
  give variant 0 and kicks give variant 1.
- Rejected: `0x0608168E` loads the fight palette in Training. It was not
  called; it runs only from the overlay entry when `slot+0xC5` is set.
- Inconclusive: the round-start copy of the body banks into the shadow.
  It was not a CPU write to the shadow word and not a `0x06037E34` copy.


## 2026-12-08 — CAM-014 Task 4 — classic Cammy design (EXP-0047 Part 4)

- Rejected: a classic mark in the slot tail `+0x340..+0x3FF`. The
  game-init clear `0x0601BF72` (from `0x0601BB58`) zeroes `+0x120..+0x3FF`
  of both slots after the select and before every round init
  (`task4-arcade2`).
- Rejected as the chooser's slot source: the caller's registers. The
  Arcade handler has it in `r11`, the Training copy in `r13`; the stock
  literal `0x06069018` (`0x06053974`) serves both.
- Noted: P2's CRAM shadow body bank is `0x0605496C`
  (`0x06053C0C + 0xC00 + 0x160`, from `0x0607CFB4` and the run's `R5`);
  the hook writes only the buffer, so it needs no shadow address.
- Not tested, left to Task 5: Versus (H1d), the CAMMY list row after a
  classic pick on the same side, P2, 4 MiB, the gain and refill gates as
  code.
- Review fix: the chooser and mode-entry clear alone left the mark on a
  side after a classic game, so any later `1E` there picked without the
  chooser would be classic. The round init now keeps the mark only in a
  `1E` round (same 76-byte cave, re-laid out). Still open for Task 5:
  the Versus CAMMY row (with H1d), attract, a no-press continue confirm,
  and mode entry other than ARCADE.


## 2026-12-09 — CAM-014 Task 5 — classic Cammy poke proof (EXP-0047 Part 5)

- Rejected: H1d (`SELECT.Z` `0x06068FE4` `8B02` → `0009`) offers classic
  Cammy in Versus. Versus never loads `SELECT.Z`: on the Versus list
  `0x06066000` reads `4F22E063` (then `2FE6E308`), `OPENING.Z` is at
  `0x06068000`, and `0.BIN` (`0x0601520E`, `0x060155C6`) writes `+0xA2`.
  After a Versus match the game returns to the same list. The Versus flag
  `0x0604F3B3` is `01` there, and the chooser's Versus branch was not
  reached in any run (`task5-vexplore`). Colin then dropped H1d.
- Rejected: port 2 drives the Training dummy. `2left` for 30 frames left
  its X at 752 (`task5-acexplore`), so the Alpha Counter check moved to
  Versus.
- Rejected: Alpha Cammy's Alpha Counter is forward, down-forward, down (or
  down, down-forward, forward; or down, down-back, back) + kick. On stock
  P2 blocking P1's Z, only back, down-back, down + kick fired (meter
  `0090` → `0048`, P1 hit), and only at some gaps (1 and 9 frames after
  the press, not 5).
- Rejected (review fix): `0x060536B8` is the Training gauge setting.
  The refill (`0x060764F8`) reads base `0x060536B8` plus 9, that is
  `0x060536C1` (plus `0x0C` when base + 4 is set), and the Training menu's
  GAUGE row (cursor `0x060536BA` = 6) writes `0x060536C1` (`task5-gauge`).
  Writing `0x060536B8` did not change the setting the refill used: in the
  first runs every stock refill store was the `0x30` block's `0x06076550`
  (the `0x60`/`0x90` stores never ran), and the poked D-fight's H4 store
  `0x060765B0` capped at `0x30`. `0x060536B8` read `01` in the live
  round; writing `00` stopped the refill (reader not traced). The first
  report's "1 and 2 stop at `0x30`" was the LEVEL1 cap, not a finding
  about the refill.
- Noted for the Versus CAMMY-row design: the Versus list never writes
  `+0x11F`. With P2's mark set for one Versus match, P2's next CAMMY-row
  pick in the same session was classic again (mark `01`, `+0xD2` `02`,
  G2, no meter; `task5-vdbg` and `task5-main`, leg C+). The round init keeps the mark in a
  `1E` round, so a Versus hook must write the mark on every list confirm.
- Noted: on the continue roster with no press the fighter was `0A` (the
  press count restarts), with the old mark `01`; the round init cleared it
  in the `0A` round (leg E+).
- Driver: on the challenger roster P1's SPEED box is also open, so the
  roster waits for P1's confirm too (first challenger runs timed out).
- Driver (review fix): the slot life word `+0x5C` is signed. An Alpha
  Counter that KO'd P1 took it from `0005` to `FFFF`; an unsigned compare
  read that as no hit (`task5r0-main-ctl`, discarded; the test is now
  signed and needs P2's meter to drop too).

## 2026-12-09 — CAM-014 Task 4b — Versus: the CAMMY row (EXP-0047 Part 4b)

Colin's decision (2026-12-08): Bison's Versus cell gives no Cammy and H1d is
dropped; classic Cammy in Versus comes from one Start press on the CAMMY list
row (V1, V1b, V2, V3). Rejected hypotheses and driver faults:

- **The Versus CAMMY row goes through the `SELECT.Z` chooser** (the brief's
  lead and Part 4's H1d premise). Rejected: `SELECT.Z` is not resident in
  Versus, and `0x06068F9A` had no hit in the probe. Versus uses the `0.BIN`
  list and table `0x06047B44`. H1d therefore cannot change Versus mode.
  Its `0x0604F3B3` test matters only if the chooser runs while that byte
  is set (not seen; open).
- **A PC-relative `mov.w` in the `jmp` delay slot of V2** (first V2,
  run `task4b-proof-try1`). Rejected by an SH-2 rule, not a Mednafen
  fault: a PC-relative load in a delay slot computes its address from the
  branch target (or the delay-slot address), not from the slot's own
  position as the assembler assumed (SH-1/SH-2 programming manual,
  delayed-branch rules; to verify against the manual). `+0xA2` stayed
  `5E` with mark 0, and the stores went to wrong offsets (the run then
  corrupted RAM). V2 now loads `0x51` with `mov #imm`, and V3 doubles it.
- **The list setup resets the press count after a match** (the template
  copy at `0x06014CEC`). Rejected: rows and counts survive the return
  (P2 `1B`, count 1).
- Driver faults (not image faults): `fight()` first held punch and walk
  together and landed no hits (`try2`). The meter then read 0 for both
  sides, so the leg was rewritten as walk-in exchanges. Kick (A) confirms
  gave P1 variant 1 (lime), which looks like G2 (`try4`), so confirms
  became X. Runs `try3` and `control-try5` were killed by an outside
  SIGTERM (another session's emulator cleanup) and repeated.

## 2026-12-09 — CAM-014 Task 6 — closeout (EXP-0047)

- Closed CAM-014 as done (emulator only, RAM-poke proofs, no image byte
  changed). Part 4b was merged into the EXP-0047 README after Part 4.
- Corrected: Part 1 of the README called `0x060536B8` the Training meter
  setting. It is the refill's base pointer; the GAUGE setting is
  `0x060536C1` (Part 5).
- Left open (known_unknowns): the Alpha Counter's own refusal check (only
  the zero meter was shown), H4 for fighters other than Cammy and for P2, a
  4 MiB write-watch on the two `0.BIN` caves, whether attract ever stages a
  fight, and the Arcade starting-meter writers (seen storing 0).

## 2026-12-09 — CAM-015 — classic Cammy built (EXP-0048)

- Built classic Cammy into the default image (`--classic-cammy on`); static
  gate and the emulator gate passed (D-066).
- Rejected (plan expectation): leg R expected both sides to reach the stock
  cap in Training. Stock never refills the dummy (refill entry runs only for
  P1); built and control agree sample for sample, so the three P2 checks fail
  on both images. Not a hook fault.
- Harness: the first 4 MiB main control derailed when its Alpha Counter KO'd
  P1 (life `FFFF`) and the Quit missed. `built_legs.py` now fills P1's life
  before the counter phase in every run; all four main runs were repeated.
- zsh does not word-split unquoted `$x`; a first attract launch passed one
  argument and was discarded (no evidence kept).

## 2026-12-09 — CAM-016 Task 1 — how a Cammy frame is drawn (EXP-0049)

- Case B for her whole set: one colour word per player object
  (`0x06011D2C`) colours every part, and beret cells share 8–C with leotard
  pixels (239 of 471 beret cells). 325 frames walked from `PL1E0.Z`, cells
  decoded from `PL1E_CHA.BIN` (decoder `0x06013B4A`).
- Rejected: a frame draws consecutive cells from one start (true of idle by
  chance; the entry holds runs with per-run flips, and cells are shared).
  The first walker found 318 entries and matched 16 of 27 dumps; the run
  walker matches 27 of 27.
- Rejected: the beret is the topmost 8–C component that touches hair
  (fails on rolls and upside-down frames; median right, top quarter wrong).
  Replaced by the largest share of hair-adjacent pixels; still about 1 in 5
  frames wrong by eye, so the census is an estimate.
- Harness: `Session.save()` (run, save, pause) lets the emulator pass a frame
  before the pause; 18 of 27 dumps differ from their states. Both sets
  match walked frames. A watch on VDP1 tile writes saw none (the cells reach
  VDP1 by DMA from `0x06005000`).
- An edit to EXP-0040 `watch_writes.py` was reverted at once; EXP-0049 has
  its own `watch.py`.

## 2026-12-09 — CAM-016 Task 2 — red beret price list (EXP-0049)

- Branch B (Task 1 found case B): no RAM-poke proof is possible with a
  colour word; priced copy-to-D (55 KB with a full table, ~40 KB with a
  sparse remap), repaint-in-place (changes Alpha), second sprite (needs a
  free CRAM bank; none found). Mock-ups are renders, not captures.
- Inconclusive: R2. Both SSF2T lead pages give Cammy's palettes only as
  GIF images; no values were taken from memory. Needs Colin's OK to fetch
  the GIF, or the palette located in SRC-003.

## 2026-12-09 — CAM-016 follow-up — R2 from the SSF2T palette (EXP-0049)

- With Colin's OK, read zytor's `cammy/st01.gif` (16-colour table) and
  found the same palette in SRC-003 `ssf2t.zip` `sfxe.04a` (byte-swapped,
  offset `0x4482E`; same in `ssf2td`). The beret red is CPS `0F52`; R2 is
  that red on index 8, darkened by G2's steps for 9–C.
- Rejected: matching the GIF's colour order to the ROM (three beret colours
  in a row found nothing); the ROM block holds the same colours in another
  order.

## 2026-12-09 — CAM-016 follow-up — classic palette, exact suit (EXP-0049)

- Corrected: the first R2 (`0F52`) came from the Jab palette (blue-grey
  suit). The classic green-suit palette (in SSF2 `ssfe-03b` and SSF2T
  `sfxe.03c`/`sfxe.04a`) has beret `0F00` and suit greens `0440 0462 0684
  08A6 0AC8`. R2 is now `0F00`; the exact suit (SUIT) replaces G2 for CAM-017
  at Colin's request.
- Colin's option order for CAM-017: the extra beret sprite if a bank can be
  found, else classic-only copies; never repaint the stock cells.

## 2026-12-09 — CAM-017 step 1 — free colour banks (EXP-0050)

- Poked each of the 128 CRAM-shadow banks magenta for 6 frames in nine
  Training fight states: 49 banks changed no pixel in any state and kept
  the magenta, so the beret sprite has candidate banks. Only one stage and
  6 frames are covered; whole-match checks come next.
- Fixed in passing: mednafen will not overwrite an existing screenshot, so
  the probe deletes the old one first.

## 2026-12-09 — CAM-017 step 2 — whole arcade run (EXP-0050)

- Rejected: `7F0` as the beret bank. It is the round timer's flashing
  colour, which Training mode never shows. Step 1's still-frame probe
  missed event-driven colours, so a 49-bank "free" list was far too
  generous.
- `watch_banks.py` (one magenta shade per bank, writes logged, screenshot
  every 30 frames, rounds won on time) over a nine-opponent arcade run
  left five banks never seen or written: `1E0 4F0 510 5F0 6A0`.

## 2026-12-09 — CAM-017 step 3 — 6A0 in mirror, cart, attract, ending (EXP-0050)

- `6A0` (Colin's pick) is clean in fights, mirror matches and attract on
  both cart settings, but the post-Bison dialogue text uses it, with Cammy
  on screen. `1E0 4F0 510 5F0` were never on screen in any run.
- The watched banks' "writes" come from a whole-shadow copy at scene
  changes (`0601B528`), so beret colours must also go in its source.

## 2026-12-09 — CAM-017 Task 1 — draw-path facts, gate GO (EXP-0051)

- Rejected: a fixed blob home at `0x002F8000` (zero in 85 states). P2 CHAs
  load verbatim at `0x00290B10`; Gen's reaches `0x002FFED9`. CD loads are
  DMA, invisible to CPU write watches. The masks go at the end of
  `PL1E_CHA.BIN` instead.
- The decoder runs after the part loop, so overlays duplicate a decode-list
  entry and the mask is applied after decoding.
- CRAM bank `510` is rewritten by DMA at opponent loads (never visible):
  the beret words must be set each round.

## 2026-12-09 — CAM-017 Task 6 — acceptance (EXP-0051)

- Rejected: repointing every absolute long equal to a moved frame entry. The
  only such long was the frame base (`PL1E0.Z` `0x5E9C`); moving it reset the
  console after round init. Bisected by RAM restores (records, Z tail, CHA
  tail: no effect) and a relocate-only image (plays).
- Rejected: EXP-0049's largest-hair-share beret label for masks. In some idle
  and kick frames it picked collar or thigh stripes beside the braids, giving
  red stripes and a green beret. The topmost hair-touching component fixed
  all 57 affected frames.
- The CAM-015 legs' G2 check now expects the arcade SUIT (Task 3).

## 2026-12-09 — CAM-017 per-frame masks (EXP-0051)

- Rejected: `top_beret` alone for per-frame masks. On inverted KO fall frames
  it marked a suit patch. Head-direction and solid-hair rules got 22–43
  frames wrong. A 7-entry hand list (`HAIR_SHARE`) uses the largest hair
  share there instead.

## 2026-12-10 — CAM-017 cell lists (EXP-0051)

- Corrected: cell lists are drawn by the part loop's first variant
  (`0x06011A04`), not variant D. It matches variant C, so relocated cell
  lists are rewritten as run entries and need no new hook.
- Ruled: `D2CC` (face down, beret hidden) gets no overlay; `D2FC` uses the
  largest hair share. Both rules marked suit strips there.

## 2026-12-10 — CAM-017 hand-boxed berets (EXP-0051)

- Rejected: a rule for the last visible green berets. In six frames the
  beret merges with the suit, is under 8 px, or misses the hair; a hand
  list of boxes (`BERET_BOX`) covers them. `CC30`/`D32C` stay stock (unclear).

## 2026-12-10 — CAM-017 gate re-measure (EXP-0051)

- Rejected: "equal round timing" from the Task 6 mirror leg. It compared
  classic against an Alpha control, and its round ends are poke-driven. A
  fixed-input Versus fight (`perf_leg.py`) against the CAM-015 image gives
  equal timer steps and life in all 1,800 frames.
- Rejected: "Alpha pixel-identical" as a VRAM claim. Alpha draws the
  overlays in her own bank (D-068), so VDP1 VRAM differs; her screens match.
- Confirmed on the final image: the 14 built-image legs at EXP-0048 counts; Ryu–Bison VRAM
  identical; command peak 292 of 1,025.

## 2026-12-10 — CAM-006 goal run stopped at the prerequisites

A `/goal` asked to complete CAM-006 against its committed blueprint, run
its acceptance gate and exercise the failure case from its design review.
At `17373f0` none of these exist. `docs/superpowers/plans/` holds plans for
CAM-008 to CAM-017 only; no tracked file other than this log names a
CAM-006 blueprint or design review; the ledger row has no gate and is
`BLOCKED` on the design. Reproduce:

```sh
ls docs/superpowers/plans/ | grep -i cam-006      # no output
git grep -n "CAM-006" -- docs/superpowers         # no output
grep -n "^| CAM-006" TASKS.md                     # BLOCKED, no gate
```

The prerequisites read (EXP-0039, EXP-0040, `assets/cammy_ending`,
`docs/cammy_arcade_scripts.md#ending-cam-006`) leave the design open: the
placement-table grammar and type word, how a script routine picks a
picture, backdrop page and message and times fades, and where a 31st
routine, message list and pack entry fit (the three 30-entry tables have
no room for ID `1E`, D-028). Building against no approved design would
invent the gate, so nothing was built. No binary changed, no emulator ran,
no hashes are new. Evidence tier: static repository check only.

Smallest decision: approve a CAM-006 plan (`/plan CAM-006`) whose first
task is the ledger's next check, tracing Bison's routine `0x060699CC` from
the EXP-0039 ending state, and which names the gate and the failure case.

## 2026-12-10 — CAM-006 — where a 31st ending would be read (EXP-0052)

Continuing the goal run with the ledger's next check. A literal scan of
stock `0.BIN` and `ENDING.Z` (`EXP-0052/tables.py`, self-checking) finds
five 30-entry per-fighter tables, each loaded through one PC-relative
literal, read at six fixed sites; entry `1E` of each lands on adjacent data.
A stock Bison clear checkpoint replayed with log-mode PC breakpoints
(quiet profile, no cart) shows each site firing with ID `0A`, except the
second sound read `0602FC70`, which did not fire in 1,800 frames. Bison's
routine is a two-level step machine; its callees were not decoded.

Rejected: appending a 31st entry to the stock tables (each entry `1E` is
another table's data). No binary changed. Evidence tier: static read plus
Mednafen trace, no cart, emulator only. CAM-006 stays blocked; the
smallest decision is the table route in a CAM-006 plan (D-069).

## 2026-12-10 — CAM-006 Task 1 (draft plan) — room for the ending (EXP-0053)

While the table route waits on Colin, ran two decision-independent Task 1
checks. `ENDING.Z` has no fill run of 64 bytes or more. Sampling RAM after
it every 300 frames from the stock Bison clear checkpoint (quiet profile,
no cart) found `0x0608048C..0x060FEA87` unchanged through the ending and
credits; past the ranking only `0x0609E880..` stayed unchanged. So new
ending data can be appended to `ENDING.Z`. A read watch is still owed. No
stock file calls `0x0602FC66` (the second sound read) directly. No binary
changed; emulator, sampled, no cart. CAM-006 stays blocked on Colin's
route choice and plan approval.

## 2026-12-10 — CAM-006 — Cammy's ending passes the emulator gate (EXP-0054)

Colin chose route A. Built Cammy's ending into the default image
(`--cammy-ending`, `EXP-0054/ending.py`): tables copied with 31 entries to
the end of `ENDING.Z`, six literals repointed, a copy of Bison's scene
routine with her twelve messages, and her three panels drawn into the NBG0
plane of a grown `ENDING0A.PAK`. Three cold-boot runs failed first and are
kept: a missed sixth table (layer priorities, `0x0604EAD0`) read while
`ENDING.Z` is still loading; a blank scene-1 object over panel 1; palette
banks the ending animates; a wrong plane-wrap model (1,024 rows, not 512);
and stock Bison's ending hanging once the pack grew (his list now reads the
added chunks). The candidate (Track 1 `e946180b…ff00`) passed in Mednafen,
quiet profile: Cammy no cart, 4 MiB and with a continue show all three
panels and messages, then credits, ranking and title; stock Bison's ending
is unchanged (3,480 frames, as on EXP-0032); zero reads of the stock
tables' entry `1E`, with a positive control. Evidence tier: emulator only,
P1. CAM-006 done; other carts, P2, ID `18` and the physical run are open.

## 2026-12-10 — CAM-006 — failure case 2 completed with ID 18 (EXP-0054)

The goal check noted the plan's failure case 2 names a run of a stock
fighter sharing Bison's pack, and ID `18` had only been byte-checked. Added
`bison18` (one Start press on the Bison cell) to `arcade_run.py` and
`cammy_checks.sh` and ran ID `18` clears from cold boot, no cart, quiet
profile, on the candidate (`e946180b…`) and the reference image with the
ending off (`fce0813b…`). Both show the same three scenes and 17 messages,
then credits, ranking and title; endings of 3,495 and 3,480 frames, within
`observe.py`'s 15-frame sampling (Bison's own candidate runs gave both). A
first candidate run's Start press was not taken (selected `0A`); kept.
Emulator only.

## 2026-12-10 — CAM-018/019/020 — play reports reproduced (EXP-0055)

Colin logged CAM-018 to CAM-022 from play. Reproduced the three classic
Cammy screen reports in Mednafen on the EXP-0054 default image (no cart,
quiet profile), with regular Cammy as control: the select screen ignores
the third press; the next-opponent map figure and the HUD timer portrait
show her green suit with a green beret. Harness only (`select classic`,
per-press screenshots). Also corrected EXP-0051's stale `IN_PROGRESS`
header. Next: find what draws the select portrait, the map figure and the
HUD portrait, and how each picks its colours.

## 2026-12-10 — CAM-018 — why the select screen ignores the third press (EXP-0055)

The roster recopies a fighter's 48 select colours (`SELECT.Z` `0x06069D8C`,
from the per-ID record table `0x0604F02C` and VDP1 VRAM) only when the cell
byte changes; classic's `9E` maps back to `1E`, so the third press triggers
nothing. EXP-0046's `0x0604F1AC` and `0x060477FC` are not read on this
screen (a read watch saw no hits). A RAM blue-to-green swap of the 48
colours greens the large portrait (beret and eyes too); the small sprite is
unaffected. The cue's look is Colin's call.

## 2026-12-11 — CAM-018 — select-screen drawing (EXP-0056 Task 1)

Colin chose a red beret on both the portrait and the small sprite. Both are
16×16 parts rebuilt every frame by `0.BIN`'s object builder; each part's
bank is its object's colour word + `0x600` + 16 × a 5-bit palette field, so
the beret parts can be moved to a spare bank by data. Neither bank has a
spare index. Spare reachable banks with P1 alone: `0x7A 0x7C 0x7E 0x7F`.
The small sprite's beret cells sit next to suit pixels, so some cells may
need splitting. Plan written; next is Task 2 (where the part data lives).

## 2026-12-11 — CAM-018 — select part data and bank budget (EXP-0056 Task 2)

Portrait runs (`0x0607B30E`) and small-sprite frames (`0x0607D00E`) are
`SELECT.Z` data. Moving the portrait's run 0 to a spare bank isolates the
beret. The small sprite's object replaces every part's bank (`+12` = 1), so
its per-part fields are unused. Bank numbers do not wrap past `0x7F`.
The reachable spare banks `0x7A 0x7C 0x7E 0x7F` give one P1/P2 pair for
the portrait (`0x7C`/`0x7F`) and one for the sprite (`0x7E`/`0x7F`): P2's
two berets collide on `0x7F`. Asked Colin.


## 2026-12-11 — CAM-018 — code space and revised design (EXP-0056)

Colin chose red everywhere. There is no resident space for a builder hook,
but RAM past `SELECT.Z`'s end is unused on the select screen, so code can go
in a grown `SELECT.Z`. A per-side duplicate of Cammy's portrait record
removes the bank collision: beret banks `0x7C`/`0x7A` (portrait P1/P2) and
`0x7E`/`0x7F` (sprite). Risk to gate: the grown file sets the starting
values of `SELECT.Z`'s variables at `0x0608B2A8..B2C3`.


## 2026-12-11 — CAM-018 — small-sprite beret cells (EXP-0056)

The sprite's 8 frames are type-4 records (no per-part field); the object is
in replace mode (`0x0606908A`). In every frame the beret is exactly the 8–12
pixels of the top-row cells, so no cell needs splitting: type-6 copies of
her 8 records with the top-row runs on a beret field, plus add mode, give
the sprite its own beret bank.

## 2026-12-11 — CAM-018 — classic colour mock-up (EXP-0056)

Poked the classic look into a P1 select frame: portrait run 0 on bank
`0x7C` (R2 beret), sweater and collar on SUIT, sprite 8–12 on SUIT with the
beret cells' pixels painted R2. Both images show a red beret and green suit
with everything else stock. The sprite's parts are horizontally flipped and
reach the screen a frame later; beret cells are named by record cell number
(17 cells across the 8 frames).

## 2026-12-11 — CAM-018 — select cue built and gated (EXP-0056)

Built the cue into a grown `SELECT.Z`. Two first-build faults: with P2
joined the sprite beret was garbled, because the 2P marker uses bank
`0x7E` (the earlier spare-bank check was P1-only), so the sprite now draws
from base bank `0x30` with berets on `0x4E`/`0x4F`. And one flipped part
vanished in two frames, because type-6 records take flips from the field
word, not the cell word. A framebuffer trace found that fault. After both
fixes every non-classic select state matches stock pixel for pixel, classic
shows for P1, P2 and both, and the classic, plain, Bison and `18` clears
pass with no cart and 4 MiB, through a continue and re-entry. CAM-018 is
done in Mednafen; hardware sign-off is Colin's.

## 2026-12-11 — CAM-022 — Cammy's theme in the XvSF arcade ROM (EXP-0057)

Colin supplied the FBNeo `xmvsf`/`xmvsfu` sets. A Service Mode sweep of all
128 QSound commands found music on `01`–`2B`, but none matched Saturn
`S3C` by waveform, and chroma could not tell any cue from the Gen control,
so the Saturn theme is not an XvSF track. Rejected leads: the `A0`–`B3`
tables at `0x78956`/`0x7897C` (voices, not music) and the `000E` RAM write
at `0x1AC8` (a countdown that happened to equal the cue). Attract fights
showed the 1P cue is not the stage's. Versus runs that changed only P2's
point character settled it: the cue is `0x0B` + character ID, so Cammy is
`1C` (about 4.0 s intro + 67.65 s loop). CAM-022 is answered; building the
swap is a separate task.

Colin chose to reuse the Gen Music option for Cammy's swap (CAM-023).

## 2026-12-11 — CAM-023 — Cammy's arcade theme built (EXP-0058)

MAME renders of cue `1C` are deterministic, so the recording is pinned like
Gen's. Its period is exactly 1,057 blocks at 32 kHz; the cut takes a
127-block intro (the best seam of the whole-block choices) and +12.10 dB.
Two faults on the way: the root directory was full (moved past the new
files, only when it overflows), and `sweep.sh` was not executable. The
selector cave was full too, so the Cammy test fits by filling delay
slots. Mednafen with no cart and 4 MiB: Saturn plays `S3C`, Arcade plays
`S3E` in Versus and Training with the loop heard, Gen still `S3D`. A
residual check of sound effects (stream fitted out of the capture) was
rejected: the fit left mostly music. CAM-023 is done in Mednafen.

## 2026-12-11 — CAM-019 — red beret on the next-battle map (EXP-0059)

The map figure is not a portrait: it is Cammy's own `PL1E0.Z` frame
record, drawn at the human's chunk base `0x8800`, and it already carries
three EXP-0051 overlay cells. A one-word RAM poke of B2's base test turned
the beret red (38 pixels) and left plain Cammy alone. The B2 cave was full;
the rewrite fits by taking the side from bit 4 of the base and writing
COLR as two bytes. Fight comparisons in one emulator process drifted even
unpatched; fresh-process passes were equal, so only those count. A first
attempt stopped at the WINNER screen (`1.2.3.5`), where classic's portrait
is stock blue: logged as CAM-027. Cold-boot clears: red on all 7 maps with
no cart and 4 MiB; whole-screen diffs between runs were dropped because
the courses and background frames do not match.

## 2026-12-11 — CAM-020 — timer portrait traced (EXP-0060)

Not the map's case: the HUD face is its own 48×33 image in her fight bank,
emitted from constants in `0.BIN` and built from HUD tiles, so EXP-0051's
overlay never touches it. The beret is the 8–C pixels of rows 2–11; eyes
and collar use 8–C below. A VRAM write watch fired only on the `0x05C…`
mirror. Mock-ups: a row split keeps R2 shading; a repaint to the unused
reds is flat and orange. No `0.BIN` room for either; the build waits on
Colin's choice.

## 2026-12-11 — CAM-020 — timer-portrait beret built (EXP-0060 Task 2)

Option A. No free code space anywhere (every padding run in `0.BIN` and
`PLAYER.Z` is table data), so the HUD block became a table loop and the
freed bytes hold a hook. A palette bank would have needed CRAM and shadow
writes; a VDP1 look-up table of palette codes needed only 32 VRAM bytes
per side and leaves the palettes alone. Rejected on the way: a static
mask or table loaded from `STDEMO.PAK` (that pack does not cover the face
area) and a fake skipped command as the table (the emitter writes PMOD
and `0xFFFF` into it). Arcade runs: red in every HUD shot for classic,
none for plain Cammy and the control.

## 2026-12-11 — CAM-024 — silent Start press found and fixed (EXP-0061)

The plan said to check the request before investigating playback, and
that was enough. Over two cycles on the Bison cell, the Alpha → classic
press is the only one that queues no sound request, because stock requests
the sound only on a fighter-byte change and classic keeps `1E`. No
playback work was needed. EXP-0056's key-change step now also issues the
stock request on that press. A first attempt to judge audibility from one
recording (high-passed RMS before and after each press) was too noisy
against the select music: some pressed requests scored below 1. A
subtracted A/B of two aligned recordings isolated the added cue cleanly.

## 2026-12-11 — CAM-025 — stale-Cammy-colour hypothesis rejected in Mednafen (EXP-0062)

Hypothesis: after Classic Cammy, a later Bison display draws stale Cammy
colours. Four cycles of single Start presses on the Bison cell, P1 and P2,
dumping both CRAM shadows and the VDP1 command list after every press. Both
Bison forms draw from the same banks every time, and none of those banks
ever changes. Cammy's private banks do keep her colours, but Bison never
uses them. The EXP-0054 reference (no select cue) matches. Rejected for
Mednafen; the console symptom needs Colin's description before the next
hypothesis.

## CAM023-TEST hardware

2026-12-11 · Colin's physical Saturn report

- Classic Cammy appeared on character select. Start was silent on her,
  whereas Bison, Classic Bison and Alpha Cammy had audible cues. Further
  cycling left Bison's colours looking wrong.
- The red beret was missing from the timer portrait and next battle screen.
  Both agree with the Mednafen observations in EXP-0055.
- The Dhalsim mid-boss fight worked. Shin Akuma did not appear despite
  reported qualification, consistent with the current Cammy skip.
- Classic Cammy appeared unable to air block, as expected. This remains
  tentative pending a matched Alpha control.

The report identifies the build by label only. Console model, cartridge,
boot method and image hash were unspecified. No music result was reported.
[Hardware plan](docs/superpowers/plans/2026-12-11-cam023-hardware.md). Documentation only, with no new run or binary change.

## 2026-12-12 — QA-002 setup and release audit

[Audit](docs/setup_audit.md) at a804f2e. A clean install succeeded, but
the documented pytest, lint, format and type checks failed. Thirty focused
release and harness tests passed. Running the release wrapper's faults
stage without inputs in a disposable export returned 0. This invalidates
using the wrapper exit code alone as evidence. No source was overwritten.
EXP-0037 is parked while REL-002 remains blocked.

[EXP-0064](research/experiments/EXP-0064/README.md) confirmed a fresh
application of the existing ZIP and rejected byte-identical Windows
repackaging under the current defaults. Only two host metadata bytes
differed. No full source rebuild, new emulator or hardware run, or
publication. ENV-003 and QA-003 through QA-006 track follow-up work.

## 2026-12-12 — QA-003 source protection

Removed recursive scratch replacement from the ZIP verifier. It refuses
existing and overlapping paths, unexpected members and incorrect patch
sizes or hashes. Git Bash on Windows with xdelta3 3.2.2, synthetic data,
`./invenv.sh pytest -q tests/unit/test_release_zips.py` passed all 17 cases.
Focused Ruff and mypy passed. No disc changes.

## 2026-12-12 — ENV-003, QA-004 and QA-005

[Clean setup results](docs/setup_audit.md#verification-after-remediation).
Locked NumPy and SciPy, deferred research-only imports and typed synthetic
fixtures. First sibling run caught the map hook's indirect assembler
dependency. Corrected it and verified 601 passes with the pinned SH-2
tools, one private test skipped. Without them, 327 passed with 24 skips.
Ruff, formatting and strict mypy passed in the clean export.

[EXP-0064 follow-up](research/experiments/EXP-0064/README.md) verified
Windows re-encoding and repacking against the original bytes. Each stage
now fails on missing inputs. The synthetic stage script passed. The
portable inventory records all six builder inputs. The three private
evidence files and original ZIP were unavailable here. The full rebuild
and macOS pass remain open. No gameplay, firmware or publication changes.

- [EXP-0063](research/experiments/EXP-0063/README.md) — Direct ending dispatch
  during boot or at the roster left stale graphics. Dispatch through the
  post-win branch produced composed stock ending images for all 18 distinct
  endings (`00`–`11`). All 18 per-ending lossless variant archives and 86
  visually reviewed curated picture crops (`build/endings/ending-stills.zip`)
  are complete, including Rose's 2-pixel-shifted (`left=98`) tarot-card panels.

## 2026-12-17 — Cammy audit and CAM-027 WINNER beret (EXP-0065)

Colin's goal asked for an end-to-end audit of classic Cammy's beret and of her
Shin Akuma path. Audit by screen: fight sprites, timer HUD, Arcade select and
P1 map were already correct. The WINNER portrait was blue (CAM-027, now done).
The VS screen before Bison (CAM-032) and the Bison exchange portrait
(CAM-028) are blue, the name-entry figure after a clear has a lilac beret
(CAM-029) (these three seen on the EXP-0061 control image; round 63 found
the new image's first sampled name-entry frame blue-jacketed, then green, by eye), the continue and GAME OVER figure is blue until Start (CAM-030; seen on the
EXP-0056 image, inferred unchanged since, as round 51 marked) and
the ending uses Alpha art (CAM-031, a question). CAM-010 was listed as blocked on the
`0x06036EC4` exception (see the audit note below).

[EXP-0065](research/experiments/EXP-0065/README.md) built `--winner-beret on`
(the default with `--select-cue on`, as round 55 corrected). Mednafen Arcade clears with and without the 4 MiB cart
show a red beret and green sweater on all seven classic WINNER screens; plain
Cammy's new banks hold her stock colours (her look inferred unchanged, not
compared by shot). A first probe let the CPU win and a second stalled
(unbounded event list, timer rewritten each frame; scratch runs, logs not
kept); both were fixed in
`winner_probe.py`.

Reviews of CAM-027 found that a P2 winner makes the hook write banks `73`/`74`
(group 7, base 0) rather than `6E`/`6F`. A RAM proof (`p2_checks.sh`) made P2
the human in Arcade (mask `0x0604F39F` = 2, slot bytes `+0x00B`/`+0x150`
set to P1 0, P2 1; round 45 corrected "swapped"): on a P2 WINNER screen of the EXP-0061 control image `73`/`74` are free
(of plainly drawn users, no pixel turning the paint colour, at one sampled
frame, as rounds 55, 67 and 73 qualified), and the new hook
fills them as designed (those legs left P2's `+0xC5` set, took the VRAM
entry by static reading and exposed a hook defect; see 2026-12-18). The poked P2 leg draws no real P2 portrait, so the drawn
P2 portrait is still unchecked (round 50, withdrawing the earlier cause, that
the poke does not load her P2 resources: the unpoked Charlie
leg draws a noise portrait too, so the RAM proof draws no real P2 portrait
for any fighter). The classic mirror state has
human mask 3 and returns to select with no WINNER screen (a lead only: the
run loads an EXP-0051 state on the EXP-0061 disc, as round 28 found).

A fresh reproduction stopped at the P2 mark-1 leg: setting P2 to Cammy at the
deciding round end (`1.2.2.2`) reset the game at `1.2.3.3` when that round
ended on time, with the stock loader bytes written back into RAM too
(rejected: swap at `1.2.2.2`). A swap on entry to `1.2.3.1` came after the
pack choice (`EXP-0065-swap/s1.log`, `s2.log`, now archived in
`exp0065-snapshot.tar.zst`). The probe now pokes P2 at the match result (`onhit` at
`0x0602044C`) on the EXP-0061 KO state and writes the new `0.BIN` runs into
RAM (`--program`): a save state holds the program in RAM.

## 2026-12-18 — EXP-0065 VRAM-entry guard and audit notes

The P2 legs of 2026-12-17 still left P2's CPU flag `+0xC5` set, so the WINNER palette loader took
the VRAM entry (by static reading of its entry tests; that the victory loader also took its `CDMLUSxx.PAK` branch is
EXP-0026's static reading (round 45: EXP-0056's kept and EXP-0026's archived runs trace a CPU winner's victory loader loading a `CDMLUSxx.PAK` pack), not traced), and where the earlier "classic" P2
banks came from was not traced (that state's `0x002EB800` matched no `CDMWUS*.PAK` chunk, the only packs compared,
before WINNER). That exposed a hook defect: on the VRAM entry the classic
colours at `0x002EBEC0` are not traced as loaded.
The hook now keeps the entry base on the stack and takes the classic path only
on the RAM entry. Swapping `+0xC5` at the round start reset the game (stock
loader too; scratch legs, logs not kept); swapped at the match result it
reaches WINNER. Setting the
challenger flag at the round start also reset the game, and at the match
result it skipped the WINNER screen (hand-poked scratch runs, logs not
kept), so a `--cpu-winner` leg covers the VRAM
entry instead (inferred from its stock hook copies with mark 1, round 67). The full rerun (image Track 1 `7fdb4315…ba37b9b1`): classic P1
(drawn) and P2 (CRAM banks and VDP1 bank use, by RAM proof) get the beret reds from her own pack, plain Cammy and the CPU-winner
entry (inferred) keep stock colours, and VDP1 draws P2's beret and eye cells from
`73`/`74` (the poked P2 cells themselves are noise, as on the control image, whose
unpoked Charlie leg is noise too (round 50); round 47:
the `--cpu-winner` shot draws no portrait).
A second rerun added `winner_chunk.py`: in the P2 Cammy legs `0x002EB800`
matches no `CDMWUS*.PAK` chunk before WINNER and `CDMWUS1E.PAK`'s at WINNER,
so P1 Cammy's chunk was not left over. The Charlie control leg was not
chunk-checked (Charlie's ID is below `0x18`, so his WINNER colours come from
another source; what `0x002EB800` holds in that leg is unknown).
The probe now reads back the CPU flags, the winner (P2's life above P1's)
and P2's slot at the end of each leg, and `reproduce.sh`/`p2_checks.sh` stop
unless the bank, paint and chunk logs read as expected. The first run with
those checks stopped on one P1 paint: bank `6F` showed a 17x24 changed box at
(314, 128) once, then was free on 12 repaints of the same state (`7F` too),
so a reload rarely differs by itself; `bank_paint.py` now calls a bank
changed only if three paints all change the screen, and logs each try. The
next run stopped on the map: both banks changed the whole screen on every
try. With no paint, the first load of the saved map state differed from four
later loads, which matched each other, and the base shot had come from that
first load. `bank_paint.py` now takes its base after a warm-up load. The
run after that changed in the same 17x24 box on every try of every bank, so
that box differs between loads whichever load gives the base. `bank_paint.py`
now counts only pixels that differ from the base and are the paint red, and
the three tries were dropped; `6E`/`6F` read free on WINNER and map and `6C`
changed, twice. The next run then read map bank `6F` as changed (an 18x7
red box). No VDP1 command used `6E`/`6F`/`73`/`74` in 300 map frames, and the
same red box appeared in an unpainted reload 3 frames after the load and in
no frame from 6 to 120: a native red map element flickers just after a load.
(These paint-debugging runs, here and above, were scratch runs whose
commands and logs were not kept; the 300-frame VDP1 result is not evidence
for the open question of what draws from these banks after WINNER.)
`bank_paint.py` now takes its shots 20 frames after the load (21 with the
load's own frame, as round 43 found); three repeats
gave `6E`/`6F` free on both screens and `6C` changed. Review then found the
map base already held 30 pure-red pixels (her beret, Bison's icon) and no
positive control (these two results also come from unkept scratch runs): `bank_paint.py` now paints pure magenta `0xFC1F`, absent
from every base screen, and the scripts require `6C`, `72` and map bank
`70` (her figure, D-075) to change and check the WINNER pixel scores.
The first run with those changes stopped in the classic clear: the select
driver (`EXP-0025/arcade_run.py`) picked `00` instead of `1E` and round one
never started; that run was set aside and the reproduction run again (by
its start time, inferred to be `EXP-0065.r18-failed`, archived as
`exp0065-r18.tar.zst`; the archive's contents were not rechecked). The
rerun passed every gate; its README numbers (title frames 42,546, 42,179
and 42,295; classic green 3,541–3,586, plain blue 3,641–3,784) and hashes
were refreshed from it.
Review round 14 (hook: no findings) found that the P1 probes did not check
the match (now: a result that P1 Cammy won), that the built tracks, the mask
log and the versus trace were not gated (now they are), that the README
lacked `0.BIN`'s original and replacement bytes (added; the pack and quote
files are recorded by hash so their text stays out of Git), cited archived
swap logs as local, and that TASKS overstated plain Cammy (her colours are
inferred unchanged, not compared by shot). The evidence was rerun and
passed every gate (title frames 41,871, 42,426 and 42,699; banks legs from
`clear-vs01`, against Ken); the README was refreshed from it.
Review round 15 (hook: no findings) found more gate holes, all closed: the
Arcade clears must reach the title with exactly seven WINNER screens each;
`bank_paint.py` reports `repainted` (failing the gate) if the game rewrote
the painted bank before the shot; the input states `clear-vs03` and
`M-M-live` are pinned by hash; every banks log is pinned by hash (exact
colours) and each probe's VDP1 portrait banks and sprite counts are
checked (round 46: each WINNER probe's; the versus probe is gated only
negatively); `equivalence.py` now requires Cammy's exact source and extra
copies (round 53: the extra copies' source and bank, not group r5) (mark 1 on the VRAM entry as mark 0). It also found D-080 and the
2026-12-17 entry still calling plain Cammy unchanged (now inferred, as in
TASKS) and an overstated README gate list (rewritten). The superseded runs
`local/evidence/EXP-0065.r19` (15:09) and `.r20` (16:38), both with the
same two Track 1 hashes, stay local until archived. The evidence was rerun (r21) and passed every gate
(no bank `repainted`); the
README was refreshed from it.
Review round 16: hook and scripts reviewers found nothing; the records
reviewer found two README wording errors (the plain blue threshold is a
minimum; the `--cpu-winner` leg arms no swap and checks only P2's flag),
fixed without a rerun.
Review round 17: no findings from any of the three reviewers.
Review round 18: hook and scripts reviewers found nothing; the records
reviewer found the paint results worded as "no pixel changed" (the check
counts only pixels turned to the paint colour) and the Reproduction text
implying `reproduce.sh` runs the unit tests (it does not; their command is
now listed). Both reworded.
Review round 19: hook and scripts reviewers found nothing; the records
reviewer found two claims with no tracked command: the static entry scan
(now `entry_scan.py`, with a unit test and `entry-scan.log`: only the
loader's own three branches enter the blocks; round 25 limited this to the
decoded branch kinds on stock `0.BIN`) and the read-breakpoint
trace at `0x0602044E` (now marked as not kept and not repeated).
Review round 20 (hook: no findings) found that the bank-copy sources were
not gated (now every probe's distinct loader copies, source, bank and
caller, must equal the recorded set; round 46: each WINNER probe's; round
56: source, group, bank and caller; round 45 found the caller range also
takes one copy from outside the loader) and two more unbacked statements: the
challenger-flag results (now marked as unkept scratch runs) and the Charlie
leg's chunk region (now marked unchecked). The evidence was rerun with
the copy gates (r22, after round 15's rerun was moved aside as `.r21`, 18:05, with the same two Track 1 hashes) and passed every gate,
same two Track 1 hashes; title frames 42,311, 42,189 and 42,254; the README
hashes and numbers were refreshed and `entry-scan.log` regenerated into it.
Review round 21 (hook: no findings). The records reviewer found the third
VRAM-entry condition unrecorded (a non-zero byte at `0x0604630D`, meaning
unknown, read statically from the stock loader; now in the README, D-080
and known_unknowns as unchecked) and the four-sector claim without a
command (now `sectors.py` with a unit test and `sectors.log`: user-data
bytes 150, 549, 13 and 13 as stated). The scripts reviewer found the
`--cpu-winner` leg's VDP1 gate passing on an empty bank list; it now
requires the recorded line exactly, and the README says that screen draws
nothing from banks `69`–`7F` at the probe frame, so the leg shows CRAM
banks only. The line is the same in r20, r21 and r22, so no rerun.
Review round 22 (hook: no findings, but a note): the records reviewer found
the README's Reproduction not naming the sector diff or the two standalone
logs as outside the run, and the EXP-0061 builder inputs unlisted (now
listed with hashes). The hook reviewer's note, that the VRAM-entry screen's
`6E`/`6F` (P1) or `73`/`74` (P2) were never shown free, is now in the
README as unchecked. The scripts reviewer found the P2 chunk gate blind to
a leftover control-image chunk (the input state was saved on the control
image, whose `CDMWUS1E.PAK` tail differs): `winner_chunk.py` now takes
several file folders and `p2_checks.sh` passes both images. Rerun on r22's
own `prewin`/`winner` states: `prewin none` and
`winner image-files/CDMWUS1E.PAK` for both marks, so the claim holds.
Review round 23 (hook: no findings). Records: TASKS' CAM-027 row called
the VRAM entry "checked" (only for a CPU winner; it now lists
`0x0604630D` and the VRAM-entry bank question as not covered); the chunk
rewrite and two script hashes postdated the run; the contact-sheet and
control-cue inputs were unnamed (now listed); `s2.log` lacked its archived
folder. Scripts: `entry_scan.py` passed on an empty file (it now requires
the three loader entries, with a unit test). `reproduce.sh` now pins the
stock `0.BIN` and runs and pins the entry scan and the sector diff, so all
evidence comes from one run; r22 moved to `local/evidence/EXP-0065.r22`
and the reproduction was rerun (r23): it passed every gate; title frames
42,156, 42,032 and 41,997. A lint fix to `entry_scan.py` (line length;
same behaviour) then changed its hash, so r23 moved to
`local/evidence/EXP-0065.r23` and the reproduction was rerun (r24): it
passed every gate; title frames 42,540, 42,296 and 42,192; banks legs from
`clear-vs01` (classic, against Ken) and `clear-vs03` (plain, against Charlie); README hashes and numbers refreshed. (In r23 one
plain WINNER screen scored 333 green: the last stage's background behind a
blue sweater, seen by eye; r24 has no such case.)
Review round 24: the records reviewer found the README still giving
`entry_scan.py`'s pre-lint-fix hash (now `d85a68f5…5e78aeb0`, the file r24
ran; `entry-scan.log` is pinned and unchanged). A full check of every README
hash against its file then found no other mismatch.
Review round 25: hook and scripts reviewers clean; the records reviewer
found TASKS line 51 still calling CAM-010 blocked (reworded to the backlog
status), and the claim that the VRAM entry loads `CDMLUSxx.PAK` stated as
measured although this run traced no pack on that leg (README, D-080 and
CAM-027 now mark it as EXP-0026's static reading (round 45: EXP-0056's kept and EXP-0026's archived runs trace a CPU winner's victory loader loading a `CDMLUSxx.PAK` pack), not traced; a new
known-unknowns question asks which pack that path loads). The scripts
reviewer noted that `entry_scan.py` decodes only `bra`/`bsr`/`bt`/`bf` and
aligned words, not `braf`/`bsrf`, `mova` tables or computed `jmp`/`jsr`,
and reads only the stock `0.BIN`; the README now names those entries as
unchecked (scripts left as run, to keep their hashes).
Review round 26: hook and scripts reviewers clean; the records reviewer
found round 15's entry calling its own rerun `.r21` superseded (moved to
the round-20 entry) and the image Track 1 hash written in full in the
README (now first8…last8).
Review round 27: hook and scripts reviewers clean; the records reviewer
found D-080 saying both loader blocks ran in Mednafen, though only the
RAM-mode block is traced (the VRAM-mode entry is inferred from the
`--cpu-winner` leg's copies on the new image); D-080 now says so.
Review round 28: hook reviewer clean; the records reviewer found the README
not naming the SH-2 model extension (`tests/unit/sh2_cpu.py`: signed
`cmp/ge`, `extu.w`, `mov.l rm,@-rn`, `mov.l @rm+,rn`) that the 768-case
equivalence runs on; the README now names it with its hash. The scripts
reviewer found the versus leg not image-matched (an EXP-0051 state on the
EXP-0061 disc) with only a negative gate; README and D-080 now call its
"no WINNER screen" result a lead.
Review round 29: the hook reviewer reported no findings but noted the
README listing only the two `bf` entries into block A, not the
fall-through from `0x0602A9F2` (now listed), so the round does not count
as clean. The records reviewer found D-080's Not covered list missing
whether the extra banks are free on VRAM-entry screens (README, TASKS
and known_unknowns carry it); D-080 now lists it.
Review round 30: hook reviewer clean. The scripts reviewer found that the
free-bank gates sample one frame each (about 51 frames into the 180-frame
P1 WINNER screen, about 41 into the map; lower bounds, as round 42 noted), while the records claimed whole
screens, though the hook's banks may hold new colours from `1.2.3.3`
onward (not traced; see rounds 32 and 33, and round 34, which found the
hook's copies 1–3 frames before `1.2.3.3` is first sampled); README, D-080 and TASKS now say one sampled frame, the rest
unchecked. It also found `changes.log` (the byte record's source) unpinned
and the "only these four files differ" claim resting on `sectors.log` plus
a hand mapping; `reproduce.sh` now pins `changes.log` (`f5ee6929…d71b27df`,
added after the run and checked by hand against that run's log, so the
script is now `63b26b9a…31e579ee`), and the README says how the four-file
claim is supported. The records reviewer found three: the Conclusion
saying every other fighter keeps its colours "in Mednafen" (only the
static check covers them; reworded), the two-player WINNER lead missing
from the Not covered lists of TASKS and D-080 and from known_unknowns
(added, with a next step), and the P2 legs' `+0x00B` = 1 stated as read
though it is inferred from the swap (reworded).
Review round 31: hook and scripts reviewers clean. The records reviewer found the map
sample stated as about 21 frames into `1.2.4.8` (it is about 41: the paint
state is saved 20 frames in, then loaded (1 frame) and settled 20 more, 21
in all, see round 43; a lower bound, see round 42), the
sampled-frame bank question missing from known_unknowns (added, with a
next step, and row 35's `73`/`74` "free" qualified), and TASKS saying only
`73`/`74` are written on a P2 win though other stock copies (`0x68`,
`0x6A`, `0x75`) happen in the same load (now: the hook writes only those).
Review round 32: hook and scripts reviewers clean. The records reviewer found the span
in which the hook's banks keep the new colours stated as ending at
`1.2.4.8`, though nothing traced where they are rewritten and the run
passes `1.2.3.4`–`1.2.3.8`, `1.2.4.1`–`1.2.4.11` and the next `1.2.1.x` (now: until
rewritten, not traced, with those states named); "every other fighter"
claimed beyond the equivalence's IDs `0x00`–`0x1F` (`0x20`/`0x21`, listed
in D-062, not run; now said); the 2026-12-17 entry still stating `73`/`74`
free and the mirror result without the later qualifiers (added); and the
README conclusion stating the mirror result as fact and omitting the
two-player WINNER from its not-checked list (fixed). A sweep of the earlier
entries then qualified the 2026-12-18 entry's "both WINNER loaders took
the `CDMLUSxx.PAK` branch" (static reading (round 45: EXP-0056's kept and EXP-0026's archived runs trace a CPU winner's victory loader loading a `CDMLUSxx.PAK` pack)) and its P2 beret claim (banks,
by RAM proof).
Review round 33: hook and scripts reviewers clean. The records reviewer found six: the
probe logs already show stock round-start copies at `1.2.2.0` into `0x6F`
(from `0x0604D800`, PR `0x0602B7BA`) and `0x74` (from `0x0604D820`, PRs
`0x0602B198`/`0x0602B3A8`), so those banks hold fight-time colours the hook
overwrites until, inferred, the next round start (now recorded in README,
D-080, TASKS and known_unknowns; no writer of `6E`/`73` is logged); the
round-32 entry naming `1.2.3.6` alone (now `1.2.3.4`–`1.2.3.8`; the
reviewer's reason, that the run never shows `1.2.3.6`, was wrong: the
4 MiB clear log shows it at frame 9866, as round 34 found); the round-30 entry stating the bank span as fact
(now "may hold"); known_unknowns missing IDs `0x20`/`0x21` and plain
Cammy's inferred look (added, with next steps); the continue-screen
question only in the README (added to TASKS, D-080 and known_unknowns); and
CAM-010 and its audit note blaming "per-ID demo tables" where EXP-0042
traces one table, `0x0604EDF4` (corrected).
Audit note for CAM-010: EXP-0042 explains its own exception, which has
EXP-0026's vector and return address (the per-ID halfword table `0x0604EDF4`
read past its end for `1E`; the other lookups worked), and D-058 now covers
the per-ID tables, so CAM-010 is no longer blocked: EXP-0042 gives a lead on
the still-unexplained EXP-0026 exception (whether it is that over-read is
unchecked).
Separately, `release.sh` passed its build stage on an unexpected prototype
result under macOS bash 3.2 (`set -e` skips a failing standalone `[[ ]]`);
fixed in `0eb8696`.

## 2026-12-18 — Checkout cleanup

Colin asked for a liberal cleanup. Archived the evidence and images of
finished experiments from `0eb8696` to
`Alpha2GoldUltimate-Saturn-2026-12-18-cleanup` on the homelab and removed
the local copies. The Mac went from 39 GiB to 81 GiB free, and `local/`
plus `build/` went from 48 GiB to 4.5 GiB. `local_agent_guidance.md` has
the archive path and the restore command.

| Bundle | Entries | File bytes | Tar SHA-256 |
| --- | ---: | ---: | --- |
| `experiment-builds.tar.zst` | 7,792 | 27,414,216,980 | `abaadb8d…3605` |
| `research-evidence.tar.zst` | 118,944 | 19,153,769,498 | `ba752da9…5c4a` |
| `emulator-builds.tar.zst` | 1,079 | 141,880,391 | `fc510527…5d84` |

`experiment-builds` holds every `build/EXP-*` from EXP-0030 through
EXP-0060 (including the CAM-023 hardware image, `build/EXP-0058/image`),
`build/alpha2-ex-rc5`, `build/cammy-art-20261207` and
`build/cammy-showcase.png`. `research-evidence` holds `local/evidence/`
for EXP-0001, 0016, 0019, 0021, 0027, 0030 through 0060, 0062, and the
superseded EXP-0065 runs `.failed`, `.pre-guard`, `.prev`, `.r10` and
`.r11-failed`. `emulator-builds` holds the `aud-002-build` SCSP key-on
trace Mednafen used by EXP-0021, 0027 and 0032 through 0035.

The method repeats the 2026-12-05 cleanup with the same
`verify_archive.py` (SHA-256 `448499cd…25d8`). Bundles were packed with
bsdtar 3.5.3 (`--no-xattrs --no-mac-metadata`) and Zstandard 1.6.0
(`-T0 -6 --long`) and streamed to the server. As `filebrowser` on the
homelab, `sha256sum -c` passed and the verifier matched every path, size,
SHA-256 and symlink target against the checkout manifests. Before
deletion, a source recheck found no changes except the three directories
whose `.DS_Store` files were removed (their entries were dropped from the
manifests). A full restore of `emulator-builds` matched with `diff -r`.
The empty `keys.fifo` pipes were removed first. Caches
(`.mypy_cache`, `.ruff_cache`, `.pytest_cache`, `__pycache__`) were
deleted. `./invenv.sh pytest -q -p no:cacheprovider` passed 643 tests.

The checkout keeps what current tooling reads: `build/release`,
`build/EXP-0061`, `build/EXP-0065`, `build/EXP-0027/wav_replay.dylib`,
`build/EXP-0028/HW-001-sheet.pdf`, and `local/evidence/` for EXP-0003,
0005, 0017 (`mednafen-cart`), 0025, 0061, EXP-0065 and its later runs,
`EXP-0051/mirror-none-pf` and `EXP-0056/checks` (both also archived).

Later the same day, the superseded runs `EXP-0065.r12` and `.r13-failed`
through `.r16-failed` (3,210 entries, 334,470,115 file bytes, tar SHA-256
`4bebcad5…fb15`) went to `exp0065-runs.tar.zst` in the same archive, which
was verified the same way before the local copies were removed. Another
session's `reproduce.sh` was writing `local/evidence/EXP-0065` at the time,
so that folder stayed. A leftover `build/release-stages.*` folder from
`tests/release_stages.sh` was deleted.
`build/EXP-0061/control` (4 entries, 491,333,050 file bytes, tar SHA-256
`240a4410…35ee`) went to `exp0061-control.tar.zst` the same way;
`build/EXP-0061/image` stays because EXP-0065 pins it.
After the other session's `reproduce.sh` finished successfully at 13:02 CST,
a copy of its result went to `exp0065-snapshot.tar.zst` (3,060 entries,
1,278,601,781 file bytes, tar SHA-256 `f7c356f7…950e`; verified on the
server): `local/evidence/EXP-0065`, `EXP-0065.reproduce.log`,
`EXP-0065-swap`, and `build/EXP-0065/image` and `control`. The local
files stay because that session started a new `winner` leg in
`local/evidence/EXP-0065` at 13:07, and `p2_checks.sh` reads the
`build/EXP-0065/*-files` trees.
At 13:09 that session started a fresh `reproduce.sh`, which renamed the
13:02 result to `EXP-0065.r17` (now with a 13:07 `winner` leg). It went to
`exp0065-r17.tar.zst` (3,049 entries, 295,554,343 file bytes, tar SHA-256
`dcbd3b99…e4f4`; verified on the server) and was removed locally, as was
`EXP-0065-swap` (in `exp0065-snapshot`). `build/EXP-0065`,
`local/evidence/EXP-0065` and `EXP-0065.reproduce.log` stay: the new run
writes them.
The failed run `EXP-0065.r18-failed` (78 entries, 13,286,640 file bytes,
tar SHA-256 `28d0a5a7…e7ca`; verified on the server) went to
`exp0065-r18.tar.zst` and was removed locally.

## 2026-12-19 — EXP-0065 review rounds 34 onward

Rounds 34–36 were done on 2026-12-19, after the 2026-12-18 run; their script
edits have 2026-12-19 file times. (Rounds 24–33 are filed under 2026-12-18, but their dates were not
recorded: `tests/release_stages.sh` ran at 22:16 on 2026-12-18 and next at
07:40 on 2026-12-19, so the later of them were probably done on
2026-12-19.)

Review round 34: the hook reviewer found no hook defect but two wording
errors: the test docstring calling the VRAM entry the "loser or
challenger" pack and `winner_beret.py` omitting `0x0604630D`, and the pin
described as the whole loader with its pools though it stops at
`0x0602AB33` (the last pool, `0x0602AB34..4B`, which the hook does not
read, is unpinned; round 36 corrected this: the last pool starts at
`0x0602AB28`, and its pinned head holds the RAM base the hook reads). Fixed in the README, the test and `winner_beret.py`
(comments and docstring only, with its RAM-mode "only loads" claim and
block A's entry comment corrected too; now `210cb409…ae1668fc`, and
`build()` on the control `0.BIN` still gave the image `0.BIN` exactly, a
by-hand check whose output was not kept; round 35 added `rebuild_check.py`).
The scripts reviewer found nothing. The records reviewer found three: the
round-33 entry's reason for dropping `1.2.3.6` (wrong: the 4 MiB log shows
it; reason corrected); `winner_beret.py`'s docstring and a `reproduce.sh`
comment still saying plain Cammy draws exactly as before and the banks are
free on whole screens (now inferred and one sampled frame; build output
still identical, by hand, not kept; scripts now `2cee8243…93ebd6e5` and
`fff727d1…87267641`); and the hook's copies placed "on entry to
`1.2.3.3`", though the probe logs have them 1–3 frames before `1.2.3.3`
is first sampled (round 35 corrected a "last `1.2.3.2` frame" wording)
(README, TASKS, D-080 and known_unknowns now say so).
Review round 35: the hook reviewer found `winner_beret.py`'s printed SH-2
listing (the README's record of the new bytes) decoding from a zero buffer,
so the stock literals it reads showed as 0 (it now pokes `0x00A2`,
`0x00CC`, `0x05C74F84` and `0x002F1A4C` in, as the unit test does), and
`build_combined.py`'s `--winner-beret` help omitting the RAM-entry
condition for the classic colours (added). Scripts now `566bfeb9…e8c950dd`
and `e90e58f8…c9d62408`; `build()` still gives the image `0.BIN` exactly (a by-hand check whose
command and output were not kept).
The scripts reviewer found `winner_probe.py`'s docstring and a
`p2_checks.sh` comment stating the victory loader's CPU-winner branch as
checked (now EXP-0026's static reading (round 45: EXP-0056's kept and EXP-0026's archived runs trace a CPU winner's victory loader loading a `CDMLUSxx.PAK` pack)). The records reviewer found five:
the hook's write placed on "the last `1.2.3.2` frame", though states are
polled every 3 frames and `1.2.3.2` shows at the copy frame in only two
logs (now 1–3 frames before `1.2.3.3` is first sampled, in all five
places); the 2026-12-18 paint-debugging observations, including "no VDP1
command used the banks in 300 map frames", stated without a kept command
or log (now marked as unkept scratch runs that do not answer the open bank
question; `bank_paint.py`'s comment too); `winner_probe.py`'s challenger
results stated as checked (now hand-poked, logs not kept); "each with the
stock loader too" for all three dropped set-ups (now the first two only);
and the `build()` equivalence claimed with no command or kept output (new
`rebuild_check.py`, which exits 1 on a mismatch, and `rebuild-check.log`).
New script hashes are in the README beside the run's.
Review round 36: the hook reviewer found no hook defect but two accuracy
errors: the pin described as stopping before the loader's last pool, which
really starts at `0x0602AB28` (after `jmp @r3` at `0x0602AB24`), so the
pinned range also covers the epilogue and that pool's head, including the
RAM base the hook reads (README and `winner_beret.py` corrected); and the
printed listing decoding the low half of the `DELTA` long as a
`mov.w r0,@(0,r2)` (it now prints each `mov.l` literal as one `.long`).
The scripts reviewer found `rebuild_check.py` compared only `build()`'s
`0.BIN`, not the `CDMWUS1E.PAK` change made by `winner_cells`/`patch_pack`
(a mutated `BERET_CELLS` still passed; a by-hand check whose command and output were not kept); it now rebuilds both packs from the
stock files and the EXP-0025 portrait and compares them too (the same
mutation now fails on the image pack; a by-hand check whose command and output were not kept), and `winner_beret.py`'s docstring
now calls the VRAM-mode absence EXP-0026's static reading (round 45: EXP-0056's kept and EXP-0026's archived runs trace a CPU winner's victory loader loading a `CDMLUSxx.PAK` pack). The records
reviewer found four: `rebuild-check.log` missing from the README's "not
from that run" list; the `6F`/`74` round-start copies called a reload at
"each round start" from one logged round start per probe (now inferred);
the `+0xC5` round-start result not marked as unkept scratch legs; and
rounds 19 and 34's entries lacking a pointer to their later corrections.
All fixed. `winner_beret.py` is now `71ea9522…140d5f36`, `rebuild_check.py`
`aea8a294…c8107a44`, `rebuild-check.log` `b2d1e291…c7b58e20`.
Review round 37: the hook reviewer found nothing. The scripts reviewer found
`rebuild_check.py`'s docstring claiming it shows every post-run script edit
left the output unchanged, though it checks only `winner_beret.py`'s build
functions, not `build_combined.py` or the other edited scripts (narrowed).
The records reviewer found six: two README sentences stating
that the VRAM entry loads no classic blob as measured (now EXP-0026's static
reading (round 45: EXP-0056's kept and EXP-0026's archived runs trace a CPU winner's victory loader loading a `CDMLUSxx.PAK` pack)); known_unknowns saying the archived VRAM-entry leg "drew" classic
banks (now "showed", as in the README and D-080); the 2026-12-17 entry's
"fills them as designed" for P2 legs that took the VRAM entry (by static reading), and the
round-30 entry's `1.2.3.3` timing, each without a pointer to its correction
(added); the versus leg's "P1 won" with no match-result breakpoint hit (now
P1 had more life, 144 against 1); and rounds 34–36, done on 2026-12-19,
filed under 2026-12-18 (moved here).
`rebuild_check.py` is now `b120aea1…c389c3f8` (docstring only); its rerun log is
unchanged.
Review round 38: the hook reviewer found one: the README said the copy stub
clobbers r0–r7, though the stock stub at `0x0601B500` writes only r1–r7 (the
model clobbers r0–r7 as a cautious stand-in); reworded.
The scripts reviewer found nothing. The records reviewer found ten:
`equivalence.py`'s docstring stating the VRAM-mode pack holds no classic
blob (now EXP-0026's static reading (round 45: EXP-0056's kept and EXP-0026's archived runs trace a CPU winner's victory loader loading a `CDMLUSxx.PAK` pack)); `winner_beret.py`'s docstring giving
P1 banks with no side (P2's `0x70`–`0x74` added); the portrait cell map with
no command or kept output (new `cell_map.py` and `cell-map.log`, whose
cell lists match the README; the grouping into beret, collar and eye is
read from the positions); two 2026-12-18 paint results after the
unkept-runs note (now covered); round 34's by-hand `build()` checks (now
marked not kept); the claim that rounds 25–33 were done on 2026-12-18 (date
now unknown; the later ones probably 2026-12-19); D-080 and
known_unknowns missing the entry scan's undecoded kinds (added, with a new
open question); the README's rebuild sentence giving the control pack
`winner_cells` and `patch_pack` (corrected); the sibling assembler not
listed as an input of the scripts that import `winner_beret.py` (added);
and the physical-Saturn question asked only for P2 (now P1 too).
`equivalence.py` is now `52ccd09d…2fd85cb2` and `winner_beret.py`
`de39cf89…86521ae1`; the rebuild check, rerun, is unchanged.
Review round 39: the hook and scripts reviewers found nothing. The records
reviewer found three: the Mednafen binary in the sibling Cyberbots checkout
(`2fc3d547…8b0aeaaf`, `bac6fde`) and the sibling NWD `tools/mednafen` that
`EXP-0025/drive.py` imports not named as inputs (added, with the scripts
that read each); the entry scan's undecoded kinds missing from the CAM-027
Not covered list and the README's Not checked list (added); and
`cell-map.log` written before the last `winner_beret.py` edit, which
`cell_map.py` imports (rerun: unchanged).
Review round 40: the hook and scripts reviewers found nothing. The records
reviewer found one: the README's inputs omitted the profile config
(`3a049c56…496d9f35`), the BIOS `mpr-17933.bin` (`96e106f7…3330266f`), the
pinned Python packages and `launch.sh`'s clang/SDL2 build; added.
Review round 41: the hook reviewer found nothing. The scripts reviewer found
`rebuild_check.py` compared against whatever was in `build/EXP-0065`, so a
rerun of `reproduce.sh` with changed code (which re-extracts those folders
before its Track 1 pin stops it) would let it compare the new code with its
own output and pass; it now pins the run's three file hashes and fails on
any other file (tested with the control folder in place of the image's; a by-hand check whose command and output were not kept).
`rebuild_check.py` is now `3b660a3f…2382784e`; its log is unchanged.
The records reviewer found four: the BIOS date (the file is from 2026-04-30,
its link and the config from 2026-11-29); the run log and the redirect that
wrote it not named, and the reproduction command failing on the existing
folder (log `9fe1cc3c…f9e4f656` named, command and folder note added);
Python 3.13.13 and `uv` 0.11.7 not recorded (added, as today's versions);
and two research-log claims with no pointer (the stalled probes, now
unkept scratch runs; the failed select run, inferred to be the archived
`r18-failed`).
Review round 42: the hook and scripts reviewers found nothing. The records
reviewer found five: the sibling `sor_collection_saturn` `iso_to_bin.py`
that `build_arcade.Track` imports not named (added); the claim that the
run's `__pycache__` files show CPython 3.13 (no such files exist from the
run: every call but the three `tools.disc.iso9660` extractions uses
`python -B`, and those left none; dropped); the Conclusion missing which
pack the VRAM entry loads (added as a static reading (round 45: EXP-0056's kept and EXP-0026's archived runs trace a CPU winner's victory loader loading a `CDMLUSxx.PAK` pack), with the archived
leg's untraced classic banks); the sample timings stated as exact, though
the probe and paint saves run on a few frames (now lower bounds, the probe
logs' closing lines being 32–35 frames after `1.2.3.5` is first sampled);
and known_unknowns' CAM-010 row missing EXP-0042's lead (added).
Review round 43: the hook reviewer found nothing. The records reviewer found
two: the CAM-027 row missing the archived VRAM-entry leg's untraced classic
banks (added, as in the other three records), and the README's "every other
leg's `69` and `75:84`", which the versus leg (no WINNER, empty `banks`
line) does not have (now "every other WINNER leg's").
The scripts reviewer found the paint shots described as 20 frames after the
load, though `bank_paint.py`'s `load()` advances one frame first, so they are
21 (README, its docstring and the 2026-12-18 entry corrected; the results
stand, as base and painted shots share a frame). `bank_paint.py` is now
`96bf4c81…433930ff` (docstring only).
Review round 44: the hook reviewer found nothing. The scripts reviewer found
`bank_paint.py`'s docstring saying a `NAME@S` state is saved on reaching S,
though the code advances 20 more frames first (the README's "about 41"
already counts them); docstring corrected, now `0645098b…cbb5e7f7`. The records
reviewer found four: round 31's "saved 20 frames in, then loaded and settled
20 more" adding to 40, not 41 (now 21 with the load's frame, pointing to
round 43); the repeat instructions overwriting the cited run log (now: move
it aside or redirect elsewhere); `bac6fde` credited to EXP-0025 (it is
EXP-0005's); and known_unknowns calling CAM-010 "unchanged" though TASKS
moves it from blocked to backlog (reworded).
Review round 45: the hook reviewer found nothing. The scripts reviewer found
two wording errors: `--p2` described as swapping slot bytes `+0x00B` and
`+0x150`, though it writes P1 0, P2 1 without reading them (for `+0x00B` a
swap, by `mask.log`; `+0x150`'s starting values are not recorded); and the
`copies` gate called the WINNER loader's copies, though its caller range
`0x0602A900`–`AFFF` also takes the `PR 0602AFB0` copy into bank `0x68`
from outside the loader (the gate stays exact). Reworded in `winner_probe.py`,
the `copies` comments of `reproduce.sh` and `p2_checks.sh`, the README and
the 2026-12-17 entry. Scripts now `9cf9364c…621bb2f3`, `d4c625b9…990c693b` and
`87fb1c98…c9a3eddb` (comments and docstring only). The records reviewer found four:
the README saying the unit tests all need the sibling NWD assembler (the
`winner_beret` test file skips without it; the builder tests do not need
it); "which pack the VRAM entry loads" called EXP-0026's static reading,
though recorded runs (EXP-0056 kept, EXP-0026 archived) trace a CPU winner's victory loader loading a
`CDMLUSxx.PAK` pack (EXP-0056 `checks-classic-cont.log`: `0x0600DF98` with
P2's slot, then `CDMLUS05.PAK`; EXP-0026's losses `CDMLUS0C`, `0D`, `02`),
now cited, with the open question narrowed to which loader entry those runs
took and the challenger and `0x0604630D` cases, in the README, TASKS, D-080,
known_unknowns and four scripts' comments; round 20's copies-gate text
lacking a pointer to round 45 (added); and a `winner_beret.py` comment
stating the blob is in the RAM-mode pack only (now: traced loaded only on
the RAM entry). Scripts now `c3c09355…4680c098`, `72b102d2…e48f8ce6`,
`e089b80d…1f291d91` and `1353d3c9…b04a554e` (comments and docstrings only;
`rebuild_check.py`, `cell_map.py` and `equivalence.py` rerun unchanged;
`equivalence-rerun.log` `67bf50fb…30fb5388`, kept from round 46, equals the
run's log).
Review round 46: the hook reviewer found nothing. The scripts reviewer found
the README saying every probe's banks and copies are gated, though the versus
probe is gated only by the absence of a `1.2.3.x` state (now "each WINNER
probe's", and the versus trace's copies and `banks` line marked ungated).
The records reviewer found three: round 45's "`equivalence.py` rerun
unchanged" with no kept output (now `equivalence-rerun.log`
`67bf50fb…30fb5388`, equal to the run's log); eight earlier entries still
calling the CPU-winner pack a static reading with no pointer to round 45
(pointers added); and the CPU-flag VRAM-entry condition called a static
reading only, though the `--cpu-winner` leg's first copy shows it at
runtime (VRAM base `05C74E24`, caller `0602D1EA`; README and D-080 now say
so, leaving `0x0604630D` and the challenger flag as static readings) (round 48: that copy
is from a separate routine at `0x0602D18C`; the evidence is the leg's stock
hook copies with mark 1).
Review round 47: the hook reviewer found nothing. The scripts reviewer found
two: `human_mask.py`'s docstring calling `+0x00B` a human byte, though the
README and `mask.log` show it does not mark a human side (docstring now says
its meaning is not established; the printed label is unchanged, as the gate
and `mask.log` pin depend on it); and `reproduce.sh`/`p2_checks.sh` inheriting
`GOLD_CART` and `GOLD_MEDNAFEN` from the caller (both now `unset` them; the
run's thirteen `mednafen.log` files read `Cart: None` except the stated 4 MiB
leg, checked by hand). The records reviewer found six: "no pack's chunk" for `0x002EB800`, though
`winner_chunk.py` compares only `CDMWUS*.PAK` tails (now says so, README,
D-080 and the 2026-12-18 entry); "noise in every poked leg", though the
`--cpu-winner` shot draws no portrait (the three noise shots and that one now
named with hashes); Reproduction saying "the last two commands" after
`equivalence-rerun.log` made it three (fixed); the binary wording stale after
the `unset` and the run's binary not identified by its logs (now inferred);
EXP-0026's runs cited as kept though their logs are archived (now archived,
per its README, not rechecked; one misplaced round-45 pointer in the round 37
entry also moved to its sentence's end); and a `reproduce.sh` comment saying
plain screens have no red, though they measure 4 (reworded).
Scripts now as the README records; `rebuild_check.py`, `cell_map.py` and
`equivalence.py` rerun by hand with unchanged logs.
Review round 48: the hook reviewer found nothing. The scripts reviewer found
one: the `unset` comment and README calling the binary pinned, though no
script checked it, its config or the BIOS (both scripts now `shasum -c`
all three before any leg; a one-hex-digit mutation of the binary's hash
stops the block under bash 3.2; a by-hand check whose command and output were not kept). The records reviewer found two: round
46's runtime evidence for the CPU-flag VRAM entry cited the `05C74E24` copy
(caller `0602D1EA`), which comes from a separate routine at `0x0602D18C`
making the same two flag tests and a `+0xC5` test of the slot at
`*(0x0604F3FC)` (static reading; round 68 corrected "the same three"), not from the loader (now the leg's stock hook
copies with mark 1, callers `0602AAB2`/`0602AA8C`, by inference, in the README
and D-080); and the NWD revision `876cd71` credited to EXP-0060, whose README
records none (now EXP-0025 and EXP-0044).
Review round 49: the hook reviewer found nothing. The scripts reviewer found
four: the P1 `winner` and `p2-control-cammy` paint legs called RAM-entry
screens though only `p2-control-charlie`'s sources show the entry (now
inferred for the two); the README's Build command writing into the run's
evidence folder (now a scratch folder); `p2_checks.sh` not checking the new
image or the two `0.BIN` files it writes into RAM (now a `shasum -c`); and
the audit contact sheets rebuilt from unpinned earlier-run inputs (the sheets
now pinned, after a by-hand scratch rebuild matched byte for byte, output not
kept). The records reviewer found one: four by-hand checks (rounds 35,
36, 41 and 48) reported with no kept command or output and not marked so
(now marked, as round 34's is).
Review round 50: the hook reviewer found one: `equivalence.py`'s docstring
saying it prints every source difference, though Cammy's variants 2-5 are
neither printed nor checked (docstring now says so; script `0d007dc0…f42a8140`,
`equivalence-rerun.log` rerun unchanged). The scripts reviewer found
two: that new docstring saying variants 2-5 are not checked at all, though
their source is checked outside the classic case (a mutation of plain
Cammy's v3 source fails the script, a by-hand check whose output was not
kept; docstring now says only their extra copies and classic source go
unchecked); and `winner_probe.py`'s docstring omitting its timer poke
`0x0604F3CD` = 1 (added). Scripts now `ce4802d6…054bcc92` and
`dffe6386…7b95ec7a`; `equivalence-rerun.log` rerun unchanged. The
records reviewer found six: the P2 portrait noise blamed on the ID poke,
though the unpoked Charlie leg's shot is noise too (README, TASKS and two
log entries now say no P2 leg draws a real portrait); `equivalence.py`'s
hash stale mid-edit (already updated above); the match-result instruction
quoted as `mov.b @(0xA2,r11)`, not an SH-2 encoding (now
`mov.b @(r0,r11),r3` with r0 = `0xA2` loaded at `0x0602044C`, README and
`winner_probe.py`); "each probe log" for the 32–35-frame closing lines,
though the versus log has no `1.2.3.5` (now each WINNER probe log); a
doubled "needs" in the CAM-010 known_unknowns text (fixed); and the audit's
CAM-028–CAM-032 open questions missing from known_unknowns and the
Conclusion, and no licences for the reused tools (row, Conclusion paragraph
and MIT/GPL notes added).
`winner_probe.py` is now `5a9514aa…2844c332` after the instruction fix.
Review round 51: the hook reviewer found one: the README's range for the
static reading of the entry conditions, `0x0602A9D0..0x0602A9F2`, left out
where r0 = `0xC5` is formed (`0x0602A9C0`/`0x0602A9C6`; range now starts at
`0x0602A9C0`). The scripts reviewer found two: the README omitting the probe's
round-start life writes (P2's full on the P2 legs; on the versus leg, P1's
full, P2's 1 and the timer 1, so its "P1 had more life" was a forced
time-over; both now stated); and `reproduce.sh`'s header claiming every
result, though it skips the unit tests and by-hand reruns (reworded;
`315e91f6…eaf617bd`). The records reviewer found four: the new audit row in known_unknowns
missing its First-check cell (added); known_unknowns and the 2026-12-17
entry blaming the P2 noise on the poke not loading P2 cells, which nothing
measured (now: no real P2 portrait drawn, poked or not, with the earlier
cause withdrawn); "every call uses `python -B`", though the three
`tools.disc.iso9660` extractions do not (now stated; no run-time bytecode
exists); and the continue/GAME OVER audit row presented as today's look,
though seen only on the EXP-0056 image (now marked inferred, README and
CAM-030).
Review round 52: the hook reviewer found nothing. The scripts and records
reviewers both found `winner-shots.log` emptied (its file time read 11:08,
before round 51's last `reproduce.sh` edit at 11:10, so it happened before
this round; what wrote it was not found); each rebuilt it in scratch with
`reproduce.sh`'s command, byte-identical to the cited `b3ccbd54…b4caab1b`,
and it was regenerated in place by hand with that command (hash matches;
README notes it). The records reviewer also found the RAM entry of the P1
`winner` and `p2-control-cammy` paint legs called inference only, though
both logs show the `0x0602D18C` routine's RAM-base copy (`002F18EC`, caller
`0602D252`; now cited as consistent with, not proof of, the loader's
entry).
Review round 53: the hook reviewer found nothing. The scripts reviewer found
one: `equivalence.py` and the README saying the two extra copies must match
"exactly", though the script compares only their source and bank, not the
group r5 (a scratch mutation dropping both `mov r11,r5` still passed it, a
by-hand check whose output was not kept; the unit tests and emulator
`copies` gates do check r5); both now say source and bank. Script now
`e96df9c7…5d52a7b8`; `equivalence-rerun.log` rerun unchanged. The records reviewer found
two: the README saying the probe reads none of the entry conditions on the
`p2-control-cammy` leg, though it reads back the winner's `+0xC5` = 0 at
`1.2.3.5` (now stated; only `0x0604630D` and the challenger flag are unread
on both legs, and the P1 `winner` leg reads none); and the Build and
Reproduction instructions protecting only the logs, though `build.sh` and
`reproduce.sh` replace `build/EXP-0065`'s cited built files before any
check (both now say to move `build/EXP-0065` aside first).
Review round 54: the hook and scripts reviewers found nothing (the hook
reviewer noted, as not a defect, `winner_probe.py`'s docstring leaving out
the R5 it logs; added, script now `9dd7c73d…58597df5`). The records reviewer found one:
known_unknowns and the 2026-12-17 entry stating the continue/GAME OVER
figure without round 51's EXP-0056-image qualifier (added to both).
Review round 55: the hook reviewer found one: `build_combined.py`'s
`--winner-beret` help and the README calling it "the default with classic
Cammy", though it follows `--select-cue`, so a classic build with
`--select-cue off` gets no WINNER beret (both now say "the default with
`--select-cue on`"; a builder test for that case added, 13 builder tests;
`build_combined.py` now `f1bd6507…de159cb9`). The records reviewer found
two: the audit table saying the select screen is not in the sheets, though
`classic-states.png` has it at `1.1.2.0` with the cursor on Bison (now: her
select portrait is not in them); and the Conclusion saying a classic
variant 2 or above would read past the blob, though its normal copies read
inside it and only its beret copy past the end (reworded). The scripts
reviewer found nothing.
Review round 56: the hook reviewer found one: round 55's rewording of what
an unsupported classic variant reads held only for variant 2 (from variant
3 the three banks also read past the blob and the data chunk's end at
`0x002EC000`; every variant 2+ beret copy reads past it; now stated). The
records reviewer found two: TASKS CAM-027 and the 2026-12-17 entry still
calling `--winner-beret on` the default with classic (both now "the default
with `--select-cue on`"); and the round-33 CAM-010 audit note saying EXP-0042
explains EXP-0026's exception, though it is only a lead (reworded to match
TASKS and known_unknowns). The scripts reviewer found one: the README's
Reproduction list giving the `copies` gates' fields as source, bank and
caller, though they diff the whole line including the group r5 (now
"source, group, bank, caller").
Review round 57: the hook reviewer found nothing. The scripts reviewer
found one: `p2_checks.sh` run on its own on the evidence folder would
delete the cited `p2-*` folders (each leg starts with `rm -rf`), and its
hash check left out the two `CDMWUS1E.PAK` files `winner_chunk.py`
compares against. It now refuses an `EVDIR` with `p2-*` folders and pins
both packs (checked by hand on a scratch folder and against the current
build, not kept; `p2_checks.sh` now `55425765…85850aa4`). The records
reviewer found one: the README and the round-52 entry placing the
emptying of `winner-shots.log` (file time 11:08) during round 52, though
round 51's last `reproduce.sh` edit is 11:10 (both now say it was found in
round 52 and its time came before that edit).
Review round 58: the hook reviewer found nothing. The scripts reviewer
found two: a `p2_checks.sh` comment saying a poked P2 Cammy resets the game
after a time-over round on either loader, though only the round-end
`1.2.2.2` ID poke was seen to (now says so; `p2_checks.sh` now
`9a5bb17a…d5744ec4`); and the README's `bank_paint.py` passage leaving out
its upload-flag write `0x06053C07` = 1 (added). The records reviewer
found three: the round-15 and round-20 entries' gate wording lacking
pointers to the round-46, -53 and -56 corrections (added); the free-bank
result stated without "on the control image" in TASKS CAM-027, the
`winner_beret.py` docstring and the README Conclusion's P1 clause (added);
and a `reproduce.sh` comment stating the versus result as fact (now a lead).
`winner_beret.py` is now `895d49c4…841ec331`, `reproduce.sh`
`ed373cfd…52d99065`.
Review round 59: the records reviewer found that `rebuild-check.log`,
`cell-map.log` and `equivalence-rerun.log` predated round 58's
`winner_beret.py` edit, which they import; the three Reproduction commands
were rerun into the same paths (12:18), each output unchanged
(`b2d1e291…c7b58e20`, `5ca8bfdc…cdebd892`, `67bf50fb…30fb5388`). The hook
reviewer found nothing. The scripts reviewer found two: `p2_checks.sh`
pinned only 2 of the 40 `CDMWUS*.PAK` files `winner_chunk.py` compares
against (now one digest over all 40), and neither script pinned the booted
images' cue sheets or Track 2 files (now pinned in both; hashed after the
run, so their match with the run is inferred). The new checks pass on the
current files and a changed digest stops them (by hand, not kept).
`reproduce.sh` is now `e21cf218…2be7889a`, `p2_checks.sh`
`c24e5aeb…caa62d8a`.
Review round 60: the hook reviewer found nothing; the scripts reviewer
found nothing. The records reviewer found two: the pack digest written
without its last eight characters (now `bf6dec38…cbe942da`), and the
mirror run's kept `versus/winner.png` (`caf38d09…7146b30f`) never cited:
it shows the Versus win/loss table with P1 Cammy's win scored, so the
README's alternative of a mismatch-caused return to select is dropped; the
result stays a lead (README, Conclusion and known_unknowns now cite it).
Review round 61: the hook and scripts reviewers found nothing. The records
reviewer found five: kept shots bearing on claims not cited (the control
image's classic WINNER, the four paint base shots, now with a by-hand
count of no `0xFC1F` pixel in any, not kept, and the new image's classic
and plain WINNER shots, now cited; the cell grouping now names its shots);
"her cells are unchanged" for plain Cammy, though their palette numbers
move (now: pixel data unchanged); `winner_probe.py` stating unkept
scratch results and an offered cause as fact (now marked; `bb2d7eaa…dd0d266a`); the
2026-12-17 entry's swap results lacking their archived log pointer
(added); and TASKS saying her right eye moves, though only cell 12 does
(fixed).
Review round 62: all three reviewers found nothing (the first clean round since round 17).
Review round 63: the hook reviewer found nothing. The records reviewer found one: the VS,
exchange and name-entry rows rest on EXP-0061 control-image shots without
saying so, and this run's new-image frames were not cited; among them the
no-cart clear's first `1.4.1.0` frame (`clear-149.png`, frame 40,284)
shows the name-entry figure with a blue jacket, green 15 frames later and
in the 4 MiB entry shot (checked by eye on crops, not kept). Now marked
and cited in the README table and Conclusion, TASKS CAM-028/029/032 and
known_unknowns, with a next step for `1.4.1.0`; the cause is untraced.
The round-63 scripts reviewer found one: the Reproduction block wrote
straight to the cited run log and three by-hand logs, so pasting it would
empty them before `reproduce.sh` refused the existing folder. It now takes
`EV` and `LOG` placeholders and runs nothing if either exists (run by hand
with the cited paths: it refused and both cited logs kept their hashes; not
kept).
Review round 64: the hook reviewer found nothing (it offered bank `0x6F`
as a possible source of the name-entry frame's blue; a by-hand colour
comparison, not kept, found the whole figure's colours differ in that
frame and none matches a WINNER bank colour, now noted in the README; the
cause stays untraced). The scripts reviewer found one: the Reproduction
block ran the later commands after a failed `reproduce.sh` (now only on
success). The records reviewer found two: the audit table's column read "today"
though every row comes from the earlier images and the WINNER row is now
fixed (column renamed, WINNER row and intro marked); and the classic
before/after WINNER shots are not matched in state, opponent or fight,
which nothing said (now stated in the Conclusion and D-080).
Review round 65: the hook reviewer found nothing. The scripts reviewer
found one: the Reproduction block's later commands were not chained and
its refusal and failure branches exited 0, so a failure did not show in
its status (now chained with `&&`, and both branches end with `false`;
tested on a scratch copy with stubs, not kept). The records reviewer
found two: the round-62 entry calling it the first clean round, though
round 17 was (now "since round 17"); and `winner_probe.py` marking the
`1.2.2.2` reset itself as inferred, though archived `s1.log` logged it (now
cites it and marks only the offered cause; `ff30201d…bf717dbd`).
Review round 66: the hook reviewer found nothing; the scripts reviewer found
two: the README claiming no changed file could change the cart or binary
unnoticed, though `launch.sh` and `cammy_checks.sh`, which choose them, are
not pinned (narrowed and named); and the read-back said to cover P2's slot
on every P2 leg, though the Charlie leg reads none (now stated, with its logged but ungated
`ids (30, 3)`). The records reviewer found one: TASKS
CAM-029 put "(untraced)" on the green 4 MiB shot rather than the blue
frame's cause, and four places dropped "by eye" from that reading (all
fixed).
Review round 67: the hook reviewer found nothing; the scripts reviewer found one:
`bank_paint.py` counts only pure-magenta changed pixels, so a bank user drawn
blended, shaded or colour-offset would not be seen, and no record said so.
The paint legs were not rerun; the limit is now stated in its docstring and
every "free" claim (README, TASKS, D-080, known_unknowns) now reads "free of
opaque users" (round 73: "free of plainly drawn users").
The round-67 records reviewer found four: the stock Track 1 called pinned,
though only the extracted `0.BIN` is (now "hashed by hand"); the CPU
winner's VRAM entry stated as fact in four places, though inferred from its
stock hook copies (qualified); the beret/eye cell grouping stated as fact,
though read by eye (qualified, including `winner_beret.py`'s comment); and
CAM-028/032 dropping "by eye" (added). The three by-hand logs were rerun
after the `winner_beret.py` comment edit and are byte-identical.
Review round 68: the hook reviewer found two docstrings wrong:
`rebuild_check.py` said every rebuild starts from the stock files, though
`0.BIN` is rebuilt from the control `0.BIN`; and `winner_beret.py` still said
plain "free" (both fixed). The scripts reviewer found two: the VDP1 `banks`
gates matched only the line's tail from the first portrait bank, so extra or
missing banks below it passed (now exact from bank `0x69` up; the fighter
banks below vary; checked on the kept logs and failing on a copy with P1
banks added, not kept); and `p2_checks.sh`'s refusal used `$ev` as part of a
glob, so a path with glob characters passed it (now tests the folders
literally; tested in scratch, not kept). The by-hand logs were rerun after the
edits and are byte-identical. The records reviewer found six: "free"
unqualified in a `reproduce.sh` comment and the 2026-12-17 entry; the earlier
P2 legs' VRAM entry stated as fact in the README, four log entries and D-080
(now marked static reading or inferred); D-080 crediting the new-image VDP1
and chunk observations to the control image (now naming the new-image legs);
the `0x0602D18C` routine said to make "the same three tests", though its
`+0xC5` test reads the slot at `*(0x0604F3FC)`, not the loader's (now stated,
as a static reading); the date note leaving out round 24 (now "24–33"); and
a stale placeholder in the round-43 entry (deleted).
Review round 69: the scripts reviewer truncated `winner/paint.log` and
`winner/paint-map.log` to 0 bytes at 14:02 (a scratch gate replay that kept
`reproduce.sh`'s redirects into the evidence folder). Both were restored from
the byte-identical copies in `EXP-0065.r21/winner/` (`859e7cf7…6a0d362d`,
`ea2f7b89…cc5880e7`, as cited), with r21's file times (2026-12-18 16:45 and
16:46), not this run's. Nothing else in the evidence folder changed. The
reviewer also found `reproduce.sh`'s and `p2_checks.sh`'s comments saying
classic reads all its copies from the blob, though its eye bank (`6F`/`74`)
still comes from stock bank 1, as the gated copies show (fixed). The hook
reviewer found nothing. The records reviewer
found two: clang 21.0.0 stated as the run's, though it is today's (now
marked, with SDL2 2.32.74 cited from the kept `live_keys.dylib`'s link
record); and no byte sizes beside the cited hashes, which the template asks
for (a size list for every cited file still on this machine added after the
Inputs section, taken by hand).
Review round 70: the records reviewer found two: the size list missed three
cited files on this machine (the Mednafen binary, `track1-files.json`,
`run.wav`; added); and the README did not record the round-69 restoration of
the two paint logs (now in Reproduction and where they are cited). The hook
and scripts reviewers found nothing.
Review round 71: the hook and scripts reviewers found nothing. The records reviewer found two: the size list claimed every
cited file, though files cited by path only had none (now headed "every file
this README gives a hash for", with hashes and sizes added for EXP-0056's
`checks-classic-cont.log` and `live_keys.dylib`, the evidence behind the
`CDMLUS05.PAK` and SDL2 claims), and for the control `0.BIN` `p2_checks.sh` pins; and "five comments' wording" for
`reproduce.sh`, though more comments changed (now "comment wording").
Review round 72: the hook reviewer found nothing; the scripts reviewer found
one: the Build block's `build.sh $PWD/...` argument unquoted, so a repo path
with a space would split it (now quoted). The records reviewer found one: the
three size-list entries added in round 71 sat at the front, not in
first-citation order (re-sorted by first citation).
Review round 73: the hook and scripts reviewers found nothing. The records
reviewer found one: "free of opaque users" (round 67) still claimed more than
the paint test shows, since an opaque user drawn shaded or colour-offset
would also go unseen (now "free of plainly drawn users (no pixel turned the
pure paint colour)" everywhere, with "plainly drawn" defined in the README's
paint method). The by-hand logs were rerun after the `winner_beret.py`
docstring edit.
Review round 74: all three reviewers found nothing (the first clean round since
round 62).
Review round 75: all three reviewers found nothing. Rounds 74 and 75 are the
two consecutive clean rounds the review rule asks for; CAM-027 is committed.

## 2026-12-19 — EXP-0066 Cammy meets Shin Akuma (CAM-010)

Audit: the only thing keeping a Cammy run from Shin Akuma was
`challenger_guard`'s `1E` test (CAM-009). The stock Shin Akuma check and the
demo's Shin Akuma branch read nothing per-ID that Cammy lacks (static
reading). A RAM-poke stand-in of the same 4 bytes on the EXP-0065 image was
started, then stopped and deleted once the built image existed (not kept).
`--cammy-shin on` replaces the test with two `nop`; the `off` build equals
the EXP-0065 image.

A first set of legs (superseded, kept in `local/evidence/EXP-0066.r1`) ran
with a `shin.sh` that swallowed step failures. Review round 1 (three
reviewers) found it, a missing test that the option reaches the built bytes,
EXP-0065's reproduction broken by the new default, the missing control leg,
and record gaps (a wrong continue-leg frame, missing sizes and log hashes,
NWD licences, the unstated `+0x8B` = `2B`, a second candidate cause for the
EXP-0026 exception, Bison's scope, open questions). All fixed: `shin.sh`
fails on any failed step or missing title (and, since round 6, on a trace
that does not reach its demo or a retry that is not Cammy's) and refuses a
non-empty folder,
`shin` is a required argument in `build_demo`, three new tests check the
option end to end, EXP-0065's `build.sh` passes `--cammy-shin off`.

The rerun showed a condition the first run hid: by static reading (EXP-0041)
human `+0xE6` must be at least 3 before the eighth fight. One no-cart image
run left it at 2 and the check (now called) declined, every other listed
condition holding in the logged fields; a second no-cart run had 3 and met Shin Akuma,
as did 4 MiB (`0A`). The control run had 6 and did not call the check at the traced eighth-fight
checks. Losses and continues at Shin Akuma (no cart, 4 MiB) went on to
Bison; stock Bison's Shin Akuma exchange and Ryu tail matched EXP-0041 (cross-run, against its README; one leg, no cart). Why EXP-0026's exception no longer occurs stays inferred.

Review round 2 (EXP-0066): no defect in the SH-2 change; fixed record and
script gaps: the full Shin Akuma condition list and caller gates, `1C` and
`1D` sharing `1E`'s `2B`, the helper's table path for `1E`, builder hashes,
the run order (the 4 MiB continue leg ran before `cammy-none-2`), both
post-continue conditions observed, "not called" limited to the traced checks,
Bison as a cross-run comparison, two stale docs, and `shin.sh`'s EXIT trap
and relative paths (none of which change the recorded runs).

Review round 3 (EXP-0066): no defect in the SH-2 change; fixed: listings
of the built guard and caller in Reproduction, the starting checkpoints'
hashes, `+0xE6` < 3 as the reason for the decline marked as a static
reading, `+0x54` staying 7 after Shin Akuma, Bison's comparison qualified
everywhere, the legs of the superseded r1 run, the clear legs' end times,
EXP-0065's control hash marked as not rebuilt, stale CAM-008 and CAM-009
lines, audio and the hardware item in known_unknowns, `shin.sh`'s usage
path and the disc-backed test's NWD skip.

Review round 4 (EXP-0066): no defect in the SH-2 change; fixed: listing
ranges (demo literals, the Shin check's `r14` restore, built caller gates
and demo path), the exception grep described as four entries, the
`+0xE6` ≥ 3 qualifier and a missing not-covered item in D-081, the
Bison wording in the log, Reproduction for the 4 MiB `cont` leg and
unscripted exact-route replay, superseded notes in EXP-0026, EXP-0043 and
the CAM-009 plan, EXP-0065's size list, and the disc skip of one test.

Review round 5 (EXP-0066): no defect in the SH-2 change; the record now
states that the rival check runs second and would replace Shin Akuma with
Dhalsim at human `+0xE4` ≥ 5 (static reading; the win-on-time legs leave it
at 0), lists the built Shin Akuma branch instead of the rival/final code,
describes how this control's hash relates to EXP-0065's build, and the
disc-backed tests skip on a missing Track 1 file.

Review round 6 (EXP-0066): no defect in the SH-2 change; `shin.sh` now
fails when a trace runs out of frames before its demo or the retry is not
Cammy's (all nine cited traces pass both checks); the rival-check
condition is carried into TASKS, setup_audit and the hardware plan; the
rival gates list is complete, the built rival byte is dumped in
Reproduction, the disassembler's Python is recorded, and two more CAM-009
plan lines and EXP-0065's builder note are corrected.

Review round 7 (EXP-0066): no defect in the SH-2 change; `shin.sh` now
fails when the selected ID is wrong (all cited legs pass) and prints its
full usage; Reproduction compares the built checks and helper with stock;
the untested `+0x8C` path, SDL2 and `xxd` versions, the NWD Mednafen
tooling, the `+0x8C` = 0 qualifier on `2B`, the default-image and P1/cart
scope, the rival condition in the hardware item, and EXP-0042's Shin Akuma
scene note are added.

Review round 8 (EXP-0066): no defect in the SH-2 change or the scripts;
the stock-vs-built comparison and listings now reach the Shin Akuma
check's second literal pool and the helper's last slot (still only the
CAM-009 literal differs); the default-image-not-release scope, the rival
and `+0x8C` qualifiers in TASKS and known_unknowns, cue and Track 2
hashes, by-eye checks of the selection screenshots (regular Cammy) and
system tool versions are recorded.

Review round 9 (EXP-0066): the scripts reviewer found nothing and the
code reviewer only a doubled comma; the records gained the `+0x8C` = 0
qualifier on `2B` in the Conclusion, the default-image scope in
setup_audit and EXP-0026, scoped superseded notes in TASKS' CAM-008 row and
D-058, the remaining system tools, and `select.log` hashes.

Review round 10 (EXP-0066): the code and scripts reviewers found nothing;
the records gained the `+0x8C` = 0 qualifier in the TASKS, setup_audit
and hardware-plan summaries, `pkg-config` 3.0.10 and the remaining system
tools.

Review round 11 (EXP-0066): all three reviewers (code, scripts, records)
reported no findings, the first clean round. A second consecutive clean
round is still needed before CAM-010 counts as reviewed; work was paused
here at Colin's request and committed as it stands.

Review round 12 (EXP-0066): all three reviewers (code, scripts, records)
reported no findings. Rounds 11 and 12 are the two consecutive clean
rounds the review rule asks for; CAM-010 now counts as reviewed.

Correction (2026-12-21): the round 12 entry above came from commit
`0d76d79`; no reviewer reports for it were found in this workspace. A
round 12 run here on 2026-12-21 against `044312e` was not clean, so CAM-010
does not count as reviewed yet and needs two consecutive clean rounds. The
scripts reviewer found nothing and no one found a defect in the SH-2
change; the code reviewer found stale "reproduces" sentences in the
`build_combined.py` docstring, and the records reviewer found the `+0xE6`
perfect-round lead left out (EXP-0044; it matches all five EXP-0066 legs),
a wrong list of the checks added to `shin.sh` after the runs, and stale
statements in `cammy_arcade_scripts.md` and `enhancement_plan.md`. These
were corrected, apart from three more docstring sentences found in round 13.

Review round 13 (EXP-0066): no defect in the SH-2 change. The records now
say that every round was decided by debugger writes of life and timer, that
`+0x54` = 7 means the seven course opponents are beaten (so Shin Akuma comes
ninth, not eighth, after a rival fight; static reading), that the rival
check ran and did not fire in the three legs that met him, and which
`+0xE6` writers EXP-0044 logged. Three more docstring sentences in
`build_combined.py` now name every option they need (the reviewer rebuilt
each stale one and the EXP-0054 image in a scratch copy; not kept). One older test
(`test_int001_merge.py`) now skips without the NWD assembler.

Review round 14 (EXP-0066, on `9e0273b`): no defect in the SH-2 change. The
code reviewer found two stock conditions left out of the list: P1 must
confirm with X, Y or Z, and a lost round rules Shin Akuma out. The scripts
reviewer found that the README's `grep -r` hangs on a run folder's FIFO. The
records reviewer found a listing range missing, a loose `+0x54` note in
EXP-0041, the debugger-write qualifier dropped from four summaries, and
undated tool versions. All corrected; the count of clean rounds is still zero.

## 2026-12-21 — EXP-0067 classic portraits on the VS screen and in the exchanges (CAM-032, CAM-028)

Both screens load the portrait's colours with their own code, and neither
read the classic mark. The two loaders were rewritten in place to pick
classic's colours and to give the beret a bank that the screen does not draw.
Classic Cammy is now green with a red beret on the VS screen and in the
Dhalsim, Shin Akuma and Bison exchanges; regular Cammy and the other fighters
load what they did before.

Two false starts are worth keeping. The first captures were taken on the main
state alone and showed the loading screen; `portraits.py` now waits for the VS
setup routine. Poking the course bytes at `0x0604F476` did not change the next
opponent, because they are a copy; the course table row does.

EXP-0065 and EXP-0066 `build.sh` now pass `--portrait-beret off`, so they still
describe the images they recorded (not rerun; the EXP-0067 control is
byte-identical to the EXP-0066 image).

Review round 15 (EXP-0066 and EXP-0067, on `73ba025`): no defect in the game
changes. The code and records reviewers found a wrong count in the EXP-0067
change table (six literals and two more runs, not eight bytes and three), and
a CAM-010 open item that EXP-0067 had closed. The scripts reviewer found that
`check_banks.py` passed a log with no portraits, or an exchange without the
beret bank, and that the capture scripts hang if Mednafen does not start. All
corrected; `check_banks.py` now fails the control and a crashed capture, and
`launch.sh` was tried with a missing image and with a real one. Clean rounds:
still zero.

## 2026-12-21 — EXP-0068 classic figure on the continue and name-entry screens (CAM-030, CAM-029)

Both screens get the figure's colours from one routine that ignored the classic
mark. Rewritten as a loop it fits in its old space with room for the classic
case, and `CONT.Z` has free padding after its palette table for the two new
palettes. Classic Cammy's figure is now green with a red beret on both screens;
regular Cammy and the other fighters load what they did before.

Review round 16 (EXP-0066 to EXP-0068, on `b9e980f`): the code reviewer found
nothing. The scripts reviewer found that `figures.py` could succeed without a
shot. The records reviewer found that the figure's part of GAME OVER had not
been captured, a script hash newer than the runs, an as-run `build.sh` hash
overwritten, and open cases missing from known_unknowns. All corrected.

Capturing GAME OVER properly showed a new gap: her beret turns green when she
takes the "lost" pose, because that frame has no overlay. A static check of
every frame entry then found more, among them a pose table that the EXP-0051
record scan does not recognise. That is CAM-033 (EXP-0069).

## 2026-12-21 — EXP-0069 the red beret in thrown and "lost" poses (CAM-033)

The pose table was no special format: it is an ordinary animation array of 74
records, and the EXP-0051 scan gave up at 64. It holds the poses Cammy takes
while she is thrown, so every throw showed a green beret. Including it, and
boxing the beret by hand where the automatic rule fails, covers those poses and
the last GAME OVER one.

Looking at every overlay again turned up eight that were wrong since EXP-0051,
among them a red thigh stripe on a standing kick. They are corrected in the same
option. The first throw logs read the sprite list too early and gave
the previous pose's count; `thrown.py` now reads each pose's last frame.

Review round 17 (EXP-0066 to EXP-0069, on `be60a9a`): the code reviewer found
beret pixels still green in `D4D0`, `CC0C`, `D2CC`, `CA78` and `CA84`. A search of
every frame for small suit-coloured patches by the head added `C0CC`, `C344`,
`CEE4`, `CC30` and `D32C`; all ten now have boxes. The scripts reviewer found that
`check_poses.py` passed files without the thrown poses, that `check_banks.py` did
not check that the VS screen draws the beret bank, that a two-pad run hung when
Mednafen did not start, that an `over` leg could pass without GAME OVER, that
short records got no shot, and that no test covered how two options reach the
files. The records reviewer found four wrong counts in the EXP-0069 README. All
corrected; the image was rebuilt and every EXP-0069 run repeated. Clean rounds:
still zero.

Review round 18 (EXP-0066 to EXP-0069, on `6c0c3bc`): no reviewer found a defect in
the game. The code reviewer found two stale notes on how to reproduce the
EXP-0066 image. The records reviewer found two sentences wider than their
evidence. The scripts reviewer found that `check_poses.py` counted covered overlay
pixels, that no test covered how `--portrait-beret` and the `CONT.Z` half of
`--figure-colours` reach the files, that a "classic" run passed with plain Cammy,
that `arcade_run.py` waited for the roster forever, and that `shin.sh` accepted
Bison's demo as Shin Akuma's. All corrected; the recorded results stand. In all,
EXP-0069 corrects twelve EXP-0051 overlays. Clean rounds: still zero.

Review round 19 (EXP-0066 to EXP-0069, on `f5b7d43`): the code and records reviewers
found nothing. The scripts reviewer found a test that failed instead of skipping
without the NWD assembler, that a pad driver blocked forever once Mednafen had died,
that the EXP-0067 equivalence check ignored the slot passed to the VS copy, and that
`arcade_run.py select cammy` accepted another fighter. All corrected. With each
instruction of the EXP-0067 and EXP-0068 blocks blanked in turn, the equivalence
checks now miss only a byte extension that no fighter ID needs and the padding.
Clean rounds: still zero (all three reviewers must be clean).

Review round 20 (EXP-0066 to EXP-0069, on `b4998ce`): the records reviewer found
nothing. The code reviewer found that `C31C` and `CE8C` (in standing kicks) had the
red on her back and a green beret since EXP-0051, and that `CC58` and `D39C` show a
sliver of beret. All 226 distinct head drawings were then compared, stock beside red;
that added `BE2C`, whose red ran onto the sleeve. EXP-0069 now corrects fifteen
EXP-0051 overlays. The scripts reviewer found that the check for the GAME OVER shot in
`run.sh` could not fail (bash 3.2 ignores a failed `[[ ]]` under `set -e`; no other
tracked script relies on one) and that no test covered a pose box replacing an
EXP-0051 box. The image was rebuilt and every EXP-0069 run repeated. Clean rounds:
still zero.

Review round 21 (EXP-0066 to EXP-0069, on `f8c7b25`): the code reviewer found two
beret pixels past a braid still green in `C62C` (sixteen EXP-0051 overlays are now
corrected; the README lists the 25 frames whose small green patches stay). The records
reviewer found that human `+0xE6` is one higher than the perfect-round count in three
later runs, against the lead recorded in EXP-0066, and a stale `figures.py` hash. The
code settles the rule: both writers add 1 when the winner's life is 144. A logged
replay showed the time-over writer running twice in one round. The scripts reviewer
found that `check_banks.py` ignored the suit colour and that `figures.py … start`
passed when Start was ignored; both now fail. The image was rebuilt and every
EXP-0069 run repeated. Clean rounds: still zero.

Review round 22 (EXP-0066 to EXP-0069, on `15b6c56`): the code reviewer found nothing.
The records reviewer found one wrong range in the EXP-0069 README (2 to 43 beret
pixels, not 4 to 43). The scripts reviewer found that no test noticed a `0.BIN` patch
built from the stock program instead of the merged one; `test_main_applies_the_option`
now covers all five beret and colour patches that chain. No game file changed. Clean
rounds: still zero.

Review round 23 (EXP-0066 to EXP-0069, on `cf32a39`): the records reviewer found
nothing. The code reviewer found that five pixels left of the braid in `C344` are
beret, not sleeve as judged in round 21; its box now covers both sides. The scripts
reviewer found that EXP-0068 `equivalence.py` and its test covered two of the table's
six variants; both now cover all six (732 cases equal, 12 as designed). The image was
rebuilt and every EXP-0069 run repeated. Clean rounds: still zero.

Review round 24 (EXP-0066 to EXP-0069, on `71cb34c`): the code and records reviewers
found nothing. The scripts reviewer found that EXP-0067 `shots.sh` could finish without
its VS or exchange shots, and that tests compared the pack constants with themselves
and did not see whether the grown files are written. The scripts now fail; the tests
hold literals, a digest of the reviewed beret boxes, and a run of the builder's write
loop. No game file changed. Clean rounds: still zero.

Review round 25 (EXP-0066 to EXP-0069, on `08729ba`): the records reviewer found
nothing. The code reviewer found that four frames listed as hiding the beret show some
of it: `CAD0` and `CB28` a triangle of seven pixels between sleeve and hair, red in the
poses before and after, and `D1A0` and `D26C` an edge of three beside the hair. All four
have a box now; `POSE_HIDDEN` is gone. `C590` was looked at again and left: the green
there runs on down her arm. The scripts reviewer found that the EXP-0067 addresses and
colours, the EXP-0068 reds and the `HAIR_SHARE` list could change without failing a
test; they are pinned now. New image `5b4495ae…07cf0663`, all runs repeated. Clean
rounds: still zero.

Review round 26 (EXP-0066 to EXP-0069, on `fdde9aa`): the code reviewer found that
`C590`, stock since EXP-0051, taken for hidden in EXP-0069 and looked at again in round 25, shows most of
the beret: its head is the one of `C54C`. It has boxes along the sleeve's edge now (50
pixels), and `CAD0` and `CB28` lost their last green pixel the same way. Lining up all
heads found no other case. A new script, `held.py`, holds single records on screen; it
showed the five frames of rounds 25 and 26 red. The scripts reviewer found that a wrong
box rule passed all tests, and that the scripts that win to the title accepted a lost
run; both are checked now. The records reviewer found 15 boxed frames that the EXP-0069
README did not explain. New image `68a9f6d4…8e02c7dc`, all runs repeated. Clean rounds:
still zero.

Review round 27 (EXP-0066 to EXP-0069, on `459c215`): the code reviewer found three beret
pixels still green in each of `CABC` and `CB10`, just outside the sleeve's outline, where
they touch the sleeve and so escaped the patch search. A listing of all suit-coloured
pixels that touch the red found one more in each of `D1A0` and `D26C` and nothing else.
The scripts reviewer found that `thrown.py` accepted a run that crashed or froze after
the first throw, that `figures.py … win` accepted a lost match as the name entry, and
that no test covered the pack half of `--winner-beret` or `grow`'s size check; all are
fixed. The records reviewer found a mistyped hash, a wrong run date and a run missing
from the perfect-round counts. New image `4f4b0e64…27679101`, all runs repeated. Clean
rounds: still zero.

Review round 28 (EXP-0066 to EXP-0069, on `e8090b1`): the code reviewer had no findings.
The scripts reviewer found that `figures.py … start` stopped when a shot was due exactly
three frames after the press, and that no test noticed when the grown files were built
from the stock files or P2 got P1's file; both are fixed. The records reviewer found a
wrong run date for `sixth/` and that `C590` was never judged in EXP-0051. The game files
did not change. Clean rounds: still zero.

Review round 29 (EXP-0066 to EXP-0069, on `da73c17`): the code and records reviewers had
no findings. The scripts reviewer found builder faults that no test noticed: the place and
length of the patch blocks, the WINNER cell lists, files written to several sectors, and,
without the disc, options that `cammy()` ignores. `test_patch_bytes.py` now pins every
beret patch by address, length and digest, checked against the EXP-0069 image, and runs
`cammy()` on stubs; 19 such faults were tried and all fail a test. The game files did not
change. Clean rounds: still zero.

Review round 30 (EXP-0066 to EXP-0069, on `1108352`): the code reviewer had no findings.
The scripts reviewer found that no test noticed a wrong overlay position, a wrong beret
rule or a missed record array in the grown files, nor a fault in EXP-0060's HUD beret. The
tests now cover these on synthetic data, and with the disc `test_the_default_build` runs the
builder and compares ten of its files with the EXP-0069 image (`0.BIN` without the ending
art); 25 faults were tried and all fail a test. The records reviewer found that EXP-0067
called three portrait cells without beret pixels beret cells. The game files did not
change. Clean rounds: still zero.

Review round 31 (EXP-0066 to EXP-0069, on `59fa852`): the code reviewer had no findings.
The scripts reviewer found that `test_the_default_build` compared ten of the files the
builder writes; dropping the stage race fix or the option screen patch passed. It now
compares all of them except the ending art's two, and both faults fail it. The records
reviewer found no wrong statement, but several cited save states, dumps and screenshots had
no recorded hash. Each of the four experiments now has an `evidence.tsv`. EXP-0069 also
gives the full commands of its two runs by hand. The game files did not change. Clean
rounds: still zero.

Review round 32 (EXP-0066 to EXP-0069, on `0e2c4a8`): the code and records reviewers had
no findings. The scripts reviewer found that EXP-0066 `e6_trace.sh` exited 0 when it had
logged no write or the fight was not won. It now checks both. The three kept logs pass the
check; a new run (`EXP-0069/e6-r32/`) passes with the same writes, and a run from a
checkpoint outside a round exits 1. The game files did not change. Clean rounds: still zero.

Review round 33 (EXP-0066 to EXP-0069, on `53b4e57`): the code and records reviewers had
no findings. The scripts reviewer found that round 32's check in `e6_trace.sh` proved
little: the script also watches P1's life, which is written between rounds in every won
fight. It now requires a write by `0x0607B818` when a round ended with full life, and says
so when none did. Both replays pass with the same writes as before; with the watch moved
off `+0xE6` the script exits 1 (`EXP-0069/e6-r33*/`). `evidence.tsv` now also lists the
`t-meter.tsv` files. The game files did not change. Clean rounds: still zero.

Review round 34 (EXP-0066 to EXP-0069, on `b25d6b2`): no findings from any of the three
reviewers. Round 35, on the same commit: the code and records reviewers had no findings.
The scripts reviewer found that the check in `e6_trace.sh` took a lost match for a won one
and let one counter write stand for every perfect round. The check is now `e6_check.awk`,
which follows the log round by round, with a unit test. It passes the seven kept good
logs and fails the broken-watch log, a lost match and logs with one round's writes cut. The
opponent check in `shin.sh` could match a life value; it now reads the ID only. The game
files did not change. Clean rounds: zero again, as round 35 had findings.

Review rounds 36 and 37 (EXP-0066 to EXP-0069, both on `2ea4da0`): no findings from any of
the six reviewers. Clean rounds: two in a row on the same commit, which completes the
review of these four experiments. Still open: the ending art's colours (CAM-031, a question
for Colin), throws by the other fighters, a 1 MiB cartridge and a physical Saturn.

## 2026-12-22 — EXP-0070 classic Cammy's ending (CAM-031), EXP-0071 its palettes (CAM-034)

CAM-031 had waited for Colin's answer on whether classic should keep the blue ending
panels. It was implemented without one, as an option that can be turned off. The panels are
recoloured from the tracked art when the image is built, and a stub before the ending's
pack loader picks them by the classic mark. A first recolour also turned the eyes and some
hair red in panel 1 and tinted Bison's cape in panel 3; tighter boxes and saturation limits
fixed both before any image was built. In Mednafen every pixel of the three panels is as
built, for classic (no cart, 4 MiB) and for regular Cammy.

Listing the pack's chunks showed a fault from EXP-0054: palettes of fewer than 15 colours
moved the later ones and 18 bytes went past the buffer. EXP-0071 fixes it as a
second option. The hypothesis that the wrong banks could be seen was not confirmed: the
88 frames of her ending compared are the same with and without the fix.

A Bison run on the fixed image first seemed to differ from the earlier one (811 to 18,681
pixels in most screenshots). The monitor and the lightning flicker, and a screenshot every
60 frames keeps meeting the same phase. Frame by frame from the start of the scenes, 64
screenshots are the same on the EXP-0066, EXP-0070 and EXP-0071 images.

Also seen: 16 black rows under the third panel, for both looks (CAM-035, not started).

Review round 38 (EXP-0070 and EXP-0071, on `b18e699`): two of three reviewers found that three
recipes in the docstring of `build_combined.py` ("reproduces the EXP-0054 / 0066 / 0067
image") had become false, since the two new options default to on. They are corrected, and
each was built as now written: the recorded Track 1 hashes come out. The third found that
the tests did not cover `ending.build()` itself (classic's panels, table entries, the stub's
literal or the whole banks could be dropped, and Bison given Cammy's list, unnoticed) nor the
recolour's hue, saturation and per-panel limits. New tests cover them; 14 injected faults are
all caught. The game files did not change: the default build still gives `1288acc7…946dc699`.
Clean rounds for this change: zero.

Review round 39 (on `27a3462`): the game-code reviewer had no findings. The records reviewer
found one false sentence in the EXP-0070 README: the 255 frames before the ending are not new,
since older runs have them too. The test reviewer found three gaps: panels in
the wrong scene, the saturation limits of panels 1 and 3 (the one that keeps Bison's cape
blue), and `build_combined.py` dropping what the ending step returns or the patches before
it. New tests cover these; 27 injected faults, round 38's included, are all caught. No game
or builder code changed. Clean rounds for this change: still zero.

Review round 40 (on `5ef1280`): the game-code reviewer had no findings again. The records
reviewer found that round 39's count of older runs left out five; the EXP-0070 README now
names one run of each length instead. The test reviewer found faults that the tests missed in
the pack's plane and zero sprite chunk, panel 1's hair ties and the pairing of pictures with
areas. The `ending.build()` test now loads the pack through each fighter's list and reads
back every pixel, pattern name and palette of the panels, for classic, regular Cammy and the
stock banks for `0A` and `18`. 37 injected faults, the earlier ones included, are all
caught. No game or builder code changed. Clean rounds for this change: still zero.

Review round 41 (on `f2b5a70`): the game-code reviewer had no findings. The records reviewer
found an old false comment in EXP-0054's `ending.py` (Bison's list reads the whole pack, not
six chunks); corrected. The test reviewer found that the recolour's shades and hue limit
could change unnoticed. The tests now hold checksums of the recolour of a synthetic picture
for each panel, and of the three files `ending.build()` makes from synthetic ones. 51
injected faults, the earlier ones included, are all caught. Only a comment changed in the
builder's code, and the default build still gives `1288acc7…946dc699`. Clean rounds for this
change: still zero.

Review round 42 (on `8a1e6c1`): the game-code and records reviewers had no findings. The test
reviewer found that no test ran the builder without options, so that either new option could
become off by default unnoticed, and that `--ending-palettes off` was not tested for regular
Cammy's palettes. New tests cover both. A docstring in `classic_art.py` now names panel 1's
hair ties. 57 injected faults, the earlier ones included, are all caught. The default build
still gives `1288acc7…946dc699`. Clean rounds for this change: still zero.

The first push of round 42's fixes (`30af62f`) said that 57 injected faults were caught when
one still survived; `d3fb0f6` corrected the test, and all 57 are.

Review rounds 43 and 44 (EXP-0070 and EXP-0071, both on `d3fb0f6`): no findings from any of
the three reviewers in either round. Two consecutive clean rounds, so the review gate for
this change is met. Optional remarks were left as they are: unit tests do not cover the
Pillow part of `panel_tiles()`, its colour conversion or three error guards, nor the order of the
builder's three panel files; a rebuild shows a fault there in the Track 1 hash.

Colin's decision (2026-12-22): classic Cammy's ending keeps the recoloured panels, so
`--classic-ending on` stays the default (CAM-031). Only the records changed.

## 2026-12-22 — Ending stills on the Mac and their art style (EXP-0072, ART-002)

Colin asked whether the ending images are fully extracted and the art style
profiled. Neither was: EXP-0063's outputs were only on the Windows machine and
no style record existed. He chose a Mac re-capture without Cammy's ending.

[EXP-0072](research/experiments/EXP-0072/README.md): the EXP-0063 scripts, made
portable through `ENDINGS_EVIDENCE`, ran with the macOS Beetle Saturn libretro
core. All 18 endings reached the credits with EXP-0063's unique-frame counts.
`profile.py` measured the 86 crops (D-087).

Rejected on the way: a crop-edge check that compared the columns just outside
each window flagged every still, because the backdrop is not uniform there; it
was dropped and the crops were reviewed by eye. A first-fit count of 15-colour
banks is kept in `style.csv` only as an estimate: the composed screen mixes
layers, so it is not the pack's bank count.

Found while measuring: Rose 01 (frame 300) and Adon 02 (frame 900) were fade
frames. Rose moved to 303, the first frame after the fade-in. Adon's kick shows
only during a white flash, so it moved to 899, the faintest frame. A scan for
clean frames unlike every pick showed pans and animation states outside the
curated set (listed in the experiment). No image byte changed; no emulator
sound was output.

## 2026-12-22 — Ending pictures decoded from the packs (EXP-0073, ART-003)

[EXP-0073](research/experiments/EXP-0073/README.md) decodes the pattern pages
and all 350 sprite layout records of the 18 stock endings and fits them to the
EXP-0072 stills: 57 of 86 are reproduced pixel for pixel from disc data, 65 at
99% or more (D-088). No image byte changed and no emulator ran.

Rejected or corrected on the way:

- A sequential parse of a layout block stopped at the third record of
  M. Bison's block: type `00` and `02` records carry four more bytes than
  their count gives. A header scan (pointer inside the block, type low byte
  `00`/`02`/`04`/`06`, body parses) replaced it.
- "Type `18pp`" in EXP-0053's `layout.py` is type `04` or `00` with palette
  `0x18` in the high byte.
- Hypothesis: mismatched backgrounds use a VDP2 colour RAM offset. Disproven:
  no offset 0–7 reproduced Dan's third scene. Their palettes are loaded from
  `ENDING.Z` by the scene routines.
- Hypothesis: the pages hold pictures as 8x8 cells or one-page planes too.
  Not supported: those readings added no match beyond page 0's backdrop.
- Hypothesis: unmatched skies and floors are shaded line by line at run
  time. Disproven: each index showed one colour, equal to the pack's. The
  matcher had dropped banks partly hidden behind sprites; the pack's palette
  is now the default and only other banks are searched for.

## 2026-12-22 — Dan's ending drawn from his scene routine (EXP-0074, ART-004)

[EXP-0074](research/experiments/EXP-0074/README.md) reads Dan's scene routine
and the picture object table and draws his three scenes from `0.BIN`,
`ENDING.Z` and his pack alone: each equals its captured still pixel for pixel
(D-089). No image byte changed.

Rejected or corrected on the way:

- Hypothesis: the VDP1 command list shadow in work RAM (near `0x06056358`)
  can be read in order as a frame's sprites. Disproven: it is a pool that
  keeps old commands. Six stale tiles at frame 300 gave a wrong origin rule
  (x − 16, y − 64); the tracer no longer logs sprites. The rule in D-089
  comes from object 9's 67 commands in the frame-1490 dump and the pixel
  comparison.
- EXP-0073 listed "table and floor strips" of Dan's third scene as not
  reproduced (84.1%). They are plain NBG0 and sprite pixels: the static
  drawing gives 100%. That was a limit of the fit.
- The object table rule does not explain every fitted record of other
  endings (M. Bison's `00D0` sits 32 right and 72 up of it). Not followed up:
  one routine for this experiment.

## 2026-12-22 — Ken's ending drawn from his routine; placement tables corrected (EXP-0075, ART-005)

[EXP-0075](research/experiments/EXP-0075/README.md) adds Ken to
`EXP-0074/scenes.py`: six scenes from disc data, five stills equal pixel for
pixel (D-090).

Rejected or corrected on the way:

- EXP-0073's `decode.py` (and EXP-0053's `layout.py`, left as it is) read a
  placement table as "start y, then (dx, cmd)". The drawer reads x, y, tiles
  − 1, then (dx, cmd). The record pictures were right, their place relative
  to the object was not. EXP-0074's offsets (x − 32, 256 − y) were measured
  on Dan's one record and hid the swap; the origin is (x − 16, 240 − y), as
  the code says. `records.csv` changed, `match.csv` did not.
- EXP-0074's note that M. Bison's record `00D0` sits "32 right and 72 up" of
  its table object used the swapped positions. With the fix it is 56 left
  and 16 down; that object is still not explained.
- Hypothesis: Ken's fifth scene shows a picture. Disproven: both planes are
  scrolled to an empty part and the window is black, with no text.
  The capture kept no frame between 2446 and 3048, so the screen did not
  change through that scene.

## 2026-12-22 — All 18 stock endings drawn from disc art and game state (EXP-0076, ART-006)

[EXP-0076](research/experiments/EXP-0076/README.md) reads the register
shadow, palette buffer and object slots at each still's frame and draws the
screen with the EXP-0074/EXP-0075 rules: 86 of 86 stills equal pixel for
pixel (D-091). The other 16 routines were not read.

Rejected or corrected on the way:

- Taking all state from the still's own frame: 67 of 86 equal. The screen
  shows registers and objects two frames late and the palette one frame
  late. Picking the best of three frames per still was dropped for that one
  fixed rule.
- Listing live objects from the pointers at `0x06052D54`: that is the
  free-slot stack, and it drops live objects once slots are reused (Akuma's
  last scene). `scenes.py` reads no RAM, so Dan's and Ken's results stand.
- Drawing every live object: one that has not been queued yet (byte 1 = 0)
  or is in state 2 is not on screen.
- Using the whole part of the y scroll alone: wrong by one row while the
  fraction is non-zero (Ryu's fifth and sixth stills).
- A guessed rule that some objects skip the 16-pixel origin offset, a
  vertical object flip and other byte 12 palette modes: no still needs
  them, so they were removed and `compose.py` stops if one appears.
- EXP-0075's open point on M. Bison's record `00D0`: it is drawn by his own
  object type `34`, not by a table object.

## 2026-12-22 — The stock endings run from their own code (EXP-0077, ART-007)

[EXP-0077](research/experiments/EXP-0077/README.md) runs each ending's scene
routine and object handlers from `0.BIN` and `ENDING.Z` in a small SH-2
interpreter with zeroed RAM. All 86 stills are equal pixel for pixel, and
the register shadow and the changed palette banks equal the game's on all
45,154 frames (D-092).

Rejected or corrected on the way:

- Reading the 16 routines by hand: about 12,000 lines; running them reads
  them exactly.
- Stubbing the fades: 48 of 86 stills. The fades are engine tasks and had
  to run.
- Zero for the random number word: Sodom's type `2E` and Birdie's type
  `2D` objects were in other places. The word is `578E` before every ending in these
  runs.
- Skipping a frame whenever the routine left a step before the trace did:
  81 of 86. Waits that do not show in the step number were missed, and
  Ryu's last two stills stayed off. Two counter bytes the game keeps give the frames the
  loop and the scene code ran, and replaced the rule.
- Starting the fade tasks with the routine's first frame: one frame late.
  The loading step starts the first fade and it steps on that same frame.
- Akuma's stored trace log lacked 17 lines. I had first reported that all
  18 re-traces matched the stored logs; that was wrong for Akuma's. Two
  re-runs agree with each other, so the stored log was replaced.
- The stub names `wait`, `screen set-up` and `VRAM copy` for four set-up
  services were guesses; they are now listed as not read.


## 2026-12-22 — Stock ending art profile, M. Bison proportions, and SFA1 catalog (ART-008)

Measured line-weight, hue-ramp and landmark proportions across the 86 stock
Saturn ending stills of EXP-0072 (excluding the project-added Cammy ending)
and wrote the asset-free style and character guide in
[docs/ending_art_profile.md](docs/ending_art_profile.md):

- Across all 86 stills, 1,261 of the 4,096 12-bit `RGB444` colours appear
  (85 of 86 stills use only multiples of `0x10`, peak `#F0F0F0`; 84 of 86 have
  zero `#000000` pixels; median 1-pixel vs. 2-pixel dark-line share 76.8%).
- M. Bison appears in 11 stock stills across 7 endings (`02-Akuma-06`,
  `03-Charlie-01/02/05`, `04-Chun-Li-01`, `08-Birdie-01/04`, `09-Rose-01/05`,
  `0A-M. Bison-01/02`, `0B-Sagat-02`; `0A-M. Bison-03/04` show Ryu in the
  Psycho Drive). Orthographic front (`09-Rose-05`, face width `FW = 44 px`,
  head+cap height `HH = 61 px`), 3/4 (`0A-02` `HH = 71 px`, `03-05`
  `HH = 70 px`) and full/mid-frame (`04-01`, `08-01`, `08-04`, `0B-02`) views
  establish consistent construction ratios: flared cap crown `1.48 x FW`,
  ear-to-ear `1.36 x FW`, neck cylinder `1.23 x FW`, jaw corners `0.91 x FW`,
  flat cleft-chin shelf `0.73 x FW`, grin `0.59–0.70 x FW`, bare hand span
  `0.94 x HH` (wrist bracers, never gloves), outer pauldron span
  `4.7–5.1 x FW` (`3.6–3.7 x HH`) with zero vertical neck gap, standing height
  `6.8–7.1 x HH`, and billowing cape span up to `2.1 x` body height.
- Cataloged Colin's newly supplied CPS-2 *Street Fighter Alpha: Warriors'
  Dreams* parent set (`sfa.zip`, Europe `950727`, 7,365,585 bytes, SHA-256
  `77db97d4…d0da8de`) as `SRC-005` in [references/README.md](references/README.md)
  and [references/sfa_roms.tsv](references/sfa_roms.tsv); MAME 0.289 verified
  the set as good with `qsound_hle.zip`.
- Static read of `sfa`'s decrypted 68000 opcode space (`A5 = 0xFF8000`, probed
  from a headless MAME run into ignored `local/scratch/sfa-probe/`) identified
  its ending mode for `ART-009`: `$0(a5) = 0x0002`, `$4(a5) = 0x000A`
  (`0x019F2C`, set at `0x005792`), winning fighter byte `0xFFAE30`
  (`$2e30(a5)`, `00`–`0C`, or `0D` when `0xFF81BF` is non-zero), P1/P2 life
  words `0xFF8440`/`0xFF8840`, P1/P2 fighter bytes `0xFF84A2`/`0xFF88A2`,
  timer `0xFFAE09`, and the 13 character ending routine pointers at `0x01A0F8`
  (`0x0499A4`..`0x04C950`, M. Bison `0A` at `0x04C264`). Stopping before the
  `ART-009` capture pass per Colin's quota checkpoint request.

## 2026-12-22 — ART-009 · EXP-0078

Attract-mode injection stalled. Entering via Coin and Start exposed all
14 Alpha routes and 18 per Alpha 2 region. The expected Cammy appearance
was absent in the European Bison sequence. FF8192 changed dialogue while
the sampled panels stayed identical. Both regions yielded 47 exact RGB444
matches to the 86 Saturn stills. See [EXP-0078](research/experiments/EXP-0078/README.md).

## 2026-12-22 — ART-009 follow-up · EXP-0079

Consecutive sampling alone explains 16 of 39. The apparent Guy 04 flash
difference disappears with phase and vertical alignment. Both regions
produce identical selected RGB444 crops, including Zangief. The Rolento
06 wedge persists and matches five tile differences. [Evidence and
remaining uncertainties](research/experiments/EXP-0079/README.md).

## 2026-12-22 — ART-009 residuals · EXP-0080

Adon’s one-pixel shift left 66 errors until the first fragment was
mirrored. All 17 persistent Birdie pixels belong to visible speed lines.
Earlier capture changed the streak arrangement, but both runs matched
their respective object lists exactly. Map controls isolated Ken's three
foreground dots and Sodom's exposed background. [Experiment](research/experiments/EXP-0080/README.md).

## 2026-12-22 — Cammy ending composition review (ART-010)

Compared the twelve EXP-0054 messages with the regular Cammy captures in
EXP-0070 and the stock art profile. [Proposed cuts and prompts](docs/cammy_ending_prompts.md)
give Bison messages 3–5 and hold the chair until message 6. The erasure
reading is a writing proposal. Local reference packet uses the indexed
Saturn stills in build/endings/stills, EXP-0067 shots/cammy-vs.png and
shots/cammy-fight.png, and the unchanged cammy-2.png. No new game finding,
generated artwork, scene implementation or emulator run.

### ART-010 follow-up — 2026-12-22

Colin chose four pictures. Added the supplied and proposed wording side by
side, with memory loss still a draft. The local four-picture packet adds
EXP-0068 name entry and EXP-0069 throw references for construction and
expression. No change to the three-picture build.

## 2026-12-22 — Cammy art profile (ART-011)

[EXP-0081](research/experiments/EXP-0081/README.md) added SRC-006 and
compared X-Men and Alpha 3 portraits with existing Gold captures. The CPU
fight trials lost. A two-player timeout exposed the victory portrait.
A 60-frame interval missed the portrait, so the final route samples every
frame through the transition. One repeat selected Chun-Li. With host input
providers disabled all ten selected arcade captures reproduced byte for
byte. D-096 records the matched regions. The [profile](docs/cammy_art_profile.md)
keeps the sampled Gold colours separate from a proposed glove ramp.

## 2026-12-22 — Cammy arcade endings (ART-012)

[EXP-0082](research/experiments/EXP-0082/README.md) captured X-Men vs.
Street Fighter and Alpha 3 from assisted clears. Zero opponent life worked
in X-Men. In Alpha 3 zero left the fight running and FFFF stalled at KO.
One life plus attacks advanced the route. A held direction cycled initials
over the portrait in the pilot. Releasing inputs and entering initials
removed that interference. D-097 records the frame comparisons. The
[profile](docs/cammy_art_profile.md) keeps character construction and
colour guidance separate from scene directions and raw measurements.

## 2026-12-22 — Four Cammy prompt packets (ART-013)

Revised the [four prompts](docs/cammy_ending_prompts.md#generator-prompts)
with the ART-012 profile. G1 sets Cammy’s colours throughout. XE2 informs
pain, AE4 the chair shading and AE8 the final face. The chair source stays
unchanged. Checked all twelve attachments against the EXP-0081 and EXP-0082
manifests, Gold still index and chair source digest. Verified numbered
references and ZIP contents locally. No new artwork or game changes.

## 2026-12-22 — Independent prompt review (ART-014)

Reviewed the ART-013 prompts against their twelve attachments, the 86 stock
stills and the three existing panels. Re-measuring the stills reproduced
D-087: median 49.5 colours, 85 of 86 on the RGB444 grid, 84 of 86 without
pure black, median 7 colours a tile. Stills per ending run from 3 to 8,
median 4, which supports four pictures.

Findings. Picture 3 had no stock still and told the generator to follow
`cammy-2.png` closely. That panel has even dark outlines, two tones a
material and large eyes. At 192 × 112 the three panels have mean HSV
saturation 0.54, 0.49 and 0.57, against 0.33 and 0.35 for Bison 02 and 04
(D-098; `Image.convert("HSV")`, mean of the S channel over 255). AE4 and
AE8 are flatter and brighter than any stock Gold ending. The picture 3
prompt asked for the “closed eyes from image 1”, where the eyes are open
and blank. In XE2 a gauntlet covers half of Cammy’s face. G1, AE4 and AE8
were whole screens with other characters and dialogue boxes. Rose 01 shows
a soft pink plume. Bison 04 shows the bolts and the same laboratory.

Changes, approved by Colin. All four prompts end with one identical style
paragraph and name Bison 02 or 04 as the rendering authority. The chair
panel supplies layout only. XE2, AE4, AE8 and Rose 01 are dropped. G1 is
cropped to Cammy and Birdie 04 to its window. Stock references are
enlarged by pixel repetition to a shorter side of at least 448. The
[profile](docs/cammy_art_profile.md) takes its finish from Gold.
`build/cammy-prompts-v3/package.py` checks each source digest, the crop
round trip, the image numbering and the shared paragraph. The enlargement
is untested against the generator. No picture was generated.

## 2026-12-22 — Second independent prompt and reference pass (ART-015)

Audited the ART-014 (`500a165`) prompts, reference PNGs (`build/cammy-prompts-v3`)
and four-panel plan against the 86 stock stills and `EXP-0054/ending.py`.
Four `192 × 112` panels match the stock roster median/mode (7 of 18 endings,
including M. Bison `0A`, hold 4 stills) and fit inside `ENDING0A.PAK`'s
runtime VDP2/CRAM budget (`43,008` of `95,104` free cell bytes before
`0x40000`, `19` of `79` free 16-colour banks per panel; D-099), with
`CAM-035` resolved in code by shortening the final window clip height from
128 to 112 rows.

Style-leakage findings in `v3`:
- Picture 03 attached raw `cammy-2.png` (`1642 × 958`, `113,923` colours,
  `0.0%` RGB444, `sat = 0.493`) in Slot 1 at `4×` the pixel area of the
  rendering authority and left its bolted metal neck restraint collar
  unaddressed in text.
- `01-Gold-Cammy.png` (`464 × 640`, portrait) was `32.2%` `#000000` with 15
  off-grid (`0x0C`-offset) VS-backdrop dither colours, `0.776` foreground
  saturation and a bright `#F01000` glove (`y >= 150` in `G1`). Connected-
  component inspection showed Cammy's upper-body sprite (`(0, 30, 116, 150)`)
  is 100% `RGB444` except for 16 enclosed `#000000` eye-lash/pupil pixels
  (D-099).
- Pixel scales and canvas ratios mixed `7×` (`02-Gold-glass.png`, which still
  contained the second scientist at `x >= 204`), `4×` (`3:2` `Bison 04` and
  portrait `G1`), and `1×` (`cammy-2.png`).
- The shared style paragraph's open-eye / heavy-nose-plane sentence fought
  closed eyes in Pictures 01 and 03, Bison's visor-shadowed pupil-less eyes
  in Picture 02, and smooth female cheek planes, while plain-text `"no pure
  white"` risked greying `#F0F0F0` bolts and floodlight.

Changes, approved by Colin (`build/cammy-prompts-v4`, keeping `v2` and `v3`):
- Slot 1 in all four folders is now a `768 × 448` (`12:7`, `4×`) stock Bison
  still (`Bison 04` cropped `(0, 0, 192, 112)` in 01 and 03; `Bison 02` in 02
  and 04).
- `Gold-Cammy.png` crops `G1` to `(0, 30, 116, 150)` (above the red glove),
  replaces the `6,197`-pixel border-connected VS backdrop with `#303050`
  slate and maps the 16 enclosed `#000000` eye pixels to `#001060` (`4×` =
  `464 × 480`, 25 `RGB444` colours).
- `Chair-layout.png` moves to Slot 3 of Picture 03 as a `192 × 112` (`4×` =
  `768 × 448`) 23-colour `RGB444` blockout (`0.68×` saturation, `#000000` to
  `#101030`), and Prompt 03 explicitly includes the metal restraint collar.
- `Gold-glass.png` crops `Birdie 04` to `(140, 0, 203, 64)` (`4×` =
  `252 × 256`), excluding the second figure cleanly, and Prompt 04 keeps
  slate-lavender laboratory walls outside the green glass for Classic Cammy
  separation.
- Refined the shared style paragraph (`~50` total colours on a 12-bit
  palette, tinted darks, `#F0F0F0` off-white cap, compact features with clean
  skin planes) in [docs/cammy_ending_prompts.md](docs/cammy_ending_prompts.md)
  and aligned [docs/cammy_art_profile.md](docs/cammy_art_profile.md).
  Verified all digests, `RGB444` bounds and ZIP members via
  `build/cammy-prompts-v4/package.py`. No new artwork or game image built.

## 2026-12-22 · ART-016 · Cammy ending candidates

Generated four independent images per prompt from revision `4282ff3` with
the numbered PNGs in each corresponding `build/cammy-prompts-v4/` folder.
Excluded early runs for 01–03 that matched extra reference filenames and
reran them with exact folder selection. No candidate served as an approved
Cammy reference. Verified 16 distinct SHA-256 hashes in
`build/cammy-candidates-v4/SHA256SUMS` and reviewed nearest-neighbour
192 × 112 previews alongside stock Bison 02. The jolt lacks a clear cheek
scar and the final gaze varies. No palette conversion or game changes.

## 2026-12-22 · ART-017 · Scar and trance previews

Kept the v4 originals. Retained local cheek or eye edits from eight image
edits in `build/cammy-v5/source`. Used EXP-0054 `panel_tiles` with 19 banks
per picture (79 divided across four panels), 84 tiles and indices 1–15.
Merged similar colours by weighted squared error to 52 groups, then rounded
to the stock RGB444 grid (44–49 visible colours). Reconstructed all 16
192 × 112 previews exactly from the tile indices and revised RGB555 banks.
Local scripts and hashes in `build/cammy-v5/` accompany the comparison with
unmodified Bison 04, 02, 03 and Birdie 04. No builder or game changes.

## 2026-12-22 · ART-018 · Selected ending in Classic colours

Simulated the EXP-0070 ramps on ART-017’s selected tile data with new
costume masks. Used the lit ramps on 01B and regular ramps on 03C and 04D.
02D matches Alpha pixel for pixel. Excluding the whole bottom collar row
left 16 colours in tile 53 of 03C. Keeping the blue fabric in the costume
mask while excluding the metal resolved it. In `build/cammy-v5/classic/`,
`node simulate.cjs && node test.cjs && node sheet.cjs` verified the four
192 × 112 previews against their RGB555 banks on the RGB444 grid, 19 banks
per panel and at most 15 visible colours per tile. No game changes.

## 2026-12-22 · CAM-036 and CAM-035 · Four-panel Cammy ending

[EXP-0083](research/experiments/EXP-0083/README.md) integrates 01B, 02D,
03C and 04D for both looks. Reusing the second scene’s 112-row window
eliminated the 16 black rows below the final picture. The twelve corrected
messages retain their wording and duration, grouped 2/3/4/3. The default
image matched all eight native previews after decoding from disc.

Mednafen 1.32.1, P1, CPU life and timer assistance, no continues. Alpha
and Classic each cleared Arcade without a cart and with 4 MiB. All four
runs showed the pictures and messages in order (161 full picture matches)
and returned through credits and ranking to title. The no-cart Bison
control also returned to title and 64 replay frames matched EXP-0071.
No SH-2 exceptions logged. Physical Saturn remains untested. The
three-panel control rebuilt EXP-0071 Track 1 byte for byte.

## 2026-12-22 · QA-004 and QA-005 · Full 0.1.0 rebuild on macOS

[EXP-0064](research/experiments/EXP-0064/README.md#macos-rebuild--2026-12-22)
rebuilt the release from the six pinned inputs in a fresh clone. Track 1,
patch and ZIP matched the 2026-12-07 originals byte for byte, and the four
decoder faults and prototype conflict behaved as expected. The first run
stopped at `build` because the `sor_collection_saturn` sector encoder was
an undocumented dependency. The release guide now names it and the wrapper
checks for it before building. No game changes.

## 2026-12-22 · REL-003 · 0.2.0 release candidate

Colin chose a new version over releasing 0.1.0.
[EXP-0084](research/experiments/EXP-0084/README.md) packaged the default
build unchanged as 0.2.0. The round trip and Mednafen checks passed, after
repeating legs that stopped on a 30 s host wait or a missing old image.
Reviewing the screenshots found a cosmetic defect that earlier audits
missed: Classic Cammy's figure is blue and purple until the first fight.
It has been in builds since EXP-0061. Filed as CAM-037 and listed in the
release guide. Nothing was published.

## 2026-12-23 · CAM-037 and REL-003 · Classic Cammy's small figure

Colin asked for the CAM-037 fix before release.
[EXP-0085](research/experiments/EXP-0085/README.md) confirmed the EXP-0059
lead with one RAM poke: its map change also caught the select screen's
confirm pose. EXP-0084's guess that the red bank was merely unfilled was
incomplete. The pose should never have used that bank. Restoring the old
dispatcher would have left a green beret, so the pose got its own beret cell.
The two-player check then found a second fault from EXP-0056: a wait on a
flag that the background sets every frame. Both are fixed and 0.2.0 was
rebuilt, repackaged and rechecked. Nothing was published.

## 2026-12-23 · CAM-021 · Six colours for both Cammys

Colin chose the SSF2 set for Classic and Alpha 3's for Regular.
[EXP-0086](research/experiments/EXP-0086/README.md) added them behind
`--colours`, then turned them on by default at Colin's request. 0.1.0 and 0.2.0
still rebuild byte for byte. The first plan, longer
palette tables, was dropped because other screens index them by the stock
variant. The choice has its own byte instead. Two faults were found by looking
at shots: a PC-relative load in a delay slot gave P1 the other beret, and a
beaten human's slot reads as a CPU's, which dimmed the continue figure in blue.
Stock's exchange pack also has no lime for Cammy, so she talked in blue.

## 2026-12-23 · DRA-001 · Is Dramatic Battle feasible?

Colin asked for a feasibility study first.
[EXP-0088](research/experiments/EXP-0088/README.md): the mode is not hidden in
Saturn Gold, whose engine has two fighter slots. It looks feasible with 4 MiB,
in stages that can each stop the work. Rejected on the way: `0x0604FD84` is an
effect pool, not a third slot, although it sits exactly one slot after P2.

## 2026-12-23 · DRA-002 · A third fighter's code from the cartridge

Colin approved stage 1. [EXP-0089](research/experiments/EXP-0089/README.md) ran a
third, undrawn Cammy from the 4 MiB cartridge in four fights. The game kept full
speed, so the stage passes in Mednafen. Mednafen's default free instruction
fetches would have hidden the cost, so its full cache mode was used. The guess
that new poses cause the heavy frames was only partly right. In the one profiled,
the main CPU was waiting for the second CPU to unpack artwork.

## 2026-12-23 · REL-004 · 0.3.0 release checks

[EXP-0087](research/experiments/EXP-0087/README.md): the 0.3.0 candidate passes
the same Mednafen set as 0.2.0, plus Training with chosen colours. The first
Training script confirmed the default dummy by accident; the fixed one shows two
Cammys in their own colours. No console run.

## 2026-12-23 · DRA-003 · Drawing a third fighter

Colin approved stage 2. [EXP-0090](research/experiments/EXP-0090/README.md) drew
a third Cammy in four fights at full speed in Mednafen. Unpacking her artwork on
the main CPU missed a frame, and doing it on the second CPU within the frame left
as little as 2.5% spare, so she is shown one frame late. Two colour banks that
looked free were rejected: one is the fire effect, the other P2's super meter.

## 2026-12-23 · DRA-004 · A third fighter in contact

Colin approved stage 3. [EXP-0091](research/experiments/EXP-0091/README.md) let
the third fighter hit, be hit, push and throw, and rounds were won and lost by
both sides in Mednafen. Two of EXP-0090's choices were wrong: its sprite memory
held effect graphics and its colour bank was a stage's. The first version also
hung after some losses, because the winner poses only when the fighter it is aimed
at lies still. The short tests passed by luck; a round from full life showed it.

## 2026-12-23 · DRA-005 · Whole matches with three fighters

Colin approved stage 4. [EXP-0092](research/experiments/EXP-0092/README.md) ran
whole matches with two humans, and with one human and a CPU partner. The plan's
second life bar was wrong: the arcade's partners share one. Longer runs also
showed that stages 1 to 3 had put their code in the game's drawing-command list,
which one lost round overwrote. "Zero in every sampled fight" had not meant free.
Moving the code to the cartridge fixed the crash but cost frames, so it went to
other work RAM. Some input tests were void because emulators that had crashed no
longer took key presses; they were repeated on new ones.

## 2026-12-23 · DRA-006 · Dramatic Battle on the disc

Colin approved stage 5. [EXP-0093](research/experiments/EXP-0093/README.md) made
the mode a Mode Select row that needs 4 MiB. It borrows Akuma Mode's flow by
giving its flag a second value. The first complete build played Dramatic Battle
well and hung Arcade while its first fight loaded: a hook had used a register
that an older patch at the same place relied on. Testing only the new mode would
have missed it. A later "repeat" of that hang was a saved state carrying the old
program. A separate reset in Akuma Mode, seen only with an edited life value, also
happens on 0.3.0; EXP-0094 explains it.

## 2026-12-23 · DRA-006 follow-up · The Akuma Mode reset was our own edit

[EXP-0094](research/experiments/EXP-0094/README.md) traced the reset to the life bar.
The test driver had refilled Ryu's life but not the trailing end of his bar, and the
stock code then reads past a table. The original disc resets under the same edit, and
no value crossed in some 13,000 bar draws in play. The first probe had
said "no exception" because it started after the reset. No release change.

## 2026-12-24 · REL-005 · 0.4.0 with Dramatic Battle

[EXP-0095](research/experiments/EXP-0095/README.md): Colin asked for 0.4.0 with
Dramatic Battle on. The candidate passes 0.3.0's Mednafen set and plays the new mode
from a cold boot. One no-cart run failed at first because the test script counted the
dimmed row as a stop for the cursor. No console run.

## 2026-12-24 · CAM-026, CAM-038 · Player 2 Arcade and the air guard

[EXP-0096](research/experiments/EXP-0096/README.md) played both Cammys through Arcade
with pad 2 only on the 0.4.0 image. The rival, Shin Akuma, Bison and endings are right.
One fault showed: Classic's beret is green on the map between fights, because the code
there tests P1's mark. It is open as CAM-038. Classic cannot guard in the air and Alpha
can, as designed.

## 2026-12-24 · CAM-038 · Player 2's map beret, and 0.4.0 again

Colin asked for the fix and a rebuild. [EXP-0097](research/experiments/EXP-0097/README.md):
the map uses one sprite base for both sides, but the draw code still holds a pointer into
the figure's own fighter file, which gives the side in four instructions. The rebuilt
0.4.0 passes the release set, now with Arcade as player 2. No console run.

## 2026-12-24 · DRA-007 · A different fighter as the partner

Colin asked for three separate characters. [EXP-0098](research/experiments/EXP-0098/README.md)
loads the partner's artwork and code beside P1's and runs the game's own round setup for
the third slot. Ryu and Ken won a whole match, and four pairs ran in Mednafen. The first
version swapped tables for two of the four kinds of object, and Chun-Li's first special
move reset the console. Zangief with Rose runs slower than with a copy, cause open. No
release has it yet.

## 2026-12-24 · DRA-008 · Separate life for each partner

Colin chose the *Alpha 3* bar: two lives, one bar showing whoever was hit last, and both
names. [EXP-0099](research/experiments/EXP-0099/README.md) adds them. Three faults showed
up only when a partner fought on alone: no hit did damage once P1 was out, the bonus
after the win was 6,553,500 points, and the partner's name broke in round 2. The last was
first blamed on the win marks and "fixed" by moving the name, which did not help. The
letters it was unpacked from are only in memory while the fight loads.

## 2026-12-24 · DRA-009 · Eight fights in Dramatic Battle

Colin chose P1's Arcade opponents over a fixed set. The stock game already picked them
behind the mode; four bytes made it stop after one. [EXP-0100](research/experiments/EXP-0100/README.md)
sets them as Arcade does. Ryu with Ken and Bison with a copy each finished eight fights in
Mednafen. Clearing the first byte alone would have let pad 2's Start call a challenger,
and Ryu with Ken against Ken first showed two red Kens; both are fixed.

## 2026-12-24 · DRA-010 · Choosing the partner

The stock select screen now takes two picks from P1 in Dramatic Battle: a fighter, then a
partner ([EXP-0101](research/experiments/EXP-0101/README.md)). The first try took over
after a pick had blinked, but the portrait had stopped following the cursor by then;
taking the press itself works. Trying every partner found that Guy crashed the game, a
fault EXP-0098's fixed partner had too. The first fix looked for the partner in one more
field of every object, which crashed Rose with Guy, because another kind keeps other data
there; it is now for Guy's afterimages only. Classic Cammy as the partner also recoloured
P1, which is fixed.

## 2026-12-24 · REL-006 · A 0.5.0 test disc

Colin asked for a test disc with the eight fights and the partner pick. The builder's
`--dramatic course` makes it, byte for byte EXP-0101's last build, and `on` still gives
0.4.0. The other modes pass their checks
([EXP-0102](research/experiments/EXP-0102/README.md)). It has no patch or package yet.

## 2026-12-24 — Archive and cleanup

At Colin's request, everything under `build/` and `local/evidence/` was copied to
`Alpha2GoldUltimate-Saturn-2026-12-24-archive` on the homelab, and the old build images
were then removed here. The Mac went from 35 to 84 GiB free.

| Bundle | Entries | File bytes | Tar SHA-256 |
| --- | ---: | ---: | --- |
| `builds-0027-0087.tar.zst` | 17,769 | 31,947,575,677 | `6b0e69fa…d375` |
| `builds-0093-0101.tar.zst` | 1,105 | 22,006,224,130 | `b7eba666…200c` |
| `research-evidence.tar.zst` | 298,627 | 15,817,188,288 | `e00b24b9…7dab` |
| `project-notes.tar.zst` | 237 | 16,312,873 | `8d04b929…aa2b` |

The method is 2026-12-18's, with `zstd --long=31`, which suits near-identical images:
the 54 GB of builds take 3.4 GB. Every path, size and hash matched on the server, a
restored 0.4.0 Track 1 matched `d1b778ab…15078`, and the sources were unchanged just
before the removal. Removed: `build/` for EXP-0061, 0065 to 0071, 0083 to 0087, 0093,
0095, 0096, 0098, 0100, 0101 and EXP-0097's scratch folders. The checkout keeps
`build/release`, EXP-0097's `release` and `release-files`, EXP-0102, the smaller build
folders and all of `local/`. Scripts that name a removed image need it restored first.

## 2026-12-24 — Opening lines in Dramatic Battle (DRA-011)

Each opponent now says a line before the fight, on the game's own talk screen
([EXP-0103](research/experiments/EXP-0103/README.md)). Two ways of showing the opponent's
portrait were rejected: the first had the wrong colours, and the second had the right
colours on another fighter's picture, because a talk file holds only three opponents.
What works is making the opponent the talk's human while it loads and is set up.
All 18 lines were seen. It is a build option and is not on the 0.5.0 disc.

One test run after a continue got Sodom as the partner where the script had asked for
Sakura. The script's keys come from the host and can be late, and down and right together
from Sakura is Sodom. The game picked the fighter under the cursor in 50 of 50 tries, 1
to 25 frames after a move, so this is put down to the script. It was not reproduced.

## 2026-12-24 — A 0.6.0 test disc (REL-007)

Colin asked for a disc with the opening lines. The builder's `--dramatic talk` makes it,
byte for byte EXP-0103's last build, and the other modes pass their checks
([EXP-0104](research/experiments/EXP-0104/README.md)). It has no patch or package yet.
It was then moved to the homelab, `Inbox/Archives/Alpha2GoldUltimate-Saturn-2026-12-24-v060-test`
in File Browser, to be fetched from another machine.

## 2026-12-24 — The first console run of Dramatic Battle (DRA-012, CAM-039, CAM-040)

Colin played the 0.6.0 test disc on a Saturn. The mode, continuing and the ending worked,
and a list of faults came back. Eight are fixed in Mednafen
([EXP-0105](research/experiments/EXP-0105/README.md)); most had one cause, that the game
asks a question of its two slots and the third is not one of them.

The horizontal lines with Rose and Zangief were not reproduced. The idea that Zangief's
poses do not fit in the partner's 32 tiles was rejected for his normal moves: the cache
refused none in 500 frames.

The several Bisons on the select screen are the press count wrapping at six, noted in
EXP-0047 and missed in EXP-0062, which looked for stale colours
([EXP-0106](research/experiments/EXP-0106/README.md)). Cammy's ending now gives each
message 5.9 seconds. Her mid-boss at the fourth fight follows the stock rule.

## 2026-12-24 — The partner's own voice (DRA-013)

There is no room in sound memory for a third fighter's voices, but a round's length of
room is free in the announcer's bank: the round numbers are heard only before a round.
The partner's clips now go there one at a time from the cartridge, and the numbers are
put back at the next round's setup ([EXP-0107](research/experiments/EXP-0107/README.md)).
In a recording, Ken's calls match his clips and not Ryu's. The first plan, to shrink the
whole bank to three quarters of its sample rate, was not needed.

The assisted course stopped once at a knockout. The driver had given the beaten opponent
a point of life back in the frame before the game saw the knockout; 0.6.0 stops the same
way when that is forced. [play.py](research/experiments/EXP-0093/play.py) no longer does it.

## 2026-12-24 — A 0.7.0 test disc and the showcase page (REL-008)

The normal builder makes EXP-0107's last test build byte for byte, so that build's runs
count for the disc ([EXP-0108](research/experiments/EXP-0108/README.md)). It is on the
homelab in `Inbox/Archives/Alpha2GoldUltimate-Saturn-2026-12-24-v070-test`.

The showcase page now marks Dramatic Battle as in testing, says that no patch is
published, and reports the 0.6.0 console run. Its logo had white left in the gaps
between letters: only white joined to the edge was cleared. The game shows the logo over
two backdrops, and the pixels that differ between them are the backdrop.

## 2026-12-24 — Patches for every version (REL-009)

0.5.0 and 0.6.0 were rebuilt from their own commits, byte for byte, and packaged with
0.7.0. All seven patches gave their recorded disc from a fresh copy
([EXP-0109](research/experiments/EXP-0109/README.md)). Colin asked to publish them as
history. They are pre-releases, since the project is still being tested on hardware.

## 2026-12-24 — The faults of the 0.7.0 console run (DRA-015, REL-010)

The partner's voices replaced the announcer's round numbers until the next round's setup,
but with an opening line the partner's entrance comes between that setup and "Round 1".
Ken has no voice in his entrance, so testing with him alone hid it. The numbers now come
back when a round call is asked for. The partner was also drawn over the win quote, and
the wait for a super combo's finish missed the fighters' files that call it themselves
([EXP-0110](research/experiments/EXP-0110/README.md)). A 0.7.1 test disc has the fixes. It also takes 3 seconds
off the last panel of Cammy's ending (CAM-041), which is held longer than the others by
Bison's routine and not by the music.

## 2026-12-25 — The older Alpha 2's gallery runs in Gold (GAL-001)

Colin supplied the 1996 Saturn Alpha 2 disc. It has all 100 gallery pictures, and Gold's
leftover viewer shows them ([EXP-0111](research/experiments/EXP-0111/README.md)). Adding
them as 100 files would pass the 460 files that Gold's CD library can list, so they are
one file, and the viewer finds each picture inside it. The gallery was never an unlock in
the older game: its menu row is always there. D-129 had the file names wrong, by reading
two digits where the viewer writes three; it is corrected. No menu row opens the gallery
yet, and nothing was run on a console.

## 2026-12-25 — A GALLERY row on Mode Select (GAL-001)

Colin chose a ninth row. Ten lines of text do not fit on the screen, so the heading went
and the rows kept their spacing. All nine rows open, and the cursor still passes over
Dramatic Battle without 4 MiB ([EXP-0112](research/experiments/EXP-0112/README.md)).
Sending EXIT straight to Mode Select was tried and rejected: the game stopped on NOW
LOADING. It leads to the title screen, as in Capcom's viewer.

## 2026-12-25 — The 0.7.2 test disc (REL-011)

0.7.1 with the gallery, on the homelab in
`Inbox/Archives/Alpha2GoldUltimate-Saturn-2026-12-25-v072-test`
([EXP-0113](research/experiments/EXP-0113/README.md)). It replaces 0.7.1 for the next
console check. It has no patch: one would carry the pictures of another disc.

## 2026-12-25 — The faults of the 0.7.2 console run (DRA-016)

Colin's console run: the gallery works and the sound is clean, but "You win" was sometimes
missing, a throw of the partner ran too fast, the partner lost their colours in the pause
menu, and classic Ken stood still as the partner. All four are fixed in Mednafen
([EXP-0114](research/experiments/EXP-0114/README.md)).

Colin suspected that the throw speeds up when P1 does something. It does so whatever P1
does. The suspicion that the partner's own win voice cuts "You win" off was rejected with
a recording. The first pause-menu fix missed the button page's small text, which took the
partner's colours; the second covers it.

## 2026-12-25 — An AI for partners without one, and three more faults (DRA-017 to DRA-019)

The classic versions, Cammy and Evil Ryu have no CPU scripts, so they now have an AI that
plays a pad ([EXP-0115](research/experiments/EXP-0115/README.md)). The super meter shows
for a classic P1 with a modern partner. Colin also reported Bison's projectile in Ken's
colours, a partner recoloured by an opponent of the same fighter, and Ken's losing cry
after Bison fell last. All are fixed in Mednafen.

The first build with five colour rows a fighter was wrong: the table had grown into the
partner's artwork, which loads after it, and Bison came out in random colours. Unit tests
did not see it, a picture did. The table has its own place now and the build checks the
size of what is left.

The second had a shot in flight turn dark in the pause menu: the free row was picked from
saved fights, none of them paused. The row is another one now.

## 2026-12-25 — The 0.7.3 test disc, and tearing (REL-012, DRA-014)

0.7.3 has DRA-016 to DRA-019 and is on the homelab
([EXP-0116](research/experiments/EXP-0116/README.md)).

Colin reports tearing on a console, most on Sakura's stage, that stops in a pause. The
first idea, the line scroll table that is copied in late frames too, is a real fault, but
pictures show a few pixels only, so it was not accepted as the cause. The second idea, slow sprite
drawing, was rejected: it ends by line 109 of 240. Two frames were cut off all the same,
and that led to a race in the stock line count, which freezes the fighters for a frame
while the background moves. Both faults are fixed
([EXP-0117](research/experiments/EXP-0117/README.md)). Only a console can say whether
this was it.

## 2026-12-26 — The 0.7.4 test disc (REL-013)

0.7.3 with the two fixes for tearing, on the homelab
([EXP-0118](research/experiments/EXP-0118/README.md)). It replaces 0.7.3 for the console
check. Arcade was checked too, because the fix of the line count is in all modes.
The course seemed to show the game running too fast with the line scroll fix; that was
rejected: the tool logged some loops twice, and is corrected.

## 2026-12-26 — The faults of the 0.7.4 console run (DRA-014, DRA-020 to DRA-022)

Colin's video settled what "tearing" means: single lines of broken dots, which is colour
memory written while the picture is drawn. The faults of EXP-0117 were real but not this.
Our own code delayed the stock colour copy; the order is changed
([EXP-0119](research/experiments/EXP-0119/README.md)).

Rejected on the way:

- To stop P1's slot from filling the meter: M. Bison's hits are booked there too.
- The voice bank lost after a continue: it is only loaded when the partner first speaks.
- "The partner's voice is asked for, so it works": the driver dropped it. Only a recording
  showed that. The first runs also pressed kicks for Shoryukens and logged cries of pain.
- Cammy's cloak in colours from the wrong place in the table: true once it is thrown, but
  the worn cloak took the stage's row.

## 2026-12-26 — The 0.7.5 test disc (REL-014)

0.7.4 with the fixes of EXP-0119, on the homelab
([EXP-0120](research/experiments/EXP-0120/README.md)). It replaces 0.7.4 for the console
check.

## 2026-12-26 — An opponent thrown by the partner (DRA-023)

Colin's run of 0.7.5: no strips so far, and one new fault. An opponent thrown by the
partner was placed by P1's throws, up to 142 pixels off, and the camera went after them.
Now they move with the partner, whose table is in place then: right on every frame looked
at ([EXP-0121](research/experiments/EXP-0121/README.md)). In Mednafen only.

## 2026-12-26 — The 0.7.6 test disc (REL-015)

0.7.5 with the fix of EXP-0121, on the homelab
([EXP-0122](research/experiments/EXP-0122/README.md)). It replaces 0.7.5 for the console
check.

## 2026-12-26 — "Ultimate" on the title screen (ULT-001)

Three mock-ups for Colin ([EXP-0123](research/experiments/EXP-0123/README.md)); no disc byte
is changed. Rejected on the way: that "GOLD" is only a sprite. With its tiles blank it stayed
on the screen, because the background has it too.

## 2026-12-27 — "Ultimate" on the title and in the credits (ULT-001 to ULT-003)

Colin chose option C. It is built behind `--branding ultimate`
([EXP-0124](research/experiments/EXP-0124/README.md)); the loading screen has a mock-up
that waits for approval ([EXP-0125](research/experiments/EXP-0125/README.md)).

Rejected on the way: the word in the sprites alone, over a cleaned background. The title
over the fire does not draw the sprites, so it had no word.

Corrected: the 0.7.6 check said that Ryu's Dramatic Battle course showed the credits. It
does not; our own hook skips them.

Later that day Colin approved the loading screen, and it is built too (ULT-002). It needs 65
tiles where 58 are free; seven cells of bare stone share stock tiles instead of growing the
file.

## 2026-12-27 — The 0.7.7 test disc (REL-016)

0.7.6 with the "Ultimate" name, on the homelab
([EXP-0126](research/experiments/EXP-0126/README.md)). It replaces 0.7.6 for the console
check.

## 2026-12-27 — Lt. Linn Kurosawa feasibility, visual comparison and roadmap (LIN-001 to LIN-010)

Colin asked to plan adding Lt. Linn Kurosawa (*Alien vs. Predator*, CPS-2) to Saturn *Alpha 2
Gold* and supplied `avsp.zip` (`SRC-007`, `10,447,343` B, SHA-256
`b427b63e7878522ce065a0b5b44ad9ca72ae6e39fa803e96ddda28ed305651ea`) and `mvsc.zip` (`SRC-008`,
`22,699,761` B, SHA-256 `6f63627cc37c554f74e8bf07b21730fa7f85511c7d5d07449850be98dde91da8`),
copied to ignored `local/references/arcade/` and cataloged in
[avsp_roms.tsv](references/avsp_roms.tsv) and [mvsc_roms.tsv](references/mvsc_roms.tsv).

Fact-check and initial read-only inspection (no disc byte changed):

- `mvsc` contains **no official Linn Kurosawa sprite** (licensing kept her out of official
  crossovers; kept only as a pose/effect reference). *Alpha 2 Gold* itself already contains
  her official cameo sprite on Ken's yacht stage (`STAGE01.PAK` / `ST01.Z`).
- Decoded `avsp.zip` (64-bit `unshuffle` on `avp.13m/15m/17m/19m`, byte-swapped 68000 ROMs,
  P1 `pal 03` at `0x100060` converted to Saturn RGB555). Her standing idle (`0x16F0F4`,
  tile `0x2000`, `6×4`) measures **`55×80 px`** against Saturn Chun-Li `04` (`90×86 px`),
  Sakura `0D` (`76×87 px`), Cammy `1E` (`72×89 px`), and Dan `0C` (`66×94 px`). `avsp`
  already provides crouch frames (`0x16F606`, `0x16F6A2`, `0x16F808`), a low katana slice
  (`0x16F6C8`), flying knee (`0x16FBE0`), and standing/kneeling/angled pulse pistol frames
  (`0x170C76`, `0x170D5A`–`0x170DB2`, `0x170E5A`). Local side-by-side comparison PNGs and an
  offline wipe viewer were saved in ignored `build/linn_preview/` and
  `build/visualizations/linn-gameplay-comparison.html`.
- Disassembled Chun-Li's `PL040.Z` (`0x060A2C00`) vs. `PL041.Z` (`0x060BFC00`): `87,319` B
  each inside a `118,784`-byte (`0x1D000`) slot (**`31,465` B free contiguous tail**),
  `1,129` exact `+0x1D000` relocated pointers, 44-entry dispatch table at `+0x8F14`,
  `shots[4]` *Kikouken* handler at `0x060A5AE8` (range timer `0x060B1450`, speed table
  `0x060B1444`), and `shots[21]` *Kikoushou* handler at `0x060A5C5C`.

Colin's locked rulings for the master plan
([2026-12-27-linn-kurosawa-roadmap.md](docs/superpowers/plans/2026-12-27-linn-kurosawa-roadmap.md)):

- **Hardware target:** 4 MiB Expansion RAM required (`0x24FFFFFF == 0x5C`, clean refusal without 4 MiB).
- **Visual target:** Option A2 (`1.125×` *AvP* → `62×90 px` idle + 1 px `#101018` outline + de-doubling cleanup).
- **Moveset host chassis:** Chun-Li (`04`, `PL040.Z` / `PL041.Z`).
- **Combat kit:** Style 2 — Katana heavy normals + `F+HP` *Quick-Draw Shot*, `QCF`/`QCB`/`DP` specials (*Pulse Pistol* 1/2/3-burst, *Anti-Air Pulse Shot*, *Senkuu Zan*, *Ground Cyclone*, *Flying Knee*), and 3 Supers (*Pulse Barrage / Smartgun Overdrive*, *Hyper Senkuu Zan*, *13th Corps Cyber Rush*).
- **Distribution:** Build-time `--avsp-rom PATH` ingestion; zero `avsp`/`mvsc` bytes in Git or public `SRC-001`-only patches.

Registered `LIN-001` (`READY`) through `LIN-010` (`BACKLOG`) in `TASKS.md`. No experiment is
`IN_PROGRESS`.

Later the same day, the complete specification was codified for a fresh-session handoff:

- Expanded [2026-12-27-linn-kurosawa-roadmap.md](docs/superpowers/plans/2026-12-27-linn-kurosawa-roadmap.md)
  with the collision-free 4 MiB arena (`0x02600000..0x027FFFFF`, leaving Zangief/Rose
  `0x02401000..0x0247FFFF` and Dramatic Battle `0x02480000..0x025AFFFF` untouched), all 44
  `PL040.Z` dispatch pointers (`+0x8F14`), *Kikouken* sub-tables (`0x060B142C..0x060B1454`),
  move-by-move Style-2 kit, mandatory `CPS 15 → Saturn 0` / `CPS 0 → Saturn 1` pixel remap,
  `LINN.PAK` container design for the 460-file CD cap, and per-ID table map for ID `22`.
- Added the turn-key offline TDD execution plan
  [2026-12-27-linn-001-asset-census.md](docs/superpowers/plans/2026-12-27-linn-001-asset-census.md)
  (`EXP-0127`, pure Python stdlib without `PIL`/`numpy`/`mame`), recording the unencrypted Z80
  QSound sample table lead at `avp.01 + 0x08000` (`47` `0x80` PCM padding runs in
  `avp.11m + avp.12m`).
- Cross-linked both plans from `TASKS.md` (`## Start here` and `LIN-001`) and
  [docs/enhancement_plan.md](docs/enhancement_plan.md#playable-lt-linn-kurosawa-4-mib).

## 2026-12-27 — Colin's console run of 0.7.7 (DRA-024 to DRA-028)

Confirmed on a Saturn: no strips, the partner's throws, the "Ultimate" name. Four new faults
of the partner are fixed in Mednafen
([EXP-0137](research/experiments/EXP-0137/README.md)): "Come on" cut off, the colours of M. Bison
in Cammy's salute, a stop at the win quote after it, and the colours of his teleport.

Colin asked whether the partner is meant to be sparing with super combos. It is not: with
full meters it chose one about a tenth as often as the same fighter did as the opponent.
The cause is unknown. Rejected: that a super chosen and not done is a fault of ours.

## 2026-12-27 — The partner spends the super meter (DRA-028)

The CPU's choice of scripts depends on bytes that the game sets for its own two fighters
only, so the partner played the mildest ones. They get the opponent's now
([EXP-0138](research/experiments/EXP-0138/README.md)). Rejected on the way: that the supers
chosen and not done were the fault; they open with a kick or a jump that misses.

## 2026-12-27 — The 0.7.8 test disc (REL-017)

0.7.7 with the fixes of EXP-0137 and EXP-0138, byte for byte the build tested there. On the
homelab, checksums right ([EXP-0139](research/experiments/EXP-0139/README.md)).

## 2026-12-27 — P1's face on the opponents' lines (DRA-029)

Colin ran 0.7.8. Bison's teleport and supers are right and nothing tore on Sakura's stage,
but the line before a fight had P1's picture. EXP-0138 had named a new constant `HUMAN`,
which `dramatic.py` already used for another; the test used the name too, so it passed
([EXP-0140](research/experiments/EXP-0140/README.md)). A test now refuses a constant named twice.

## 2026-12-27 — A black M. Bison who turns red (DRA-030)

Also from 0.7.8: the opponent M. Bison lost his black after a burn. The game restores a
fighter's colours from its own copy, which the mode had not painted
([EXP-0141](research/experiments/EXP-0141/README.md)).

## 2026-12-27 — Evil Ryu and Cammy spend the meter more (DRA-031)

A higher chance alone did nothing for Evil Ryu: our AI sent the last "forward" and the punch
in one frame, which gives a fireball ([EXP-0142](research/experiments/EXP-0142/README.md)).
With his kick super he did twice as many as M. Bison, so his chance went down below the old
one. Rejected: that his supers take only a kick. A control with Ryu failed the same way.

## 2026-12-27 — A cursor for the partner (DRA-032)

The game's own second cursor picks the partner now
([EXP-0143](research/experiments/EXP-0143/README.md)). The first builds froze with some pairs:
the second player's cursor outlived the screen and looped the draw list. Rejected on the way:
that the figure alone was the cause, that hiding the cursor is enough, and that an object was
freed twice. A later build left pad 2 dead in the fights: P1's whole pad record was copied
over pad 2's, and its first long says what is plugged in. Only the buttons are copied now.

## 2026-12-28 — The 0.7.9 test disc (REL-018)

0.7.8 with EXP-0140 to EXP-0143, for Colin's console check
([EXP-0144](research/experiments/EXP-0144/README.md)).

## 2026-12-28 — The 0.7.8 console check closed

Colin confirms what was open but the salute, which they have not met. The runs on 0.7.7 did show
its wrong colours and the stop, twice each, and the fixed build neither, so they are closed on
that ([EXP-0137](research/experiments/EXP-0137/README.md)).

## 2026-12-28 — Linn Kurosawa's art and sounds (LIN-001)

The arcade set has a match for every frame of Chun-Li's file, so the plan's 50 or so new
drawings are not needed to start ([EXP-0127](research/experiments/EXP-0127/README.md)). Two of
the plan's facts were wrong: the four "hit box tables" are tables of animations, and the sound
driver's first write of a start address has an old bank. Open: which guest on Ken's stage is
Linn.

## 2026-12-28 — A builder for Linn's fighter file (LIN-002)

One edited copy of Chun-Li's file can be written for both sides
([EXP-0128](research/experiments/EXP-0128/README.md)). Rejected: the plan's idea that entry
`+0x44` reads the inputs. Entry `+0x40` does, from the game's own motion rows, so no new parser
is needed.

## 2026-12-28 — Linn in a fight (LIN-003)

Linn plays on either side with a 4 MiB cartridge once the debugger marks Chun-Li's slot
([EXP-0129](research/experiments/EXP-0129/README.md)). Rejected: the zeros at `0x0600B92C` as a
place for code. The game clears its flags of loaded files over them.

## 2026-12-28 — Linn's normals, specials and supers (LIN-004, LIN-005)

Her whole list of moves works in Mednafen on both sides and for the CPU, at the stock speed
([EXP-0130](research/experiments/EXP-0130/README.md),
[EXP-0131](research/experiments/EXP-0131/README.md)). Rejected: the sword's reach as the reason
for a second blow that missed (a byte of the hit says how many it may follow), and a crash of
Linn's with two CPU fighters (the test had raised life above the end of the bar, D-117). The
roadmap was wrong on two points: a Custom Combo is HP with HK, and Chun-Li has 35 thrown poses,
not Cammy's 74.

## 2026-12-28 — Linn's sheet, throws and costumes (LIN-006)

Every pose has a picture from the arcade, so no drawing was needed. Seven fighters throw her
without a wrong pose, and six costumes work ([EXP-0132](research/experiments/EXP-0132/README.md)).

## 2026-12-28 — Linn's Arcade story draft (LIN-009)

[Shore Leave](docs/linn_arcade_script.md) proposes Charlie as the rival and places Linn
at the pool ladder in the [verified Saturn capture](local/evidence/EXP-0100/kens/kens2.png)
from EXP-0100. Secondary accounts support the pool guest over the two animated
candidates from EXP-0127. This does not change costume C. Checked text widths and
local references only. Rival placement, timing and in-game rendering remain open.

## 2026-12-28 — Shore Leave references (ART-019)

Compared the [Japanese flyer](https://flyers.arcade-museum.com/videogames/show/1896)
with EXP-0127's opening and select art and redecoded SRC-007 for uniform and blade
frames. The [profile](docs/linn_art_profile.md) records crops and proposed ramps.
The [prompt pack](docs/linn_ending_prompts.md) uses stock Gold rendering references
and EXP-0100's pool capture. Ran `bash tools/linn_references.sh` with FFmpeg 9.0.1.
The local ZIP contains four prompts and 17 numbered PNGs with SHA-256 manifests.
No generated ending artwork or game change.

## 2026-12-28 — Shore Leave panel 2 candidates (ART-020)

Four independent ImageGen calls used the unchanged ART-019 panel 02 prompt
and references 01–05 in order. Originals and SHA-256 manifest are local in
`build/linn-panel2/`. FFmpeg `scale=192:112:flags=area` previews show the
offset stripe most clearly in C and D. Check the apparent second sweep of hair
before approval. No palette conversion or in-game test.

## 2026-12-28 — Linn's voice, weapons and theme (LIN-007)

Linn has 13 clips of the arcade's and the tune of its first stage, at the stock level and
without clipping ([EXP-0133](research/experiments/EXP-0133/README.md)). Rejected: cue `3F`, which
the game refuses, and a fixed address for the call after the voices, which removed Rose's hook.
The game plays a tune's first channel on the right, so the released arcade themes of Gen and
Cammy are mirrored.

## 2026-12-28 — Linn panel 2 action studies (ART-021)

One ImageGen call per concept. Local `build/linn-action/02{A,B,C,D}/` contains
each prompt and its five inputs in order. First two references by concept
were Samurai (Chun-Li 02, Ryu 03), Execution (Adon 03, Ryu 03), Flash
(Guy 04, Ryu 01), Warrior's Soul (Adon 06, Ryu 02). Each used the same
ART-019 AvP face, uniform and blade. Checked FFmpeg area previews at 192 × 112.
A emphasizes expression, D preserves the gate and shows the stolen scan.
No selection, script change, palette conversion or game test.

## 2026-12-28 — Linn 02B redraws (ART-022)

Four ImageGen runs share five ordered files. Gold Bison 02, Charlie 01 and
Chun-Li 02, Adon 03 and Ryu 03, AvP face and idle, then the grey ART-021
Execution guide. Local `build/linn-redraw-prompts.zip` preserves prompts,
inputs and comparison instructions. `build/linn-redraw-full.zip` adds originals,
area previews, RGB444 proofs and two untouched stock controls. Verified both
archives. Proofs have 48/45/50/46 colours. Only B kept the dark gloves.
C shows the clearest contact. Review the grip and exaggerated blade width
before selection. No professional blind test, game build or approval.

## 2026-12-28 — Linn impact variants (ART-023)

Four ImageGen calls used ART-022 A/C/D proofs, Bison 02 and AvP art.
Verified local `build/linn-impact-{prompts,full}.zip` archives. Compared four
192 × 112 RGB444 proofs. F's detached vent reads clearly. Checked F's impact
detail at rest and both peaks in a 60 fps mock-up. Clamped RGB sums to 255
after an initial overflow. See the local README for timing and crop.
The full-panel comparisons are stills. No hardware or emulator claim.

## 2026-12-28 — Selected F and updated Shore Leave prompts (ART-024)

Colin selected ART-023 F. Preserved the original and used its 4× proof for
01, 03 and 04. Verified the original F prompt and five numbered inputs byte
for byte. Rebuilt with `bash tools/linn_references.sh`. No dialogue or game change.

## 2026-12-28 — Linn panel 1 candidates (ART-025)

Four independent ImageGen calls used the verified ART-024 panel 01 prompt
and five ordered inputs unchanged. Verified both local linn-panel1 ZIPs.
Area-resized 192 × 112 previews and undithered RGB444 proofs are separate.
A–D proofs have 45/53/46/49 colours. D keeps the gate and vent clear.
Check shoulder side and hilt placement before selection. No game change.

## 2026-12-28 — Linn panel 01D revisions (ART-026)

Two ImageGen passes. D1 replaces duplicate silhouettes with side, front and
internal scan views. D2 restores some of Bison's scale while keeping the
bruise and scuffs. Compared ART-025 style native proofs and verified local
linn-01D-prompts.zip and linn-01D-full.zip. No approval or game change.

## 2026-12-28 — 01D2 selected and Three Weeks studies (ART-027)

Verified 01D2 and 02F hashes, used stock Charlie's yellow vest and supplied
01D2 for gate geometry. Four ImageGen runs used identical panel 03 inputs.
Compared ART-025 style proofs at 192 × 112. The invitation reads at native size
but the K is indistinct. Rebuilt with bash tools/linn_references.sh and matched
the panel 03 folder byte for byte to the inputs. Verified both panel 3 ZIPs
and the D2-F collection. No dialogue or game changes.

## 2026-12-28 — Charlie likeness studies (ART-028)

Edited 03D twice independently with stock Charlie 01 (crop 50×47 at 100,5,
12× nearest neighbour). D1 emphasizes flat planes and opaque lenses, D2
the nod and thin frames. Compared native RGB444 proofs and verified both
local linn-03D ZIPs. No selection or game changes.

## 2026-12-28 — Panel 03 selection (ART-029)

Colin chose 03D2 and found 03D1 closer to the original art style. Kept D1
for comparison. Rebuilt the three-selection pack with bash tools/linn_references.sh,
verified both ZIPs and checked the original 03 inputs against ART-027.

## 2026-12-28 — Shore Leave yacht candidates (ART-030)

Ran the unchanged ART-029 panel 04 prompt four times with the five verified
numbered images. Compared 192 × 112 proofs with 01D2, 02F, 03D2 and Ken 05.
A–D use 53/52/52/53 colours after ART-025 conversion. Both local archives
(linn-panel4-prompts-v2.zip and linn-panel4-full.zip) passed ZIP checks.
No approval or in-game changes.

## 2026-12-28 — Yacht combination (ART-031)

ImageGen edit using 04D as base and 04B for Felicia. Kept the 04D background
guest by choice. Compared 192 × 112 RGB444 proofs and verified both local
linn-04DB ZIPs. No approval or game change.

## 2026-12-28 — Yacht pose revision (ART-032)

Edited 04DB with ImageGen to cover Linn's torso with folded forearms and water
while retaining her proportions. Checked the 192 × 112 RGB444 proof and both
local 04DB2 ZIPs. No approval or game change.

## 2026-12-28 — Linn panel 4 pose revisions (ART-033)

Colin rejected 04DB2 because the water obscured Linn. Compared 04DB3-A (separate hands) and 04DB3-D (overlapping wrists) at 192×112 with simulated RGB444 palettes. Both preserve a visible midriff. Verified both local ZIPs with unzip -t. No in-game test or final selection.

## 2026-12-28 — Shore Leave selections and dialogue proofs (ART-034)

Colin chose 04DB3-D. Ran `bash tools/linn_references.sh` and checked the manifest and both ZIPs. Local `./invenv.sh --with pillow python build/linn-preview.py` placed the four 192×112 proofs at (80,16) on the 352×224 Ken scene 2 reconstruction. Used EXP-0039 split chunk 5 from SRC-001 USA Disc 2 and sampled letter colours against EXP-0083 cammy-none/clear-f032850.png. All 12 cues fit 36 columns by three lines. Raised three-line cues eight pixels to clear the bevel. Offline layout only.

Input bytes and SHA-256
- 0.BIN 291368 01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d
- ENDING01.PAK 225280 b3ab3c224eaeb2e4f6b396c16336a9f56bee158c02e459252c422c2e1649f4fe
- 01-Ken-scene2.png 11562 c4415122ec5a814e9fedac00609a7991a7e1cddaaf44c5b61bf32776a7c1b81a
- clear-f032850.png 14359 a1720851b63f86dd7db1295d83de8a449eedb56dfbf8f0793a1975c236dbe692

## 2026-12-28 — Shore Leave timing study

Ran `./invenv.sh --with pillow python build/linn-timing/render.py` with original object illustrations and temporary type. Proposed 12 holds in cues.tsv, impact peaks at E03 frames 49 and 72. ffprobe reported 2940 frames at 60 fps, 352×224. Selected panels and game playback remain open.

## 2026-12-28 — ART-035 selected panel preview

User-supplied linn-dialogue.zip (473596 bytes, SHA-256 6d96936b60e233e2aebbfd27c5c323ebe54b561a1d79d9f43389675e18c729c8). Ran `./invenv.sh --with pillow python build/linn-timing/selected.py` with the original cues.tsv. Checked flash bounds before encoding and inspected decoded frames including both peaks. ffprobe decoded 2940 frames at 352×224, 60 fps. Proposed timing only.

## 2026-12-28 — ART-036 speaker tabs

Ran `./invenv.sh --with pillow python build/linn-timing/speakers.py` using ART-035 inputs and script speaker assignments. Reviewed all four names, verified unchanged dialogue pixels before encoding and counted 2940 decoded frames. Original preview preserved.

## ART-037 — In-box speaker cues

Ran `./invenv.sh --with pillow python build/linn-timing/layouts.py` with standalone and prefix using ART-035 inputs. Verified wording, 36×3 limits and 2940 decoded frames per preview. Standalone divides E07 and E10 across two screens each. Prefix preserves all 12 holds. No game changes.

## ART-038 — Selected Shore Leave dialogue layout

Ran `./invenv.sh --with pillow python build/linn-timing/approved.py` on ART-035 inputs with ART-037 prefix breaks for panels 1–3 and original panel 4 screens. Verified 12 cues, 36×3 limits, 2940 decoded frames and reviewed E09–E12. Offline preview only.

## ART-039 — Linn pre-fight dialogue previews

Ran `./invenv.sh --with pillow python build/linn-prefight/render.py` using ART-035 attached artwork E07/E01 and ART-034 font inputs. Compared the EXP-0066 Cammy upper and lower boxes. Used mirrored portrait crops, temporary backdrops, active borders and proposed holds. Inspected all ten screens at 352×224, validated 32 columns and three rows, checked decoded counts and ZIP. No game changes.

## ART-040 — Pre-fight portrait review

USA Disc 2 SRC-001 from EXP-0073. Local build/linn-cast/bytes and sources.sha256 identify disc inputs. Used EXP-0041 split_packs and EXP-0042 render_crop on BDMUS03, 0A, 09 and 0D. Mirrored Bison matches EXP-0066 final-m01 at (272,120). Charlie faces left without mirroring. The separate Chun-Li layout 0104 was excluded because the renderer expects type 6. Used shaded Mednafen intro captures from EXP-0066 cammy-none rather than incomplete isolated stage layers. clear-f022611.png 20311 bytes 20643eda4352faea1c694a8a60a8fbb9843b6388693982a1f1e6fc895ed17684 and clear-f025553.png 24860 bytes 26cd66f848250f9cd8a365aa5e0a7b9dff1da338083b49c140d5317962e802a2.
Generated a four-up transparent sheet with five references. FFmpeg nearest 80×96, 45 opaque colours maximum. Ran ./invenv.sh --with pillow python build/linn-cast/proof.py and verified both ZIPs. Static mockups only.

## 2026-12-28 — EXP-0134, choosing Linn (LIN-008)

Linn is chosen with two presses of Start on Ken, and is Chun-Li with a mark. ID `22` was not used. Long random fights found what the planned checks did not:

- Dramatic Battle: P1's art pointer has a third copy (D-175).
- Versus and Dramatic Battle against Chun-Li: one list of shot code for both sides (D-173).
- A bolt that meets Dhalsim's fire: a byte that EXP-0130 took for the shot's life is a picture number (D-174).

Rejected: that the last one came from the new shot kinds. Their list entries were filled in the crashing match, and the reset went away with the other byte alone.

## ART-041 — Dialogue portrait D

Selected D for both exchanges. Verified the six-reference pack and ten 352×224 stills. The previous animation still uses temporary crops.

ART-041 completion. Attached linn-D-dialogue.zip (349446 bytes, SHA-256 f2e5e5acc4803db49f90af4c76572d25030521146c6bc1913fb0b2211ec553e5). Ran ./invenv.sh --with pillow python build/linn-D-preview/render.py. Verified decoded frame counts and matched both ends of every cue to the supplied stills. Combined 2430 frames at 352×224 and 60 fps. Offline only.

## LIN-009 — Shore Leave input package

Staged the four approved panels, dialogue portrait D and 22 cues under assets/linn_ending. The ignored local/linn_ending/sources.tsv records original byte counts and SHA-256 identities. Conversion with ./invenv.sh --with pillow python assets/linn_ending/convert.py gave RGB channel RMS errors of 2.66, 4.24, 4.39, 5.31 and 2.92 respectively on a 0–255 scale. Kept the source approvals separate. Verified all four indexed panel decodes pixel-for-pixel against the conversion previews with the EXP-0083 loader. Verified build/LIN-009-Shore-Leave.zip in a temporary extraction with the bundled checksums and assets/linn_ending/verify.py. This is story preparation only. No builder edits, runtime test or change to LIN-009 status.

## ART-042 — Select and VS studies

Generated four local options using the approved dialogue D, Cammy select and VS captures, 03D2 and AvP intro. See build/linn-roster/sources.txt and prompt.txt. Trial 144 × 160 canvas with three 15-colour banks. Verified each indexed roundtrip and both ZIPs. Layout crops are composition checks only. Slot routing, fit and selection open.

## ART-042 — Roster C selected

Colin selected C for select and VS. Kept D for dialogue. Verified the rebuilt LIN-009 archive and C prompt pack. The 90-cell canvas is provisional.

## ART-043 — Victory and HUD studies

Used C at native scale over the Cammy victory template. Generated four faces from C, D, Saturn HUD references and the AvP face. Local build/linn-hud/sources.txt records inputs. FFmpeg area reduction, 15 visible colours and transparency at 48×33. Mirrored into P2 on EXP-0132 r3/t0A.png. Checked all five 352×224 previews and both ZIPs. Placeholder quote and name. No runtime changes.

## ART-043 — HUD A and victory C selected

Rebuilt the private LIN-009 archive with both selected six-reference packs and placement previews. Checked the extracted manifest, source hashes, exact HUD RGBA roundtrip, C and A reference identities, ending panel decode and 22 cues. The HUD palette assignment, victory quote and live placement remain open.

## ART-044 — LINN lettering review

For SRC-001 USA Disc 2 SELECT.PAK (1241088 bytes, SHA-256 b94a2d86a2fb4dec1c8e77e54c45f12d9019a4778507d9651aba9e329eeadb75), used 4bpp tiles at 0xC780 (last four columns), 0xC7A0 (first six) and 0xC720 twice. The 26×8 silhouettes match both small CHUN-LI labels. Preserved the separate select and HUD colours from EXP-0134/c1/pick0-01+2.png and EXP-0132/r3/t0A.png. For VS used EXP-0134/c1/tr1.png LI at (97,201) 22×16 and N at (70,201) 16×16 twice. VS/HUD storage locations remain unconfirmed. From build/linn-name ran ../../invenv.sh --with pillow python letters.py then bash compose.sh. Input identities in sources.txt. Checked opaque pixels in each 352×224 composition and tested the review ZIP. No game modifications.

## ART-044 — LIN-009 nameplates accepted

Select and HUD approved 26×8, VS 54×16. Read EXP-0135 screens.py without changing its worktree. Ran assets/linn_ending/nameplates.py against SRC-001 0.BIN and STDEMO.PAK. VS matched, small names 29 px with 52 differing mask pixels on either side. The package's spacing.diff applied to a temporary copy gave zero mask differences across both small treatments on both sides and VS. The actual parallel code was left alone. Placement and palette review remain open. Preserved native stills of stance and confirmation from EXP-0135/s1/t1.png and t2.png, cropped by eight lines at each edge. Verified the archive after extraction.

## EXP-0135 — Linn's pictures, name and story (LIN-009)

One file in the cartridge, `LINS.Z`, serves a marked Chun-Li her own pictures, name, course,
talks and ending by changing constants that the game's calls read. Rejected on the way:
moving the course on by writing the fight's number (it is counted from the beaten
opponents), and the stock conditions for Charlie as a rival (her ending needs him met).
A review of the continue path found three faults, all fixed: the dimmed figure's colours,
her name on the roster, and the cursor's square. Confirmed in Mednafen; no console.
[EXP-0135](research/experiments/EXP-0135/README.md)

## EXP-0136 — Linn's build against every cartridge and mode (LIN-010)

The Mednafen matrix on the final image, the test disc and the sheet for a physical Saturn.
The physical run is open. [EXP-0136](research/experiments/EXP-0136/README.md)

## EXP-0145 — Gen's and Cammy's themes the right way round (BGM-004)

Both arcade themes were written left first, and the game plays the first channel on the right
(D-170). They are written right first now. Each file is the old one with its channels
exchanged; no other file changed. In Mednafen both sides fit the arcade recording and the level
is the same. The options of 0.7.9 now give Track 1 `36a838da…7a1b`, so 0.1.0, 0.2.0, 0.3.0 and
0.7.9 are built from `6796454` or earlier. No console, no release.
[EXP-0145](research/experiments/EXP-0145/README.md)

## 2026-12-30 · Dramatic variants (planning only)

[Plan](docs/superpowers/plans/2026-12-30-dramatic-variants.md) adds DRA-033 and DRA-034 to the backlog. DRA-035 remains optional. No experiment or image change.

## EXP-0146 — Linn after Colin's first play on a Saturn (LIN-011)

Physical result, disc `4ead0ebd…ab96`, Saturn with a Satiator: Arcade as Linn plays up to Shin
Akuma; Akuma Mode reset the console. The reset was a shot kind past two tables of 32 rows, not
the art or the memory. Rejected on the way: that the top bits of a hit record's bytes 8 and 26
alone decide what a block costs (byte 20 does), and that clip `9B` or a line of *MvC*'s select
screen is her comeback cry (it is *AvP*'s `AD`). An odd address in `LINS.Z` reset all new builds
before `b7` after a win; only a full Arcade run showed it. The new build has not been on a
console. [EXP-0146](research/experiments/EXP-0146/README.md)

## EXP-0147 — Linn's own ending tune (LIN-012)

*Across the Gate* plays in Linn's ending as `S400.MUS`, by the way of EXP-0133 (D-171) with Ryu's
cue `20` as the one asked for. Rejected: that the tune would keep time by the script's frames
alone; the game's changes of picture add about 20 frames each. Not heard on a console.
[EXP-0147](research/experiments/EXP-0147/README.md)

## EXP-0148 — Linn's portrait D (LIN-013)

Portrait D replaces C on the select, VS and winner screens. Dramatic Battle's partner Linn was
drawn as Chun-Li after the pick, on earlier discs too: the mode clears the mark in P2's slot
then. Rejected: to clear it later, for a computer's Chun-Li could then have it. Not seen on a
console. [EXP-0148](research/experiments/EXP-0148/README.md)

## EXP-0149 — Linn's ending tune with open instruments (LIN-014)

*Across the Gate* is played by GeneralUser GS 2.0.3 through FluidSynth now, Colin's choice of three
recordings. Not chosen: macOS's instruments and MuseScore_General. Only `S400.MUS` changed, and the
ending keeps time. Not heard on a console. [EXP-0149](research/experiments/EXP-0149/README.md)

## EXP-0150 — Linn's own row on the Versus list (LIN-015)

`LINN` is the 20th row, on the line that was empty above TOTAL, and Chun-Li's fourth version is
gone. Fights count by the fighter's number, which the two share; her counts change places with
Chun-Li's while a cursor is on her row. Rejected: that the list starts with both cursors on Ryu.
It keeps them after a fight, and the first build then showed Linn's win on Chun-Li's row too. Not
seen on a console. [EXP-0150](research/experiments/EXP-0150/README.md)

## 2026-12-31 — Storage review

No build directory. The only local output was the 478 MiB 0.7.8 card
staging folder. Its four manifest entries passed `shasum -a 256 -c SHA256SUMS`
before and after moving it to recoverable Trash. EXP-0139 records an earlier
homelab verification. Remote access was unavailable for a fresh check.
All files in `site/media/clips/` are referenced by `site/index.html`.

## 2026-12-31 — Homelab follow-up

Reviewed eight project directories on the storage backing Nextcloud. Kept
the migration kit, dated archives, evidence, video references and test packages.
Removed only the redundant working-copy `build/EXP-NNNN/release` directories for
0118, 0120, 0122, 0126, 0139 and 0144 (2,935,640 KiB total). Each matched
its sibling `homelab/Street*/` disc by `diff -qr` and the retained package passed
`sha256sum -c SHA256SUMS`. Plex health passed after cleanup.

To undo, from each affected experiment directory with no existing release
folder, run `cp -a homelab/Street*/ release` and `diff -qr homelab/Street*/ release`.

## 2026-12-31 — Recurring homelab cleanup

Extended the session closeout rule to cover verified redundant generated
files on the homelab. Reviewed the rule against the six prior disc copies
and the shared Nextcloud and host paths. No files on the server changed.

## EXP-0151 — Linn's dialogue portrait from roster D and standard rival rules (LIN-016)

Linn's pre-fight dialogue now crops `(5, 1)` (5 × 6 cells) from `assets/linn_ending/roster/D.txt`
with dynamic costume recolouring, matching stock fighters and Cammy. Charlie (`03`) is replaced by
Gen (`11`) in her course rows and triggers only via the unmodified stock rival check (5 super-combo
KOs, 0 rounds lost, 0 continues). Verified in Mednafen (0 exceptions): no-super clear skips Charlie
and reaches Ryu → Shin Akuma → Bison; unpoked *Pulse Barrage* KOs increment `P1+0xE4` `0 → 5`,
trigger Charlie at fight 4 (`scene=19 demo=01`), and resume cleanly to Bison. Also checked the
reported Capcom logo (`NEW_LOGO.CPK`) boot sound: files are byte-identical to stock and Mednafen
A/B audio matches (`0.9995+` correlation, only a `+1.07 s` seek delay from the moved root
directory); the user retracted that concern. Not seen on a console.
[EXP-0151](research/experiments/EXP-0151/README.md)

## EXP-0152 — Hook the first-fight course lookup for Linn (LIN-017)

On `SFA2G-LIN-016`, Colin hit course row 1 (`G+0x61 = 0x08`) and got Charlie as Fight 1 followed
by Gen still listed as Match 1. `story.py` only hooked `COURSE_CALL` (`0x060204B4` → `0x06023408`,
after Fight 1) and missed `0x060231C6` (`0.BIN` `0x06014B44` and `SELECT.Z` `0x060669F0`, before
Fight 1). Added `choose_first_course()` and hooked both (guarding `0x060669F0` against Versus).
Verified in Mednafen (`linn`, forced `row1` → Gen → Dhalsim → Birdie, `chunli`, `versus`, 0
exceptions). Not seen on a console. [EXP-0152](research/experiments/EXP-0152/README.md)

## EXP-0153 — Skip Cammy's P1 `SUIT_CAVE` for Dramatic Battle partner & mask `CLASSIC & 1` (DRA-036)

On `SFA2G-LIN-017`, Dramatic Battle with Linn (P1) and Alpha Cammy (partner) reset to the Satiator
menu as Match 1 loaded (SH-2 illegal instruction at `0x06036EB4` in Mednafen). `EXP-0086`'s
`SUIT_CAVE` (`0x06076560` → `0x06049F6C`) jumped to `0x060BD678` (`PL1E0.Z + 0x1AA78`) for side-0
partner Cammy, which any P1 file over `0x1AA78` bytes (Linn, Rose, Zangief, Gen, Evil Ryu, Shin
Akuma) overwrites. Added `PARTNER_SLOTS["suit"]` to skip `SUIT_CAVE` when `r14 == THIRD`, and
masked `CLASSIC & 1` in `credit()` and `show_meter()` so Linn (mark `2`) retains supers. Verified
`linn-alpha`, `linn-classic`, `rose-alpha`, and `classic-linn` in Mednafen (0 exceptions, meters
fill, `SHOW_METER` active). `--linn off` Track 1 updated to
`3b152c812a38dc603a1064daf0258826da909e30fdec857972243719af1eaff0`. Not seen on a console.
[EXP-0153](research/experiments/EXP-0153/README.md)

## EXP-0155 — Fix four real-Saturn bugs reported on `SFA2G-DRA-033` (DRA-037)

On `SFA2G-DRA-033`, Colin reported four issues: (1) Dramatic Battle 2P nameplate briefly changed
to Match 1's opponent right before the select screen closed; (2) Linn's HUD portrait faced away from
her opponent; (3) partner Cammy stayed burnt after fire when paired with P1 Linn; (4) partner Alpha
Cammy picked with `X` wore pink instead of her `X` blue. Fixed all four: appended `nameplate_guard`
to `SELECT.Z` (`0x06082E80` → wrapper freezing P2 once `G+PLAYING == 1` while running the
`0x06053538+20 > 0xB0` exit check) and ensured `build_combined.py` relocates grown `SELECT.Z`;
mirrored Linn's HUD face right with `HUD_SHIFT = 8` (and `splitlines()` instead of `split("\n")`)
plus mirrored `rank_face()` (`[12:44]`) in `screens.py`; changed `contact.py:one`'s sentinel from
`0x0000` to `0x0001` so Linn's `STORED[0] == 0x0000` unburns her partner; and updated
`dramatic.py:extra()` to pick chosen partner Cammy's suit/beret from `pick[0]` using `EXP-0086`
tables (with `r6 ^= 1` collision fallback and P1 Classic beret guard). Built
`build/EXP-0155/SFA2G-DRA-037/` (Track 1
`e57a6ee21866e9c6be3fd307275b5b65197277c2fc3873b4ddd34a850021d61d`; `--linn off` Track 1 updated to
`a790f39320c011da47edfa24b983816c98b695928efbb616bcd2c5752e6aa95c`). Verified in Mednafen
(`linn-alpha-x`, `linn-alpha-a`, `linn-classic-x`, `linn-classic-a`, `versus-linn`, 0 exceptions)
and full suite (`pytest` 1,363 passed, `ruff`, `mypy`, `verify.py`). Not seen on a console.
[EXP-0155](research/experiments/EXP-0155/README.md)

## EXP-0154 — Stock Survival mode static & live trace (DRA-033 Step 1)

Traced untouched stock *Street Fighter Alpha 2 Gold* (USA) Survival Mode (`G+0x33 = 1`) statically
and live in Mednafen 1.32.1 (`GOLD_CART=none`, `-sound.volume 0`, 0 exceptions across all 5 legs).
Confirmed carry-over (`+0x5C→+0xF4`, `+0xBE→+0xF6` via `0x0601FCEA` / `PLAYER.Z` `0x06076264`),
recovery formula `0x06023128` (`base+time_bonus` from `G+0x49` seconds left, `finish_bonus`,
`combo_bonus`; tick loop capped at `144`), 3 opponent permutations at `0x0604B428`, no-Continue
loss exit clearing `slot+0xE9`, and separate Survival ranking tables `0x06046404` (score) and
`0x060463B4` (win count). Ready for `DRA-033` Step 2 (Dramatic Survival two-fight prototype).
[EXP-0154](research/experiments/EXP-0154/README.md)

## EXP-0156 — Dramatic Survival two-fight prototype (`DRA-033` Step 2)

Built and verified a standalone Dramatic Survival two-fight prototype (`G+0x33 = 2`, fixed
partner Chun-Li `0x04`, opt-in `survival=True` in `EXP-0093/dramatic.py`, `SURV_STATE` at
`0x0600B758` in `CAVE`, `surv_recover` hooked via `RECOVER_LITERAL = 0x06020208`, Match 0
clear and P1→partner handoff moved to `ART_LITERAL = 0x0601EACC` before `LOAD_ART` so artwork,
code, and voices match). Disc `build/EXP-0156/proto/` Track 1
`6c53840cb9fc7b60b0ba58a5236e0f814ebfea46a9cb12b5a6463d2a871c4179`. Verified in Mednafen 1.32.1
(4 MiB, `icache` on, `-sound.volume 0`, 0 exceptions across `boot` + 4 legs: both survive,
partner KO → solo Ryu, P1 KO → solo Chun-Li under pad 1 with 0 idle AI movement, double KO →
clean exit to title). All 5 PNGs visually verified. Note: full `course+choose+talk+gallery`
`resident()` leaves only 24 B free in `0x0600B310..0x0600B768`, so Step 3 needs cave budget
planning. Not seen on a console.
[EXP-0156](research/experiments/EXP-0156/README.md)

## EXP-0157 — Full Dramatic Survival integration (`DRA-033` Step 3)

Integrated Dramatic Survival (`G+0x33 = 2`) into the default combined build (`build_combined.py`)
using 4 MiB-only cart module `SURV.Z` at `0x02580000` (moving `choosing()` + `nameplate_guard`
into `SELECT.Z`, `SURV_STATE` at `0x0600B758` in `CAVE`). Resolved three integration bugs:
(1) `picked` `rest[7]` child leak (missing stock `0x060682C0` mark before freeing P2's cursor,
causing a VDP1 bucket loop in `main (1, 1, 6, 2)` when `0xA5` reused the slot);
(2) non-Cammy chosen-partner colour (`paint()` reading `pick[3]`, saving `r0` around
`call("same_row")`) plus `LOAD_PALETTE` (`0x0601664C`) reload in `surv_art` on handoff;
(3) self-restoring `surv_pad2` hook on `0x0607647C` staying armed across `P2`'s `SETUP` call and
restoring `0x0607BCEC` on `P1`'s call so `P1+2 = 1` persists after `0x06076392`. Disc hashes:
`build/EXP-0157/default` Track 1 `f66e8e36eca49ab140f8b72b93a076a6a96f35b8ce1c836cf5363936cb0aea99`
(`519,062,880` B), `build/EXP-0157/linn-off` Track 1
`4923fed18790ade9dcb387454d27de6cd63ac789a080091d57afa0cded6c1440` (`492,341,808` B). Verified
in Mednafen 1.32.1 (`icache` on, `-sound.volume 0`, 0 exceptions): `extram4` (`submenu`,
`classic-regression`, `mixed` Legs A–F including 18-fight boundary via `G+0x50` bitmask and
`p1_pad=1`, `mirror`, `drama` regression), `none` (`no4mb`), and `extram1` (`no4mb`). All 10
fresh PNGs inspected. Emulator-only; physical Saturn check joins `LIN-010`.
[EXP-0157](research/experiments/EXP-0157/README.md)

## EXP-0158 — Go Solo Dramatic Battle one-fight prototype (`DRA-034` Step 1)

Built and verified an isolated Go Solo Dramatic Battle prototype (`build/EXP-0158/proto/`,
Track 1 `1de1606e9969584ed368ff792ad5e3ee2d3a2f109e095c3b95bf76089f7ed004`, `482,832,672` B)
as a Side-1 dual of `DRAMA.Z` (`P1` Ryu human left vs `P2` M. Bison + `THIRD` Chun-Li `0x04`
CPU right) without touching `dramatic.py` or `build_combined.py`. Saved/restored `P2_ROW`
(32 B) and `P2_USUAL` (3×32 B) around `SETUP(THIRD)` after catching M. Bison wearing
Chun-Li's `set 0` palette in the first `fight1.png`. Verified in Mednafen 1.32.1 (`extram4`,
`icache` on, `-sound.volume 0`, 0 exceptions): `boot`, `controls`, `ko_p2_first`,
`ko_third_first`, and `ko_p1_loss`. All 6 fresh PNGs inspected. 15 new SH-2 unit tests pass.
Emulator-only; next: Step 2 (full combat/edge-case matrix + voices) and Step 3 (8-fight course
+ `TEAM UP`/`GO SOLO` Mode Select submenu).
[EXP-0158](research/experiments/EXP-0158/README.md)

## EXP-0159 — Go Solo combat, voices, and edge-case verification (`DRA-034` Step 2)

Fixed `P2_BAR_START` (`0x060FD564`, 18 cells `0xD9..0xEA` leaving `0xD8` untouched), tightened
`own_life_solo` (Side-1 win-icon mark when `P2` fell first, `TIME_OVER != 0` preservation,
Simultaneous KO `RESULT = 3`, `FINISH_TYPE` kept on `P1` KO), and wired full `voices_solo`
clip streaming (`7,076 / 12,288` B cart budget, channels `(2, 6)` alive vs `(3, 4)` when `P2`
is KO with `too_long` guard). Parameterized `solo_proto.py` with `--second-cpu` and built
`proto` (`0x04`, `dbe3ca22a1960bf25d708d99ae526c7157fa1e80e3528a989b107df93fa8c0b3`), `mirror`
(`0x00`, `02decb67b9f4475783dae6d88ad7e96bbb962f7456adbe058eeb68658e50d6f7`), and
`mirror-bison` (`0x0A`, `5469210ba5c54174f8603de83f5790fb987aee9b6b292a1a3a672cbb22caa215`),
each `482,835,024` B. 42/42 Go Solo SH-2 unit tests pass. Mednafen 1.32.1 (`icache` on,
`-sound.volume 0`, `exc=0`) passed `boot`, `natural_bar`, `ko_p2_first_natural` (+ R2),
`ko_third_first_natural` (+ R2), `throws` (both targets), `crossup`, `projectiles_and_ff`
(Hadouken hit `THIRD` + zero friendly fire), `supers`, `double_ko`, `timeout_and_draw`
(`1/2/3`), `pacing` (`298/300`), `voices` (`scspram` `clips_written=True`, `calls_match=True`,
`diff_bytes=0`), offline WAV correlation (`PL040.SET` `0.843`, `PL0A0.SET` `0.864`, `PL000.SET`
`0.548`), `mirror-bison` (`ids=(10,10,10)`, `distinct_rows=3`), and `cart=none`/`extram1`
lockouts. All 14 fresh PNGs inspected. Emulator-only; next: Step 3 (`EXP-0160`, `SOLO.Z` +
`TEAM UP`/`GO SOLO` submenu + 8-fight course in `build_combined.py`).
[EXP-0159](research/experiments/EXP-0159/README.md)

## 2027-01-01 — DRA-034 integrated course

[EXP-0160](research/experiments/EXP-0160/README.md) passed in Mednafen. The initial timeout fixture lost because 144 was below the combined 200. Checking each result with 30+30 CPU life confirmed eight wins, a forced loss and retry, COMPLETE bonus and title. No disc changes.

## 2027-01-01 — DRA-035 started

[EXP-0161](research/experiments/EXP-0161/README.md) standalone SH-2 rotation passed 378 synthetic cases. No build integration yet.

## 2027-01-01 — DRA-035 Go Solo Survival

[EXP-0161](research/experiments/EXP-0161/README.md) integrated the third 4 MiB
Survival option. Seeding at the start of the results phase gave 35 versus
36 recovery. Halting at the calculator itself removed the timing difference
and gave 35 in both modes. A timeout win did not qualify for Classic records,
so the positive control uses a KO (42 changed bytes). Both CPU KO orders,
idle loss, final-pair boundary and existing mode checks passed in Mednafen.

## 2027-01-01 — DRA-035 continuous course

[EXP-0162](research/experiments/EXP-0162/README.md) cleared all 18 pairs
without skipping fights or reloading. Combat was assisted. Two stationary
controller strategies lost on time. A separate approach test showed that
the remaining CPU could move and attack. Fixed premature recovery reporting
in the driver. No game defect reproduced.

## 2027-01-01 — Controller-only Go Solo attempts

[EXP-0163](research/experiments/EXP-0163/README.md) confirmed four consecutive wins with advancing lariats and a short sweep sequence. The screenshot steering trial lost in fight four. Full controller-only clear remains open. No game or RAM edits.

## 2027-01-01 — Combined hardware disc

[EXP-0165](research/experiments/EXP-0165/README.md) staged privately with both Linn music options, verified remote SHA-256 and smoke-tested 4 MiB Go Solo Survival. Physical results pending.

## 2027-01-01 — DRA-035 hardware feedback

[EXP-0166](research/experiments/EXP-0166/README.md) logged nine additional
reports after a general checklist pass. Reproduced the Versus re-entry
exception and unchanged Cammy name. Prior super activation and CPU
movement checks did not establish correct cost or facing. No disc changes.

## 2027-01-01 — Fixes for the DRA-035 hardware reports

[EXP-0167](research/experiments/EXP-0167/README.md) traced and fixed the nine
reports, checked in Mednafen on one build. Three came from our own code sharing
a resource: the screens loader in a palette buffer, a register used for both
value and offset, and a voice bank after the end of a mirror match's shorter
map. Rejected: that the second CPU's start was random. It followed P2, and only
Sakura runs in from the far side. A crash seen while testing came from the
test, which raised life without the life shown. Colin chose Zero 3's default
balance. No text gives it, and the first answer, that it could not be found
here, was wrong: the arcade program has a one against two fight. It halves the
CPUs' level, keeps full life and leaves the player's gain alone, and so does Go
Solo now.

[EXP-0168](research/experiments/EXP-0168/README.md) made the disc that could be given
out: Linn's four files are empty and nothing of *AvP* is read to build it. One byte in
`LINS.Z` decides whether she is offered, and one in `LINN.Z` whether her theme plays.
Every mode plays in Mednafen, and a save made with Linn loads as Chun-Li. Two early
passes of the score table were empty, as the script stopped before the table was drawn.
Looking at the pictures showed that, and then an older fault: her face there can change
places with Chun-Li's (LIN-026).

[EXP-0169](research/experiments/EXP-0169/README.md) asked if Linn's conversion gives the
same bytes on each system. It passed with made-up noise, but her real clips have samples
on a tie, where the last bit of a sine decided the byte. Whole-number weights ended that,
and Windows, macOS and Linux agree. It also put the small faces right (LIN-026). The
fault was wider than found: three more tables of scores read the first one's rows.

The same experiment then asked which bytes of her packs come from the set. Notes in the code
that builds them, a search for copies and builds with a changed set answer it. The last found
what a search cannot: a face of our own, drawn in numbers of her colours.

[EXP-0170](research/experiments/EXP-0170/README.md) is the tool that adds her from a player's own
set. Its disc is our own build, byte for byte. A review found that it said "Done" for a disc with
no music track, and did not accept that face as an exception. Both are fixed. Restoring her
figure as the partner in Dramatic Survival came before it: the fix of the small faces had given
one name two values, and the first test of it passed wrongly, as it used the same name.

[EXP-0171](research/experiments/EXP-0171/README.md) asked if MAME records her theme alike on each
system. At 48 kHz it does not: Linux on x86-64 gave another file than this Mac. MAME's
resampler is the cause, and at the sound chip's own rate there is no resampling and no
difference. The tool now runs the player's MAME at that rate and cuts the theme in whole
numbers. Also corrected: a disc without the theme is not silent in Versus and Training,
it plays the stage's music.

[EXP-0172](research/experiments/EXP-0172/README.md) checked the discs that the tool makes. One fault came
out: with Linn as the partner in Dramatic Survival the game was reset at the first KO, as
her files were put in place for Dramatic Battle only. The Saturn retest disc has it too. The first
version of the check for it passed on the faulty disc, as it only counted exceptions; running it
there showed that. Two fresh readers made both discs from the guide, and one of them found
that it could lead a player to delete their patched disc.

# EXP-0057 — Cammy's theme in the X-Men vs. Street Fighter arcade ROM

Task: CAM-022
Status: DONE
Confidence: CONFIRMED (the cue number); SUPPORTED (loop timing)

## Observation and hypothesis

The Saturn game plays Cammy's theme as cue `3C` (`S3C0.MUS` intro 4.48 s,
`S3C1.MUS` body 70.97 s). The Arcade BGM option only swaps Gen's cue
(`12` → `3D`, EXP-0021); Cammy has no arcade Alpha 2 track. Her sprites
come from X-Men vs. Street Fighter (XvSF, CPS-2, QSound). Hypothesis: the
XvSF ROM holds a Cammy theme that a user-supplied ROM could provide for the
Arcade setting, as the CPS-II rip did for Gen (D-010, EXP-0005).

## Controlled change and prediction

1. Play every QSound command `00`–`7F` from Service Mode and compare each
   with `S3C`. If `S3C` is a re-encode of an XvSF cue, one cue matches.
2. Find which cue the game requests for Cammy. Prediction: a per-character
   choice, so changing only the character changes only the cue.

## Inputs, tool versions, and configuration

- ROMs: `SRC-004` in [references/README.md](../../../references/README.md#x-men-vs-street-fighter-arcade-sets)
  (`xmvsf.zip` `5ec28daa…9d90`, `xmvsfu.zip` `0c9874a2…b00b`; members in
  [xmvsf_roms.tsv](../../../references/xmvsf_roms.tsv)), plus MAME's
  `qsound_hle.zip`, all under ignored `local/references/arcade/`.
- MAME 0.289 (Homebrew `/opt/homebrew/bin/mame`), set `xmvsfu` (USA
  961023), `-video none -videodriver dummy -sound none -nothrottle`,
  48 kHz `-wavwrite` for audio, per-run `cfg`/`nvram` (factory defaults).
- capstone 5.0.6 (m68k) for disassembly; numpy 2.5.5, scipy 1.18.1,
  pillow 13.0.0 via `./invenv.sh --with …`.
- Saturn streams from the Track 1 image used by EXP-0021 (`S3C0.MUS`,
  `S3C1.MUS`, `S121.MUS`).

## Procedure and exact commands

Scripts are in this directory; evidence is in `local/evidence/EXP-0057/`.

- `sweep.sh EVIDENCE SECONDS CUE…` runs `play_cue.lua`: Service Mode at
  frame 600, then the EXP-0005 sound-test packet with the cue at frame 900
  (15.09 s). Swept `00`–`7F` for 45 s (`sweep/`).
- `match_cues.py` (waveform correlation at 8 kHz, EXP-0004's
  `compare_stream`) and `chroma_match.py` (12-bin chroma, best over offset
  and transposition) score `S3C0`/`S3C1` excerpts against the sweep; `S121`
  (Gen) is the negative control.
- `trace_match.lua`: coins, a 1P Arcade game and a tap on the QSound
  mailbox (`0x618000–0x618003`). `GOLD_XVS_ATTRACT=1` adds no coins (attract
  only).
- `ram_at_cue.lua`: work-RAM dump and screenshot 60 frames after each
  attract-mode music request (`attract-ram/`, 20 minutes).
- `versus_pick.lua`: four coins, 2P Versus; P2 moves once
  (`GOLD_VS_P2`, default `P2 Up`; `none` for no move) and P1 optionally
  (`GOLD_VS_P1`), then both take two characters with Button 1.
  Runs `versus` (P2 Up), `vs-a` (none), `vs-b` (P2 Left), `vs-c`
  (P2 Up, P1 Right), `vs-d` (P2 Down), 60 s each.
- `sweep.sh … 260 1C` (`long/1C/`) for the loop.

Code read from the decrypted opcode space (dumped from MAME's `opcodes`
space): the mailbox sender at `0x000B04` drains a 64-entry, 16-byte queue at
`A5-0x59B8` (indices `A5-0x59BE`/`-0x59BC`); `0x0787F2` enqueues `D1–D3`.

## Observed result and evidence

**Sweep.** Commands `01`–`2B` start music that lasts the full take; `00` and
`2C`–`7F` are silent or short effects. Waveform scores against `S3C` stay
near 0.1 for every cue (noise; best lags fall before the cue starts). Chroma
scores (0.72–0.82) are no higher than the Gen negative control (0.72) and
pick a different cue for each excerpt. `S3C` is not a re-encode or a
recognisable arrangement of any XvSF cue.

**Attract and 1P Arcade.** Fights request `0B`–`12`; other screens use
`01` (title), `02` (select), `04` (versus screen), `05`, `07`/`08`, `09`
(win quote), `0A` (continue), `0B` and `12` (ranking). Across 21 attract
fights, RAM bytes `0xFF4053` and `0xFF44B5` predict the cue exactly
(value 2n → cue `0B` + n), but the same stage can take different cues, so
the 1P/attract cue is not the stage's.

**Versus (same mall stage in every run):**

| Run | P1 team | P2 team (point first) | Fight cue |
| --- | --- | --- | --- |
| `versus` | Cyclops, Wolverine | Cammy, Ryu | `1C` |
| `vs-c` | Ryu, Cyclops | Cammy, Ryu | `1C` |
| `vs-a`, `vs-d` | Cyclops, Wolverine | Ryu, Ken | `14` |
| `vs-b` | Cyclops, Wolverine | Cyclops, Ryu | `0C` |

The cue follows P2's point character, as `0x0B` + the character ID from the
program's debug list (Cyclops `01` → `0C`, Ryu `09` → `14`, Cammy `11` →
`1C`). So Cammy's XvSF theme is QSound command `001C`.

**Cue `1C` timing (`long/1C/run.wav`, 260 s).** First note at 15.36 s. A
5 s window recurs every 67.648 s (normalised correlation 0.89, then 0.76
and 0.62 on later passes: the passes drift in phase rather than repeat
sample for sample). Successive 0.05 s windows match one period later from
about 19.40 s. So the cue is about a 4.0 s intro plus a 67.65 s loop, close
to the shape of Saturn `S3C` (4.48 s + 70.97 s).

| Evidence | Bytes | SHA-256 |
| --- | --- | --- |
| `long/1C/run.wav` | 49,920,048 | `1e27bdb5cb800397a8ebaf4b715b177667d1dc0e675dd16ce7e11bac36490900` |
| `sweep/1C/run.wav` | 8,640,048 | `de0ac603b0b9e424dde3b3659e4cb4d8e46b9394714a4223323dd7f7acf91d6e` |
| `sweep/14/run.wav` | | `b71f7a3720103dc88ef12a67d4de2ce93c042bd58990cf42c45b6c329b9659f3` |
| `sweep/0C/run.wav` | | `1187bc2d5ab8fc12544842ad4d547dd55767e1612e8b562ebe92b5187b715516` |
| `xvsu-68k.bin` (word-swapped program) | 3,670,016 | `1b1a5a26bb0dcd38ebfd8f3360b4824309e28c5e99441119d8dd9060ea0c2dd1` |
| `xvsu-ops.bin` (decrypted opcodes) | 4,194,304 | `dfc179aa19ed96fa4805a788923ca338b5d1cee7b145cd2fc492322e2b2a817b` |

## Conclusion and uncertainty

Yes: the XvSF parent set (`xmvsf.zip`; sound ROMs `xvs.01`, `xvs.02`,
`xvs.11m`, `xvs.12m`) holds a Cammy theme, QSound cue `1C`. It is a
different piece from the Saturn `S3C` theme, so "Arcade" for Cammy means
this cue. The ROM works as a source the way the Gen rip does: it stays a
user-supplied input under `local/`, is never committed or shipped, and the
build renders the cue with MAME (EXP-0005 method) and encodes it as a new
32 kHz MUS pair.

Mapping: when the Arcade setting is on, Saturn cue `3C` → a new stream from
XvSF cue `1C`, intro about 4.0 s and loop about 67.65 s, just as Gen's `12`
→ `3D`. Cue `3C` plays in Versus and Training; Arcade fights play the
stage's music (D-043, D-046, D-051), so Versus and Training are where the
swap is heard.

Not settled here: the sample-exact loop point (the phase drift means the
loop must be cut once and looped by the Saturn stream, not taken from a
later pass); the level match against the Saturn streams; and
how the 1P/attract fight cue is chosen (the RAM bytes above are an
unexplained index). Only `xmvsfu` was traced; the Europe parent shares its
sound ROMs.

Decision (Colin, 2026-12-11): the swap rides the existing Gen Music option;
its Arcade setting will switch both Gen's and Cammy's cues.

## Reproduction

```bash
research/experiments/EXP-0057/sweep.sh $PWD/local/evidence/EXP-0057/sweep 45 $(printf '%02X ' $(seq 0 127))
research/experiments/EXP-0057/sweep.sh $PWD/local/evidence/EXP-0057/long 260 1C
```

For a Versus run, from an empty `local/evidence/EXP-0057/vs-c/`:

```bash
SDL_VIDEO_DRIVER=dummy SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_MAC_BACKGROUND_APP=1 GOLD_VS_P2="P2 Up" GOLD_VS_P1="P1 Right" mame xmvsfu -noreadconfig -nowriteconfig -rompath ../../../references/arcade -video none -videodriver dummy -window -nomaximize -sound none -keyboardprovider none -mouseprovider none -joystickprovider none -nothrottle -samplerate 48000 -seconds_to_run 60 -cfg_directory cfg -nvram_directory nvram -snapshot_directory . -autoboot_delay 0 -autoboot_script ../../../../research/experiments/EXP-0057/versus_pick.lua > run.log 2>&1
grep MUSIC run.log
```

Pass an absolute evidence path to `sweep.sh`.

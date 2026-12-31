# EXP-0134 — Choosing Linn, in every mode

Task: LIN-008
Status: DONE
Confidence: CONFIRMED in Mednafen; not run on a console

> **Changed by [EXP-0146](../EXP-0146/README.md)** after Colin's first play on a console: she is on
> Chun-Li's square, after **three** presses, and Ken's square is Ken's alone. Her shot kinds `22`
> and `23` below went past two tables of 32 rows and could reset the console.

## Question

Can Linn be picked with buttons in every mode with 4 MiB, be refused with less, and leave
every other fighter as they were?

## Answer

Yes. Press Start twice on Ken, on the select screen or in the Versus list. With no cartridge
or 1 MiB the presses go between Ken's two versions, as before.

**She has no fighter number of her own.** The plan was ID `22`. She stays Chun-Li (`04`) with
the mark 2 at slot `+0x11F`, as classic Cammy is Cammy with the mark 1. So the 25 tables by
fighter, and the list of 460 files on the disc, keep their places. What the game looks up by
fighter needs a look at the mark where she differs; LIN-009 does that for faces and story.

[choose.py](choose.py) makes these changes:

| Where | Was | Now |
|---|---|---|
| `SELECT.Z` `0x060829A4`, `0x0608292C` | `01`, Ken again | `44`: mark 2, fighter 4 |
| `SELECT.Z` `0x06068FF0` | EXP-0047's choice of fighter | jump to the new one at the file's end |
| `SELECT.Z` `0x06068CFA`, `0x0606B4BA` | a cursor's place and shape by fighter | the same, with Linn on Ken's square |
| `0.BIN` `0x0600B9A4` | EXP-0047's reading of a Versus entry | splits the fighter and the mark |
| `0.BIN` `0x06047B8D`, `0x06047BD9` | `5E`, classic Cammy | `3E`: mark 1, fighter `1E` |
| `0.BIN` `0x06047B95` | `81` | `FF`, end of Ken's row |
| `0.BIN` `0x06047B4A`, `0x06047B95`, at run time | `FF` | `44`, once Mode Select has seen 4 MiB |
| `PLAYER.Z` `0x0607652E`, `0x06076564` | a round clears the mark of all but Cammy | keeps 2 for fighter 4 |

In [install.py](../EXP-0129/install.py):

- **Left-over marks.** A computer's fighter loses the mark as a fight loads, except in Versus
  and Training. Else a computer Chun-Li is Linn after a Linn has played on that side.
- **Voices.** The game takes Linn and Chun-Li for two of a kind, with one bank. Chun-Li's own
  file is in `LINN.Z` too, and each side gets its own. The game's note of what is loaded
  (`0x060635CC`) becomes `FFFF`, so the next fight loads its voices.
- **Art.** A side's art has a third pointer, `0x06053714` and `0x0605371C`.
- **Dramatic Battle's partner.** The game has just loaded Chun-Li's files for the third
  fighter. Linn's code (moved to `0x02480000`), art, voice and first three costumes go over
  them. [dramatic.py](../EXP-0093/dramatic.py) takes the sizes of her voice from `LINN.Z`, and
  no longer takes the mark 2 for classic Cammy's.

In [kit.py](../EXP-0130/kit.py), two faults of her shots:

| Where in her file | Was | Now |
|---|---|---|
| `0x14C`, `0x16D6` and her own spawner | shot kind `04` (list entry `0x0600C210`) | `22` (`0x0600C288`) |
| `0x154`, `0x205A` | shot kind `15` (`0x0600C254`) | `23` (`0x0600C28C`) |
| byte 12 of each shot's row, for the shot's `+0x9C` | `7F` | `FF` |

## Checks

Builds `q3` to `q5`, the last with all the changes. Stock Mednafen, volume 0, picked with
buttons only.

| Check | Result |
|---|---|
| Arcade, Survival, Akuma, Training | she is chosen, and a fight starts; in Training as either side |
| Versus: Linn–Chun-Li, Chun-Li–Linn, Linn–Linn | each side its own fighter, colours, voice bank and rows |
| Chun-Li twice, straight after Linn | files and sound banks equal a fight without Linn before it |
| X, A, Y, B, Z, C | six costumes |
| A computer Chun-Li with a left-over mark | Chun-Li; Linn in the build before |
| No cartridge, 1 MiB | roster and Versus list as in 0.7.9 |
| 4 MiB, roster and list, 0 to 3 presses on every square | as 0.7.9, but Ken's third is Linn |
| `--linn off` | Track 1 is 0.7.9's, `2797e917…48f5` |
| Versus with Chun-Li, random moves on both pads | `q3` reset; `q4`, with her own shot kinds, ran 700 s on either side |
| Dramatic: Ryu and Linn against Chun-Li, random moves | `q3` crashed within 1,300 frames; no fault in `q4` |
| Her bolt against Dhalsim's fire, one saved state in `q4` | reset 4 frames on with `+0x9C` = `7F`; the fight goes on with `FF` |
| Dramatic: Linn and Linn, Linn and Ryu, `q5`, random moves with help to win | the whole course of eight, to the title |
| Dramatic: Ryu and Linn, `q5`, random moves | seven opponents, Chun-Li first; no fault |

The two squares that pick at random differ from run to run in any build.

## Faults found

- Dramatic Battle with Linn as P1 crashed within 20 s of the partner's first effect. After it,
  the game puts P1's art back from `0x06053714`, which was still Chun-Li's. Pictures unpacked
  from the wrong data ran over the program to `0x0600F46B`, and an interrupt hit it.
- With her on Ken's square, the cursor went to Chun-Li's.
- A Mode Select state from another build crashes: the files are at other places on the disc.
- **Shots.** One list (`0x0600C200`) holds the code of every shot by its kind, for both sides,
  and the fighter loaded last fills it in. Linn's shots had Chun-Li's kinds, so with both in
  a fight one's shot ran the other's code and drew from the wrong art. No fighter's file
  registers `22` or `23`.
- **Shots that meet.** When some shots meet (`+5` = 4), the game shows the picture numbered in
  the shot's `+0x9C`. EXP-0130 took that byte for a life and set `7F`, far past the table. The
  stock value for "no change" is `FF`. Ryu's Hadoken does not take this way and was harmless,
  so EXP-0130 and EXP-0131 did not see it.

## Not covered

- A console.
- Her portrait, face and name are still Chun-Li's, and so is her story (LIN-009).
- After a fight in a mode that goes back to the roster, the cursor starts at Chun-Li.
- The partner's own play is Chun-Li's (EXP-0115), so she does few of Linn's specials.

## Reproduction

```bash
QA=EXP-0134 bash research/experiments/EXP-0129/build.sh q5 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav
export QA=EXP-0134 GOLD_IMAGE=build/EXP-0134/q5    # GOLD_CART=none or extram1 for the gates
bash research/experiments/EXP-0093/start.sh c1
R=local/evidence/EXP-0134/c1
./invenv.sh python research/experiments/EXP-0093/play.py $R menu
./invenv.sh python research/experiments/EXP-0134/roster.py $R 1
./invenv.sh python research/experiments/EXP-0134/versus.py $R ll 1+2 1+2 x a
./invenv.sh python research/experiments/EXP-0134/monkey.py $R ll 300 1 12
```

Files are in [evidence.tsv](evidence.tsv).

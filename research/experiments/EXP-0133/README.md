# EXP-0133 — Linn's voice, weapons and theme

> Since [EXP-0171](../EXP-0171/README.md) the theme is cut from a recording at 24,038 Hz. The 48 kHz
> recording below is not the same file on each system, and `--linn-wav` no longer takes it.

Task: LIN-007
Status: DONE
Confidence: CONFIRMED in Mednafen, Versus; not heard on a console

> **Changed by [EXP-0146](../EXP-0146/README.md)** after Colin's first play on a console: sound
> `6E` is clip `AD`. Clip `06`, which her other wins play, is the arcade's announcer calling her
> name, not her voice.

## Question

Can Linn have the arcade's voices and weapon sounds, and a theme from its music, at the
game's level, without harm to the other sounds?

## Answer

Yes. [sounds.py](sounds.py) makes a `.SET` from 13 of the arcade's clips and
[theme.py](theme.py) cuts its first stage's tune into `S3F0.MUS` and `S3F1.MUS`.

**Clips.** The game's files hold 8-bit sound. Hers is at 12,019 Hz, half the arcade's rate,
filtered, and raised to about Chun-Li's average level with a soft limit. One side's file is
`0x18718` bytes of the `0x19000` there is. Each sound is a song of one note; the losing cry
keeps Chun-Li's fading echo.

| Sound | Arcade sample | When |
|---|---|---|
| `60`–`62` | `4D` | Hurt |
| `63` | `16` | Loses |
| `68`, `69` | `AD`, `B1` | A super starts, and goes |
| `6B` | `D5` | Heavy normals |
| `6A`, `6C` | `C0` | Throw |
| `6D`–`71` | `06` | Wins |
| `72` | `7E` | Each bolt |
| `73` | `47` | Each sword trail and turn |
| `74`, `75`, `76` | `B7`, `52`, `D7` | Knee, Senkuu Zan, Cyclone Cut |

The kit of EXP-0130 has a sound for a shot, for a special as it starts, and for a step.

**Loading.** Her file is in `LINN.Z`, on the cartridge. The game loads the fighters' voices
after its call to the loader of EXP-0129, so the loader changes the literal of a later call
(`0x060179A0`) to its own code. That puts the literal back, copies her tones, songs and rows
over the stock ones for each side of hers, sets the sound driver's map, and goes on to the
call that was there: Rose's hook (EXP-0014) in this build, `0x0601922C` in the game.

| Side | Sound memory | Map | Rows |
|---|---|---|---|
| 1 | `0x46000` | `0x510` | `0x06048CE4` |
| 2 | `0x5F000` | `0x520` | `0x060492E4` |

Two of a kind share a bank in the game. Two of her have one each, so the count of banks
passed on is 3.

**Theme.** Command `07`, the tune of the first stage. Two recordings are the same bytes. It
repeats after 5,074,176 samples (105.712 s); block 297 is the best place for the cut (fit
0.9998). +9.58 dB brings the loop to −13.71 LKFS, with EXP-0033's limiter; Cammy's is −13.58.

The game refuses a cue above `3C`, and all up to it are taken. In Versus and Training she
asks for `3C`, and her code gives the number `3F` when the two file names are made. Both
literals (`0x0601F96C`, `0x0601A868`) are then put back. In Arcade her fights have the stage's
tune, as Cammy's do. GEN MUSIC changes nothing for her.

**Left and right.** The game plays a file's first channel on the right. The stock
`S041.MUS` fits its recording better crossed (0.989 and 0.981, against 0.971 and 0.976).
Her file has the right channel first. The arcade themes of Gen (EXP-0007) and Cammy
(EXP-0058) do not, so they are mirrored.

## Checks

Recorded with the emulator's sound on and its volume 0.

- Both banks and both sets of rows in memory are the file's, byte for byte.
- 50 sounds asked for by five moves, a heavy normal, a throw, a loss and a win, on both sides
  (`g3-heard.txt`): in each, her right clip is in the recording within a frame of the call.
- 210 s of one fight with a pause, twelve normals and two time-outs (`l5-level.txt`): the
  theme starts, holds in the pause, goes on where it was, and starts its second pass 105.72 s
  after the first. It goes on through both changes of round.
- The game plays it 1.66 dB (±0.04) below the file, and the stock stage tune also 1.66 dB
  (`l2-level.txt`). In a fight it is 0.1 LU from Cammy's theme.
- Highest sample 27,981 of 32,767.
- With GEN MUSIC on ARCADE she has her theme; a Cammy fight straight after has `S3C0` and
  `S3C1` (`s1.wav`).

## Rejected

- `0x0601922C` written back as a constant: it removed Rose's hook.
- Asking for cue `3F`: refused, and the fight is silent.
- Reading Linn's mark when the music starts: the code of EXP-0047 clears it at each round
  start for anyone but Cammy.

## Not covered

- A console, and how the clips sound to a person.
- Linn against stock Chun-Li: the game takes them for two of a kind (LIN-008).
- Gen's and Cammy's mirrored themes, which are in the release.

## Reproduction

```bash
R=local/evidence/EXP-0133
bash research/experiments/EXP-0133/cue.sh $R/cue-a 260 07
QA=EXP-0133 bash research/experiments/EXP-0129/build.sh a6 --linn-wav $R/cue-a/run.wav
# record a Versus fight with GOLD_SOUNDRECORD=PATH and EXP-0093's start.sh, then
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python \
    research/experiments/EXP-0133/level.py $R/l5.wav build/EXP-0133/files S3F0 S3F1
```

Files are in [evidence.tsv](evidence.tsv).

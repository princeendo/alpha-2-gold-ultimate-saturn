# EXP-0135 — Linn's pictures, name and story

Task: LIN-009
Status: DONE
Confidence: CONFIRMED in Mednafen; not run on a console

> **Her ending's tune: [EXP-0147](../EXP-0147/README.md).**
>
> **Changed by [EXP-0146](../EXP-0146/README.md)** after Colin's first play on a console: she has
> winning quotes, the tune of Ken's ending, and her own place in the ranking. Her square is
> Chun-Li's.

## Question

Can every screen show Linn, and can she have her own Arcade course, talks and ending, when
the game looks all of this up by a fighter number that is Chun-Li's?

## Answer

Yes. A new file, `LINS.Z` (160,388 bytes), loads to the cartridge at `0x02700000` with the
select screen or the Versus list and stays there. It redirects the game's calls, looks at the
mark `+0x11F` = 2 and swaps in her data; for anyone else it goes on to the game's own routine.
The disc has 457 files of at most 460. No stock ending, talk or portrait file changes.

[screens.py](screens.py) has the pictures and names, [story.py](story.py) the course, talks
and ending. The source art and the script are Colin's, in
[assets/linn_ending](../../../assets/linn_ending/README.md); her fight figures come from
`avsp.zip` as the image is built.

| Where | Hers |
|---|---|
| Select, VS, winner | portrait C, its top and belt in the colours of the six costumes ([EXP-0148](../EXP-0148/README.md): D) |
| Life bar | face A (P2's mirrored), `LINN`; also as Dramatic Battle's partner |
| Names | `LINN` from the game's own letters, spaced as in ART-044 (0 pixels differ) |
| Continue screen | her figure with dimmed fight colours |
| Course | the first six of Chun-Li's rows, with Ryu for Charlie, then Charlie and Bison |
| Before Charlie | her talk with him, always |
| Before Bison | her talk with him |
| Shin Akuma | the game's general talk, with her face D, on the game's own conditions |
| Ending | four pictures and twelve messages; two flashes in the second picture only |

**Charlie's talk always plays.** A stock rival needs five super finishes and no lost round. Her
ending takes it for granted that she has met Charlie.

## Changes to the game's files

| Where | Was | Now |
|---|---|---|
| `0.BIN` `0x0600B768`, 73 bytes | zeros | loads `LINS.Z` with 4 MiB, and calls it |
| `0.BIN` `0x06014DE4` | `0x0600DF6C` | the loader above (Versus list) |
| `SELECT.Z` `0x06066230`, `0x06066754` | `0x0600E304` | the loader above (select screen) |
| `SELECT.Z` `0x06068E8C`, 28 bytes | a cursor's square by fighter | jump to the same with Linn on Ken's square (EXP-0134's `choose.py`) |
| `LINN.Z` | EXP-0129's | calls `LINS.Z` for the face and name |
| `DRAMA.Z` | EXP-0134's | calls `LINS.Z` for the partner's name |

At run time `LINS.Z` replaces these constants in memory, which the game's calls read:
`0x060143B4`, `0x0601475C`, `0x060157B8` (names as text), entries 3 and 4 of the list of
drawing routines, and `0x060204B4`, `0x0601EABC`, `0x0601EADC`, `0x060248C8`, `0x0602FA1C`,
`0x06030274`, `0x060226F8` (the story and the continue screen).

## Result

Mednafen 1.32.1, 4 MiB. `a4` and `a9` are two builds; `a9` is the final one.

| Check | Result |
|---|---|
| Arcade as P1, `a9`, eight fights | ending, credits, ranking, title; no exception |
| Arcade as P2, `a9`, eight fights | the same. Rose won once, in the sixth fight, and the run went on from that fight's saved state |
| Arcade as P1, `a4`, from the sixth fight | Charlie's talk, Shin Akuma's fight and talk, Bison's talk, the ending |
| Second picture of the ending, every third frame | both flashes; frame, text and box unchanged |
| Three-line messages | inside the box, a row higher than two lines |
| Loss, continue | countdown in her colours; the roster opens on Ken's square with `LINN`; the cursor moves on from there |
| Versus, Linn–Linn | both names, faces and portraits, two costumes |
| Dramatic Battle, Ryu and Linn | `LINN` and `RYU` over the bar |
| `--linn off` | Track 1 is 0.7.9's, `2797e917…48f5` |

The runs were won by setting life before each hit, as in EXP-0093's `win`.

## Faults found

- `decide_rival` stored its two registers the wrong way round, so Charlie never spoke (`a2`).
- The continue screen gave her Chun-Li's dimmed colours: pink with a white outline.
- After a continue the roster named her `CHUN-LI`, and the cursor, drawn on Ken, moved on
  from Chun-Li's square.
- A build with `BDMUS03.PAK` left out of the list of files failed; `--linn on` without
  `--four-panels on` is now refused.

## Not covered

- A console.
- Her winning quotes are Chun-Li's. The script has none for her.
- The ranking after a clear shows Chun-Li, in the costume of the button Linn was picked with.
- 1 MiB and no cartridge, and the other modes with this build: LIN-010.

## Reproduction

```bash
QA=EXP-0135 bash research/experiments/EXP-0129/build.sh a9 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav
./invenv.sh --with pillow python assets/linn_ending/nameplates.py
export QA=EXP-0135 GOLD_IMAGE=build/EXP-0135/a9
bash research/experiments/EXP-0093/start.sh s1
R=local/evidence/EXP-0135/s1
./invenv.sh python research/experiments/EXP-0093/play.py $R menu
./invenv.sh python research/experiments/EXP-0135/arcade.py $R 1    # or 2: which pad
```

Files are in [evidence.tsv](evidence.tsv).

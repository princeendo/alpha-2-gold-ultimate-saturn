# EXP-0107 — The partner's own voice

Task: DRA-013
Status: DONE (a build option; in no release)
Confidence: CONFIRMED in Mednafen for the checks below. Not run on a console.

## Question

In Dramatic Battle the partner spoke with P1's voice (Colin, on a Saturn, 2026-12-24).
Can the partner have their own, with P1's, the opponent's and the announcer's kept?

## Why it was P1's

Sound memory has a bank for the common sounds and the announcer, one for side 1 and one
for side 2. A sound is asked for by a side and a number, and the partner is on side 1.
The two fighters' banks and the common one leave no room for a third, of about 100 KB
([EXP-0009](../EXP-0009/README.md)).

## Change

`voices` in [dramatic.py](../EXP-0093/dramatic.py), only with a partner that is not a
copy. It loads the partner's `PLnn0.SET` to the cartridge (`0x02540000`) before the
fight, and plays from there:

- The announcer's round numbers ("Round 1" and so on, `0xB656` to `0x12C32` of sound
  memory) are heard only before a round. During it, that space holds a bank 3: the
  partner's tones and songs without the clips, and a buffer of 26 KB. The longest clip
  of any fighter is 23,183 bytes.
- Asking for a voice puts its clip in the buffer. The first 1 KB is there before the
  sound starts, and 1 KB a frame follows. Ken's clips play about 164 bytes a frame.
- Each round's setup, and the end of the fight, put the round numbers back.

The voices use sequence channel 2, the announcer's, so they do not cut P1's off.

| Address | Stock | New |
|---|---|---|
| `0x06019160`, 12 bytes | `2FE62448 4F227FF8 2F521F61` | `D001402B 00090009`, then the address of the new code |
| `0x06019112`, 10 bytes | `2448 2FE64F22 7FF82F52` | `D001 402B0009`, then the address of the new code |

Both routines play a sound for a slot. The jump is there only during the mode's fights.
Another slot, or a sound that is not a voice, goes on in the stock code unchanged.

## Result

Mednafen, 4 MiB, `-sound.volume 0`. `new` is `build/EXP-0105/v3x`, `old` is EXP-0105's
`fix9`. Ryu and Ken against Sakura, with Ken's fireball and rising punch on pad 2.

**The recording** ([at.py](at.py)): at each voice the partner asked for, every clip of
Ryu's and Ken's was compared with the sound of the next half second.

| Build | Request | Best match | Next clip that differs |
|---|---|---|---|
| Old | `60` | Ryu's clip 67 (0.41, 0.32) | 0.12, 0.16 |
| New | the same | Ken's clip 70 (0.29, 0.41) | 0.11, 0.13 |
| New | `61` | Ken's clip 71 (0.34), the same sound as Ryu's 68 | 0.14 |

The scores are far below 1 because music and other sounds are in the recording too.

| Check | Run | Result |
|---|---|---|
| Ken's clips in sound memory | `vc` | Equal to his file, byte for byte |
| "Fight", "K.O." and the rest of the common bank, during play | `vc`, `vr` | Unchanged |
| The round numbers before round 2, after the partner spoke in round 1 | `vr` | Equal to `PLCOM.SET` |
| Ryu's whole course with Guy, assisted | `co10` | Eight fights won, then the ending (followed to the title in EXP-0105's `en9`) |
| Main loops in 300 frames, Ryu and Guy, by fight | `co10` | 295 to 299 |
| The same, Zangief and Rose against Sakura, the slowest pair, six samples each | `spb`, `sb2`; `sp9`, `s92` (five); `spv`, `sv2` | 0.6.0: 290 on average. EXP-0105's fixes: 285. With the voices: 287 |

The pair's samples run from 277 to 294, so the voices cost nothing that shows, and the
fixes one or two frames in a hundred.

All 19 fighters' files fit the sizes used, and no call needs more than two clips; only
Ken's was heard.

A saved state from another build cannot be used with this one: the mode's file is longer,
so files moved on the disc.

## Not covered

- A physical Saturn. Copying to sound memory during a fight is new there.
- The other partners' voices by ear, and the "Round 2" call by ear (its data was checked).
- Pausing in the first frames of a long clip stops its loading but not its playing.

## Reproduction

```sh
python -B -m research.experiments.EXP-0098.build choose build/EXP-0105/v3x course talk
GOLD_SOUNDRECORD=out.wav QA=EXP-0105 GOLD_IMAGE=build/EXP-0105/v3x \
  bash research/experiments/EXP-0093/start.sh NAME
./invenv.sh --with numpy==2.5.5 python research/experiments/EXP-0107/at.py \
  out.wav requests.txt PL010.SET PL000.SET
```

`requests.txt` has a line for each voice, its frame and number, and last `total` with the
frame at the end. [evidence.tsv](evidence.tsv) lists the logs and recordings. They stay
local, under `local/evidence/EXP-0105/`.

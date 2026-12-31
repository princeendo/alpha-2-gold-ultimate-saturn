# EXP-0127 — Linn Kurosawa: art, sounds and frame map

Task: LIN-001
Status: DONE
Confidence: CONFIRMED for the formats and counts; the matching of poses is a design choice, not
yet seen in the game. Which party guest is Linn is UNKNOWN.

Nothing on the disc changes here.

> **Changed by [EXP-0146](../EXP-0146/README.md)** after Colin's first play on a console: her outline
> is her own edge made dark, with nothing added around it, and her stance breathes.

## Question

Does the arcade *Alien vs. Predator* set hold everything a Linn on Chun-Li's code needs, and
does it fit in the 1 MiB set aside for her pictures?

## Answer

Yes, with room. Each of the 327 frame entries of `PL040.Z` has a match: 301 are frames of hers
as they are, 7 are one of her frames flipped, turned or bent, and 19 (the blur of Chun-Li's
hands and feet) are left empty. No new drawing is needed to start, against the plan's guess of
about 50. At 1.125 times with an outline the pictures take 289,283 bytes, less than Chun-Li's own
298,394. With all 237 frames that show Linn it is 448,567 of 1,048,576.

## Inputs

| File | Bytes | SHA-256 |
|---|---:|---|
| `avsp.zip` (SRC-007) | 10,447,343 | `b427b63e7878522ce065a0b5b44ad9ca72ae6e39fa803e96ddda28ed305651ea` |
| `PL040.Z` | 87,319 | `c2a8896d4101bdaf7b4018ab6191c833fd57e1707ad4727ee8fe18045f2ef0dd` |
| `PL04_CHA.BIN` | 298,394 | `3abc5790d8f8d99677a3a4c2ec09e36e3b2ec6b31d8b76e9a4a9b01cbb055e80` |
| `ST01.Z` | 10,848 | `44816435169fe6aebafd1ad97d3f783ef7f63e9c2214ada29b0787d9aa136486` |
| `STAGE01.PAK` | 415,744 | `f07ddcf80ccc3244ab353338cc7045cacda3c8887307fcf161687af9b6cc5bd3` |
| `STAGE01.BIN` | 16,384 | `fb0c3e29206a09f5a467178b2e0111c52e44e91f8b2519c69d2651fbfb03a1e1` |

The disc files are from SRC-001, Track 1. MAME 0.289 is needed only for the sound names. It calls
the set bad because `avp.14m`, `16m`, `18m` and `20m` are 2 MiB: each is the right 1 MiB twice.
Cut to the first half they verify.

## Pictures

[avsp_decode.py](avsp_decode.py) describes the format. The scan finds 1,035 frames in
`0x160000`–`0x17FFFF`, 237 with Linn's tiles (`2000`–`2FFF`, palette `03`). Their animation
scripts are at `16D2BC`–`16F06C` and `1703FE`–`1709DE`. The first description of both formats is
from the public port `lamb2k/avpsaturn`, which has no open licence: we took facts, no code.

| Script | Motion | Script | Motion |
|---|---|---|---|
| `16D2BC` | stand | `16DAC4` | jump kick |
| `16D384` | walk, 12 poses | `16DB18` | katana down, in the air |
| `16D448` | crouch | `16DB80` | high kick |
| `16D490` | jump | `16DC24` | katana slash |
| `16D528`, `16D5AC` | somersaults | `16DCB8` | flip kick |
| `16D68C`–`16D82C` | combo hits | `16DD60` | katana spin |
| `16D8A0` | low katana slash | `16DEC4` | ground cyclone |
| `16D914` | double palm | `16E0FC`, `16E140` | win, reload |
| `16D9B8` | dive | `16ED5C`–`16EFA0` | hurt, down, getting up |
| `1703FE`–`17059E` | pistol, standing | `170632`–`1709BE` | pistol, kneeling and in the air |

Effects are at `030250`–`0302EA` (bolts), `087274`–`0872AC` and `093206`–`0932E8` (bursts),
`07FF5A`–`07FFEE` (slash arcs), `09D28C`–`09D2B6` (muzzle flash) and `093430`–`0934FE` (hits).
The blue ones use palette `0F`, the yellow ones `0C`.

## Sounds

[avsp_qsound.py](avsp_qsound.py) reads the table at `avp.01`+`0x8000`: 223 clips, 24,038 Hz
([qsound_samples.tsv](qsound_samples.tsv)). [commands.lua](commands.lua) sent all 470 sound
commands (26 are music) and [linn_sounds.py](linn_sounds.py) matched them with play as Linn
([linn_sounds.tsv](linn_sounds.tsv)). The driver writes a clip's start address twice, the first
time with the bank of the voice before it, so only the last one counts.

`022A`–`022D` and `022F` are attack shouts, `0231` the flip kick, `0233` the cyclone, `0234` the
katana spin, `0225` pain, `0226` a knockdown, `0265` her choice on the select screen; `0054` is
the pistol, `0055` the katana.

## Chun-Li's file

- The 327 frame entries lie at `Z+0xEB44`–`0x105AF`, 297 of them different.
- **The roadmap has dispatch slots `+0x10` to `+0x1C` as hit box tables. They are tables of
  animations**: `Z+0xCB68` (64, basic), `0xCC68` (96, attacks), `0xCDE8` (48, hurt), `0xCEA8` (48,
  the same for the second case). `+0x54` (`Z+0x8B14`) is the projectiles' table (54). They give
  216 different animations.
- An animation is 12-byte records: count, flags (bit 15 ends it), a *16-bit* offset from
  `Z+0xEB44`, and six more bytes.

[manifest.tsv](manifest.tsv) lists each entry, the animations that use it and its match.
[chunli_manifest.py](chunli_manifest.py) holds the map, and replacements for six whole animations
where the motion differs (walks, jumps, two katana normals).

## The party on Ken's stage

`ST01.Z` holds 64 guest frames, `STAGE01.PAK`+`0x52000` their 624 cells, `STAGE01.BIN`+`0x3000`
the 128 colour rows. Two women could be Linn: frames `23`–`2D` (row `62`, dark hair, long open
dress) and `2E`–`36` (row `65`, short blue-grey hair, red jacket). Published sources say she is
at the party, but none we could read says which she is. [stage01_cameo.py](stage01_cameo.py)
draws both and prints their colours. Costume `C` waits for this (LIN-006).

## Not checked

- No frame has been shown by the game, and no sound played by it.
- The names of the attack slots come from the look of the frames.
- `mvsc.zip` was not needed.

## Reproduction

```sh
F=research/experiments/EXP-0127
./invenv.sh python tools/disc/iso9660.py path/to/alpha2-track1.bin \
    --extract local/evidence/EXP-0127/disc
./invenv.sh python $F/avsp_decode.py local/references/arcade/avsp.zip build/EXP-0127
./invenv.sh python $F/avsp_qsound.py local/references/arcade/avsp.zip \
    local/evidence/EXP-0127/qsound_wav $F/qsound_samples.tsv
./invenv.sh python $F/chunli_manifest.py local/evidence/EXP-0127/disc \
    local/references/arcade/avsp.zip
./invenv.sh python $F/stage01_cameo.py local/evidence/EXP-0127/disc \
    build/EXP-0127/stage01_linn_cameo.png
./invenv.sh python -m pytest -q tests/unit/test_exp0127_*.py
```

`capture.sh` plays the arcade game without a window or sound. Choosing Linn needs
`900C 1000S 2300D 2400A`: input before frame 2220 or so picks the Predator.

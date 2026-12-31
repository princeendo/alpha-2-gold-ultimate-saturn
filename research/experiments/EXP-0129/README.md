# EXP-0129 — Linn on Chun-Li's code in a fight

Task: LIN-003
Status: DONE
Confidence: CONFIRMED in Mednafen; not run on a Saturn

> **Changed by [EXP-0146](../EXP-0146/README.md)** after Colin's first play on a console: the
> hook on the voices stays for one more load, which gives her own yell at a continue.

## Question

With a 4 MiB cartridge, can Linn's art and an edited fighter file replace a marked Chun-Li on
either side, without touching an unmarked one or a console without the cartridge?

## Answer

Yes. A Chun-Li whose slot has 2 at `+0x11F` is Linn from the first frame of the round. There is
no way to set that mark on the disc yet: here the debugger writes it after the select screen.

| Check (0.7.9 with `--linn on`) | Result |
|---|---|
| P1 and P2: stand, walk, crouch, punches and kicks, pistol shot and being hit by it | Right pictures and colours |
| P1: jump, wall jump, fierce slash, throw; P2 thrown, down, getting up | Right pictures |
| Pistol, weakest, from the far side of the screen | Connects (the Kikouken ends short of it) |
| 600 frames, both sides Linn and busy | 600 main loops; 0.7.9 with Chun-Li logs 602 (an interrupt can log one twice, EXP-0118) |
| A whole match, both Linn, then a new fight from the select screen | Ends and loads normally; the next pair (Birdie, marked) is stock |
| Chun-Li without the mark, 4 MiB, 63 pictures and states every 6 frames | Identical to 0.7.9 |
| Marked, no cartridge or 1 MiB | Stock Chun-Li; states identical to 0.7.9 |
| `--linn off` | Track 1 is 0.7.9's, byte for byte (`2797e917…`) |

## How it loads

- [linn.py](linn.py) makes the fighter file for both sides with the builder of EXP-0128: all 327
  frame entries, their layouts, the cell table and six animations are Linn's, by the
  [manifest](../EXP-0127/manifest.tsv). A picture's cells are stored in a row, so every entry
  fits where the stock one was. A picture used twice is stored once.
- Colours: the round's set-up runs after the game has loaded the side's five rows, so its first
  12 bytes now go to added code that writes Linn's rows over them.
- [install.py](install.py) makes `LINN.Z` (482,039 bytes: start code, both files, art) and one
  hook where the fight loads its stage, after the fighters' files. The hook loads `LINN.Z` to
  `0x02600000` once, and the start code copies a marked side's file over Chun-Li's, points the
  side at the art and tells the game its Chun-Li file is no longer loaded.

| Where | Stock | Now | Why |
|---|---|---|---|
| `0x0601EAD8` | the stage loader's address (Dramatic Battle's in 0.7.9) | `0x06043EE0` | the hook, which ends by jumping to the old value |
| `0x06043EE0..0x06043F3F` | zeros | the hook | see below |
| Z+`0` in the fighter file | `2FE6 6E43 907E 2FD6 4F22 03EC` | jump to the added code | colours |
| Z+`0xE850` | `04 05 06` | `7F 7F 7F` | the shot's loops of life; the game itself removes a shot off screen |

## Rejected on the way

- **`0x0600B92C` as the hook's place.** It looks free and is zero in 80 save states, but the game's
  flags of loaded files start at `0x0600B88C` and are cleared from there on. The hook was gone by
  the time the menu was up, and the console reset when it was called.
- **Loading to the uncached address `0x22600000`.** The first build did so and reset. It also had
  the fault above, so this was not proved to be wrong by itself; the cached address is what every
  other cartridge file here uses.

The new place is the upper half of the C library's table of character kinds (`0x06043E60`,
characters `80` to `FF`), which is all zeros. Only number and format text with such a character
would read it.

## Not covered

Stock Chun-Li straight after Linn on the same side, other opponents' throws, and Dramatic Battle. They
belong to LIN-006 and LIN-008.

## Reproduction

`ALPHA2_TRACK1` is Track 1 of the 1996 Saturn Alpha 2.

```bash
bash research/experiments/EXP-0129/build.sh four
export QA=EXP-0129 GOLD_IMAGE=build/EXP-0129/four GOLD_CART=extram4   # or extram1, none
bash research/experiments/EXP-0093/start.sh c1
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0129/c1 menu
bash research/experiments/EXP-0129/versus.sh local/evidence/EXP-0129/c1 both 02 02
./invenv.sh python research/experiments/EXP-0129/strip.py local/evidence/EXP-0129/c1 both \
    build/EXP-0129/t2.png 12 6 left:4 down+left:4 down:4 down+right:4 right:4 right+z:4 -:140
```

Mednafen 1.32.1 with the agent of EMU-020 (Night Warriors Deluxe), muted, as in EXP-0093.
Files are in [evidence.tsv](evidence.tsv).

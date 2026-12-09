# EXP-0050 — Which colour banks can the beret sprite use? (CAM-017)

Task: CAM-017
Status: DONE
Confidence: SUPPORTED (one arcade run, P1 Cammy, no cart)

## Observation and hypothesis

Colin's first choice for the red beret is the extra beret sprite
(EXP-0049 `second-sprite`), which needs a 16-colour bank of its own. The
EXP-0049 bank map found no bank zero in every one of 27 states, but a bank
can hold leftover colours and still be unseen. Hypothesis: some banks of
the CRAM shadow (`0x06053C0C`) are not referenced by anything on screen
during a fight, so writing them changes no pixel.

## Controlled change and prediction

For one bank at a time, all 16 words in the shadow are set to magenta
(`FC1F`) before each of 6 frames, and nothing else changes. If the bank is
unused, the screenshot after 6 frames equals the unpoked one, and the
magenta reaches colour RAM (the game uploads the shadow and does not
rewrite that bank).

## Inputs, tool versions, and configuration

- Image: the CAM-015 default build `build/EXP-0048/image` (as EXP-0049).
- States: the nine EXP-0049 `parts-none` fight states (Training, classic
  Cammy P1, no cart): idle, jump, block, spiral, spike, crouch, crouch-c,
  stand-c, stand-x.
- Mednafen 1.32.1 agent build via EXP-0028 `launch.sh` (`-sound.volume 0`,
  isolated profile, cart none).
- Tool: `bank_probe.py` (this folder); tests
  `tests/unit/test_exp0050_bank_probe.py`.

## Procedure and exact commands

Per state `S`, in its own run directory with `P-S.mc0` copied in:

```bash
bash research/experiments/EXP-0028/launch.sh RUN "build/EXP-0048/image/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B research/experiments/EXP-0050/bank_probe.py RUN P-S.mc0 6 > RUN/probe.txt
```

The probe first runs the state twice unpoked; both screenshots matched in
all nine states (`repeatable True`). Then all 128 banks `000`–`7F0`.

## Observed result and evidence

- Controls: P1 body `700` changed 2,918 pixels and P2 body `6B0` 4,116 in
  idle; `7F0` changed none.
- Free banks per state (changed 0, magenta uploaded): 56–62 of 128.
- **Free in all nine states (49):** `170 190 1A0 1B0 1C0 1D0 1E0 1F0 210 220 230 260 360 400 410 490 4A0 4C0 4D0 4E0 4F0 510 540 550 590 5A0 5B0 5C0 5D0 5E0 5F0 650 660 670 6A0 6C0 6D0 6E0 6F0 710 720 730 740 750 760 770 790 7A0 7F0`.
- Four bank/state pairs were overwritten by the game within 6 frames
  (`uploaded False`, all also visible): `090 270 280` in jump, `130` in
  spike. They are live, not candidates.
- Evidence: `local/evidence/EXP-0050/`; hashes in `hashes.sha256` (36
  files), SHA-256 `14726de17ff808a2ddb0d8bf5874160c71ba3e4d1390820f818d10060440de78`.

### Step 2: whole arcade run (Colin asked to check `7F0`)

Still frames miss colours that only appear on events, so `watch_banks.py`
fills each candidate bank with its own magenta shade (B 31, R 30–31, G =
index), logs CPU writes to those shadow bytes and writes the shade back
after one, wins each round on time (EXP-0041 `demo_trace.py win`), and
screenshots every 30 frames. Start: EXP-0043 `cammy-none-clear/fight1-active.mc0`
(Cammy vs Birdie, arcade, no cart; image `build/EXP-0043/image`, Track 1
`effdbe1fe68fe8543d8533ae7906b43feab495a75d9c2e5e35b5b8c7d9db907f`), SHA-256
`58dc9d709f1cb9fc4ce49d178409921fadfb8d6389be6374ee86673f6b8beeb3`.

```bash
./invenv.sh python -B research/experiments/EXP-0050/watch_banks.py RUN fight1-active FRAMES BANK...
```

- Controls: `watch_7f0` (since generalised) on P2's body `6B0` saw writes
  and 4,747 magenta pixels; on `7F0` it saw 308 magenta pixels at frame
  1,348: **the round timer's digits** (`wb`/`w7f0-002.png`), used while the
  timer flashes at low time and at round end. Training mode has no timer,
  so step 1 missed it. `7F0` is not free.
- The 49 step-1 banks in a live arcade round (`probe-arcade`): all 49
  still changed no pixel, so event-driven use needs the long watch.
- 3,000 frames, all 49 banks (`watch-arcade`): 28 seen on screen, mostly
  stage backgrounds and round-transition screens.
- 20,000 frames (1,077 s), the other 21 (`watch-arcade-21`): opponents
  Birdie `06`, Gen `11`, `13`, Ken `01`, Dhalsim `0F`, `08`, `0E`, `03`,
  and Bison `0A` (about 840 frames of that fight). Seen: `260 360 490 4A0
  4D0 540 550 590 5A0 5B0 5C0 5D0 5E0 660 710`. `710` (next to P1's body)
  first at frame 3,587, fight 3. `540`–`5E0` together at fight 7, a stage
  background. `660` overwritten at four opponent loads, seen at frame
  17,947.
- **Never on screen and never written: `1E0 4F0 510 5F0 6A0`.** `190` was
  never seen but was overwritten once (at Gen's load), so it is riskier.

### Step 3: the five survivors in the uncovered cases (Colin chose `6A0`)

Same `watch_banks.py`, banks `1E0 4F0 510 5F0 6A0`, four runs in parallel:

| Run | Image, cart | Start | Frames | Seen | Shades lost at a pair change |
|---|---|---|---:|---|---|
| `watch5-mirror-none` | EXP-0048, none | EXP-0048 `mirror-none/M-M-live.mc0` (classic Cammy mirror) | 6,000 | none | none |
| `watch5-mirror-4m` | EXP-0048, 4 MiB | EXP-0048 `mirror-4m/M4-M-live.mc0` | 6,000 | none | none |
| `watch5-attract-none` | EXP-0048, none | EXP-0048 `attract-none/from-E-fight1-live.mc0` (opponents `0C`, `06`, `04`) | 6,000 | none | none |
| `watch5-arcade-4m` | EXP-0043, 4 MiB | EXP-0044 `cammy-4m-select-1/fight1-active.mc0`, nine opponents to Bison and past | 32,000 | **`6A0`**, frames 20,894–22,064 | none |

`cart.txt` was not written by these runs; `mednafen.log` confirms `Cart:
4MiB Extended RAM` for the 4 MiB runs and `Cart: None` for attract.

- **`6A0` is the colour of the dialogue text after the Bison fight**
  (`wb-20894.png`: Bison's lines drawn in `6A0`'s shade, 2,267–3,376
  pixels). Cammy's sprite is in that scene too. No fight, mirror match or
  attract fight used it.
- **`1E0 4F0 510 5F0` were never on screen in any run**: both arcade runs
  (no cart and 4 MiB, through the post-Bison scene), both mirror matches
  and the attract fights.
- The logged writes (1,632 in attract, 5,752 in the 4 MiB arcade run) come
  from a loop that copies the whole shadow (`PC 0601B528`–`0601B538`, end
  bound `R2 = 06054C0C`) at scene changes, so every watched bank is
  rewritten then. A beret bank therefore has to be set in whatever source
  that copy reads, not only in the shadow. The source is not identified.

## Conclusion and uncertainty

Colour does not block the extra beret sprite. `6A0`, Colin's pick, is safe
in fights but is the post-Bison dialogue text colour, with Cammy on screen.
A sprite there would need its colours restored after that scene, or the
text would turn red. `1E0`, `4F0`, `510` and `5F0` were never on screen
in any run (nine Training states, two full arcade runs on both cart
settings, classic mirror matches on both, attract fights). `7F0`, the first
candidate, is the round timer's flash colour.

Not covered: Cammy's own supers (rounds are won on time), the ending past
frame 32,000, Versus and Survival modes, and uses shorter than the
30-frame screenshot interval. The scene-change copy rewrites every bank
from a source not yet found, so the build must write the beret colours
there.

Colin chose `510` for the beret sprite (2026-12-09).

## Reproduction

Step 1: as above, for each of the nine states, about 2 minutes each.
Step 2: the `watch_banks.py` command above, one run per bank list; 20,000
frames take about 18 minutes.

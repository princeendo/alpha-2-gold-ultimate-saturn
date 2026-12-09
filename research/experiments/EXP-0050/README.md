# EXP-0050 — Which colour banks can the beret sprite use? (CAM-017)

Task: CAM-017
Status: DONE
Confidence: SUPPORTED (one stage, Training mode, P1 side only)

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
- Evidence: `local/evidence/EXP-0050/probe-*/probe.txt`; hashes in
  `local/evidence/EXP-0050/hashes.sha256` (18 files), SHA-256
  `1217fecef8b59e3f35041f50fdcad33d0b5ebd337a62d890cf33955b6d23c2a8`.

## Conclusion and uncertainty

The extra beret sprite is not blocked on colour: 49 banks change no pixel
in any of the nine fight states, and the game leaves them alone for 6
frames. `7F0` (last bank) and `710`–`7A0` (next to P1's body bank) are
the nearest candidates.

Not covered: other stages (VDP2 backgrounds may use these banks), round
start and KO, super-move flashes, hit sparks other than those in these
states, P2 side and mirror matches, and Alpha (kick) Cammy. A bank also
needs to stay untouched for a whole match, not 6 frames. The next step is
to pick one bank and watch its shadow words for writes across a full match
on several stages.

## Reproduction

As above, for each of the nine states. Each run takes about 2 minutes.

# EXP-0033 — Arcade Gen music level (BGM-003)

- Task `BGM-003`
- Status `DONE`
- Confidence `CONFIRMED` offline and in Mednafen 1.32.1 with no cart and
  4 MiB. With +10.41 dB and a peak limiter, the arcade Gen body plays
  within 0.1 LU of the Saturn body. A clip-free linear gain alone cannot
  get within 1 LU. Emulator and offline only.

The record has two parts. The first gate (linear gain) failed, and Colin
chose the peak limiter on 2026-12-06 ([decision](#decision-2026-12-06)).
The second gate (gain plus limiter) passed, and that level is now the
builder default.

## Observation and hypothesis

On hardware (HW-001, H3), the arcade arrangement of Gen's theme sounded "a
little quieter" than the Saturn one with both carts. EXP-0032 also found
that the Arcade Gen stream scored lowest of all fights. No level had been
measured.

Hypothesis (the ledger's plan): a build-time linear gain on the arcade PCM
brings the arcade body to the Saturn body's loudness within a stated
tolerance, offline and in a matched Mednafen capture, with no clipping and
with loops and transitions unchanged.

## Design

**Metric.** ITU-R BS.1770-4 integrated loudness (K-weighted, gated) of one
loop body: the whole `S121.MUS` (51.968 s) and `S3D1.MUS` (50.496 s)
files. [loudness.py](loudness.py) uses the published 48 kHz K-weighting
coefficients after resampling. Synthetic tests check the BS.1770 reference
tone (997 Hz, 0 dBFS in one channel, -3.01 LKFS) and the relative gate.
FFmpeg 9.0.1 `ebur128` gives the same three body values to 0.1 LU
(`S121` -12.6, arcade control -23.0, candidate -14.3 LUFS).

**Tolerance: ±1 LU.** This is the EBU R 128 tolerance for programmes that
cannot be normalised exactly, and about the smallest level step listeners
notice on programme material. It was chosen after the first stream
measurement but does not depend on it.

**Build-time gain.** `render()` in [EXP-0006 build_cue.py](../EXP-0006/build_cue.py)
takes an optional `gain_db` applied to the resampled PCM before encoding.
The default (0) leaves the EXP-0006 payloads unchanged. A gain that would
round any sample outside the 16-bit range raises `Clipping`, which
replaced the encoder's silent clip for scaled output. The combined
builder (the normal entry point) passes `--gen-gain DB` through. In the
first gate its default was 0. After the decision the default became
+10.41 dB with the limiter (below), and `--gen-gain 0` reproduces the
EXP-0032 image.

**Failure cases.** The INT-001 design-review failure case
(`--layout prototype`) must still exit 1 and write nothing. The gain that
matches loudness must also exit 1 and write nothing when it clips.

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Stock Track 1 (`local/disc_images/saturn_gold_us`) | 472,573,248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| Stock Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| Stock CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| EXP-0005 `final-isolated/run.wav` | 29,568,048 | `dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59` |
| EXP-0025 `portrait-stock/cammy-portrait.bin` | 9,728 | `8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e` |
| EXP-0003 `track1-files.json` | 119,217 | `6ca4a98a20b75004bdada3fbaae1391ec43db884c5f70c7b62ead6fc9d8cf04e` |
| SCSP key-on trace Mednafen 1.32.1 (`aud-002-build`, as EXP-0032) | 12,729,528 | `c1da9f151c5bbc737b9b7c6cf7455797d8ea28dc9b7d55634d6412f71ed9c41e` |

Python 3.13.13, NumPy 2.5.5, SciPy 1.18.1, FFmpeg 9.0.1. The unchanged
`night_warriors_deluxe/tools/disc/iso9660.py` at
`876cd71192cd0c6e6df979bf402169d14db3471d` catalogs each image. Captures
use the EXP-0028 launcher: SDL dummy video and audio, background app,
`-sound 1 -sound.volume 0 -sound.rate 48000`, `-soundrecord`, the isolated
`local/mednafen/gold-us` profile with the NA BIOS.

## Images

[build_all.sh](build_all.sh) runs the combined builder five times with the
final defaults. Before the default changed, the same images came from
defaults (control), `--gen-gain 10.41` (match), `--gen-gain 8.7`
(candidate) and `--gen-gain 10.41 --gen-limiter` (limited), with the same
hashes and errors.

| Build | Arguments | Exit | Output |
| --- | --- | ---: | --- |
| control | `--gen-gain 0` | 0 | Track 1 `183f12e66a3abb85eef63882820bf6575f8ee849e09b8581f6265d98901d4037`, the EXP-0032 default image byte for byte |
| prototype | `--layout prototype` | 1 | none. `Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3` |
| match | `--gen-gain 10.41 --no-gen-limiter` | 1 | none. `Clipping: gain +10.41 dB would clip 9 samples (peak +1.65 dBFS)` |
| candidate | `--gen-gain 8.7 --no-gen-limiter` | 0 | Track 1 `ce5f40d0dd57fb9621769af7f5cfea48a98af13d3a95baade070abb303ba8549` |
| limited (default) | none | 0 | Track 1 `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` |

Each image is 481,282,704 bytes, and Track 2 and the CUE are stock. The
independent catalog of each reports 204,627 sectors with no sync, mode or
address errors. That catalog does not check EDC/ECC. The builder checks
them as it writes each sector, and the [gate review](#gate-review-2026-12-06)
rechecked the changed sectors. Between control and either candidate only the 3,396
sectors of the two arcade extents differ (`S3D0` LBA 201081, 240 sectors;
`S3D1` LBA 201321, 3,156 sectors). Sizes and LBAs are unchanged.

| File | Control SHA-256 | Candidate (+8.7 dB) SHA-256 | Limited (default) SHA-256 |
| --- | --- | --- | --- |
| `S3D0.MUS` (491,520 bytes) | `e8a7e03d251c101d8384d1ba30e6548186e6fcbe14be987538a68762d3820fb9` | `16de822cbeae213362bc92bb1e30636f2c74fe4cbce97af73079612532a84260` | `4ddc24720f3ed15d5290dacb36fa31fdfc41e25c67f0059ddc2004748879ae8c` |
| `S3D1.MUS` (6,463,488 bytes) | `e4b2160697c2c61d1e14c1f68104156350ad6cd6b1b7290c9807a682c70b5e5a` | `ea500c77214a06765f9d1884490b84c123890711885b8f06f72d0af309e1bec2` | `0a218c5ac7c2f7fba66f6b854cc66d686b3dd07abfde2c3aa498ce6dc25aa4d2` |

## First gate: linear gain (failed)

### Offline result

[offline_gate.py](offline_gate.py) on the stock, control and candidate
catalogs with gain 8.7 (`local/evidence/EXP-0033/offline-gate.txt`):

| Stream | Seconds | LKFS | RMS dBFS | Sample peak | True peak | At 16-bit limit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saturn `S120` intro | 4.608 | -11.80 | -14.51 | -0.00 | 0.00 | 0 |
| Saturn `S121` body | 51.968 | -12.59 | -15.02 | 0.00 | +0.09 | 4 |
| Arcade `S3D0` intro, control | 3.840 | -22.45 | -24.70 | -10.35 | -10.09 | 0 |
| Arcade `S3D1` body, control | 50.496 | -23.00 | -25.43 | -8.76 | -8.68 | 0 |
| Arcade `S3D0` intro, +8.7 dB | 3.840 | -13.75 | -16.00 | -1.65 | -1.39 | 0 |
| Arcade `S3D1` body, +8.7 dB | 50.496 | -14.30 | -16.73 | -0.06 | +0.02 | 0 |

- The stock arcade body is **10.41 LU** quieter than the Saturn body
  (intro 10.66 LU). This is far more than "a little".
- The arcade PCM peaks at 11,954 (-8.76 dBFS), so the largest gain that
  does not clip is **+8.76 dB**. It leaves the body **1.66 LU** short. The
  0.1 dB candidate step (+8.7 dB) leaves 1.71 LU. **Level: FAIL** at ±1 LU.
- The matching gain (+10.41 dB) would clip 9 samples in five places, each
  under 0.2 ms: `S3D0` 0.719 s (+0.06 dBFS), `S3D1` 40.000 s (+0.06),
  40.113 s (+0.36) and 46.727 s (four samples, up to +1.65 dBFS).
- No candidate sample reaches the 16-bit limit. **PASS.** (The Saturn
  `S121` itself has four samples at the limit.)
- Every candidate sample is the control's times the gain to within
  rounding (largest error 1.860, bound 1.861), sizes and LBAs are the
  control's, and the intro-to-body and wrap steps scale with the gain, so
  loop points and the handoff are unchanged. **PASS.**
- Only the arcade extents changed in Track 1. **PASS.**

The offline gate fails on level alone.

### Mednafen captures

**Route.** [gen_route.sh](gen_route.sh) is the EXP-0032
`capture_route.sh` schedule for course `0x78` (boot idle 609, roster idle
120, Cammy from the M. Bison cell), whose fight one is on Gen's stage. The
Options step either presses Right (Arcade) or waits the same 26 frames
(Saturn). Fight one is held live for 8,400 frames (140.4 s) by EXP-0032
`long_round.py`, and the run stops after it. [runs.sh](runs.sh) launches
it muted and off-screen with the EXP-0032 SCSP key-on trace build. Every run
read course `78`, stage word `00 11`, Cammy (`1E`) against Gen (`11`), and
a single request for cue `12`. The RAM buffers named `S120`/`S121` with
Saturn and `S3D0`/`S3D1` with Arcade.

**Measurement.** [capture_level.py](capture_level.py) first finds the
intro and body onsets and the first repeat. A single 2 s excerpt at body
1 s (the EXP-0032 probe) matched a repeated phrase in the arcade body
47 ms late. The script therefore maximises the mean correlation of twelve
excerpts. The music level comes from stretches with no sound-effect or
voice key-on in the preceding 1 s. Each is at least 0.4 s long, and about
9–19 s of each two-pass window qualifies. In those stretches the
recording's K-weighted power is compared with the decoded body's at the
same position. A first version fitted least-squares gains per 1 s window
instead. It gave the arcade stream about 0.65 of the Saturn gain at every
analysis band, because the played arcade copy correlates less with its
stream under fight sound. A power ratio does not depend on correlation,
and with it both streams show the same mixer gain. The mix loudness of
one body loop is printed for information only. The rounds' sound effects
differ (below).

**Loop rule.** The first version of the script also required the
EXP-0032 excerpt rule: 90 % of the 2 s excerpts at 5 s steps, and the seam
excerpt, within 10 ms. The unchanged stock arcade stream (control) failed
that rule, so it cannot judge "unchanged". The loop now passes when the
period equals the body length within 0.03 s, the intro-to-body gap is
within 10 ms, and the repeat scores at least half the body onset. The
excerpt rule is still printed, for information. All reports below are from
the final script. The rule was changed after the control result.

| Run | Long round frames | Intro → body gap | Period (file) | In-game gain | Music LKFS | Arcade − Saturn |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| candidate, Saturn, no cart | 5251–13651 | -1.7 ms | 51.9644 s (51.9680) | -1.67 dB | -14.25 | |
| candidate, Saturn, 4 MiB | 5251–13651 | -1.7 ms | 51.9644 s (51.9680) | -1.67 dB | -14.25 | |
| control, Arcade, no cart | 5257–13657 | -2.6 ms | 50.4924 s (50.4960) | -1.63 dB | -24.63 | **-10.38 LU** |
| candidate, Arcade, no cart | 5256–13656 | -2.6 ms | 50.4924 s (50.4960) | -1.65 dB | -15.95 | **-1.70 LU** |
| candidate, Arcade, 4 MiB | 5252–13652 | -2.8 ms | 50.4925 s (50.4960) | -1.53 dB | -15.83 | **-1.58 LU** |

- **Level: FAIL** with each cart. The in-game shortfall (-1.70 and
  -1.58 LU) is the offline one (-1.71 LU). The control shows that the
  stock arcade level is 10.4 LU low in game too. The music-only gain varies
  by at most 0.14 dB between streams, and by 0.03–0.14 dB between
  stretches of one run. The same no-cart pair with a 1.5 s guard (8 s of
  stretches) gives -1.69 LU.
- **No clipping: PASS.** Recording peaks are -0.95 to -1.06 dBFS, and no
  sample is at the 16-bit limit.
- **Loops and handoff unchanged: PASS** under the final rule. The candidate's arcade period and
  intro-to-body gap equal the control's, and EXP-0021 measured 50.4924–
  50.4925 s on the stock arcade stream. Both streams run about 3.6 ms
  short of their file length, which is the emulator's clock. The Saturn
  loops pass the EXP-0032 excerpt rule (20/20, seam +1.5 ms). The arcade
  runs do not: 13/20 control, 16/20 and 18/20 candidate, and the seam
  excerpt not found within 10 ms. At the predicted positions those
  excerpts do correlate (0.24–0.49), but repeated bars 0.18–0.21 s away
  score higher under fight sound. The control fails worse than the
  candidate, so this is the detector on this music, not the gain.
  Pause and round transitions were not rerun. The program bytes and every
  stream length equal the EXP-0032 image, so EXP-0021's pause and
  round-two checks carry over by construction, not by test.
- **Determinism and sound effects.** The Saturn recordings with no cart
  and with 4 MiB are byte-identical (`04ca2b54…1a31b`). The three Arcade
  runs entered the long round at frames 5256, 5252 and 5257, so their CPU
  fights differ, and EXP-0032 `compare_keyons.py` reports different
  sequences (control 566, candidate 474 and 542 bank key-ons). Neither a
  soundtrack switch nor this gain could therefore be checked key-on for
  key-on. The gain changes only the two arcade extents (offline check 4),
  so it cannot reach the sound-effect path. The run-to-run drift on the
  Arcade path is a new observation.

Recordings are under `local/evidence/EXP-0033/runs/` (48 kHz stereo).

| Recording | Bytes | SHA-256 |
| --- | ---: | --- |
| `candidate-saturn-none/run.wav` | 43,815,944 | `04ca2b542b471228d822baff3f328dcf950eb098beac47304caa440b1671a31b` |
| `candidate-saturn-extram4/run.wav` | 43,815,944 | `04ca2b542b471228d822baff3f328dcf950eb098beac47304caa440b1671a31b` |
| `candidate-arcade-none/run.wav` | 43,831,992 | `8f31d4af7d0b63e14f59772503411aa93b615e01e6e828d96ccb171de6acd2cc` |
| `candidate-arcade-extram4/run.wav` | 43,819,156 | `c87b4f4732635ea3e4755629e468c7326e1b437df93bdac826e7fabad9dcb398` |
| `control-arcade-none/run.wav` | 43,835,204 | `5cc549c80a2360c6f23415b945207bfb072bf20f682efb07bb3bd0b009a4f2df` |

Reports: `level-none.txt` (`eee0881d…a38c`), `level-extram4.txt`
(`670dbc6f…5b7f`), `level-control-none.txt` (`90545cd5…2a1e`),
`level-none-guard1.5.txt` (`ff91f4f7…4246`), `offline-gate.txt`
(`f30aaf23…3e23`), and the three `keyons-*.txt` comparisons.

### First-gate conclusion

The design needed revision. A linear build-time gain cannot match the
arcade Gen music to the Saturn arrangement within ±1 LU without clipping.
The arcade body is 10.41 LU quieter offline and 10.38 LU quieter in
Mednafen. The game's mixer applies the same gain to both streams, so the
whole difference is in the PCM. The largest clip-free gain (+8.76 dB;
+8.7 dB built) leaves 1.71 LU offline and 1.58–1.70 LU in game. The
matching gain clips 9 samples. Everything else in the gate passes: no
clipping, unchanged sizes, LBAs, loop period and handoff, and changes
confined to the two arcade extents.

The options put to Colin were:

1. **Allow a short peak limiter** on the arcade PCM so the full +10.41 dB
   fits. It would act only at the five places listed above (under 0.2 ms
   each, at most 1.65 dB of gain reduction). The expected result is within
   0.1 LU of Saturn. It needs one more build, an offline gate and a capture
   pair.
2. **Accept ±2 LU** and ship `--gen-gain 8.7` as the default: no change
   beyond linear scaling, and the arcade body stays about 1.7 LU quieter.
   The measured candidate already passes every other check.
3. **Keep the stock level** (the arcade theme stays about 10 LU quieter).

## Decision (2026-12-06)

Colin chose option 1, the peak limiter.

## Second gate: gain and peak limiter (passed)

**Limiter.** `limit()` in [EXP-0006 build_cue.py](../EXP-0006/build_cue.py)
works on each part after the gain. For every stereo frame, the needed gain
is `min(1, ceiling / peak of both channels)`, with the ceiling at
-0.1 dBFS (32,391.9), so no sample can reach the 16-bit limit. It takes the
minimum need over ±64 samples (2 ms at 32 kHz), then smooths with a
129-tap Hann window. A smoothed value is an average of minima whose
windows all contain that frame, so it never exceeds the frame's need.
Gain reduction starts and ends gradually, and reaches at most 128 samples
(4 ms) either side of an over. Both channels share the gain. The body is
padded as a loop, the intro at its edges. Frames with no over nearby keep
the plain scaled value. `--gen-limiter` (now the default) enables it.
Synthetic tests check the ceiling, the reach, linked stereo, a smooth
ramp, loop wrap, and no change without overs.

### Offline result

`offline_gate.py ... limited-files.json 10.41 --limited`
(`offline-gate-limited.txt`, `93d6e3c9…6bd6`): **GATE PASS**.

| Stream | Seconds | LKFS | RMS dBFS | Sample peak | True peak | At 16-bit limit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Arcade `S3D0` intro, limited | 3.840 | -12.05 | -14.29 | -0.10 | +0.16 | 0 |
| Arcade `S3D1` body, limited | 50.496 | -12.59 | -15.02 | -0.10 | 0.00 | 0 |

- **Level: PASS.** Body -0.00 LU, intro -0.25 LU against Saturn (FFmpeg
  `ebur128`: -12.6 and -12.0 LUFS against -12.6 and -11.8).
- **No clipping: PASS.** Sample peaks are -0.10 dBFS. The true peaks
  (+0.16, 0.00 dBFS) are no higher than the Saturn `S121` body's (+0.09).
- **Loops and handoff unchanged: PASS.** Sizes and LBAs are the
  control's. Every frame outside the limiter's reach is the control's times
  the gain to rounding. Every departure lies inside that reach and moves
  towards zero (`S3D0` 233 frames, `S3D1` 1,198 frames). The intro-to-body
  and wrap steps are the control's times the gain.
- **Only the arcade extents changed: PASS** (3,396 sectors).

The limiter acted in seven places. The ceiling is 0.1 dB under full scale,
so two places that did not clip at +10.41 dB were also limited.

| Part | Region | Length | Scaled peak → limited |
| --- | --- | ---: | --- |
| `S3D0` | 0.7157–0.7230 s | 7.4 ms | +0.06 → -0.10 dBFS |
| `S3D1` | 21.2072–21.2122 s | 5.0 ms | -0.10 → -0.10 dBFS |
| `S3D1` | 39.2159–39.2224 s | 6.4 ms | -0.07 → -0.10 dBFS |
| `S3D1` | 39.9968–40.0042 s | 7.3 ms | +0.06 → -0.10 dBFS |
| `S3D1` | 40.1089–40.1164 s | 7.5 ms | +0.36 → -0.10 dBFS |
| `S3D1` | 41.8790–41.8857 s | 6.6 ms | -0.07 → -0.10 dBFS |
| `S3D1` | 46.7232–46.7308 s | 7.7 ms | +1.65 → -0.10 dBFS |

### Mednafen captures

The same route and script on the limited image, `limited-{saturn,arcade}-
{none,extram4}`. Each read course `78`, stage `00 11`, Cammy against Gen,
one cue `12` request, and the expected names.

| Run | Long round frames | Intro → body gap | Period (file) | In-game gain | Music LKFS | Arcade − Saturn |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| limited, Saturn, no cart | 5255–13655 | -1.6 ms | 51.9643 s (51.9680) | -1.65 dB | -14.24 | |
| limited, Saturn, 4 MiB | 5251–13651 | -1.7 ms | 51.9644 s (51.9680) | -1.67 dB | -14.25 | |
| limited, Arcade, no cart | 5252–13652 | -2.8 ms | 50.4925 s (50.4960) | -1.57 dB | -14.16 | **+0.08 LU** |
| limited, Arcade, 4 MiB | 5252–13652 | -2.8 ms | 50.4925 s (50.4960) | -1.57 dB | -14.16 | **+0.09 LU** |

- **Level: PASS** with each cart (`level-limited-none.txt` `6521705d…5d5c`,
  `level-limited-extram4.txt` `36225a97…2d6f`). With a 1.5 s guard (5 s of
  stretches) it is +0.09 LU (`1ad55055…d998`).
- **No clipping: PASS.** Recording peaks are -0.99 to -1.07 dBFS, and no
  sample is at the limit.
- **Loops: PASS.** The arcade period and handoff equal the control's
  (50.4924 s, -2.6 ms) to 0.1 ms and 0.2 ms. On the EXP-0032 excerpt rule
  the arcade runs place 18/20 (control 13/20), for information.
- **Determinism.** The two limited Arcade recordings are byte-identical
  (`fe1cb420…369a`). The 4 MiB Saturn recording is byte-identical to the
  first gate's two Saturn recordings. The limited no-cart Saturn run
  entered the long round four frames later, at 5255. Run-to-run drift of a
  few frames therefore happens on either path. It is not specific to the
  Arcade stream.

| Recording | Bytes | SHA-256 |
| --- | ---: | --- |
| `limited-saturn-none/run.wav` | 43,828,784 | `1a9c3401936f7a501d6d7a74ed94359b92ed372e2491ff69e7790ea97cbf78ec` |
| `limited-saturn-extram4/run.wav` | 43,815,944 | `04ca2b542b471228d822baff3f328dcf950eb098beac47304caa440b1671a31b` |
| `limited-arcade-none/run.wav` | 43,819,156 | `fe1cb42031c25c5dbb7538aa815e0bcceba540b4dfd13df30f1293e3e907369a` |
| `limited-arcade-extram4/run.wav` | 43,819,156 | `fe1cb42031c25c5dbb7538aa815e0bcceba540b4dfd13df30f1293e3e907369a` |

## Conclusion and uncertainty

BGM-003 passes in Mednafen and offline. With +10.41 dB and a 2 ms
look-ahead peak limiter at -0.1 dBFS, the arcade Gen body is within
0.1 LU of the Saturn body offline (-0.00 LU) and in game (+0.08 LU with no
cart, +0.09 LU with 4 MiB). No sample clips. The loop period and the
intro-to-body handoff are unchanged, and only the two arcade files'
samples change. The limiter touches seven spans of 5–8 ms, with at most
1.75 dB of reduction. This level is now the combined builder's default
(Track 1 `7671b4fd…c8136`).

Uncertainty: emulator and offline only. Hardware loudness through the
Saturn's analog stage is untested (HW-002). The loudness tolerance was
chosen after the first stream measurement, and the capture loop rule was
changed after the control failed the EXP-0032 excerpt rule. Neither
change affects the limited result, which is within 0.1 LU and matches the
control's loop timing. The limiter was not judged by ear. Sound effects
and voices were not compared key-on for key-on, because runs drift by a
few frames. The gain only changes the two arcade extents, so the sound
effect path cannot be affected. Pause and round transitions were not
rerun. The program bytes and stream lengths equal the EXP-0032 image, so
EXP-0021's checks carry over by construction, not by test. The intro is
0.25 LU quieter than the Saturn intro, within tolerance.

## Gate review (2026-12-06)

Two read-only reviews of `23bd72c` tested this record against the
BGM-003 finish criteria. One tried to disprove memory and resource
ownership from the builder's claims, file sizes and sector arithmetic.
The other tried to disprove the user-visible result from the recordings
and decoded streams. Neither ran an emulator.

**Supported.**

- Images. A rebuild from `23bd72c` with no arguments gives Track 1
  `7671b4fd…c8136`, and `--gen-gain 0` gives the EXP-0032 image. Both
  failure builds exit 1 and write nothing.
- Ownership. There is no linker map. The builder's claim map
  (`merge()`/`claims()` in EXP-0027 `build_combined.py`) stands in for
  it, and the music component's claims (`0.BIN`, `OPTION.Z`, the
  selector cave) do not depend on the gain. A byte compare of control and
  default Track 1 differs only from byte 472,942,530 to 480,929,904,
  sectors 201081–204476, the two arcade extents. Sync and headers are
  unchanged, and EDC and P/Q ECC are valid in all 3,396 changed sectors.
  `0.BIN` and `OPTION.Z` hash the same. `.MUS` has no header, and
  `limit()` keeps the array length, so the sound RAM stream buffer
  (`0x78000..0x80000`, EXP-0009) is fed the same amount.
- Level. An independent decoder and FFmpeg `ebur128` give the limited body
  -12.6 against -12.6 LUFS and the intro -12.0 against -11.8. All nine
  recording hashes match, and `capture_level` reproduces its report. A
  check without the key-on trace (10th-percentile block power against the
  decoded stream) gives the same mixer gain on both soundtracks.
- The cart setting was applied (`Cart: None` and `Cart: 4MiB Extended
  RAM` in the logs, different state sizes). Identical recordings across
  carts are determinism, so the no-cart and 4 MiB levels are one
  measurement, not two.
- No clipping, and loop period, handoff and intro onset as recorded above.

**Corrected.** The limiter ceiling is 32,391.9, not 32,390. Seven limited
samples lie between the two, and none reaches 32,767.

**Open, moved to HW-002 (Colin, 2026-12-06).**

- Transitions. Pause and the round-two cut were not rerun. Their timing
  cannot change, but the arcade stream now meets those cuts about 10.4 dB
  louder, and a click there is untested.
- Sound effects and voices after a soundtrack switch were not compared,
  and no run used a two-player or deterministic replay. Whether the louder
  arcade music masks effects was not measured.
- The limiter was not heard. The worst span (`S3D1` 46.72 s) is a 1.75 dB
  gain dip whose residual is -17 dB against the music for about 8 ms. The
  other six are 31–73 dB down.
- The capture never places the loop seam (+0.35 s on every arcade run,
  control included). The wrap is shown offline.
- No cart other than none and 4 MiB was run. The cart does not affect the
  stream audio.

## Reproduction

From the repository root in Bash, with the EXP-0030 builder inputs (the
EXP-0025 portrait restored as in `local_agent_guidance.md`):

```sh
exp=research/experiments/EXP-0033
ev=local/evidence/EXP-0033
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
bash "$exp/build_all.sh"   # control, prototype (1), match (1), candidate, limited
for v in control candidate limited; do
  ./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py \
    "build/EXP-0033/$v/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
    --check > "$ev/$v-files.json"
done
py -m research.experiments.EXP-0033.offline_gate local/evidence/EXP-0003/track1-files.json \
  "$ev/control-files.json" "$ev/candidate-files.json" 8.7     # exits 1
py -m research.experiments.EXP-0033.offline_gate local/evidence/EXP-0003/track1-files.json \
  "$ev/control-files.json" "$ev/limited-files.json" 10.41 --limited
bash "$exp/runs.sh" candidate-saturn-none candidate-arcade-none \
  candidate-saturn-extram4 candidate-arcade-extram4           # two at a time
bash "$exp/runs.sh" control-arcade-none
bash "$exp/runs.sh" limited-saturn-none limited-saturn-extram4 \
  limited-arcade-none limited-arcade-extram4
r="$ev/runs"
for image in candidate limited; do   # candidate exits 1, limited exits 0
  for cart in none extram4; do
    py -m research.experiments.EXP-0033.capture_level "$ev/$image-files.json" \
      "$r/$image-saturn-$cart.log" "$r/$image-saturn-$cart" \
      "$r/$image-arcade-$cart.log" "$r/$image-arcade-$cart"
  done
done
py -m research.experiments.EXP-0033.capture_level "$ev/control-files.json" \
  "$r/candidate-saturn-none.log" "$r/candidate-saturn-none" \
  "$r/control-arcade-none.log" "$r/control-arcade-none"           # exits 1
py research/experiments/EXP-0032/compare_keyons.py \
  "$ev/control-files.json" "$r/control-arcade-none.log" "$r/control-arcade-none" \
  "$ev/candidate-files.json" "$r/candidate-arcade-none.log" "$r/candidate-arcade-none"
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q -p no:cacheprovider
```

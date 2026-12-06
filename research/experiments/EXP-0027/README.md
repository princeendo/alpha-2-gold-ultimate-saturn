# EXP-0027 — Combined prototype image

- Task `INT-001`
- Status `DONE`
- Confidence `CONFIRMED` in Mednafen 1.32.1 for the combined image, its
  layout audit, and the INT-001 emulator gate. Physical Saturn results are
  pending (HW-001).

## Question and controls

Can one image from the pinned base carry the Rose audio fix (AUD-002), the
4 MiB Zangief animation (ANI-002), the Gen Music option (BGM-002), and
Cammy's Arcade run (CAM-002 and CAM-003) with each feature behaving as in
its own prototype? The controls are the prototype records:
[EXP-0014](../EXP-0014/README.md), [EXP-0019](../EXP-0019/README.md),
[EXP-0021](../EXP-0021/README.md), [EXP-0025](../EXP-0025/README.md), and
[EXP-0026](../EXP-0026/README.md).

The 2026-12-03 integration review in the [research log](../../../research_log.md)
identified the failure case: the Rose hook and the animation wrapper use
the same `0.BIN` bytes.

## Inputs and tools

- `T-1222H V1.000`, original CUE and both tracks (`tools/disc/build_noop.py`).
- File catalog `local/evidence/EXP-0003/track1-files.json`, SHA-256
  `6ca4a98a20b75004bdada3fbaae1391ec43db884c5f70c7b62ead6fc9d8cf04e`.
- EXP-0005 arcade recording `final-isolated/run.wav`, SHA-256
  `dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59`
  (EXP-0021 input).
- EXP-0025 portrait cells `portrait-stock/cammy-portrait.bin`, SHA-256
  `8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e`.
- Night Warriors Deluxe SH-2 assembler, ISO validator, and agent client at
  `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT), unchanged. Streets of
  Rage Saturn Mode 1 codec, unchanged, as in the prototypes.
- Python 3.13.13 through `./invenv.sh`, NumPy 2.5.5, SciPy 1.18.1, FFmpeg 9.0.1.
- Emulators, all with the isolated `gold-us` profile, SDL dummy video and
  audio, `SDL_MAC_BACKGROUND_APP=1`, and `-sound.volume 0`:

| Use | Binary | SHA-256 |
| --- | --- | --- |
| Stock captures and video | Homebrew Mednafen 1.32.1 | `bd425e50439cfd332ab30d06a440957828806668e3306f287c13c52926f2d73e` |
| SCSP key-on traces (EXP-0011) | `local/mednafen-build/aud-002-build` | `c1da9f151c5bbc737b9b7c6cf7455797d8ea28dc9b7d55634d6412f71ed9c41e` |
| Cart load traces (EXP-0017) | `local/evidence/EXP-0017/mednafen-cart` | `434a08190018207e09433b3f078e237b621eed67d500c4bbf33a473b76d65661` |
| Arcade runs (EXP-0025) | Cyberbots `build-agent` | `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf` |

## Builder

[build_combined.py](build_combined.py) calls each prototype builder's own
patch function on the stock files. Each function keeps its checks of the
original bytes. The merge then gives every changed byte, and every byte of
each assembled code block, to exactly one component. A second claim on
any byte stops the build before an image is written. A literal such as
`24 FF FF FF` keeps stock `FF` bytes inside a block, so block bytes count
even when unchanged. All new files are appended after the stock Track 1
data in one pass. The root directory, the volume size, and the 150-sector
end padding are rewritten once.

Only the animation component moves. The probe and wrapper go from
`0x0600BA00` and `0x0600BA40` to `0x0600BBC0` and `0x0600BC00`. Each block
keeps its 0x40 spacing and 4-byte alignment. The builder sets the EXP-0017
`CAVE` and EXP-0019 `WRAPPER` constants for the call, then restores them.
The wrapper build rewrites the probe's last literal, the cartridge offset,
which is now at `0x0600BBF4`. Both blocks assemble to the same bytes as in
EXP-0019; their code is position-independent.

### Failure case

With `--layout prototype` the builder keeps the prototype addresses:

```text
Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3
```

It exits with status 1 before creating the output directory
(`local/evidence/EXP-0027/prototype-layout.log`). No other pair of
components conflicts in any file. The unit tests reproduce the same two
overlaps from the recorded block lengths.

### Program layout

`0.BIN` loads at `0x06008000`. The `FF` run that the header word at
`0x06008004` points to starts at `0x0600B98C` and continues to
`0x0600CFFF`. Stock literals point at `0x0600C000` and above (for example
`0x0600E99C` → `0x0600C000` and the unlock byte `0x0600CC3A`), so that
part is live data at runtime. No stock literal other than the header word
points into `0x0600B98C..BFFF`. The combined blocks stay below
`0x0600C000`.

| Range | Bytes | Owner |
| --- | ---: | --- |
| `0x0600B990..0x0600B9C3` | 52 | Cammy boss-demo routine (EXP-0026) |
| `0x0600B9C4..0x0600B9FB` | 56 | Cammy credits routine (EXP-0026) |
| `0x0600BA00..0x0600BB9F` | 416 | Rose stage-load hook (EXP-0014) |
| `0x0600BBC0..0x0600BBF7` | 56 | Animation staging probe (EXP-0017), moved |
| `0x0600BC00..0x0600BC73` | 116 | Animation mirror wrapper (EXP-0019), moved |
| `0x0600BD00..0x0600BE33` | 308 | Gen Music selector and flag `0x0600BE30` (EXP-0021) |
| `0x0600BF10..0x0600BF3B` | 44 | Cammy challenger guard (EXP-0026) |
| `0x0600BF40..0x0600BFE3` | 164 | Cammy victory hooks and data (EXP-0025) |
| `0x0600BFE4..0x0600BFFF` | 28 | Cammy ending routine (EXP-0026) |

Unclaimed `FF` remains at `0x0600B98C..B98F`, `B9FC..B9FF`, `BBA0..BBBF`,
`BBF8..BBFF`, `BC74..BCFF` (140 bytes), `BE34..BF0F` (220 bytes), and
`BF3C..BF3F`.

Pointer and call-site edits outside the run:

| Component | Addresses |
| --- | --- |
| Rose | `0x060179A0` literal → `0600BA00` |
| Animation | `0x0600DAE6..DAED` call; `0x0600DB34` literal → `0600BBC0`; `0x0600DC90` and `0x0600DF80` literals → `0600BC00` |
| Music | `0x0601A79C..A7A1` jump; `0x0601A868` literal → `0600BD00`; `OPTION.Z` at `0x06066192`, `0x06066230`, `0x0606697C`, `0x060669BC` |
| Cammy | `0x0600E09A..E0AD` and `0x0600E0CE..E0D3` calls; literals `0x0600E164`, `0x0600E180`, `0x0601EABC`, `0x0601EC3C`, `0x0602FA1C`, `0x0602FA44`; call site `0x0601EA0E..EA17`; `SELECT.Z` `0x06068FD2..9005`; quote records in `PL1E0.Z` and `PL1E1.Z` |

The original and replacement bytes for each edit are in the prototype
records. Rose claims 419 `0.BIN` bytes, animation 190, music 317, and
Cammy 397, counted with each block's full length (1,323 in all). Nine of
the claimed bytes are `FF` inside a block and equal stock: Rose
`0x0600BA6D`, animation `0x0600BBF1..BBF3` and `0x0600BC6D..BC6F` (the
`24FFFFFF` literals), and Cammy `0x0600B9BA..B9BB`. The combined image
changes 1,314 bytes: Rose 418, animation 184, music 317, and Cammy 395.
The merge claims only the changed bytes of an edited literal, so an
unchanged byte inside a partly changed pointer (for example the `06` of
the Rose literal at `0x060179A0`) has no owner. No component writes one.

## Image and audit

Two independent builds matched on all three components. Track 2 and the
CUE are the pinned originals.

| Component | Bytes | SHA-256 |
| --- | ---: | --- |
| Track 1 | 481,282,704 | `775037cc1517d23402b4577e1511f7c65beb412768a90467a9e627673b7cc494` |
| `0.BIN` | 291,368 | `db65c40db6fcfe5c094c56c0c5fdcc4fad1853329b06e1ff8a5d854374636b0f` |
| `OPTION.Z` | 4,932 | `a7c32650f042bd3da74131d76eed4e74a33cb47f7a9e62ce32331a2db4302251` |
| `SELECT.Z` | 152,232 | `685d3accaff26be1535914fa1eab9846c0cac10ee0aa44602fb2526231ecd7bd` |
| `PL1E0.Z` | 83,803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |
| `PL1E1.Z` | 83,803 | `8d0628024cdb529a0939b3f2541199e1c419403271414dfc78ed97b12ab49b1a` |

| Added file | Start LBA | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| `AR090.SET` | 200774 | 114,688 | `0fea39a19164912d0bf34a69899621ee6a976907d26a63544b21219cdc02a8d8` |
| `AZ100.SET` | 200830 | 104,448 | `bf6455a42a804834a611cb722599033208b3673ce8d56740a3d6f78f675ace4d` |
| `AZ200.SET` | 200881 | 104,448 | `2759a63285371e2d0b6551a82c7476b1fc42850953b3f62f25f56863010e0bd6` |
| `CDMWUS1E.PAK` | 200932 | 305,152 | `f6b50b19d57fd4eb93cad26c605e8dbf0c72e00c8d59118f764fcdf17a55128c` |
| `S3D0.MUS` | 201081 | 491,520 | `e8a7e03d251c101d8384d1ba30e6548186e6fcbe14be987538a68762d3820fb9` |
| `S3D1.MUS` | 201321 | 6,463,488 | `e4b2160697c2c61d1e14c1f68104156350ad6cd6b1b7290c9807a682c70b5e5a` |

Every patched and added payload has its prototype's SHA-256. The files
keep their names, which the game resolves through the root directory, so
their new LBAs need no program change. [audit.py](audit.py) found:

- 438 stock payloads unchanged, all 443 catalog entries at their stock
  LBA and size, volume size 208,310 sectors.
- Each component, built at its prototype addresses, reproduces that
  prototype's recorded `0.BIN`: Rose `1e4b2fd6…6353`, animation
  `d28cb044…f975`, music `dbbc830e…6fe4`, and Cammy `f3158399…08f5`.
- Every `0.BIN` byte that differs from stock is claimed by one component
  and equals that component's patch.

The independent Night Warriors Deluxe ISO validator read 449 root entries
(443 stock and 6 added) with no bad sync, non-Mode 1, or address errors
in 204,627 sectors. Every cold boot reached the title, read as main state
`(2,1)` or the menu after it, so the longer root directory still resolves
the last stock entries (`TITLE.PAK`, `WARNING.PAK`).

## Emulator gate

All gate runs use the combined image (Track 1 `775037cc…c494`), cold-booted
in each profile. They are emulator results only. The physical Saturn batch
is HW-001 and is reserved for Colin.

### Replay clock

The first gate attempt replayed the prototype key schedules on the host
clock, as the prototypes did. The Gen Music verifier failed on both
modes. In the 4 MiB jab driver, the RAM reads found no fighter loaded
(both archive pointers zero). The
cause was host speed, not the image. Every capture recorded about 12% less
audio than its schedule length. A stock Mednafen idle test on the stock
disc gave 0.894 of host time, the combined image 0.882, and the trace
build with agent breakpoints 0.877. The EXP-0021 control captures had
recorded 0.946–0.959. The emulator ran at 91–93% of one core and nice 5.
Holding a user-initiated `NSProcessInfo` activity in the process did not
change the ratio (0.884), so App Nap was not the cause. During part of
this work another session also loaded the host to an average above 100.

[wav_replay.c](wav_replay.c) replaces the EXP-0005 host-clock injector in
EXP-0027 captures. It keeps the schedule format. Each key fires when the
`-soundrecord` WAV, which grows only with emulated output, reaches its
target. The target advances 0.962 ms per schedule ms, or an FF pace while
the schedule's fast-forward is on. Tab is logged but not delivered, so the
emulator never fast-forwards and the WAV stays an emulated clock.
[mednafen_paced.sh](mednafen_paced.sh) loads it in place of the EXP-0005
library and turns frame skipping off. [paced_capture.sh](paced_capture.sh)
and [paced_match.sh](paced_match.sh) pad each schedule with a no-op F13
key so the capture outlasts its last paced key. They exit if a scheduled
key did not fire.

| Setting | Value | Calibration from the controls |
| --- | --- | --- |
| Pace | 0.962 | The paced Saturn 99 replay puts S120 at 50.62 s (control 50.65 s). The first 4 MiB jab then starts at frame 481 (control 486). |
| Jab offset | 83 ms | Moves the first jab to frame 486. |
| FF pace, title and roster | 2.3 | The title accepts Start from 29.3 to 32.3 s of emulated boot. The control's Start at 22.8 s of host time was accepted, so its fast-forward covered at least 13.3 s in 6 s. The resulting checkpoints match the controls by RAM. |
| FF pace, Rose fights | 3.21 | The first Soul Spark call comes 17.46 s after the last FIGHT voice key-on (`841a1a4d…`), as in the EXP-0014 P1 control trace. Paces 2.3 and 2.68 gave 7.50 s and 11.64 s. |

Screenshots from these captures can show an older frame. The audio of
four cold boots matched second by second while their screenshots
disagreed. Checkpoints were therefore judged from RAM.
[state_check.py](state_check.py) loads each state in the EXP-0025 agent
build and reads the main-state words.

| Checkpoint | Main state | Control |
| --- | --- | --- |
| Paced cold-title | `(12,2,0,0)` | EXP-0021 `native-none-title`: `(12,2,0,0)` |
| Paced roster | `(1,1,1,1)` | EXP-0014 `native-roster`: `(1,1,1,1)` |
| Jab round, 1 MiB | `(1,2,2,1)`, timer 92 | EXP-0019 `stage05-extram1`: timer 92 |
| Jab round, 4 MiB | `(1,2,2,1)`, timer 93 | EXP-0019 `stage05-extram4`: timer 92 |

The paced method was validated on rebuilt control images. EXP-0021
reproduced Track 1 `7d1f0a75…6fa00` and EXP-0014 `0ea083f2…158d`. On the
EXP-0021 image the paced replays pass every EXP-0021 check in both modes.
On the EXP-0014 image the paced Rose traces match the combined image's.

### Verifier changes

Three checks use a wrapper around the prototype code. Each wrapper
reproduces the prototype's own published result on the control recordings.

- [verify_music.py](verify_music.py) runs EXP-0021 `verify_audio.py`
  unchanged, except for the event selection. `verify_audio.py` takes the
  nine non-music events from SCSP sample times 52.5–71 s. That counter
  does not follow the replay clock. Two paced title checkpoints put the
  same events 2.2 s and 13.7 s from the control times, and the second has
  the control's main state. The wrapper looks for the run of nine
  consecutive events whose fields hash to `e82e5447…03ea`, the digest that
  all four EXP-0021 control runs printed. On the control recordings it
  finds that run at 52.656 s and prints the original output.
- [jab_measure.py](jab_measure.py) is EXP-0019 `measure_jab.py` with the
  idle poses taken from 2.5–7.5 s, not 3.6–4.95 s. The stock idle cycle
  (A B A C D C A E F G H G) takes about 80 refreshes, so a checkpoint with
  another idle phase left pose F two frames before the 81-refresh window.
  P1 is idle from the state load to the first jab near 8.1 s. On all three
  EXP-0019 control movies it prints the published poses, frames, holds,
  and timer steps.
- [rose_mix.py](rose_mix.py) runs EXP-0014 `check_mix.py` on a copy of the
  trace with the low byte of the Soul Spark send/pan word zeroed. That
  byte is the effect-send level and pan, which the driver leaves from the
  slot's previous sound. With FF pace 2.3, the second projectile took slot
  16 after a `DF` effect-send sound, on the combined image and on the
  EXP-0014 image alike. The final runs at 3.21 needed no masking.

### Gen Music

Ryu versus Gen in two-player Versus, Gen's alley forced with stage word
`0011` at `0x0601EA3C`, the EXP-0021 schedules, and the trace build. Each
replay starts from its own paced cold-boot title checkpoint.

| Cart | Setting | Intro, body | Intro at | Body period | Round two | Pause before Quit | Nine events |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| None | Saturn | `S120`, `S121` | 50.620 s | 51.9644 s | −1.50 ms | 0.03 / 0.04 | `e82e5447…` |
| None | Arcade | `S3D0`, `S3D1` | 50.906 s | 50.4925 s | −1.00 ms | 0.004 / 0.010 | `e82e5447…` |
| 4 MiB | Saturn | `S120`, `S121` | 50.620 s | 51.9644 s | −1.50 ms | 0.03 / 0.04 | `e82e5447…` |
| 4 MiB | Arcade | `S3D0`, `S3D1` | 50.906 s | 50.4925 s | −2.12 ms | 0.004 / 0.010 | `e82e5447…` |

The EXP-0021 controls give 51.9644 s and 50.4924–50.4925 s. Intro
correlations are 0.79 (Saturn) and 0.58–0.60 (Arcade), and body
correlations 0.56–0.72. Each of the eight combined-image traces matches
the paced EXP-0021 control trace for the same no-cart replay, or the
combined no-cart trace for 4 MiB. Slot, start, length, sample hash, and
all 32 registers match for every key-on (50–61 per replay). Against the
paced controls, times differ by at most 87 samples. Between 4 MiB and no
cart they differ by at most 695 samples (Saturn) and 704 (Arcade) in the
25-second replays and by 0 in the 99-second replays.

The Arcade round-two phase at 4 MiB is −2.12 ms, outside the 2.0 ms
reported for the EXP-0021 host-clock trials. The paced EXP-0021 control
replay gives the same −2.12 ms, so the difference follows the replay,
not the image.

### Zangief jab

P1 Zangief versus P2 Rose in Versus, with `ST05.Z` forced by stage word
`0005`. The Rose hook and the animation wrapper both act in this match.
The load identities come from a separate paced run with the EXP-0017 cart
debugger and its RAM reads ([anim_loads.py](anim_loads.py)).

| Cart | P1 archive, overlay | P2 Rose archive | Jab poses | Refreshes | Timer steps | Rose block |
| --- | --- | --- | --- | --- | --- | ---: |
| 4 MiB | `PP10_CHA.BIN`, `PL1F0.Z` | `0x02401000` (cart) | 6, 6, 6 | 18, 19, 19 | 48 (one 47) | 0 |
| 1 MiB | `PL10_CHA.BIN`, `PL100.Z` | `0x00290B10` | 5, 5, 5 | 19, 19, 18 | 48 (one 47) | 0 |
| None | `PL10_CHA.BIN`, `PL100.Z` | `0x00290B10` | 5, 5, 5 | 19, 19, 18 | 48 (one 47) | 0 |

Every jab starts at frames 486, 601, and 716. The 4 MiB and 1 MiB control
starts are 486, 601, and 717, and the no-cart control starts are 483, 599,
and 714. The timer cadence matches the controls (48 frames per step, one
47), but the recordings hold 13 full steps where the 4 MiB control holds
12, and 12 where the 1 MiB and no-cart controls hold 13. With the 4 MiB
timer at 93 against the control's 92, this shows the round checkpoints
are not phase-matched to the controls. The `state_check.py` output for
the checkpoint table was not retained, and the no-cart jab checkpoint has
no state entry. The pose masks do not depend on the timer phase.
[jab_compare.py](jab_compare.py) compares the ordered attack-pose masks
of each jab with the EXP-0019 movie for the same cart. All nine jabs are
identical.

### Rose audio

Rose versus Zangief in Versus, `S091.MUS` (stage word `0008`), EXP-0010
lifecycle keys, and the trace build. The music names come from `0x62AD8`.

| Cart | Order | Call, projectile | Pitch | Pan | Lariat in call | Call r | BGM L/R |
| --- | --- | --- | --- | --- | --- | --- | --- |
| None | Rose P1 | `0x4CF54`, `0x45AF6` | `7156`, `7000` | `15` | Both shots | 0.798, 0.585 | 0.23/0.32, 0.15/0.22 |
| None | Rose P2 | `0x642B8`, `0x5CE5A` | `7156`, `7000` | `07` | Both shots | 0.824, 0.624 | 0.33/0.23, 0.23/0.13 |
| 4 MiB | Rose P1 | `0x4CF54`, `0x45AF6` | `7156`, `7000` | `15` | Both shots | 0.798, 0.585 | 0.23/0.32, 0.15/0.22 |
| 4 MiB | Rose P2 | `0x642B8`, `0x5CE5A` | `7156`, `7000` | `07` | Both shots | 0.519, 0.680 | 0.37/0.21, 0.49/0.36 |

Same-session reselection with no cart and with 4 MiB: after Quit from the
enhanced Rose P1 match, Rose versus Ryu used the original mixed samples at
`0x4CA68` (`69D1`) and `0x462DE` (`6800`) for both shots.

With 4 MiB, the Rose P1 trace matches the no-cart trace exactly. The
reselection traces match in every field except time, which differs by up
to 700 samples. Rose P2 at 4 MiB is the combined case: P1 Zangief loads the
mirror archive, and the Rose hook loads the packed SETs. Its key-ons match
the no-cart trace through both Rose calls and projectiles, then differ at
key-on 57. There Zangief's Lariat sample `742d1b9b…` starts 181 samples
earlier, and its slot register at offset `0x0C` (total level) is `000A`
instead of `0047`. The trace has 72 key-ons instead of 73.

The Lariat plays as two interleaved streams of the same sample, with total
levels `000A` and `0047`. Each keys on about every 0.15 s. The same paced
P2 run was repeated on the rebuilt EXP-0019 image (Track 1
`d4562eee…360b`), which has the 4 MiB mirror Zangief but stock Rose
sounds. The EXP-0014 host-clock P2 control
(`local/evidence/EXP-0014/v2-p2-trace.K2iq6k`, `ss.cart none`) used the
Rose prototype alone; its `0.BIN` is `1e4b2fd6…6353`.

| Image, cart | Replay | Rose samples | Lariat key-ons | Second Lariat |
| --- | --- | --- | ---: | --- |
| Combined, none | Paced | Mirror | 16 | `0047` at 99.905 s, `000A` at 99.916 s |
| EXP-0019, 4 MiB | Paced | Stock mixed | 16 | `0047` at 99.904 s, `000A` at 99.918 s |
| Combined, 4 MiB | Paced | Mirror | 15 | `000A` at 99.901 s; no `0047` |
| EXP-0014, none | Host clock | Mirror | 15 | `000A` at 127.262 s; no `0047` |

`compare_traces.py` reports the EXP-0014 control and the combined 4 MiB
P2 trace as 72 and 72 key-ons, identical apart from time. The Rose
prototype alone, with no cart, therefore shows the same missing key-on.
It is not caused by the two features acting together. It depends on the
replay timing: in the combined 4 MiB run the last FIGHT voice comes
0.334 s later than in the no-cart run (78.609 s and 78.275 s), and the
second Lariat's first key-on comes 17 ms earlier (99.484 s and
99.501 s). The discarded no-cart P2 runs at FF paces 2.3 and 2.68 give 14
Lariat key-ons on both the combined and the EXP-0014 images. Only one
paced 4 MiB P2 run exists. In that run the later key-ons near 100.12 s keep their
times, and the `0047` near 100.27 s comes 3 ms later. Rose's calls and
projectiles, their samples, pitch, and pan are unchanged, and check_mix
passes. The 4 MiB P2 call correlation (0.519) is the lowest of the four
and above the 0.45 threshold. Its first projectile comes 0.255 s after
the call, against 0.235 s with no cart. The second comes 0.255 s after
its call, against 0.253 s. The driver rule that drops the key-on, and
whether it is audible, are open (see Uncertainty).

The same paced runs on the rebuilt EXP-0014 image produce the same 73,
73, and 114 key-ons. Times differ by at most 91 samples, and the
check_mix figures agree within 0.06. Background-music overlap correlations are lower than
the EXP-0014 table (0.37–0.67) on both images. They come from the replay
conditions, not from the integration.

### Cammy Arcade

The EXP-0026 runs, repeated on the combined image with
[cammy_checks.sh](cammy_checks.sh). Every run selected Cammy (`1E`) with
the stock unlock value. No SH-2 exception vector fired.

| Run | Cart | Observation |
| --- | --- | --- |
| No-continue clear | None | Opponents `01 0F 08 0E 04 0B 03 0A`. Sixteen round wins and seven `CDMWUS1E.PAK` loads. The challenger guard skipped seven times. The boss-demo routine took its skip path once. The ending routine passed `0A`, loading `ENDING0A.PAK` and `PLEND.SET`. The credits rendered, then `CONGRA.PAK`, CONGRATULATIONS, `CONT.PAK`, `OPENING.BIN`, and the title at frame 37,552. SCORE RANKING showed `CAP 768800` first with Cammy's sprite. |
| No-continue clear | 4 MiB | `Cart: 4MiB Extended RAM`. Opponents `10 01 0C 0B 0E 07 03 0A`. The same hooks and loads, and the title at frame 37,732. |
| Game over and continue | None | A loss to Ken loaded `CDMLUS01.PAK`, then GAME OVER and the title. A continue at `(1,3,1,6)` opened the roster on Bison. Two Start presses selected Cammy. She then cleared through Charlie and Bison. `ENDING0A.PAK`, `CONT.PAK`, and `OPENING.BIN` followed, with no CONGRATULATIONS, as in EXP-0026. The title came at frame 44,072. |

The Cammy runs advance the emulator 15 frames at a time through the agent,
so host speed does not affect them.

## Uncertainty and scope

- Every result is from Mednafen 1.32.1. Physical Saturn results are pending
  and are Colin's to record (HW-001).
- The checks repeat each prototype's own scope: Gen's stage for the
  music, one standing jab on one stage, two Soul Spark sounds in one
  pairing, and Cammy's single-player Arcade. 1 MiB was tested for the jab
  only. Cammy's deferred content and open items stay as in EXP-0026.
- The gate replays were paced to the control runs' emulated timing, and
  three checks use the validated wrappers above. The prototypes used host
  timing and their verifiers unchanged.
- Rose and Zangief load in the same match as the 4 MiB mirror archive and
  the cached Rose archive. This combined case passed both its audio and
  its animation checks. In its paced Rose P2 trace, one key-on of
  Zangief's second Lariat does not occur (15 instead of 16). The EXP-0014
  Rose prototype shows the same trace with no cart, so the count follows
  replay timing, not the feature combination. The driver rule, and
  whether a missing key-on is audible, are open.
- The jab round checkpoints are not phase-matched to the EXP-0019
  controls (timer 93 against 92 at 4 MiB, and one more or one fewer
  timer step in the window). The poses do not depend on it, but the
  checkpoint states cannot be rechecked from retained output.
- The 6 added root entries make 449 records in the stock 10-sector root
  directory. Every boot reached the title, which needs the last stock
  entries. No directory-table limit was measured.
- The header word at `0x06008004` (`0x0600B98C`) is still unexplained. All
  combined blocks start at or after `0x0600B990`, as in the prototypes.
  The `FF` run continues past `0x0600C000` into live data, so the run may
  be uninitialised storage rather than proven free space. No check
  watched for runtime writes to `0x0600B98C..BFFF` outside the tested
  modes.
- The root directory has 230 free bytes across its 10 sectors (26 in the
  last), so it has little room for more added files.

## Reproduction

Since [EXP-0033](../EXP-0033/README.md) the builder defaults to the BGM-003
arcade Gen level (`--gen-gain 10.41` with the peak limiter). Add
`--gen-gain 0` to every image build below to reproduce this record's images.

From the repository root in Bash. Since [EXP-0029](../EXP-0029/README.md)
the builder defaults to `--unlock default`. Add `--unlock earned` to the
image build below to reproduce this record's Track 1, and pass `earned` as
the audit's last argument. Use the archived control evidence for
the comparisons (`local_agent_guidance.md`, EXP-0014, EXP-0017, EXP-0019,
and EXP-0021 members).

```sh
exp=research/experiments/EXP-0027
catalog=local/evidence/EXP-0003/track1-files.json
wav=local/evidence/EXP-0005/final-isolated/run.wav
cells=local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin
ev="$PWD/local/evidence/EXP-0027"
out="$PWD/build/EXP-0027/image"
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
# Failure case: exits 1 with the Rose/animation conflict and writes nothing.
py -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  "$PWD/build/EXP-0027/prototype" "$catalog" "$wav" "$cells" --layout prototype
py -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  "$out" "$catalog" "$wav" "$cells"
track="$out/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
py -m research.experiments.EXP-0027.audit "$track" "$catalog" "$wav" "$cells"
./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py "$track" --check \
  > "$ev/combined-files.json"
cue="$out/Street Fighter Collection (USA) (Disc 2).cue"
clang -Wall -Wextra -Werror -dynamiclib -O2 $(pkg-config --cflags --libs sdl2) \
  -o build/EXP-0027/wav_replay.dylib "$exp/wav_replay.c"
GOLD_REPLAY_PACE=0.962 bash "$exp/paced_music.sh" "$cue" "$ev/combined-files.json" \
  "$ev/paced-music" none extram4
for cart in extram4 extram1 none; do
  bash "$exp/anim_checks.sh" "$cue" "$ev/anim" "$cart"
done
for cart in none extram4; do bash "$exp/rose_checks.sh" "$cue" "$ev/rose" "$cart"; done
for cart in none extram4; do bash "$exp/cammy_checks.sh" "$cue" "$ev/cammy" "$cart" cammy; done
bash "$exp/cammy_checks.sh" "$cue" "$ev/cammy" none cammy continue
```

`anim_checks.sh` makes the round checkpoints and calls
[jab_record.sh](jab_record.sh). Rerun that alone with a saved checkpoint
as `jab_record.sh CUE EVIDENCE CART CHECKPOINT`. Compare the movies with
`jab_compare.py CONTROL.mov TEST.mov`. For the controls, rebuild EXP-0021
and EXP-0014 with their own builders into `build/EXP-0021/control` and
`build/EXP-0014/control`. Also rebuild EXP-0019 into
`build/EXP-0019/control` for the 4 MiB Rose P2 comparison. Catalog the
EXP-0021 image with the ISO validator. Run `paced_music.sh` and
`rose_checks.sh` on them, then
`compare_traces.py CONTROL-LOG TEST-LOG` on matching traces. Check a
checkpoint with `state_check.py RUN STATE...` against a running EXP-0025
`launch.sh` session.

## Retained evidence

Paths are relative to `local/evidence/EXP-0027/`. Runs that preceded the
paced clock, or that were stopped, are kept under `discarded/` with their
logs.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `prototype-layout.log` | 11,201 | `93d43f720042c4093236dc26e33fc7c98b32072291a87fa7d5be6a75706458cf` |
| `build-image.log` | 11,602 | `f3afb6b9158e55f77e8e6b8e436b7d15c154cc7a59c4c873adb5f9da4150b3f3` |
| `audit.log` | 1,729 | `5079c132c026de509ce78ab1220b5459d064f19635c7eef506c674887b747aef` |
| `combined-files.json` | 120,821 | `e82229de0144fe68a97746b73ad56fed519cd0913fb4881c936f90566f93dd45` |
| `paced-music/verify-none-saturn.log` | 500 | `fbfbe17df115a98fc3efaf33dda9a0bbcdbe3d45f7b4219890e2a6b38c4eae8c` |
| `paced-music/verify-none-arcade.log` | 501 | `42481ad69641257bdae7a85b9d019edb57ba3b1ac775634f06419a96efd6e3ce` |
| `paced-music/verify-extram4-saturn.log` | 500 | `4542561218c6c4d97eaac419d6346001e7b9d707e3cc99913ac93ba93b4c83f2` |
| `paced-music/verify-extram4-arcade.log` | 498 | `bb012fe5b400c56d2d56b8112cab5d3c2bb47bcb7e9a5d450caa6115f073e51b` |
| `paced-control/verify-none-saturn.log` | 500 | `9435fe561f89d5f9fc962c58a724776e707085ea24e3732d92eb227661ec5270` |
| `paced-control/verify-none-arcade.log` | 504 | `25cf1a5dfb4b34910d7b1d9cde7f4f1841da5610a6e13adab798b29a54e19110` |
| `anim-extram4.log` | 975 | `244f2246ba265e7be34962b14f89de99e08112f3fae0086bcded95556fdceddc` |
| `anim-extram1.log` | 1,376 | `c88b4e4adfdeada423a506efecb068ea2c600403148f1815efa6fb5277f51b27` |
| `anim-none.log` | 1,355 | `2268bb2625848713824ecc22ff78e19309be43bbc8f595db46fe5eb73376e963` |
| `jab-extram4.log` | 495 | `b5fd42d2d4e1a3165c5585be77d8b786b08a8702e64c62acccd8948c2ae6339f` |
| `jab-extram1.log` | 482 | `b3f1d13977297339ca9822456a36c72b12ec43ddad8e25b77be5307fda84e034` |
| `jab-none.log` | 473 | `4e7cc00013680cd79ac7e7be06264be398db2407666c7aa9c1dbffef2f71714c` |
| `jab/matched-extram1.7P5van/run.mov` | 359,824,142 | `c263fb1879f4e10441d5f59731e15e3a2f8cd048972b3f3c978f527d6d9222a3` |
| `jab/matched-extram4.0lncyI/run.mov` | 362,074,847 | `4f456241d89e21d9299a2153cb5e68187a486a1e60d396a126154a4a696157ec` |
| `jab/matched-none.UXzd5F/run.mov` | 358,358,722 | `495aed8d5886c1522c3816f950dccaeb843bdcae46cc420483cf0afd1dda9c1a` |
| `rose-none.log` | 2,714 | `b5e15df0c8f4632593cd89a1289a67909e043059caaf1a619c536dea2b6d2190` |
| `rose-extram4.log` | 2,726 | `91f509394274576b2018a5dd4a6a19e12cd6fb93ffabf1cff2c5770f70891218` |
| `rose-control-none.log` | 2,746 | `33d80be411bdd6e720d465beb96d457fd98287e304154e89b8686b4eb8c7c582` |
| `rose-anim-control.log` | 3,448 | `ae463345e564652b36f1c489ba4caa32a632a3b98e539aa651a7a9d35d9de165` |
| `rose/none-p1-trace.56wwDb/mednafen.log` | 26,027 | `f55c55beed5f2fa82d85dc992274c6b1b2a9d74a375d9ff04ca352ffd414682d` |
| `rose/none-p2-trace.Ky60Qf/mednafen.log` | 26,035 | `79925b226c281636bbfda7a749710a484284e97e8366fb0124ab60a024c38b98` |
| `rose/extram4-p1-trace.4tf404/mednafen.log` | 26,064 | `c9eb758e579e9c4297ad2eab9812774c4d9bf5800196ec7139e22cdb1d6d0bdd` |
| `rose/extram4-p2-trace.1ojJpW/mednafen.log` | 25,812 | `369c4a50c37ccc332ffa0307cb198aab278c9506471f8d4541631a9172369c6b` |
| `rose/none-reselect.KmcpAI/mednafen.log` | 39,087 | `0dfdfe35de7bac12c6f2e02bfe68f11d7f0fac830d8f7a770eac2cd50b21339e` |
| `rose/extram4-reselect.HoC2lF/mednafen.log` | 39,124 | `de33a09cc3dea3f594f744ba5e808c139f4d1bc4d188965b580187a98b63229b` |
| `rose-control/none-p1-trace.VTwlOZ/mednafen.log` | 26,097 | `d2fe178b22ad4d5426e5099d228055f8e7d3b0ba65f1d6895e3c2ab77da2989c` |
| `rose-control/none-p2-trace.Od8Vwl/mednafen.log` | 26,105 | `32e9f7582bbfac79928e1fe7e4146e0415260e3007757ba6e3d1bef25db68c4b` |
| `rose-control/none-reselect.jUOHuS/mednafen.log` | 39,157 | `e7028c6b02900ebb3232d57d78c49c012668e2de3e978f17fed69df8769113c1` |
| `rose-anim-control/extram4-p2-trace.m6UanQ/mednafen.log` | 26,180 | `d4b311b7abbcbc026f6326df17cd2c2ba3bf2fefd6cc834fd75fddb96a538b47` |
| `cammy/cammy-none-clear.log` | 25,124 | `1303c73a42923af5e306ecd1173a7db72435c99e528ff415e1f6e8678dfd699a` |
| `cammy/cammy-extram4-clear.log` | 24,495 | `7df76c2e33482dcb8cddc1abef3902ce77ef2fa1bbc24ea0b65cd23c0ffd312a` |
| `cammy/cammy-none-continue.log` | 33,797 | `20da1790a180364fa121d886af90ab91baf8196d92cb68ecc2807325b4635808` |
| `cammy/cammy-none-clear/attract-f041287.png` | 13,355 | `b40036db7bd4be2cd6f2016b2e621d4f405d9efe9537214d198b8128fd10e84d` |
| `cammy/cammy-none-clear/clear-143.png` | 76,959 | `f64374d3fddf378f1212e1d7d69c393126c7b386de1203b48032e4623c31af3f` |

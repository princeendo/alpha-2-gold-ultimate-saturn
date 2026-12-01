# EXP-0021 — Native Gen Music option

- Task `BGM-002`
- Status `DONE`
- Confidence `CONFIRMED` for the native Gen Music setting and matched
  Mednafen replays with no cart and a 4 MiB cart.

Add a Gen Music row before Button Config using the stock cursor, choice
sound, and text renderer. Test whether the two options select both
of the expected intro and body filenames on a single image.

## Selector and image

Options shows **Gen Music** between BGM Test and Button Config. Left
selects Saturn and Right selects Arcade. The cold default is Saturn.
The choice lives in work RAM at `0x0600BE30` for the current session.
The wrapper delegates to the stock left/right handler and supplies
the reversed input and output order for this row. A smoke replay opened
Button Config, switched the original Sound option to Mono, and advanced
and started BGM Test 01.

The program intercepts the existing cue filename formatter. Cue `0x12`
uses `0x3D` for both names when the flag is one. The stock stream setup
still sees cue `0x12`. Both paths use the same PCM driver and mixer.
Other cue numbers go to the original formatter unchanged.

| File and CPU address | Original bytes | Replacement bytes |
| --- | --- | --- |
| `0.BIN 0x0600BD00` | 308 bytes of `FF` | Assembled selector below |
| `0.BIN 0x0601A79C` | `4F 22 76 04 D7 31` | `D0 32 40 2B 00 09` |
| `0.BIN 0x0601A868` | `06 04 25 60` | `06 00 BD 00` |
| `OPTION.Z 0x06066192` | `E6 0C` | `E6 0D` |
| `OPTION.Z 0x06066230` | `06 06 73 04` | `06 00 BD 90` |
| `OPTION.Z 0x0606697C` | `06 06 70 B0` | `06 00 BD C8` |
| `OPTION.Z 0x060669BC` | `06 01 DB E4` | `06 00 BD 1C` |

The selector's SHA-256 is
`948adf9fc4d9645d06172adb93d6e5317c2c8cd01e14467c5d4b000c6ad2095c`.
Its first trial used the stock toggle's original ordering and
required Left from the default to select Arcade. The corrected
build inverts the value for that call and returns it to the new
ordering before writing the flag. The final menu replay exercises
Arcade, Saturn, and Arcade before exiting Options.

The [builder](build_selector.py) reuses the pinned stock image
and the [dual-cue builder](../EXP-0007/README.md). It uses the
unchanged Night Warriors Deluxe MIT assembler and ISO validator
at `876cd71192cd0c6e6df979bf402169d14db3471d` and the Streets
of Rage Saturn Mode 1 codec at `456dbdc`. The independent ISO
audit agrees with all 445 EXP-0007 records except for the two
program digests. Compared with that image, only Track 1 LBAs
37, 66, 67, 3235, and 3236 differ. Two independent builds
match across every component. Track 1 is 480,560,640 bytes.
Track 2 and the CUE match the pinned stock components.

| Component | SHA-256 |
| --- | --- |
| Track 1 | `7d1f0a75825fa749a244af4f1ca99bb1da75643aaf0846cf6b148ed338e6fa00` |
| `0.BIN` | `dbbc830eadffbf91d6ecb58c1e07e2d17095e1651766e808f27c7ed0ba326fe4` |
| `OPTION.Z` | `a7c32650f042bd3da74131d76eed4e74a33cb47f7a9e62ce32331a2db4302251` |

## Matched playback

Use the same Ryu versus Gen two-player Versus route, controls, actions,
and Gen alley. The game loads both settings through Options and the
player selects both fighters normally. A debugger write sets the stage
word at `0x0604F3C4` to `00 11` just before the common stage initialization
loads the files. This controls background selection across the four
trials. It makes no changes to the soundtrack flag, stage cue, mixer,
or save data. Both cartridge configurations start from their own
cold-booted checkpoints for this image.

| Setting | Live names after resume | CD play FAD, intro and loop | Body period |
| --- | --- | --- | ---: |
| Saturn | `S120.MUS`, `S121.MUS` | `0x1811C`, `0x1823C` | 51.9644 s in both cart settings |
| Arcade | `S3D0.MUS`, `S3D1.MUS` | `0x310DC`, `0x311CC` | 50.4924–50.4925 s |

Stock pause and resume issued requests 2 and 3. The long time-limit
replay verifies each intro in the first round and the first body repeat
after resume. Matching half-second excerpts against the selected
disc PCM gives per-channel correlations of 0.57–0.79 for the intros and
0.53–0.74 across the repeated body windows. The 25-second time-limit
replay cuts directly from the first-round result to round two with
no new setup request for cue `0x12`. Its round-two body excerpt
matches the resumed phase within 2.0 ms in all four trials. The
second pause mutes the selected cue before Quit, and the 25-second
replays return to title.

The SCSP trace captures the round announcement and Ryu's projectile-hit
sequence in the long replays. The nine non-music events in that window
match in order, sample SHA-256, length, pitch word, and mixer send/pan
across the four runs. The waveform and key-on checks cover this fight.

## Backup compatibility

The unmodified disc saved a 50-second Time Limit to Saturn system
memory. A fresh native-image profile loaded that backup via Backup
and showed 50 in Options. In the same session, changed Time Limit to 75,
selected Arcade for Gen Music, and saved. A second cold native profile
loaded the newly created backup and showed 75 and Gen Music Saturn.
This verifies both base-game backup operations and the cold default
of the session-only choice. The two source backups and matching
screenshots are listed in [private evidence](evidence.md).

## Reproduction

Build and audit the native image from the repository root in Bash.
Use [EXP-0006](../EXP-0006/README.md) for the pinned arcade recording and
encode inputs. The capture uses the unchanged combined Mednafen 1.32.1
agent and SCSP logger from [EXP-0011](../EXP-0011/README.md#reproduction)
with the pinned NA firmware. Use SDL dummy video and audio and
`-sound 1 -sound.volume 0`. The music checks use the saved recordings.

```sh
exp="$PWD/research/experiments/EXP-0021"
evidence="$PWD/local/evidence/EXP-0021"
build="$PWD/build/EXP-0021/repro"
catalog="$PWD/local/evidence/EXP-0003/track1-files.json"
mkdir -p "$evidence"
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 \
  python -B -m research.experiments.EXP-0021.build_selector \
  local/disc_images/saturn_gold_us "$catalog" \
  local/evidence/EXP-0005/final-isolated/run.wav "$build"
disc='Street Fighter Collection (USA) (Disc 2)'
cue="$build/$disc.cue"
./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py \
  "$build/$disc (Track 1).bin" --check > "$evidence/native-files.json"
base=research/experiments/EXP-0008/capture.sh
keys=research/experiments/EXP-0014/cold-title.keys
for cart in none extram4; do
  run=$(GOLD_CAPTURE_CART="$cart" GOLD_CAPTURE_CUE="$cue" \
    GOLD_CAPTURE_EVIDENCE="$evidence" bash "$base" "title-$cart" - "$keys")
  title=$(find "$run/profile/mcs" -name '*.mc0' -print)
  for mode in saturn arcade; do
    for limit in 99 25; do
      schedule="$evidence/$mode-$limit.keys"
      ./invenv.sh python -B "$exp/schedule.py" "$mode" "$limit" > "$schedule"
      driver=$(bash "$exp/replay_match.sh" "$cart" "$mode-$limit" "$cue" "$title" "$schedule")
      printf '%s\n' "$(cat "$driver/capture.path")" > "$evidence/$cart-$mode-$limit.path"
    done
    ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
      "$exp/verify_audio.py" "$evidence/native-files.json" "$mode" \
      "$(cat "$evidence/$cart-$mode-99.path")" "$(cat "$evidence/$cart-$mode-25.path")"
  done
done
```

During a long replay, read the choice from work RAM H offset `BE30`
and the two filenames from `62AD8` (29 bytes) after resume. The
program bus addresses add `0x06000000`. The input and trace helpers
restore no images from a different build.

For the backup check, run `stock-backup.keys` with the EXP-0001
stock title checkpoint and stock CUE. Then use `backup-compat.keys`
from a fresh process with the native CUE, no checkpoint, the
native title slot basename in `GOLD_CAPTURE_SLOT`, and the resulting
stock `.bkr` in `GOLD_CAPTURE_BACKUP`. For the fresh-save verification,
truncate those keys through 56,920 ms and pass the newly created native
`.bkr` to another fresh process with the same native slot name.

The tests cover Gen's stage only. The integrated prototype and
physical Saturn test are tracked in QA-001.

## Selector bytes

```text
0600BD00  60 43 88 12 8B 04 D1 1E 60 10 88 01 8B 00 E4 3D
0600BD10  4F 22 76 04 D7 14 D0 15 40 2B 00 09 4F 22 D0 14
0600BD20  40 0B 00 09 D1 13 60 11 88 0C 89 03 D4 15 D0 12
0600BD30  40 0B 00 09 D1 12 60 10 88 01 89 02 D4 12 A0 01
0600BD40  00 09 D4 12 D0 0C 4F 26 40 2B 00 09 4F 22 D1 0C
0600BD50  60 10 CA 01 D1 09 41 0B 64 03 CA 01 D1 08 21 00
0600BD60  4F 26 00 0B 00 09 00 09 06 04 25 60 06 01 A7 A2
0600BD70  06 01 DB E4 06 04 F3 66 06 01 DD 6A 06 06 69 C4
0600BD80  06 00 BE 30 06 00 BE 00 06 00 BE 0C 06 00 BE 18
0600BD90  06 06 62 34 06 06 62 8A 06 06 63 3C 06 06 63 96
0600BDA0  06 06 63 EC 06 06 64 54 06 06 64 70 06 06 64 8C
0600BDB0  06 06 64 AA 06 06 64 C8 06 06 64 E4 06 06 65 48
0600BDC0  06 00 BD 4C 06 06 66 94 06 06 70 04 06 06 70 10
0600BDD0  06 06 70 1C 06 06 70 28 06 06 70 34 06 06 70 40
0600BDE0  06 06 70 4C 06 06 70 58 06 06 70 64 06 06 70 70
0600BDF0  06 06 70 7C 06 06 70 88 06 00 BE 00 06 06 70 94
0600BE00  00 19 00 14 00 0A 00 02 06 00 BE 24 00 23 00 14
0600BE10  00 06 00 02 06 06 6D AF 00 23 00 14 00 06 00 02
0600BE20  06 06 6D A7 47 45 4E 20 4D 55 53 49 43 40 00 00
0600BE30  00 00 00 00
```

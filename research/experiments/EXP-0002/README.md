# EXP-0002 — Byte-identical control build

- Task `IMG-001`
- Status `DONE`
- Confidence `CONFIRMED` for the pinned image and Mednafen checkpoints below

## Observation and hypothesis

The pinned USA Gold image boots and plays Arcade in stock Mednafen
([EXP-0001](../EXP-0001/README.md)). A separate, byte-identical CUE/BIN
build should keep the same disc layout and accept the stock checkpoints.

## Controlled change and prediction

Change the directory from which Mednafen opens the disc. Keep the release
components, CUE filenames, BIOS, region, cartridge, emulator version, and
initial profile settings fixed. Two fresh builds should match every source
component. The derived image should cold boot and play the same Arcade round.

## Inputs and configuration

- [Pinned source](../../../references/README.md#sega-saturn-patch-base),
  `T-1222H V1.000`, original CUE and two BIN tracks.
- Python 3.13.13 under `./invenv.sh`. For each output component the new
  builder verifies the byte size and SHA-256 against the pinned values.
- Stock Mednafen 1.32.1, forced Saturn module, North America (`0x4`),
  `ss.cart=none`. Each run uses a separate profile with the original
  `mednafen.cfg`, the same BIOS, and fresh backup RAM.
- Keep emulated sound on and set `-sound.volume 0` for every run.

## Procedure and exact commands

From the repository root:

```sh
./invenv.sh python -m tools.disc.build_noop local/disc_images/saturn_gold_us build/EXP-0002/noop-a
./invenv.sh python -m tools.disc.build_noop local/disc_images/saturn_gold_us build/EXP-0002/noop-b

mkdir -p local/evidence/EXP-0002
for image_dir in local/disc_images/saturn_gold_us build/EXP-0002/noop-a build/EXP-0002/noop-b; do
  ./invenv.sh python -m tools.disc.hash_source --json "$image_dir"/* \
    > "local/evidence/EXP-0002/${image_dir##*/}-sha256.json"
done
cmp local/evidence/EXP-0002/saturn_gold_us-sha256.json local/evidence/EXP-0002/noop-a-sha256.json
cmp local/evidence/EXP-0002/noop-a-sha256.json local/evidence/EXP-0002/noop-b-sha256.json
```

For each replay, point `MEDNAFEN_HOME` to its separate profile and use
the same Mednafen flags with the matching original or derived CUE:

```sh
mednafen -force_module ss -sound 1 -sound.volume 0 \
  -ss.region_autodetect 0 -ss.region_default na -ss.cart none \
  -ss.input.port1.gamepad.a 'keyboard 0x0 13' \
  -ss.input.port1.gamepad.x 'keyboard 0x0 24' \
  -qtrecord "$recording" "$cue"
```

After the cold boot, put the stock `arcade/title.mc0` into the slot 0 path
under the replay profile's `mcs/` and press F7. Press Return to reach
Mode Select. Replace slot 0 with `match/ryu-select.mc0` and press F7 again,
then repeat with `checkpoint/ryu-gen-round1.mc0`. Press U for Saturn X
after the fight call. The local driver schedules steps at 32, 35, 38, 42
and 46 seconds after launch. It stops the run at approximately 49 seconds.
The slot filename is
`Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8.mc0`.

## Observed result and evidence

Both builds matched all three [pinned sizes and SHA-256 hashes][source].
The stock and derived Mednafen logs report the same disc type and TOC:

| Entry | MSF | LBA | Type |
| --- | --- | ---: | --- |
| Track 1 | `00:02:00` | 0 | Data |
| Track 2 | `44:42:74` | 201074 | Audio |
| Leadout | | 204607 | Audio |

Both replays reached the Gold title after a cold boot, accepted the
stock title, fighter selection, and round saves, and showed Mode Select
and Ryu's standing light punch in the Ryu-versus-Gen match. Each
recording contains 48 kHz stereo PCM. FFmpeg 9.0.1 `volumedetect`
reported match peaks of −1.5 dBFS for stock and −1.6 dBFS for the
derived image from 43–47 seconds.

The first stock run ended before the fighter selection checkpoint
because macOS did not foreground Mednafen. Both accepted runs used
the same retry logic for acquiring focus and a temporary `caffeinate
-di` assertion. Emulation settings stayed fixed.

| Private evidence under `local/evidence/EXP-0002/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `stock-retry/run.mov` | 612879454 | `b102bfffe159d499bfc43a86b4310bf48582406d4e0d7a20eaaac96e00a8e19d` |
| `derived/run.mov` | 614076444 | `f51913875fe63bd72f9e588d11bb741dfbb6a12179cb995f3c93f8234092ccab` |
| `stock-retry/mednafen.log` | 4336 | `f1e1fcc7d6e7c1da025712be920aee3b6395d9d48dfedc2ada6805528ba0ce1f` |
| `derived/mednafen.log` | 4267 | `6158dd9da6fabba0645f030e1238dd6d8afd30a170055cfa72bd9bd9da9dda01` |

## Conclusion and reproduction

Use `python -m tools.disc.build_noop` under `./invenv.sh` to create an
untouched control in a new directory before a prototype. The command
checks each copied component and refuses to reuse an output directory.
The experiment changed no sectors. The emulator check covers the
stock no-cart path through the opening of one Arcade match.

[source]: ../../../references/README.md#sega-saturn-patch-base

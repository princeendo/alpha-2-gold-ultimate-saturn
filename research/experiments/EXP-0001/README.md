# EXP-0001 — Stock Saturn Gold baseline

- Task `EMU-001`
- Status `DONE`
- Confidence `CONFIRMED` for the stock Mednafen setup below.

## Observation and hypothesis

The supplied *Street Fighter Collection* (USA), Disc 2, has the expected
Saturn Gold disc header and checksums. Its [source identity][source] is pinned
under `SRC-001`. A clean North American Mednafen profile without an expansion
cartridge should boot the untouched CUE and play an ordinary Arcade match.

## Inputs and configuration

- Stock Mednafen 1.32.1 with an isolated `local/mednafen/gold-us/` profile.
- North American firmware `mpr-17933.bin`, SHA-256
  `96e106f740ab448cf89f0dd49dfbac7fe5391cb6bd6e14ad5e3061c13330266f`.
- Forced Saturn module and North America region. `ss.cart=none`.
- `-sound 1 -sound.volume 0` keeps the emulated sound in the recording with
  speaker output muted. Capture and analyze evidence under
  `local/evidence/EXP-0001/`.

## Cold boot

The capture showed the Saturn BIOS, Sega and Capcom splash screens, and the
game loading screen. The log reported region `0x4`, cartridge `None`, and
the expected two-track TOC. The muted run recorded stereo PCM with a peak
of −1.6 dBFS across the boot capture.

## Title, menu, and fighter select

The first input run reached the Gold title and saved `arcade/title.mc0`.
Loading that state into the same Mednafen build and pressing Saturn Start
opened `MODE SELECT`. The menu directly offered Arcade, Versus, Training,
Survival, and Akuma, plus Option and Backup. Arcade opened on Ryu. The confirm
sequence proceeds from fighter selection to control style and game speed.
The replay saved the Ryu selection screen as `match/ryu-select.mc0`.

This establishes stock menu access as the starting point for `EX-001`.
Mode access work can focus on any remaining stock shortcuts or omissions.

## Arcade match and audio

Selecting Ryu, Manual, and the highlighted speed led to Ryu versus Gen in
China. The Arcade run showed the map, matchup screen, and the opening of
round 1. A second run saved `checkpoint/ryu-gen-round1.mc0` near the round
intro. F7 returned to that intro. At the start of active play, Saturn X
produced Ryu's standing light punch. The capture around 17.1–17.4 seconds
shows the wind-up, extension, and recovery. Use the round checkpoint and
that move as a starting case for later animation comparisons.

`checkpoint/checkpoint.mov` contains video at 60000/1001 fps and stereo
48 kHz PCM. Audio analyzed offline from 14 to 22 seconds had a peak of
−1.4 dBFS. The capture is the stock stage mix, ready for cue comparison in
`BGM-001`. Physical Saturn and expansion-cartridge behavior are untested.

## Evidence retained locally

Files are under `local/evidence/EXP-0001/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `arcade/title.mc0` | 1576736 | `20a095c3dce7cc138a8fbac1dcf8b2d1d9e6b2d2dd6af405a95d0617541449c7` |
| `match/ryu-select.mc0` | 2057024 | `855527975e0c1727cc47d49286e8cc8b119556c255be760139256b6e038e6ca2` |
| `checkpoint/ryu-gen-round1.mc0` | 2308510 | `0d44f1850977c173e1886ed161b6f7695398121ed05fa3af64e9a6e6da15a8ad` |
| `checkpoint/checkpoint.mov` | 360407907 | `cf05a3577ffacf6958459eeeb0984218c3a52d7ac6ac5a3b32898a26616378da` |

## Reproduction

From the repository root, point `MEDNAFEN_HOME` at the isolated profile with
the North American BIOS under `firmware/`.

```sh
MEDNAFEN_HOME="$PWD/local/mednafen/gold-us" mednafen \
  -force_module ss -sound 1 -sound.volume 0 \
  -ss.region_autodetect 0 -ss.region_default na -ss.cart none \
  -ss.input.port1.gamepad.a 'keyboard 0x0 13' \
  -ss.input.port1.gamepad.x 'keyboard 0x0 24' \
  -qtrecord "$PWD/local/evidence/EXP-0001/arcade/arcade.mov" \
  "$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
```

Use Return for Saturn Start, J for A, and U for X. F5 saves the current
slot and F7 loads it. For each restore use the original profile and either
save a fresh checkpoint or place the named `.mc0` in the profile's `mcs/`
folder with the disc-specific filename used for slot 0. Keep a copy of each
checkpoint before replacing the slot.

Press Return at the title and J to enter Arcade. At the default Ryu cell,
press J to select Ryu, J for Manual, and J for the highlighted speed. Wait
for the round intro, then press U once the `FIGHT!` overlay clears. Loading
the saved round and waiting for the same cue repeats the opening sequence.

[source]: ../../../references/README.md#sega-saturn-patch-base

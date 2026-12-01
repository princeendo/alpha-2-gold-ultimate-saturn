# EXP-0022 — Saturn Gold and Alpha 2 EX rc5 controls

- Task `EX-001`
- Status `DONE`
- Confidence `CONFIRMED` for the menu, selection, and match observations below. See the rc5 kit for reference behaviors beyond those replays.

## Question and controls

Which EX features improve access to existing Saturn content? Compare native menu,
fighter selection, and Training paths on the stock USA Saturn disc and locally
reconstructed USA EX rc5. Use isolated profiles and native controller inputs.
Neither comparison modifies game code or writes to a user backup.

## Inputs and tools

- USA Saturn Gold `T-1222H V1.000`, original CUE and both tracks. Their SHA-256
  hashes match the [source catalog](../../../references/README.md#sega-saturn-patch-base).
  Stock Mednafen 1.32.1, North America, no RAM cartridge, the EXP-0001 BIOS,
  and its 1,576,736-byte [stock title checkpoint][stock-title]. Apple clang
  21.0.0 builds the existing SDL input interposer. The stock capture runner
  uses a fresh profile with `-sound.volume 0`.
- USA EX kit rc5 revision 1, stock Asian `sfz2al`, QSound firmware,
  and the US PS2 anthology ISO. Their SHA-256 hashes match the [input
  inventory][inventory]. The kit builds and verifies its 4 MB set with
  Python 3.13.13. Stock MAME 0.289 boots that set from the CLI with the
  expected ROM checksum messages for patched members. Each run starts with
  fresh MAME NVRAM, dummy video and audio, and native I/O fields for inputs.
- The unchanged Saturn [capture runner][capture] and [SDL interposer][sdl]
  use the same process-local input path as [EXP-0005][exp-0005]. The MAME
  [replay][mame-replay] uses the same frame notifier, I/O field, and snapshot
  APIs as EXP-0005, with a new input schedule and no CPU memory access.
- The kit's `README.txt` (7,591 bytes, SHA-256
  `e8cd9fcc19fad6881ec3b274d7cbc39647087d3a8015f21b069a38a18a634bbd`)
  and the author's [EX rc5 release notes][ex] describe training and roster
  behavior used for comparison.

## Observed results

| Area | Stock USA Saturn Gold | USA EX rc5 Console |
| --- | --- | --- |
| Mode access | Start opens Mode Select with Arcade, Versus, Training, Survival, Akuma, Option, and Backup. | Title choices cycle through Arcade, Versus, Training, Survival, Dramatic Battle, Akuma, and Options. Dramatic Battle has no row in stock Saturn Mode Select. Stock Saturn shortcuts for that mode remain unverified. |
| Roster and forms | Arcade shows 18 cells. On Ryu, the first Start press shows his plain-gi alternate and the second shows his dark-gi alternate. Training shows the same 18-cell layout on the baseline profile. Two Start presses on M. Bison return to his initial appearance in that profile. | Training and Versus select show dedicated Cammy and Random cells in addition to the 18 shared cells. The [rc5 release notes][ex] describe Cammy as an Arcade opponent and most alternate forms taking one or two Start presses, including EX Akuma and EX Cammy. |
| Versus setup and reselect | Native setup offers handicap, Manual/Auto controls, and Normal/Turbo. A two-round Ryu mirror win returns directly to the player selection and win/loss screen with the original sides and the result recorded. Both sides reselected Ryu, confirmed setup, and started the second match on a different stage. Global Options has separate Human/COM choices. With P2 set to COM, the tested match still used both pads for selection and setup, then the CPU fought on P2. | Before selection, each side has a Human/Computer row. Switching P2 to Computer leads to P1 selection first. The [rc5 release notes][ex] describe automatic post-match return to selection. |
| Training entry and replay | Pick player and computer, then choose Normal Mode, Recording Mode, Replay, or Character Change. Normal Mode shows an infinite timer. A timed recording of Ryu moving and striking Ken enabled Replay, which reproduced the approach and hit without new fight inputs. Start during play shows Continue, Button Config, Menu, and Quit. | Pick player and computer to enter practice immediately. Holding Start opened Training Menu with Continue, Restart, Setup, Computer Settings, and Quit. Recording and Replay are described in the [rc5 kit and release notes][ex]. |
| Training settings | The setup screen offers Stand/Crouch/Jump, Normal/Turbo 1/Turbo 2, and Level 1/2/3 gauge. Direction inputs changed all three rows. | The kit describes guard, movement, roll and throw escape, plus gauge, stun, attack data, input history, and same-stage Restart. The paused stage appeared with no visible menu text when navigating past the first Training Menu screenshot in MAME. The detailed submenu items come from the kit. |

Saturn's Arcade and Training grids and the tested M. Bison presses establish
the baseline profile's visible access. They do not establish Cammy's unlock
steps, alternate-form movesets, or Arcade eligibility in a profile with Cammy
unlocked. `CAM-001` owns the stock unlock and fighter checks and the Arcade
route trace, including post-clear dispatch.

## Prototype order

1. **Versus rematch.** Add an explicit repeat action at the stock post-match
   selection screen. Reuse the normal matchup launch with the same fighters,
   sides, stage, control settings, and handicap. Exercise a mirror and a mixed
   matchup, keep default fighter reselection available, and verify both result
   updates and repeat loads. The pairing and results can stay session-local.
2. **Visible alternate-form selection.** Expose one stock alternate on its
   existing fighter cell. Use the same eligibility and fighter selection data
   as the original shortcut. Test portrait, moves, palette, the original
   shortcut, and save round-trips. Unlock policies and new roster cells need
   their own checks.
3. **Training restart.** Try a direct same-stage restart from the Training
   pause screen using the native setup state. Preserve dummy action, speed,
   gauge, controller ownership, and recording validity. Input history and
   programmable guard are separate additions. Saturn's existing recording,
   replay, and dummy actions should anchor those designs.
4. **Dramatic Battle and EX-specific fighters.** Confirm existing Saturn actor,
   mode, and asset support before choosing an implementation. These would
   reach beyond menu access.

A single-controller Versus setup is another usability candidate. It can reuse
Saturn's existing Computer behavior if the human controller can confirm both
fighters and sides while retaining the existing global Options behavior.

## Reproduction

Run from the repository root with the inputs linked as in the source catalog
and local guidance. This reconstructs only the USA MAME build. Use a fresh
output directory for reconstruction.

```sh
e="$PWD/local/evidence/EXP-0022"
exp="$PWD/research/experiments/EXP-0022"
mkdir -p "$e/kit"
unzip -q local/references/alpha2_ex/sfa2-ex-rc5-kit.zip -d "$e/kit"
unzip -p 'local/references/alpha2_ex/Street Fighter Alpha Anthology (USA).zip' \
  > "$e/anthology.iso"
./invenv.sh python "$e/kit/apply.py" --iso "$e/anthology.iso" \
  --romset "$PWD/local/references/arcade/sfz2al.zip" --region us --platform mame \
  --out-dir "$PWD/build/alpha2-ex-rc5"

for trial in modes training versus; do
  bash "$exp/replay_ex.sh" "$trial"
done

title="$PWD/local/evidence/EXP-0001/arcade/title.mc0"
for trial in arcade-forms bison training record versus versus-cpu; do
  GOLD_CAPTURE_EVIDENCE="$e" bash research/experiments/EXP-0008/capture.sh \
    "stock-$trial" "$title" "$exp/saturn-$trial.keys"
done
```

The EX replay navigates Test Menu → Configuration → EX, enables Console,
saves via Save & Exit, then chooses the named title path. MAME records the
schedule and named screenshots in its run directory. The Saturn runner
records sequential F9 snapshots in each profile's `snaps/` folder.
Fast-forward is used for loading and selected waits. Saturn scheduling follows
host time, so screenshot timing can vary with emulator throughput.

## Retained evidence

Raw captures live under `local/evidence/EXP-0022/`. Numbered Saturn
snapshots are under each run's `profile/snaps/` with the disc name prefix.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Build `build/alpha2-ex-rc5/mame/us/sfz2al.zip` | 14437028 | `433bc27ddd3773d45855d7eb45edc57686b91183fc2713cc7ec40ff4a8727083` |
| `training-probe.VQK5Qd` snapshot 0000 | 13184 | `fa608cf8d0ca693173673b03c893b7465109b4e8023b256df168d5ae5ee4cfab` |
| `arcade-forms.X51uUP` snapshot 0000 | 37369 | `2389780e5ad1cfdb4a4d9a1d01106b4cdf4ee6aafeb72e5e445f92dac284183a` |
| `arcade-forms.X51uUP` snapshot 0001 | 37470 | `0129741893f91e3254239a40111a59e0fb33d6463627f2cc4f614e41c6580c05` |
| `arcade-forms.X51uUP` snapshot 0002 | 37378 | `61fbd4812cf9d9e510d65181547df38d1bb476558d7bbf8365d9aefa91f0339f` |
| `bison-codes.eK7lBf` snapshot 0000 | 26819 | `b10a2b4263d43ba6dd76bee9d06bb187afc8ee8ace57510f137eb9f22d4e389c` |
| `bison-codes.eK7lBf` snapshot 0002 | 26906 | `430250b8bdbdeaa71052eb84b6d101b0e52218e8aa9e6a4d448dc72ebf311b43` |
| `stock-training-settings.XcRzql` snapshot 0000 | 24721 | `4abbdffa27f599eec36b8d6ccb705f312d9e6fa2ef205171e1b27a258d95ba87` |
| `stock-training-settings.XcRzql` snapshot 0003 | 24908 | `e141d9a7f436a27937cc161679636d86c05c3b4c9c467fe929265147b891b4d8` |
| `stock-training-pause-final.YCrBha` snapshot 0007 | 23334 | `a34bed4eebcbd132b32f247b8a02e9ec7aa1e10dc4a4459e085f6e2b98d7fca1` |
| `stock-training-replay.oL9ZfK` snapshot 0002 | 28474 | `5d25ade2ed0541d6451a2630bd79b1bf91455370263befb590489aa19df299be` |
| `stock-training-replay.oL9ZfK` snapshot 0007 | 6014 | `afd3a86e4eea61768ea5774979fa100af4b604aad6263e965dc252cbfe38c4b7` |
| `stock-training-replay.oL9ZfK` snapshot 0010 | 28351 | `ef01d028886df0858364528c544d86f359a77b12ee53b9b6ae4e871c88633b75` |
| `stock-versus-repeat.c7T3UG` snapshot 0010 | 26469 | `f61e0d1ef18386217d1a7d343af94010fa7b94ab47301882e41d131bce0c4bee` |
| `stock-versus-repeat.c7T3UG` snapshot 0011 | 16093 | `1f9b1bde0e95a13220710c7777ef0ff3261f4ae8649e81bdcfb663b6e676277f` |
| `stock-versus-repeat.c7T3UG` snapshot 0016 | 10507 | `ccf26d1b5f626e9f3d284b4e221d145da85a6b2b67b52311c77c9fd1230e97ee` |
| `stock-versus-repeat.c7T3UG` snapshot 0017 | 25353 | `14b99ad6874eae8f2dbbfff64c043a77a68ed3f39af5ca0319d67d6a595523a0` |
| `stock-com-both.JlVepQ` snapshot 0001 | 15216 | `8b91427c29424123c02ea4f21d53c24e82c34f0b3a960e8c874592031f40eec5` |
| `stock-com-both.JlVepQ` snapshot 0007 | 27777 | `15f48637f4d2001ee3f97bc175e8c521f6fa1eab19246b9e4df9dd75d29e5094` |
| `rc5-modes.FlEtiD/console.png` | 3873 | `8920f436d524619fd55d18e719dc8df6d0cee3d66c6945162a0c6bac18fb0bee` |
| `rc5-modes.FlEtiD/down4.png` | 15938 | `32d1e2ae97c9367a045dced131a8642fd65a6e1309588d3cd67f7107d21a633f` |
| `rc5-modes.FlEtiD/down6.png` | 9915 | `4dfdffe40c666cbfe1e2e7ecca0ec2c68e9a2d9bc99475806d5f9fe73afc8240` |
| `rc5-training.UJZH2b/player-select.png` | 26687 | `8c04592c1c9be4ad57f27dac1d3a9613d94fd33ca27266aa0abe8ce6b60182af` |
| `rc5-training.UJZH2b/practice.png` | 18607 | `a11a5fc2468882ed659a113594b9c332770b1d385f770c2a492e933859b4942e` |
| `rc5-training.UJZH2b/pause.png` | 20700 | `19420cc6fa3f5c44272225751ab1eca4f7c754c9e3e3be855fc8ca66a1b1d473` |
| `rc5-versus.JjFYl8/versus-cpu.png` | 10816 | `35d64d3802bd76766e8cee8562df1cc8f42b63bebb24dce68f48c7fa0fcadc59` |
| `rc5-versus.JjFYl8/versus-select.png` | 39840 | `4725c14ceb5b6b5c5ea4a27f60e542b85332a99fb9b4370a042e87c7e709f983` |
| `rc5-training.bOnpyk/setup-settled.png` | 18768 | `85123f4803b689120cc7d90cb7eaa1c319eac5176f01d64836c1ac6f27c5cd31` |

[stock-title]: ../EXP-0001/README.md#evidence-retained-locally
[inventory]: ../../../references/README.md#input-inventory
[ex]: https://arcadepatches.com/sfa2-ex/
[exp-0005]: ../EXP-0005/README.md#background-emulation-and-reproduction
[capture]: ../EXP-0008/capture.sh
[sdl]: ../EXP-0005/sdl_replay.c
[mame-replay]: mame_replay.lua

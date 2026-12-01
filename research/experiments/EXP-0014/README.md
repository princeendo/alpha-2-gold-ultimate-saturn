# EXP-0014 — Native Rose mirror audio in mixed Versus

- Task `AUD-002`
- Status `DONE`
- Confidence `CONFIRMED` for normal-load Rose versus Zangief in both player
  orders and the fallback cases listed below.

## Native load

Use the layout verified in [EXP-0011](../EXP-0011/README.md), with
two lower-RAM sample destinations loaded through the native SET transfer
list proven in [EXP-0013](../EXP-0013/README.md). This experiment
expects the normal game path to play both larger Soul Spark sounds
while Zangief's audio and stage streaming remain active.

The [builder](build_native.py) reads the verified original SETs and
preserves each stock scratch sector. It packs each transfer record on
its own 2 KiB sector boundary and sets the terminal bit on the last
destination word. Each payload has the packed tone and sequence, then
the 512-byte stock scratch transfer. The Zangief payloads carry the
two auxiliary ranges, including the two guard bytes per sample used
in EXP-0011. The P1 and P2 Zangief variants use different full-word
offsets for the same lower sound-RAM locations.

| File | Start LBA | Sectors | Bytes | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| `AR090.SET` | 200774 | 56 | 114688 | `0fea39a19164912d0bf34a69899621ee6a976907d26a63544b21219cdc02a8d8` |
| `AZ100.SET` | 200830 | 51 | 104448 | `bf6455a42a804834a611cb722599033208b3673ce8d56740a3d6f78f675ace4d` |
| `AZ200.SET` | 200881 | 51 | 104448 | `2759a63285371e2d0b6551a82c7476b1fc42850953b3f62f25f56863010e0bd6` |

The stock `0.BIN` loads at `0x06008000`. The SH-2 call target at
`0x060179A0` changes from `06 01 92 2C` to `06 00 BA 00`.
At `0x0600BA00`, 416 bytes of `FF` become the
[assembled hook and tables](native_hook.py). A 1,296-byte live read of
the span after the stock match load still held `FF`. The replacement bytes
are reconstructed by the pinned source, assembler source, and bank
sizes above. The 416-byte replacement hashes to
`40c4851bd89dd5a60f3379b4b80a3722c7dc7ff3388b3fddbcfff6cf7168a1d8`.
The final `0.BIN` hashes to
`1e4b2fd63ab2f227b956133e4cf2e1a517c49b8c10868c4425ef2ce04a4b6353`.

The hook checks the parent stage-initialization return address
`0x0601EA62`, the stock selector argument `3`, and the two loaded
bank IDs at `0x060635CC`. It dispatches only for `0A 11` or `11 0A`.
It passes both private files through `0x06016BF0` and installs the
packed area map from EXP-0011 after both lengths match. The common map
and stage ring retain their stock addresses. On a failed read, both
stock banks reload through `0x0601830C`. The hook invalidates both
cached bank IDs so the next stock preparation can reload its banks.
The original tail at `0x0601922C` runs with its stock argument.

A read-only SH-2 trace placed the hook between the second stock
bank return at frame 1608 and the original tail at frame 1695.
The extra reads therefore consumed 87 emulated frames in that replay.
The first PCM setup ran two frames after the tail.

## Image verification

The assets-only control preserved all 443 original file extents,
sizes, and payload digests. The native build changes only `0.BIN`
among those entries. It adds 158 sectors and retains the original
150-sector end padding. The complete Track 1 is 472,944,864 bytes,
with SHA-256
`0ea083f26a3bc7e8a07a44fb7f8cdc2a8371564a12e37e946e1f25033624158d`.
The Track 2 and CUE hashes match the pinned source. Two independent
builds matched on all three components.

Build tools run read-only from sibling repositories. The SH-2
assembler and independent ISO validator are the Night Warriors
Deluxe MIT tools at `876cd71192cd0c6e6df979bf402169d14db3471d`.
The Mode 1 sector codec is the Streets of Rage Saturn MIT tool from
`456dbdc`. Read its generated sectors back through its verifier
and audit the full image with the independent ISO validator.

## Playback and recovery

Cold boot the derived image and save its own title and Versus
roster checkpoints. Stock Mednafen 1.32.1 runs both player orders
without a cart. Separate instrumented runs on the same image
capture SCSP key-on identities. The game loads the two extra SETs
through normal selection. The instrumented runs apply no debugger
writes. The no-cart stock runs return to the title after Quit.

| Case | Observed result |
| --- | --- |
| Rose P1 against Zangief | Call at `0x4CF54`, projectile at `0x45AF6`. Pitch words `7156` and `7000`, level 7, P1 pan `15`. |
| Rose P2 against Zangief | Call at `0x642B8`, projectile at `0x5CE5A`. The same pitch and level, P2 pan `07`. |
| Reselect in the same session | Quit the enhanced Rose P1 versus Zangief match, then select Rose versus Ryu. Both shots use the original mixed hashes at `0x4CA68` and `0x462DE`. |
| Rose mirror | Stock mirror addresses `0x462DE` and `0x6C82E` and exact mirror hashes. |
| Missing second packed SET | Change the initial byte of `AZ200.SET` in RAM at `0x0600BB14` from `41` to `58`. The read returns `-11`, both stock loads run, and Rose uses the original mixed hashes at `0x4CA68` and `0x462DE` for both shots. |
| Emulated 4 MiB cart | A separate cold-booted profile reaches Rose P1 versus Zangief. Both shots use the exact mirror hashes. |

Both normal no-cart traces match the two mirror SHA-256 hashes from
EXP-0008. Zangief's original 3,303-byte cue plays from `0x0A140`.
His stock Lariat PCM starts after the call and before the projectile
in each trial. An active P1 debugger read identifies all eight
music-ring blocks from `S091.MUS`. Match the mirror call in the
stock WAV and compare the stage body at the same phase during overlap:

| Side | Trial | Call correlation | BGM left / right correlation | Phase adjustment |
| --- | --- | ---: | ---: | ---: |
| P1 | 1 | 0.648 | 0.365 / 0.481 | −0.25 ms |
| P1 | 2 | 0.653 | 0.454 / 0.503 | −0.38 ms |
| P2 | 1 | 0.717 | 0.667 / 0.523 | −0.12 ms |
| P2 | 2 | 0.851 | 0.523 / 0.395 | −0.38 ms |

This implementation covers the two tested light Soul Spark sounds
in the specified pairing. Longer routes and physical hardware
remain for QA.

## Reproduction

From the repository root:

```sh
exp=research/experiments/EXP-0014
base=research/experiments/EXP-0008
dest="$PWD/build/EXP-0014/repro"
evidence="$PWD/local/evidence/EXP-0014"
catalog=local/evidence/EXP-0003/track1-files.json
./invenv.sh python -B -m research.experiments.EXP-0014.build_native \
  local/disc_images/saturn_gold_us "$dest" "$catalog"
cue="$dest/Street Fighter Collection (USA) (Disc 2).cue"
export GOLD_CAPTURE_EVIDENCE="$evidence" GOLD_CAPTURE_CUE="$cue"
title=$(bash "$base/capture.sh" native-title - "$exp/cold-title.keys")
state=$(find "$title/profile/mcs" -name '*.mc0' -print)
export GOLD_CAPTURE_SLOT="${state##*/}"
select=$(bash "$base/capture.sh" native-select "$state" "$exp/title-to-roster.keys")
roster="$select/profile/mcs/$GOLD_CAPTURE_SLOT"
side=1
./invenv.sh python -B "$base/schedule.py" roster "p$side-mixed" > "$evidence/roster.keys"
./invenv.sh python -B research/experiments/EXP-0010/lifecycle.py \
  "$evidence/roster.keys" "$side" > "$evidence/native.keys"
stock=$(bash "$base/capture.sh" native-mixed "$roster" "$evidence/native.keys")
trace=$(GOLD_SCSP_KEYON=1 GOLD_MEDNAFEN="$PWD/local/mednafen-build/aud-002-build/src/mednafen" \
  bash "$base/capture.sh" native-trace "$roster" "$evidence/native.keys")
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
  -m research.experiments.EXP-0014.check_mix "$side" "$catalog" \
  "$trace/mednafen.log" "$stock/run.wav" --music S091.MUS
```

Visually confirm the title, roster, and first round snapshots. Set
`side=2` for the other player order. The stage choice is retained by
the roster checkpoint. The recorded native case uses `S091.MUS`.
The [evidence manifest](evidence.md) records the retained captures.

The roster remembers the last fighters after Quit. For the same-session
fallback, keep P1 on Rose and press P2 down twice from Zangief to Ryu.
Generate the second schedule by removing scancode 26 and changing
scancode 82 to 81 in the EXP-0010 P1 roster schedule. Pass it to
`lifecycle.py --stop-in-fight` and append it with
[`reselect.py`](reselect.py). The initial fallback pilot reached Ryu
versus Zangief because it assumed the cursors had reset to Ryu.

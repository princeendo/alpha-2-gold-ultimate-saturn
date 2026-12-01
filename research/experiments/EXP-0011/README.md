# EXP-0011 — Rose mirror audio in a packed mixed-match layout

- Task `AUD-002`
- Status `DONE`
- Confidence `CONFIRMED` for the traced no-cart Versus replays and
  the two relocated Zangief samples.

## Hypothesis

Use the two stock-zero regions from [EXP-0010](../EXP-0010/README.md)
for two existing Zangief samples. Repack the two mixed fighter banks,
replace only Rose's two light Soul Spark samples and their tone
descriptors with the verified mirror entries, and keep both stocks'
sequence data. The 68000 driver should play the two mirror sounds
with Zangief's mixed sounds and the China street BGM.

## Runtime placement

The [overlay tool](overlay.py) reads three SET files from the pinned
Track 1 and checks each against the EXP-0003 catalog. It preserves the
two banks' existing playable PCM ranges outside the two replacements
and carries two following bytes per sample for the interpolator. It
checks the active stock map and bank headers before writing. Both
player orders fit in the 206,826-byte arena measured in
[EXP-0009](../EXP-0009/README.md).

| Rose side | P1 tone and sequence | P2 tone and sequence |
| --- | --- | --- |
| P1 | `0x45818..0x60BE2` | `0x60BE4..0x77F48` |
| P2 | `0x45818..0x5CB7C` | `0x5CB7C..0x77F46` |

End addresses are exclusive. The round uses a modified area map at
`0x500`. The common record stays stock. The music ring starts at
`0x78000`, 184 bytes after the latest aligned end of the packed
fighter banks. The script installs the layout in one debugger batch.
The stock disc and stock assets serve as inputs for the experiment.

| Sound | Stock tone record | Stock SET sample offset | Runtime placement | PCM bytes |
| --- | ---: | ---: | --- | ---: |
| Rose call | `PL090.SET + 0x3C` | `0x6A68` | Mirror `PL091.SET + 0x2DE` to `0x4CF54` on P1 or `0x642B8` on P2 | 13,505 |
| Rose projectile | `PL090.SET + 0x240` | `0x02DE` | Mirror `PL091.SET + 0x2682E` to `0x45AF6` on P1 or `0x5CE5A` on P2 | 6,576 |
| Zangief note `0x4D` | `PL100.SET + 0x25A` | `0x15748` | `0x0A140` on either side | 3,303 |
| Zangief note `0x4E` | `PL100.SET + 0x27A` | `0x06008` | `0x06800` on either side | 2,038 |

The driver adds the bank base to the packed 32-bit sample descriptor
including the format bits. The first trial wrapped the lower destination
offset while keeping the stock high flags. Carry toggled the 8-bit
format bit, and the 3,303-byte Zangief clip registered as a 6,606-byte
16-bit fetch. Use the full descriptor's flag bits plus the signed
destination delta, so the carry reconstructs the original format.
For example, Zangief at `0x60BE4` uses `20 0A 95 5C` at record
`+0x25A` in place of stock `20 11 57 48`. The driver's addition
produces `0x2010A140`.

## Playback

Both lifecycle runs start from EXP-0003's normal Versus roster state.
Apply the overlay once the first stage PCM start is logged and both
fighter banks are resident. Pause and Quit after two Soul Sparks and
Lariats. Both runs reached the Gold title. In both player orders:

- Rose plays the exact two mirror digests from EXP-0008. The pitch words
  are `0x7156` for the call and `0x7000` for the effect. Both use level
  7 and pan `0x15` on P1 or `0x07` on P2.
- Zangief's stock Lariat sample digest starts `742d1b9b22d2`. Its first
  key-on occurs 0.202–0.206 s after Rose's call, before her effect at
  0.235–0.254 s. The full call has approximately 0.92 s of PCM at the
  recorded pitch. The relocated `0x4D` sound also plays during the
  round introduction with the exact 3,303 stock bytes and 8-bit format.
- The `S051.MUS` phase is present during both overlaps. Match 330 ms
  excerpts at file offsets 18.52 and 22.12 s within ±6 ms of the phase
  measured from the surrounding music. The inferred WAV body origins
  stay within 0.5 ms of 49.9890 s on P1 and 49.9720 s on P2. Stereo
  correlations during overlap range from 0.264 to 0.425.

The isolated whiff replays also match the mirror bytes against the WAV
after subtracting the same-overlay exact-phase controls. P1 call scores
were 0.9983 and 0.9965, and effects 0.9845 and 0.9866. P2 call scores
were 0.9999 and 0.9988, and effects 0.9965 and 0.9957. An earlier P1
replay had different BGM phase and failed exact control subtraction.

The stock 2,038-byte Zangief sample was present in the rebuilt data.
To check its pointer through the driver, use the same
[note probe](probe_note.py) with the stock and packed mappings. It
temporarily changes `50` to `4E` at offsets 28 and 44 in P2 Zangief
sequence entries 19 and 41. Both trials invoke Lariat. Eight key-ons
match the exact sample digest `0bdc609fff883bad36b7a3e0d8bb0558adaa3c696578713885ef6410c4489c7b`
from the stock `0x65008` and relocated `0x06800` addresses. The
pitch, pan, and format agree. The normal lifecycle trials use the
stock sequence notes.

The game-side loader, stock fallback in other matchups, and physical
hardware remain open. The two lower RAM regions are verified only
for these emulator routes.

## Reproduction

Use the Mednafen 1.32.1 build from EXP-0010 with the unchanged
Cyberbots agent patch added, as identified in
[EXP-0005](../EXP-0005/README.md#inputs-and-tools). The combined
binary used for the above has SHA-256
`c1da9f151c5bbc737b9b7c6cf7455797d8ea28dc9b7d55634d6412f71ed9c41e`.
The agent client is the unchanged Night Warriors Deluxe tool from
that experiment.

```sh
exp=research/experiments/EXP-0011
slot='Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8.mc0'
state="$PWD/local/evidence/EXP-0003/menu/profile/mcs/$slot"
for side in 1 2; do
  keys="$PWD/local/evidence/EXP-0010/p$side-exit.keys"
  bash "$exp/replay_overlay.sh" "p$side-packed" "$side" "$state" "$keys" --wait-music
done
```

For the isolated audit, omit `--wait-music`, use the matching
EXP-0008 active round state and either `*-spark-whiff.keys` or
`*-control-whiff.keys`, then use the EXP-0008 waveform analysis.
For the note probe, start an agent-enabled active-state replay. The key
schedule holds F7 (64) from 2,000 to 2,120 ms and P2 Lariat (15) from
6,300 to 6,420 ms. A screenshot (66) from 6,740 to 6,820 ms keeps the
capture running through the end of the move. After any overlay has
completed and before the Lariat input, run
`./invenv.sh python -B -m research.experiments.EXP-0011.probe_note "$agent_dir"`.
Use the EXP-0008 key-on trace to check the stock and packed runs.

The [evidence manifest](evidence.md) identifies the retained logs and WAVs.

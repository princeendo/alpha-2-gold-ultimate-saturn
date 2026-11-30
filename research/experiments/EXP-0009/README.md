# EXP-0009 — Sound-RAM budget for Rose's mirror samples

- Task `AUD-002`
- Status `DONE`
- Confidence `CONFIRMED` for the loaded banks and music buffers in the
  tested rounds. `DISPROVEN` for fitting both larger samples inside the
  stock fighter-bank arena while preserving all other resident bytes.

## Hypothesis and control

The two light Soul Spark samples from
[EXP-0008](../EXP-0008/README.md) may fit by reclaiming the gaps around
the mixed fighter banks. Test the available space with the stock common
bank, Zangief's bank, and active stage music resident. Use the same
USA Gold control disc and EXP-0008 round checkpoints for Rose versus
Rose and both slot orders against Zangief. Use the North American BIOS,
no cartridge, and dummy video with speaker volume zero.

## Loaded regions

Read sound RAM and the bank base table through the debugger immediately
after each stock round checkpoint loads. The live table starts at
sound-RAM offset `0x500` with four big-endian words per record. The low
20 bits give the tone base and length followed by the sequence base and
length. The end of the tone region is the beginning of the sequence
region in each active record. The SH-2's two stock fighter base literals
at `0x060489CC` and `0x060489D0` hold `0x46000` and `0x5F000`.

| Round | First fighter bank | Second fighter bank |
| --- | --- | --- |
| Rose vs. Zangief | `PL090.SET`, `0x46000..0x5EE2A` | `PL100.SET`, `0x5F000..0x77870` |
| Zangief vs. Rose | `PL100.SET`, `0x46000..0x5E870` | `PL090.SET`, `0x5F000..0x77E2A` |
| Rose vs. Rose | `PL091.SET`, `0x46000..0x73F36` | Shares the first bank |

End addresses are exclusive. Each entire listed fighter range matches
the corresponding verified Track 1 SET prefix byte for byte. The
common map record spans `0x0B000..0x45816` in all three dumps. All
eight 4 KiB blocks at `0x78000..0x80000` match the China street body
`S051.MUS`, in the two channel regions described in
[EXP-0005](../EXP-0005/README.md).

## Budget

Mixed Rose occupies 101,930 bytes and mixed Zangief occupies 100,464
bytes, including their sequence data. The area between the common bank
and stage buffers has 206,826 bytes. Removing all address and alignment
constraints would leave at most **4,432 bytes**. This includes 2,026
bytes before P1, 470 after Rose, and 1,936 after Zangief, regardless of
which side Rose uses.

The mixture would need 20,081 bytes for the two mirror samples in place
of the original 10,442, an increase of **9,639 bytes**. Even the
optimistic packed layout falls **5,207 bytes short**. The entire
mirror bank would add 86,284 bytes. This rejects an in-place replacement
or a repack confined to the existing fighter-bank area. Both stock banks
and the live stage buffers were resident together.

The lower `0x0A100..0x0B000` span reads as zero at these checkpoints.
Its ownership and activity through the 68000 driver, DSP, and load
transitions remain open. It also holds fewer than 5,207 bytes. Cartridge
RAM could hold staging data. SCSP playback still needs room in sound RAM.
The next test is to trace candidate regions across battle loading,
playback, and exit before trying to store additional PCM there.

## Reproduction

The read-only agent binary and client are the unchanged Mednafen
1.32.1 tools validated in
[EXP-0005](../EXP-0005/README.md#inputs-and-tools). The direct read issues
`loadstate`, `pause`, and both memory reads in one agent batch at the
same frame boundary. The halt request takes effect after that batch.
The bank and music checks use the independently validated Track 1
inventory from EXP-0003. A fresh replay of the P1 state yielded an
identical 512 KiB debugger dump.

```sh
exp=research/experiments/EXP-0009
slot='Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8.mc0'
state="local/evidence/EXP-0008/p1-mixed.ernM0A/profile/mcs/$slot"
run=$(bash "$exp/read_residency.sh" p1-mixed "$state")
./invenv.sh python -B "$exp/analyze_residency.py" \
  local/evidence/EXP-0003/track1-files.json "$run/sound.bin" PL090.SET PL100.SET
```

Use `p2-mixed.ENw1xI` with `PL100.SET PL090.SET` and `mirror.6DB12e`
with `PL091.SET` for the other two checkpoints.

| Private dump under `local/evidence/EXP-0009/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `p1-mixed.oTL3On/sound.bin` | 524288 | `3b30e7888feb2d6c858b04a686ee4c8f9fffb5ed735a898e8af19fafbc4420f2` |
| `p2-mixed.QnSSMr/sound.bin` | 524288 | `7000bdd1883536ab95d43c653693c7ee7ca6bcec6672f2c0c1284b6c0c58f251` |
| `mirror.aXvOrz/sound.bin` | 524288 | `ea75e9dda62883f0a12a9920173431bb839debdf6c38511912ac3c1180d62c32` |

The three `map.bin` files are identical at 96 bytes each, with SHA-256
`5df39b9b214458962ff0c173d3170cb014acf464cb95a9d5a102ce776fcdf8ef`.

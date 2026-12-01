# EXP-0015 — Stock residency of Zangief's character resources

- Task `MEM-001`
- Status `DONE`
- Confidence `CONFIRMED` for the complete payloads and addresses at the
  three stock checkpoints, and for the low work RAM capacity limit.

## Hypothesis and control

The stock Versus loader leaves identifiable blocks of the selected
Zangief character files resident when the round begins. Compare direct
debugger reads from the [EXP-0003](../EXP-0003/README.md) matched
mirror and Rose-opponent rounds against the verified Track 1 payloads.
Use the shared roster checkpoint as a pre-load control. No game memory
or disc changes are needed for this comparison.

## Inputs and procedure

- Pinned [USA Gold disc](../../../references/README.md#sega-saturn-patch-base),
  `T-1222H V1.000`. Rehashed the CUE and both tracks before the runs. All
  three match the catalog. The EXP-0003 Track 1 inventory supplies each
  file's LBA, length, and SHA-256. The analyzer verifies each file against
  that inventory before searching memory.
- Stock Mednafen 1.32.1 produced the EXP-0003 checkpoints on the China
  street stage with no cartridge. Rechecked all three save hashes against
  EXP-0003. The memory reads use the unchanged Mednafen 1.32.1 agent
  and client [validated in EXP-0005](../EXP-0005/README.md#inputs-and-tools).
  The agent executable still matches the pinned hash.
- Use a fresh profile per read, the North American BIOS, no cartridge,
  SDL dummy video and audio, and `-sound 1 -sound.volume 0`. The agent
  restores the stock save and reads both 1 MiB work RAM banks and both
  512 KiB VDP VRAM spaces in the same command batch before the CPU
  resumes. The dumps are direct debugger reads. Two independent restores
  of each checkpoint produced identical dumps.
- The [capture script](read_residency.sh) adapts the EXP-0009 runner for
  the four address spaces. The [analyzer](map_residency.py) uses EXP-0009's
  unchanged disc reader and searches for exact, complete file payloads.

## Observed residency

Every row is one full, byte-identical copy. Addresses are end-exclusive.

| Stock checkpoint | File | Address range | Bytes |
| --- | --- | --- | ---: |
| Zangief mirror | `PP10_CHA.BIN` | `0x00200000..0x002A6C44` | 683076 |
| Zangief mirror | `PL1F0.Z` | `0x060A2C00..0x060BF0DF` | 115935 |
| Zangief vs. Rose | `PL10_CHA.BIN` | `0x00200000..0x00290B03` | 592643 |
| Zangief vs. Rose | `PL09_CHA.BIN` | `0x00290B10..0x002F72EB` | 419803 |
| Zangief vs. Rose | `PL100.Z` | `0x060A2C00..0x060BD20B` | 108043 |
| Zangief vs. Rose | `PL091.Z` | `0x060BFC00..0x060DB774` | 113524 |

None of the six complete payloads occur at the pre-load roster checkpoint
or in either round's VDP VRAM dumps. Partial or transformed graphics may
still reside in VRAM. The two full mixed archives occupy
1,012,446 bytes with a 13-byte gap. Rose starts on the next 16-byte
boundary. The span leaves 36,117 bytes to the end of physical low work RAM.
The mirror archive adds 90,433 bytes over Zangief's stock mixed archive.
Even without alignment or any other resident data, that archive plus
Rose's requires 1,102,879 bytes, exceeding the entire low work RAM bank by
54,303 bytes.

The stock low-work-RAM layout cannot hold both full archives together.
The checkpoint measures residency at round start. The load peak,
scratch and padding requirements, graphics consumers, and `.Z` lifetimes
still need tracing. Use the matched roster replays to identify the two
archive destinations as the loader assigns them and after changing opponents.

## Reproduction

Run from the repository root in Bash. The runner prints the private output
directory for each trial.

```sh
exp=research/experiments/EXP-0015
slot='Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8.mc0'
runs=()
for match in menu mirror-probe mixed-probe; do
    state="$PWD/local/evidence/EXP-0003/$match/profile/mcs/$slot"
    run=$(bash "$exp/read_residency.sh" "$match" "$state") || exit
    runs+=("$run")
done
./invenv.sh python -B -m research.experiments.EXP-0015.map_residency \
    local/evidence/EXP-0003/track1-files.json "${runs[@]}"
```

| Private dump under `local/evidence/EXP-0015/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `menu.WwS7S7/workraml.bin` | 1048576 | `c97673601772b83d715be4e02bf27fb3d61591d993e6fa0d1e653cb7dfb894c0` |
| `menu.WwS7S7/workramh.bin` | 1048576 | `97d79e58a7666a0b84b7184d3405c3fdca9a3485779aa3e058d1312c81586eea` |
| `menu.WwS7S7/vdp1vram.bin` | 524288 | `3aa8490564d06e4f3aeaacf279aa5b20213337f5dc65c11bc2b7e8ad3088d5cb` |
| `menu.WwS7S7/vdp2vram.bin` | 524288 | `8c144eb1a7b6ed5660702c7625649caddf1c7167a57c22ad056f8d63907f6c7c` |
| `mirror-probe.am4eLQ/workraml.bin` | 1048576 | `bfc6dedb0daa38b43338ee6da54d914df58602cc24faf99e7087db7e501a16a4` |
| `mirror-probe.am4eLQ/workramh.bin` | 1048576 | `d71c42821d5bd7ad13e7bdb4044cbcc31921fe1c1272c0066a317c5ac0b13980` |
| `mirror-probe.am4eLQ/vdp1vram.bin` | 524288 | `d68335c80efaca3789b9257adab2d422d29afafde970ca90bf04a42aff0b1a87` |
| `mirror-probe.am4eLQ/vdp2vram.bin` | 524288 | `1b60ee2530ffa17e052405b25a58423d071954f7f43bd6e8754bcba65fefdbad` |
| `mixed-probe.L7YeIk/workraml.bin` | 1048576 | `f402b4e2ae1dd098b423b387d8257110ff72089fa3fbcf50ae7e2a9d1854b412` |
| `mixed-probe.L7YeIk/workramh.bin` | 1048576 | `deb8a97378cb1e0a069510b7e684e431076292e03fd8404d334b1ccbc1c3ed18` |
| `mixed-probe.L7YeIk/vdp1vram.bin` | 524288 | `1c586c5471fb91859f512ea4480835eaa03eb4d7f4a81dba5a286ce6834c7c98` |
| `mixed-probe.L7YeIk/vdp2vram.bin` | 524288 | `cfdec21cb17148e8c3f6d344f320826a75014da4e03ed47f1d7f4c8f4c992b1c` |

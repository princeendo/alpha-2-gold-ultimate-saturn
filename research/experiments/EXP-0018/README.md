# EXP-0018 — Mirror Zangief resources in mixed Versus

- Task `ANI-002`
- Status `DONE`
- Confidence `CONFIRMED` for both native file transfers, the initial jab
  comparison, and the cache-through sprite artifact in Mednafen.

On the [EXP-0017](../EXP-0017/README.md) 4 MiB staging image, the stock
mixed match can use Zangief's mirror archive and its P1 overlay together.
First check the two native transfers and the resulting mixed fight.

## Runtime resource substitution

Use the [pinned EXP-0017 image](../EXP-0017/README.md#probe-image),
its own 4 MiB Versus roster checkpoint, and the EXP-0017 Mednafen
1.32.1 debugger. The roster checkpoint is 1,942,170 bytes and hashes to
`52fd69b9e47bd664feead311b34adb8967d69505f87a3f841447c9f53218f966`.
Use the [EXP-0016 mixed roster schedule](../EXP-0016/README.md#reproduction)
and append F5 at 24,700 ms and F9 at 25,700 ms. Enable emulated sound at
zero speaker volume and run with SDL dummy video and audio.

Change only the pointers for the P1 mixed Zangief resource pair, after
F7 restores the roster and before selecting either fighter.

| CPU address | Stock bytes and file | Probe bytes and file |
| --- | --- | --- |
| `0x06044688` | `06 04 19 EC` · `PL10_CHA.BIN` | `06 04 1A 4C` · `PP10_CHA.BIN` |
| `0x060447B0` | `06 04 1C 8C` · `PL100.Z` | `06 04 1C FC` · `PL1F0.Z` |

With a normal P1 Zangief versus P2 Rose selection, the SH-2 reaches
`0x060169FE` with the two substituted names and the two stock Rose
names. The destination fields and direct dumps agree. The size and
SHA-256 of each dump match the verified Track 1 payload.

| Dump | Native destination | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `zangief-cha.bin` | `0x00200000` | 683076 | `7dbc5e64aafb8674d1175ea1f0cab08c3a0f0bc87818e6aad488cde9304e900a` |
| `zangief-z.bin` | `0x060A2C00` | 115935 | `6e1f22af754623dce8c88de064cf24168a950db9047758671a4a56deae2ad905` |
| `rose-cha.bin` | `0x22401000` | 419803 | `05d03259afc83b271cb02ec62d4f8270fc199fe0f0ff967af1416a65453d27f2` |
| `rose-z.bin` | `0x060BFC00` | 113524 | `d4f1d1aa0d4ae5b228812e31c7d189d2e223f074955f7d6920390325f1cb7584` |

The P1 overlay ends at `0x060BF0DF`, 2,849 bytes before Rose's
overlay. The stock loader completes the full P1 transfer before reading
P2. The first active screenshot showed both fighters. Rose later showed
a solid sprite block for one idle pose.

## Jab and cartridge address findings

An initial move scan from round checkpoints paired six standing and
six crouching buttons with two Lariats. The P1 standing jab gives a
clear candidate. The five-color Zangief mask used in EXP-0003 shows
six displayed poses with the mirror resources, versus five in the
mixed control. Each has a 19-refresh window from first visible jab
pose through recovery in this scan.

The block also occurs with stock mixed Zangief resources. In the
matched 4 MiB replay, modify the selected offset word at
`0x0600BA34` from `22 20 10 00` to `02 20 10 00`. This publishes
the cached SH-2 alias `0x02401000` for Rose while the same physical
archive bytes remain in cartridge RAM. In the follow-up jab replays
with an idle period before retreat, the cache-through hybrid shows
the block on 131 of 880 recorded frames and the cache-through mixed
control shows it on 130 of 892. The cached hybrid shows zero hits
in 889 frames. The detector counts at least 4,000 pixels of the
block's RGB color `192,144,32` in the right half of the fight.
These counts cover the tested sequence. Other modes and hardware
remain open. Use the cached alias for the next image.

## Reproduction

Run the EXP-0008 capture script with `GOLD_CAPTURE_CART=extram4`,
the EXP-0017 derived CUE and its own roster checkpoint. Set
`GOLD_MEDNAFEN` to the EXP-0017 debug binary and supply a new
`MEDNAFEN_AGENT_DIR`. After the roster load, use the unchanged
Night Warriors Deluxe agent client with these commands.

```text
bpmode log
bp pc 060169FE-060169FE 06016A86-06016A86 0600DC6A-0600DC6A 0600DAEE-0600DAEE
write workramh 44688 06041A4C
write workramh 447B0 06041CFC
```

For the cached replay, add `write workramh BA34 02201000` at the same
point. At the first active screenshot, issue `read workramh A2C00
115935`, `read workramh BFC00 113524`, `read workraml 0 683076`,
and `read extram 1000 419803` with separate absolute output paths.
Load each round checkpoint for the recording comparison with
[the EXP-0019 video runner](../EXP-0019/README.md#video-comparison).

The four dumps and the 10,038-byte SH-2 log are in the private
`mirror-pair-driver.vwzNV1/` directory. The log hashes to
`925d6f972f88e6570945e5626fb33aabf76e1e730a256ab6cd4a4a93f487b130`.
The cached control log in `cached-cart-driver.DVvaYF/` has SHA-256
`424f1024ca4289708613250ef3c3430a95cda9534031108db53fb8fab5a3591a`.

# Confirmed Findings

| ID | Finding | Evidence |
| --- | --- | --- |
| D-001 | The supplied USA Saturn archive contains standalone Alpha 2, `T-1213H V1.000`, area `U`. | The local Track 1 header and SHA-1 agree with Redump disc 5833. See the [source catalog](../references/README.md). |
| D-002 | The local `sfz2al` and `sfz2alj` archives pass stock MAME 0.289's audit with QSound firmware. The Asia parent ran through a headless attract-mode capture. | [Intake verification](../research_log.md#2026-11-29--session-0002--source-intake-and-alpha-2-ex). |
| D-003 | The US anthology ISO and the stock arcade ROMs match EX rc5's input specifications. | Direct SHA-256 comparison with `media.json` and `rom_inputs.json` in the verified kit. See [EX reference notes](../references/alpha2_ex.md#verified-local-inputs). |
| D-004 | The supplied Collection Disc 2 is the USA Saturn Gold base, `T-1222H V1.000`, area `U`. | Header and all three CUE/track SHA-1 values agree with the published identification. [Source catalog](../references/README.md#sega-saturn-patch-base). |
| D-005 | The untouched USA Saturn Gold disc boots and plays Arcade in stock Mednafen with no RAM cart. Start opens a mode menu with direct access to Arcade, Versus, Training, Survival, and Akuma. | Restored title, character select, and Ryu-versus-Gen round checkpoints with video and audio. [EXP-0001](../research/experiments/EXP-0001/README.md). |
| D-006 | The no-op builder preserves the pinned USA Gold CUE and both tracks byte for byte. The derived CUE has the stock TOC and accepts the stock Arcade checkpoints in Mednafen. | Two fresh builds and matched muted replays with no RAM cart. [EXP-0002](../research/experiments/EXP-0002/README.md). |
| D-007 | Stock Gold loads different Zangief character files in mirrors and against Rose. His standing heavy punch and Double Lariat show pose substitutions with equal displayed pose counts in the tested stock pairings. | Matched China-stage captures and Track 1 traces. [EXP-0003](../research/experiments/EXP-0003/README.md). |
| D-008 | Stock Gold streams stage BGM from block-planar stereo PCM `.MUS` files on Track 1. The China street uses `S050.MUS` then `S051.MUS` with a 59.45-second loop. Gen's alley uses `S120.MUS` then `S121.MUS`. | Both-channel waveform matches and ordered Track 1 reads in stock Mednafen. [EXP-0004](../research/experiments/EXP-0004/README.md). |

# Confirmed Findings

| ID | Finding | Evidence |
| --- | --- | --- |
| D-001 | The supplied USA Saturn archive contains standalone Alpha 2, `T-1213H V1.000`, area `U`. | The local Track 1 header and SHA-1 agree with Redump disc 5833. See the [source catalog](../references/README.md). |
| D-002 | The local `sfz2al` and `sfz2alj` archives pass stock MAME 0.289's audit with QSound firmware. The Asia parent ran through a headless attract-mode capture. | [Intake verification](../research_log.md#2026-11-29--session-0002--source-intake-and-alpha-2-ex). |
| D-003 | The US anthology ISO and the stock arcade ROMs match EX rc5's input specifications. | Direct SHA-256 comparison with `media.json` and `rom_inputs.json` in the verified kit. See [EX reference notes](../references/alpha2_ex.md#verified-local-inputs). |

# Known Unknowns

| Task | Open question | First check |
| --- | --- | --- |
| `AUD-001` | Does Rose use different voice or effect samples, playback settings, or mixing in mirror matches? | Compare one matched Soul Spark at constant distance, then trace the selected sound event. |
| `BGM-001` | Where and how does the Saturn game select and play music? | Follow one repeatable music change from a stock match checkpoint and match it against `sfz2al`. |
| `MEM-001` | Which stock memory regions and animation records supply the substituted Zangief poses? Can the mirror resources share a mixed match with Rose? | Follow the `PP10_CHA.BIN` and `PL1F0.Z` loads from [EXP-0003](../research/experiments/EXP-0003/README.md). Measure peak residency and transfer sizes in each pairing. |
| `ANI-002` | Can the game load and use additional animation data through 4 MiB expansion RAM within the required timing? | Compare one controlled cartridge-backed test against stock behavior. |
| `EX-001` | Which EX-style changes fill gaps in stock Saturn Gold? | Inventory existing mode access, form selection, and Training controls. |
| `CAM-001` | Which Arcade tables and callbacks can already handle Cammy's stock Saturn fighter ID? | Establish Cammy's stock selection in an available mode, then trace a stock fighter's Arcade selection and progression. |

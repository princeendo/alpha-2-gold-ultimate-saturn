# Known Unknowns

| Task | Open question | First check |
| --- | --- | --- |
| `AUD-002` | Where can Gold store the two mirror samples alongside Zangief and BGM? The stock fighter-bank arena is 5,207 bytes short even when packed. | Trace access to candidate sound-RAM regions through battle load, playback, and exit before trying a placement. [EXP-0009](../research/experiments/EXP-0009/README.md). |
| `BGM-002` | How can one match select either the stock stream or the arcade render while preserving voices and sound effects? | Connect the soundtrack choice to Gen's two file lookups in the dual-cue build and compare the full matched replays. [EXP-0007](../research/experiments/EXP-0007/README.md). |
| `MEM-001` | Which stock memory regions and animation records supply the substituted Zangief poses? Can the mirror resources share a mixed match with Rose? | Follow the `PP10_CHA.BIN` and `PL1F0.Z` loads from [EXP-0003](../research/experiments/EXP-0003/README.md). Measure peak residency and transfer sizes in each pairing. |
| `ANI-002` | Can the game load and use additional animation data through 4 MiB expansion RAM within the required timing? | Compare one controlled cartridge-backed test against stock behavior. |
| `EX-001` | Which EX-style changes fill gaps in stock Saturn Gold? | Inventory existing mode access, form selection, and Training controls. |
| `CAM-001` | Which Arcade tables and callbacks can already handle Cammy's stock Saturn fighter ID? | Establish Cammy's stock selection in an available mode, then trace a stock fighter's Arcade selection and progression. |

# Known Unknowns

| Task | Open question | First check |
| --- | --- | --- |
| `QA-001` | How does the native Rose audio build behave across more stages, modes, repeated matches, and physical Saturn configurations? | Test the confirmed match in the grouped hardware batch. Record loading time, the stock fallback, and normal round and match transitions. [EXP-0014](../research/experiments/EXP-0014/README.md). |
| `BGM-002` | How can one match select either the stock stream or the arcade render while preserving voices and sound effects? | Connect the soundtrack choice to Gen's two file lookups in the dual-cue build and compare the full matched replays. [EXP-0007](../research/experiments/EXP-0007/README.md). |
| `MEM-001` | What are the peak memory and scratch requirements of the mapped fighter archives, and which records supply the substituted poses? Can the game stage one archive in 4 MiB RAM? | Trace the stock loader from the shared roster state through an opponent change. Start with the low work RAM archive destinations mapped in [EXP-0015](../research/experiments/EXP-0015/README.md). |
| `ANI-002` | Can the game load and use additional animation data through 4 MiB expansion RAM within the required timing? | Compare one controlled cartridge-backed test against stock behavior. |
| `EX-001` | Which EX-style changes fill gaps in stock Saturn Gold? | Inventory existing mode access, form selection, and Training controls. |
| `CAM-001` | Which Arcade tables and callbacks can already handle Cammy's stock Saturn fighter ID? | Establish Cammy's stock selection in an available mode, then trace a stock fighter's Arcade selection and progression. |

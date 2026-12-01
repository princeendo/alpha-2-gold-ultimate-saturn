# Known Unknowns

| Task | Open question | First check |
| --- | --- | --- |
| `QA-001` | How does the native Rose audio build behave across more stages, modes, repeated matches, and physical Saturn configurations? | Test the confirmed match in the grouped hardware batch. Record loading time, the stock fallback, and normal round and match transitions. [EXP-0014](../research/experiments/EXP-0014/README.md). |
| `BGM-002` | How can one match select either the stock stream or the arcade render while preserving voices and sound effects? | Connect the soundtrack choice to Gen's two file lookups in the dual-cue build and compare the full matched replays. [EXP-0007](../research/experiments/EXP-0007/README.md). |
| `QA-001` | Does the cached cartridge path hold on hardware and across modes, stages, repeated pause and reselect? Which other moves gain poses, and how do their hit timing and hitstop compare? | Start with the verified standing jab and resource gate from [EXP-0019](../research/experiments/EXP-0019/README.md) in the grouped 4 MiB and no-cart batch. |
| `EX-001` | Which EX-style changes fill gaps in stock Saturn Gold? | Inventory existing mode access, form selection, and Training controls. |
| `CAM-001` | Which Arcade tables and callbacks can already handle Cammy's stock Saturn fighter ID? | Establish Cammy's stock selection in an available mode, then trace a stock fighter's Arcade selection and progression. |

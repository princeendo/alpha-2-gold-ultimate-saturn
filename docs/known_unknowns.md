# Known Unknowns

| Task | Open question | First check |
| --- | --- | --- |
| `QA-001` | How does the native Rose audio build behave across more stages, modes, repeated matches, and physical Saturn configurations? | Test the confirmed match in the grouped hardware batch. Record loading time, the stock fallback, and normal round and match transitions. [EXP-0014](../research/experiments/EXP-0014/README.md). |
| `BGM-002` | How can one match select either the stock stream or the arcade render while preserving voices and sound effects? | Connect the soundtrack choice to Gen's two file lookups in the dual-cue build and compare the full matched replays. [EXP-0007](../research/experiments/EXP-0007/README.md). |
| `ANI-002` | Which mirror animation records supply Zangief’s changed poses, and can a mixed match use them while keeping its timing? | Keep Rose in the [verified 4 MiB region](../research/experiments/EXP-0017/README.md) and trace Zangief’s mirror archive and companion `.Z` before comparing the same move against stock. |
| `QA-001` | Does cartridge staging hold across modes, stages, physical Saturn timing, and repeated pause and reselect? | Include the grouped hardware batch. One emulated pause screenshot showed a transient block that did not recur in the matched cart and fallback replay. [EXP-0017](../research/experiments/EXP-0017/README.md). |
| `EX-001` | Which EX-style changes fill gaps in stock Saturn Gold? | Inventory existing mode access, form selection, and Training controls. |
| `CAM-001` | Which Arcade tables and callbacks can already handle Cammy's stock Saturn fighter ID? | Establish Cammy's stock selection in an available mode, then trace a stock fighter's Arcade selection and progression. |

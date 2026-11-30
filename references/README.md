# Source Catalog

## Sega Saturn Patch Base

The first candidate is the North American Sega Saturn *Street Fighter
Collection* Disc 2 (`T-1222H`), which contains *Alpha 2 Gold*. The supplied
folder's Saturn archive instead contains the standalone *Alpha 2* release.
Its Track 1 header identifies `T-1213H V1.000`, area `U`, and its SHA-1
matches Redump disc 5833. [Collection Disc 2 identification][collection-disc]
· [Standalone Alpha 2 dump record][standalone-disc]

Intake remains blocked (`SRC-001`). When the Gold dump is available, record
the released title, region, product code, revision, provenance, and track
layout. List the filename, size in bytes, and SHA-256 of the CUE and every
referenced track under `local/disc_images/`.

## Arcade BGM Reference

The initial reference (`SRC-002`) is the stock CPS-2 *Street Fighter Zero 2
Alpha* Asia build dated `960826` (`sfz2al`). The Japan `960805` clone
(`sfz2alj`) is available for cross-checks. The CPS-2 branch is the arcade
predecessor of the Gold revisions. MAME 0.289 audited both sets successfully
with shared QSound firmware. `BGM-001` will establish individual cue mappings
to Saturn events. [MAME CPS-2 definitions][cps2] · [Gold version lineage][gold]

## Input Inventory

The original archives are from the supplied `alpha_2_base` folder, with
`qsound.zip` from alongside it and the EX kit from Arcade Patches. Local path
details are in `local_agent_guidance.md`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Street Fighter Alpha 2 (USA).7z` | 392495722 | `0297b0663eec2f225fc822e78a3b36c4494d0e005b1ac47bc6b0bdcc385dc6e6` |
| `sfz2al.zip` | 13713606 | `91b91dac0358ceaca4fc8bdae84f95128239fcd0b37d76504222182fc3b464a7` |
| `sfz2alj.zip` | 1211163 | `19c9a0a089e4c1a5aa5d65c83bf1ae27bfee00173f135399e39259eb093634a3` |
| `qsound.zip` | 2676 | `55feb9b70dacb7364f0310ed16cc9281b5b0a31318b9e2e0587ae06d15f95356` |
| `Street Fighter Alpha Anthology (USA).zip` | 1686992685 | `c9af80f240e9493af49f4c6d54ffc53e66268f595364aa5d4eda7633c47828f4` |
| `Street Fighter Alpha Anthology (USA).iso` (ZIP member) | 4698767360 | `34331ca19721aafeef25ec1fdfd9b777eb0034f13c4cdf15f250832e9d617340` |
| `sfa2-ex-rc5-kit.zip` | 1151452 | `88b9e922932ad6d4ccab534397363ce6d140f1fe3015030998fa92a72cb54a29` |

See [Alpha 2 EX](alpha2_ex.md) for the kit and the features under consideration.

## Tool Provenance

The following MIT-licensed files came from `night_warriors_deluxe` at
`876cd71192cd0c6e6df979bf402169d14db3471d`. The hash tool, its tests, and the shell
wrappers are carried over unchanged. The project metadata was adapted for
Alpha 2 Gold.

- `tools/disc/hash_source.py` and `tests/unit/test_hash_source.py`
- The `tools` and `tests` package markers
- `setup_venv.sh`, `invenv.sh`, `LICENSE`, and `pyproject.toml`

The reference repo's disc layouts, game offsets, and emulator findings are
leads for investigation. Verify each proposed behavior on the selected Alpha 2
Gold source.

[collection-disc]: https://github.com/satiator/compatibility/issues/9
[standalone-disc]: https://redump.info/disc/5833
[cps2]: https://github.com/mamedev/mame/blob/mame0289/src/mame/capcom/cps2.cpp
[gold]: https://arcadepatches.com/sfa2-gold/

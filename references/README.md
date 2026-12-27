# Source Catalog

## Sega Saturn Patch Base

`SRC-001` pins the North American Sega Saturn *Street Fighter Collection*
Disc 2, which contains *Alpha 2 Gold*. The Track 1 header identifies
`T-1222H V1.000`, area `U`, with `19971001` and `CD-2/2`. The CUE describes
Track 1 as `MODE1/2352` (200,924 sectors) and Track 2 as `AUDIO` (3,683
sectors, including a two-second pregap). The CUE and both tracks match the
SHA-1 values in the [Collection Disc 2 report][collection-disc].

The supplied ZIP was extracted into ignored `local/disc_images/saturn_gold_us/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Street Fighter Collection (USA) (Disc 2).zip` | 428418332 | `0f8b03f48421219441e40ca233db984470218c5f3222f74e0ad379556b455979` |
| `Street Fighter Collection (USA) (Disc 2).cue` | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| `Street Fighter Collection (USA) (Disc 2) (Track 1).bin` | 472573248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| `Street Fighter Collection (USA) (Disc 2) (Track 2).bin` | 8662416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |

The previously supplied standalone *Alpha 2* Track 1 identifies
`T-1213H V1.000`, area `U`, and matches [Redump disc 5833][standalone-disc].

## Arcade BGM Reference

The initial reference (`SRC-002`) is the stock CPS-2 *Street Fighter Zero 2
Alpha* Asia build dated `960826` (`sfz2al`). The Japan `960805` clone
(`sfz2alj`) is available for cross-checks. The CPS-2 branch is the arcade
predecessor of the Gold revisions. MAME 0.289 audited both sets successfully
with shared QSound firmware. `BGM-001` will establish individual cue mappings
to Saturn events. [MAME CPS-2 definitions][cps2] · [Gold version lineage][gold]

## SSF2 and SSF2T Arcade Sets

`SRC-003` is the CPS-2 *Super Street Fighter II* (`ssf2`) and *Super Street
Fighter II Turbo* (`ssf2t`) parent sets with 29 clones, supplied by Colin on
2026-12-09 as leads for custom Cammy sprites, colours and hitboxes. Sprite
graphics (`ssf.13m`–`ssf.20m`, `sfx.11m`–`sfx.27m`) are only in the two
parents; the clones carry program ROMs. They are kept in ignored
`local/references/ssf2/`. Nothing from them is a finding until checked
against this game's own data. Every ZIP and member, with byte size, CRC-32
and SHA-256, is in [ssf2_roms.tsv](ssf2_roms.tsv); every stored CRC matched
on read.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `ssf2.zip` | 10330846 | `51d045c96091f0f129838aa434b9350b6e68396559f95cdd0f22892cd4ecf8c6` |
| `ssf2t.zip` | 11892505 | `359337a89e7ed65b63424dd3e90281db8b73db7add3d24278ec9918de449435e` |

## X-Men vs. Street Fighter Arcade Sets

`SRC-004` is the CPS-2 *X-Men vs. Street Fighter* parent (`xmvsf`, Europe
`961004`) and its USA clone (`xmvsfu`, `961023`), from an FBNeo 1.0.0.2
split set, supplied by Colin on 2026-12-11 for `CAM-022` as the lead for
Cammy's arcade theme (she is not in the `sfz2al` reference). The sound
program (`xvs.01`, `xvs.02`) and QSound samples (`xvs.11m`, `xvs.12m`) are
only in the parent; the clone carries its program ROMs and key. MAME 0.289
audited both sets as good with the existing `qsound_hle.zip`. They are kept
in ignored `local/references/arcade/`. Capcom's copyright applies; only
measurements and our own scripts are tracked. Every ZIP and member, with
byte size, CRC-32 and SHA-256, is in [xmvsf_roms.tsv](xmvsf_roms.tsv); every
stored CRC matched on read.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `xmvsf.zip` | 19605648 | `5ec28daab8721d4e99752d7aa40d9217364076ce604d48d99ba00e12445e9d90` |
| `xmvsfu.zip` | 624156 | `0c9874a2c4f11d0bbb2e83088b98627aea8a371ca60f8be25ffb4d6cc237b00b` |

## Street Fighter Alpha Arcade Set

`SRC-005` is the CPS-2 *Street Fighter Alpha: Warriors' Dreams* parent set
(`sfa`, Europe `950727`), supplied by Colin on 2026-12-22 under ignored
`local/references/arcade/` as an ending-artwork reference alongside the
existing `sfz2al` / `sfz2alj` sets. MAME 0.289 audited the set as good with
the existing `qsound_hle.zip`. Capcom's copyright applies; only measurements
and our own scripts are tracked. Every member, with byte size, CRC-32 and
SHA-256, is in [sfa_roms.tsv](sfa_roms.tsv); every stored CRC matched on read.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `sfa.zip` | 7365585 | `77db97d4f3e892f1cabcf4378c884046f7cf6ab811e3b7bbf398784e1d0da8de` |

## Street Fighter Alpha 3 arcade sets

`SRC-006` covers the [nine supplied archives](sfa3_roms.tsv) in ignored
`local/references/arcade/`. The table includes archive and member sizes,
member CRC-32 and SHA-256 for both levels. MAME 0.289 verified the Europe
980904 parent `sfa3`, USA 980904 `sfa3u`, and `sfa3b`, `sfa3h`, `sfa3hr1`,
`sfa3ud`, `sfa3ur1` and `sfa3us` with the existing QSound device archive.
Only Europe and USA 980904 were run for [EXP-0081](../research/experiments/EXP-0081/README.md).
`sfa3xl` is inventoried only, with no matching short name in this build.
Capcom game data and captures stay local.

## Alien vs. Predator Arcade Set

`SRC-007` is the CPS-2 *Alien vs. Predator* parent set (`avsp`, Europe
`940520`, containing decrypted 68000 ROMs `avpe.03d`/`avpe.04d`/`avp.05d`,
data ROM `avp.06`, graphics ROMs `avp.13m`–`avp.20m`, QSound ROMs `avp.01`
and `avp.11m`–`avp.12m`, and `avsp.key`), supplied by Colin on 2026-12-27
under ignored `local/references/arcade/` for Lt. Linn Kurosawa sprite,
effect, voice, and music research (`LIN-001`..`LIN-010`). Capcom's
copyright applies; only measurements, factual metadata, and our own scripts
are tracked. Every member, with byte size, CRC-32 and SHA-256, is in
[avsp_roms.tsv](avsp_roms.tsv).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `avsp.zip` | 10447343 | `b427b63e7878522ce065a0b5b44ad9ca72ae6e39fa803e96ddda28ed305651ea` |

## Marvel vs. Capcom Arcade Set

`SRC-008` is the CPS-2 *Marvel vs. Capcom: Clash of Super Heroes* parent set
(`mvsc`, Europe `980123`), supplied by Colin on 2026-12-27 under ignored
`local/references/arcade/` as a fighting-game pose and effect reference
alongside `SRC-007`. Linn Kurosawa has no official sprite in `mvsc`.
Capcom's copyright applies; only measurements, factual metadata, and our own
scripts are tracked. Every member, with byte size, CRC-32 and SHA-256, is in
[mvsc_roms.tsv](mvsc_roms.tsv).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `mvsc.zip` | 22699761 | `6f63627cc37c554f74e8bf07b21730fa7f85511c7d5d07449850be98dde91da8` |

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

`REL-001` adapted three more files from the same revision (MIT):
`tools/disc/make_patch.py`, `tools/release/make_zips.py`, and
`tools/release/check_zips.py`, with their tests. Each module's docstring
lists its changes: this disc's defaults, hashing through `hash_source`, a
direct read of the raw sector instead of the sibling ISO 9660 reader,
`--expect` in place of `--reference`, one record and one zip, and a
round-trip check of every component. [EXP-0036](../research/experiments/EXP-0036/README.md)
validates them on this image.

`REL-002` copied three files from `cyberbots_saturn_en_translation` at
`bac6fde0744b67e64c580d4f05dc9c7c66a97d9c` (MIT), which came there from
the MSHvSF and XvSF repositories. `tools/disc/iso9660.py`,
`tools/disc/sector.py` and `tests/unit/test_iso9660.py` are unchanged
apart from a provenance note. `tools/disc/make_ssp.py` is adapted: only
its `--add-new` path remains, the built track may be longer than the
source, the PVD may change in its volume size only, and the shared checks
come from this repository's `make_patch`. Its docstring lists the changes,
and `tests/unit/test_make_ssp.py` keeps the bsdiff tests and adds image
tests. [EXP-0037](../research/experiments/EXP-0037/README.md) validates
them on this image.

The reference repo's disc layouts, game offsets, and emulator findings are
leads for investigation. Verify each proposed behavior on the selected Alpha 2
Gold source.

[collection-disc]: https://github.com/satiator/compatibility/issues/9
[standalone-disc]: https://redump.info/disc/5833
[cps2]: https://github.com/mamedev/mame/blob/mame0289/src/mame/capcom/cps2.cpp
[gold]: https://arcadepatches.com/sfa2-gold/

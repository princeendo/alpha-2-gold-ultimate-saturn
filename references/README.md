# Source Catalog

## Sega Saturn Patch Base

The patch base is open (`SRC-001`). Store each untouched dump under its own
directory in `local/disc_images/`. Record the title as released, region, product
code, revision, source provenance, and track layout. List the filename, size in
bytes, and SHA-256 of every component, including the CUE and all referenced
tracks. When using a catalog match, record its identifier and which checksums
were compared.

## Arcade BGM Reference

The exact music reference is open (`SRC-002`). Record the title, region and
revision, local source provenance, and the evidence tying reference cues to
Saturn game events. Keep original media in `local/references/` and raw captures
in `local/evidence/`.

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

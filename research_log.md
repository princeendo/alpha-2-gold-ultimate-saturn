# Research Log

This chronological log preserves substantial work, including inconclusive
and rejected hypotheses. Put durable game findings in
[docs/discoveries.md](docs/discoveries.md).

## 2026-11-29 — SESSION-0001 — Repository setup

Task `ENV-001` established the documentation, source catalog, task ledger,
experiment records, ignore rules, and Python tooling. The scaffold follows
Night Warriors Deluxe and the related Saturn projects. The inherited hash
utility is the starting tool for cataloging input media.

The initial feature scope is a selectable arcade soundtrack and additional
character animation frames with 4 MiB expansion RAM. The first game tasks
are identifying the Saturn patch base and arcade music reference.

Verification passed with `./setup_venv.sh`, `uv lock --check`, and
`./invenv.sh` for `pytest -q` (4 tests), `ruff check .`,
`ruff format --check .`, and `mypy`. The hash CLI returned the expected
filenames, sizes, and SHA-256 values for a synthetic two-component fixture.
Relative Markdown links resolved, and `git check-ignore` matched sample
disc, firmware, capture, patch, and local guidance paths.

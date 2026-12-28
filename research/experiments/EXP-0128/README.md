# EXP-0128 — A builder for Linn's fighter file

Task: LIN-002
Status: DONE
Confidence: CONFIRMED for the builder; the notes are code reading unless they say otherwise

Nothing on the disc changes here.

## Question

Can one edited copy of Chun-Li's file be written for both sides, and what must change for Linn's
inputs?

## Answer

Yes. [linn_overlay.py](linn_overlay.py) finds the 1,129 pointers by comparing `PL040.Z` with
`PL041.Z`, refuses a pair that differs in anything else, and writes the file for any load address.
Both stock files come back byte for byte. New bytes go in place or after the end, with their
pointers named; 31,465 bytes are free before the slot of `0x1D000` ends, and going past it is
refused.

[disasm_notes.md](disasm_notes.md) describes the 44 entries of the function table. The input is
read by entry `+0x40`, not by `+0x44`, which only runs the special that was chosen. It is a chain
of calls that name a row of the game's motion table, and Ryu's works the same way, so Linn's
quarter circles and dragon punch are a change of numbers.

## Inputs

| File | Bytes | SHA-256 |
|---|---:|---|
| `PL040.Z` | 87,319 | `c2a8896d4101bdaf7b4018ab6191c833fd57e1707ad4727ee8fe18045f2ef0dd` |
| `PL041.Z` | 87,319 | `1c1efe7dbd1630eefb799bbe0d044fe399c451ebed863f876a6aa82092543a99` |

Also read: `PLAYER.Z` and `PL000.Z`. All from SRC-001, Track 1. Disassembled with `tools/sh2` of
Night Warriors Deluxe, unchanged.

## Reproduction

```bash
./invenv.sh python research/experiments/EXP-0128/linn_overlay.py local/evidence/EXP-0127/disc
./invenv.sh python -m pytest -q tests/unit/test_exp0128_overlay.py
```

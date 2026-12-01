# EXP-0012 — Native loading path for the two packed banks

- Task `AUD-002`
- Status `DONE`
- Confidence `CONFIRMED` for the observed loader calls in both mixed
  player orders. Multi-destination transfer behavior remains a hypothesis.

## Hypothesis and control

The two mixed SET loads go through a common loader before the game
starts the Versus and stage PCM streams. Locate that boundary to move
the [runtime overlay](../EXP-0011/README.md) into the normal game.
Trace the stock USA disc in both player orders using the EXP-0003
Versus roster state, with no cartridge and speaker volume zero.

## Observed calls

Both runs hit the same two call sites in order. Registers below are
observed at entry to `0x0601830C`. The mapped filenames were checked
against the pinned `0.BIN`, loaded at `0x06008000`.

| Site | Return PC | Role | Rose arguments | Zangief arguments |
| --- | --- | --- | --- | --- |
| `0x060178AA` | `0x060178AE` | Load P1 | `r4=0x0A r5=0x200A r6=0` | `r4=0x11 r5=0x2011 r6=0` |
| `0x060178D2` | `0x060178D6` | Load P2 | `r4=0x0A r5=0x200A r6=1` | `r4=0x11 r5=0x2011 r6=1` |

At `0x06018406`, the loader calls `0x06016BF0` with a filename
pointer in `r4` and a transfer-list pointer in `r5`. The delay
slot loads `r4` from `r12`.

| Bank | Filename address | Transfer list |
| --- | ---: | ---: |
| `PL090.SET` | `0x06047FE9` | `0x0604846C` |
| `PL100.SET` | `0x06048059` | `0x060484DC` |

In Rose P1, the calls start on frames 1510 and 1540 and return on
1540 and 1570. In Rose P2 they start on 1507 and 1537 and return on
1537 and 1567. Each reports file length `0x19800` at `0x0601840A`.
The first PCM setup follows the second return by two frames in
both runs. It uses cue `0x17`. The China street request uses cue
`0x05` later at `0x0601A27C`.

Static inspection of `0x06016EF8..0x06016F44` shows successive
8-byte records loaded from the transfer list. The second word's
high bit marks the final destination. The stock SET lists already
contain a main transfer and a second small destination set up at
`0x06018404`. A separate trial is needed to test the same path with
additional destination records and pair-specific SET data. The
current trace applies no game writes.

## Reproduction

Use the read-only agent and client in
[EXP-0005](../EXP-0005/README.md#inputs-and-tools), or the combined
EXP-0011 build. Use the EXP-0010 replay commands with the stock
roster schedule only and start them with `MEDNAFEN_AGENT_DIR` set.
Install these breakpoints before confirming the fighter selection:

```sh
./invenv.sh python -B ../night_warriors_deluxe/tools/mednafen/agent.py --dir "$agent_dir" \
  'bpmode log' \
  'bp pc 0601830C-0601830C 060183BC-060183BC 060183CE-060183CE 06018406-06018406 0601840A-0601840A 06018FC8-06018FC8 06019364-06019364 0601A27C-0601A27C'
```

| Private log under `local/evidence/EXP-0012/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `p1-driver.FEJcYj/agent/events.log` | 8155 | `08769efca9328493c705fa9bc3dd12b40a4bb174e6ef39bdbeb613bf06e2ff89` |
| `p2-driver.bYV20n/agent/events.log` | 8155 | `04a1b0fc54ea809c485fc0d1c259afa986c83ff637f1a5df261c6ffdea0b3327` |

# EXP-0013 — Native load into two extra sound-RAM destinations

- Task `AUD-002`
- Status `DONE`
- Confidence `CONFIRMED` for disjoint transfers and completion with a
  53-sector input in the tested Rose-first Versus load.

## Hypothesis and control

The native SET loader identified in [EXP-0012](../EXP-0012/README.md)
can read a main bank and two auxiliary sample blocks into disjoint
destinations. Test with the pinned USA Gold disc and the stock Rose P1
versus Zangief P2 roster replay. The trial uses two 512-byte probes at
the future relocation addresses from [EXP-0011](../EXP-0011/README.md).
Use the original bank and scratch destinations in the same order.

## Runtime transfer list

At `0x06018406` the SH-2 has assembled the SET transfer list. The next
instruction is the delay slot before it enters `0x06016BF0`. At that
point change the P1 Rose transfer list as follows:

| Record address | Length | Destination word | Use |
| --- | ---: | ---: | --- |
| `0x0604846C` | `0x18E2A` | `0x25A46000` | Stock Rose tone and sequence |
| `0x06048474` | `0x200` | `0x06048CE4` | Stock scratch, with terminal bit cleared |
| `0x0604847C` | `0x200` | `0x25A0A140` | First auxiliary probe |
| `0x06048484` | `0x200` | `0xA5A06800` | Second auxiliary probe and terminal bit |

The contiguous write at `0x06048478` changes
`86 04 8C E4 00 01 8A 16 00 00 00 00 00 00 02 00 80 00 00 00` to
`06 04 8C E4 00 00 02 00 25 A0 A1 40 00 00 02 00 A5 A0 68 00`.
The bytes after the original Rose terminal record are from the unused
`PL0A0.SET` descriptor for this disposable replay.

## Sector boundaries

The normal `PL090.SET` uses 51 sectors. The scratch copy equals
`PL090.SET` at offset `0x19000`. This is the start of sector 51,
following the 50 sectors consumed by the main tone and sequence
record. It differs from the unrounded offset `0x18E2A`.

In the added-record run with the 51-sector source, the loader
returned successfully after copying the two stock entries. Both
extra destinations stayed zero. With `PL091.SET` (93 sectors), both
extra copies matched the input at `0x19800` and `0x1A000`, but the
loader stalled on the loading screen after the terminal record. The
observed failure is consistent with consuming fewer sectors than the
file length used by the loader's completion check.

The 53-sector trial redirects the filename at `0x06047FE9` from
`PL090.SET` to `PL100.Z` for its length and test bytes. The probe
restores the stock filename, Rose region and scratch at the loader
return before playback. The original 512-byte scratch is taken from
`PL090.SET + 0x19000` and the resident Rose bytes from
`PL090.SET + 0x0..0x18E2A`. The loader returns `0x1A60B` for the
substituted file and `0x19800` for the stock P2 load. The common,
Rose, and Zangief live bank ranges and the scratch match the stock
control. The capture reaches the active round.

The two additional destination blocks match exactly:

| Source in `PL100.Z` | Destination in sound RAM | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| `0x19800` | `0x0A140` | 512 | `b872c1fac83ce8f578f9b259b1c3d62f5ccbdea48fb9d28affd17b98ca0d0f8d` |
| `0x1A000` | `0x06800` | 512 | `70623b993fac51e4a58db7cfdf230064152c5336d0e8b15d73a1606e8a041f0d` |

The result establishes a native route for the two auxiliary writes.
A tailored SET should pad each record to its own 2 KiB boundary and
end on the last sector consumed by the terminal record. The traced
trial demonstrates transfers of 512 bytes per added record. The
full-length sample records and the game-side matchup gate remain to be
implemented and verified.

## Reproduction

Run from the repository root in Bash. Use the combined Mednafen build
specified in [EXP-0011](../EXP-0011/README.md#reproduction). The replay
uses the EXP-0010 Rose P1 roster schedule. Set `mode` to `stock`,
`short`, `long`, or `exact`. The first snapshot gives the point
for direct debugger reads of the two candidate windows.

```sh
mode=exact
root="$PWD/local/evidence/EXP-0013"
mkdir -p "$root"
driver=$(mktemp -d "$root/$mode-driver.XXXXXX")
mkdir "$driver/agent"
slot='Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8.mc0'
state="$PWD/local/evidence/EXP-0003/menu/profile/mcs/$slot"
keys="$PWD/local/evidence/EXP-0010/p1-roster.keys"
GOLD_CAPTURE_EVIDENCE="$root" \
  GOLD_MEDNAFEN="$PWD/local/mednafen-build/aud-002-build/src/mednafen" \
  MEDNAFEN_AGENT_DIR="$driver/agent" \
  bash research/experiments/EXP-0008/capture.sh "$mode" "$state" "$keys" \
  > "$driver/capture.path" &
pid=$!
./invenv.sh python -B -m research.experiments.EXP-0013.configure_probe "$mode" \
  local/evidence/EXP-0003/track1-files.json "$driver/agent" > "$driver/agent.log"
for ((attempt=0; attempt<180; attempt++)); do
  run=$(cat "$driver/capture.path")
  if [[ -d "$run/profile/snaps" ]] && compgen -G "$run/profile/snaps/*.png" >/dev/null; then break; fi
  sleep 0.14
done
./invenv.sh python -B ../night_warriors_deluxe/tools/mednafen/agent.py --dir "$driver/agent" \
  "read scspram 0 524288 $driver/sound.bin" "read workramh 48CE4 512 $driver/scratch.bin" status
wait "$pid"
```

| Private dump under `local/evidence/EXP-0013/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `stock-driver.psuAda/sound.bin` | 524288 | `f748a7924b8b5486fbc24c05d331496eb461264a32405faeb486452295c95114` |
| `scatter-driver.fVQBR9/sound.bin` | 524288 | `1084d85834223573d63061f7dbbee7cd20e27438963ae4a8b4afb475a745ec3a` |
| `long-driver.YfSOuE/sound.bin` | 524288 | `2e2f9694f25ffe284b2b91220705515711fd2edc7f9106e9744a28dc44cd6977` |
| `exact-driver.I4QE6j/sound.bin` | 524288 | `97dbc1b01a02f49fbbb0ef7c7fde162aa1de07bb8478725b5c204229c19c5d20` |

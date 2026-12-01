# EXP-0016 — Native fighter archive transfers

- Task `MEM-001`
- Status `DONE`
- Confidence `CONFIRMED` for the stock player archive transfer destinations,
  lengths, and destination reset in the tested Versus routes.

## Hypothesis and controls

The stock Versus loader assigns both archive destinations before the CD
reads, then makes the same pointers available to the fight. Trace the
pinned USA Gold disc, shared [EXP-0003](../EXP-0003/README.md) roster
checkpoint, and same initial stage in mirror and mixed. Quit the mixed
fight and reselect a mirror in the same session to check destination reuse.
Use the pinned agent, read-only breakpoints, North American BIOS, no cart,
and sound enabled at zero speaker volume.

## Observed transfers

The common file loader at `0x060169FE` receives the filename at R4 and the
destination at R5. The native transfer finishes at `0x06016A86` with the
actual byte count in R0. Durations are emulated frames from file-loader entry
through that completion site. Source names and sizes match the verified
EXP-0003 Track 1 inventory.

| Pairing | File | Destination | Bytes | Duration in frames |
| --- | --- | --- | ---: | ---: |
| Mixed | `PL10_CHA.BIN` | `0x00200000` | 592643 | 125 |
| Mixed | `PL09_CHA.BIN` | `0x00290B10` | 419803 | 91 |
| Mixed | `PL100.Z` | `0x060A2C00` | 108043 | 30 |
| Mixed | `PL091.Z` | `0x060BFC00` | 113524 | 31 |
| Mirror | `PP10_CHA.BIN` | `0x00200000` | 683076 | 142 |
| Mirror | `PL1F0.Z` | `0x060A2C00` | 115935 | 32 |

The loader starts at `0x0600D9EA`. The preceding stock path initializes
`0x06053710` and `0x06053718` to `0x00200000`. In the observed mixed path,
`0x0600DAE6..0x0600DB04` uses a table at `0x06044880` and adds the fixed
`0x90B10` split to one pointer. The mirror skips that offset, uses an alternate
resource index for Zangief, and performs one full archive read. At
`0x0600DC6A`, R2 and R3 hold the pointers just published to the adjacent
words at `0x0604F35C`. Mixed publishes `0x00200000, 0x00290B10`; mirror
publishes `0x00200000, 0x00200000`.

The direct low work RAM loads and the round-start data in
[EXP-0015](../EXP-0015/README.md) agree. The matched mixed pair's two archives
reach a combined high-water span of `0xF72EB` bytes (1,012,459 bytes including
the alignment gap). The mirror archive reaches `0xA6C44`. In high work RAM,
the two mixed `.Z` files use 221,567 payload bytes across two fixed regions
with a 10,741-byte gap. The trace also sees separate common `PLAYER.Z` and
`ST04.Z` transfers to `0x06075C00` (169,632 bytes) and `0x06066000`
(12,422 bytes). The numbers measure the traced asset destinations and
exclude unrelated game state.

The same-session test replayed Zangief versus Rose, quit to title, and
selected Zangief versus Zangief. The loader reran and the published pointers
changed from the mixed pair to a shared `0x00200000`. The second fight
showed both Zangief sprites and an active timer. The reselect chose the
Thailand stage. Stale bytes outside the new logical archive and writes
from unrelated game subsystems were outside this trace.

## Reproduction

From the repository root in Bash. Program disassembly uses the unchanged
MIT tool identified in [EXP-0005](../EXP-0005/README.md#inputs-and-tools).
Its selection and transfer predictions were checked against the logged
SH-2 registers. The pinned `0.BIN` hash is also recorded in that experiment.

```sh
root="$PWD/local/evidence/EXP-0016"
mkdir -p "$root"
slot='Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8.mc0'
state="$PWD/local/evidence/EXP-0003/menu/profile/mcs/$slot"
agent="$PWD/../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen"
client="$PWD/../night_warriors_deluxe/tools/mednafen/agent.py"
base=research/experiments/EXP-0008
./invenv.sh python -B "$base/schedule.py" roster p2-mixed > "$root/mixed.keys"
awk '!($2==82 && $1>=4290 && $1<=6005)' "$root/mixed.keys" > "$root/mirror.keys"
./invenv.sh python -B research/experiments/EXP-0010/lifecycle.py \
  "$root/mixed.keys" 2 > "$root/mixed-exit.keys"
awk '$2!=26 && !($2==82 && $1>=5640 && $1<=6005) {if ($2==82) $2=81; print}' \
  "$root/mixed.keys" > "$root/rose-to-zangief.keys"
./invenv.sh python -B research/experiments/EXP-0014/reselect.py \
  "$root/mixed-exit.keys" "$root/rose-to-zangief.keys" > "$root/reselect.keys"

for match in mixed mirror reselect; do
  driver=$(mktemp -d "$root/$match-driver.XXXXXX")
  mkdir "$driver/agent"
  GOLD_CAPTURE_EVIDENCE="$root" GOLD_MEDNAFEN="$agent" MEDNAFEN_AGENT_DIR="$driver/agent" \
    bash "$base/capture.sh" "$match" "$state" "$root/$match.keys" > "$driver/capture.path" &
  pid=$!
  ./invenv.sh python -B "$client" --dir "$driver/agent" 'bpmode log' \
    'bp pc 0600D9EA-0600D9EA 0600DC48-0600DC48 0600DC5E-0600DC5E 0600DC6A-0600DC6A 060169FE-060169FE 06016A82-06016A82 06016A86-06016A86 0600E082-0600E082 0600E090-0600E090' \
    > "$driver/agent.log"
  wait "$pid"
done
```

| Private artifact under `local/evidence/EXP-0016/` | Bytes | SHA-256 |
| --- | ---: | --- |
| mixed event trace | 15688 | `25a767905ceaed4fd7edd05f5b5fb5d8e676a9c077e757aecce93d04fdbd7825` |
| mirror event trace | 11920 | `c3a64e625bb11bec1080bbfb06e4285f24ef146b2a9716e8e99418d2e99433e2` |
| reselect event trace | 33272 | `d87a407c70ad301186e0428e8ba0bf79b264f35a41d7ad6cad7a66c461c23d55` |
| reselect first fight screenshot 0000 | 25417 | `c5a1ca76cd8e0e77a5be03b9d203fe98d4aefaac842f319dd55c3e5a28626b99` |
| reselect mirror screenshot 0009 | 26122 | `f1ac07f36eb8006f90299ba2cbf71db3620926ca299d4d858c94f05c8b1a5c50` |

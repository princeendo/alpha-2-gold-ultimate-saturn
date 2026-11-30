# Research Protocol

```text
OBSERVE -> FORM ONE HYPOTHESIS -> TEST A PREDICTION -> RECORD THE RESULT
        -> ACCEPT / REJECT / REFINE -> UPDATE THE PROJECT RECORDS
```

## Confidence

| Label | Evidence |
| --- | --- |
| UNKNOWN | The available observations support no conclusion. |
| HYPOTHESIS | A plausible explanation has a prediction that can be tested. |
| SUPPORTED | The observed results fit the explanation and competing explanations remain possible. |
| CONFIRMED | A controlled, reproducible experiment produced the predicted result within a stated scope. |
| DISPROVEN | Reproducible evidence contradicts the prediction. |

## Verification

- **Static inspection** establishes file presence, structure, or a byte-level
  difference. Runtime observations are needed to establish what players see
  or hear.
- **Emulator verification** records the release, build hash, emulator version,
  settings, cartridge configuration, and repeatable input or checkpoint.
- **Physical Saturn verification** records the console, cartridge, boot method,
  build hash, and tested cases. Report only the configurations exercised.

Use the [experiment template](../research/experiments/README.md). Keep
original files intact and compare against the same stock release. For audio,
capture the cue, loop, and transition under matched conditions. For animation,
count distinct displayed animation frames and measure elapsed game frames
under matched inputs. For both, keep raw captures private and record their
hashes and the checkpoints needed to reproduce the comparison.

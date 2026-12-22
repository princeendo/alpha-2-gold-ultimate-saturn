# Experiment Records

Use the next available `EXP-NNNN/` directory for each significant experiment.
Put the record in `README.md` and store raw evidence in the corresponding
ignored `local/evidence/EXP-NNNN/` directory.

```markdown
# EXP-NNNN — Short title

Task: TASK-ID
Status: READY | IN_PROGRESS | DONE | REJECTED
Confidence: UNKNOWN | HYPOTHESIS | SUPPORTED | CONFIRMED | DISPROVEN

## Observation and hypothesis

## Controlled change and prediction

## Inputs, tool versions, and configuration

## Procedure and exact commands

## Observed result and evidence

## Conclusion and uncertainty

## Reproduction
```

Record filenames, sizes and SHA-256 hashes for evidence used in the conclusion.
For many files, track them as an `evidence.tsv` (path, bytes, SHA-256).
Include enough information to recreate the starting checkpoint. For binary
changes, give the file offset or runtime address, original and replacement
bytes, and purpose. For visible or audible changes, include matched
before/after observations.

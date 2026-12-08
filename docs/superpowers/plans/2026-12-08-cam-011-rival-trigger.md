# CAM-011 Rival Trigger (`+0xE4`) Search Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> to run this plan task by task. Steps use checkbox (`- [ ]`) syntax. This
> is a reverse-engineering plan: each task tests one hypothesis and stops
> on its decision rule.

**Goal:** Find what raises a human slot's `+0xE4` in normal play, the
counter the stock rival (mid-boss) check needs at 5 or more. Then show
whether an unpoked Cammy Arcade run can reach the CAM-009 Dhalsim scene.

**Why it matters:** CAM-009 passed with `+0xE4` poked to 5 at
`0x0604F668`. The counter stayed `00` in every unpoked run, and every
harness win was on time (EXP-0043). Until this is answered, nobody knows
whether a player can reach the Dhalsim fight.

**Known facts (leads, not conclusions):**
- The rival check `0x0602431C` needs four things:
  - the rival's bit clear in `G+0x50`;
  - human `+0xE4` ≥ 5;
  - `G+0x1C` = 0;
  - human `+0xD3` = 0.

  Source: EXP-0041, "Rival, `0x0602431C`".
- Human slots are `0x0604F584` (P1) and `0x0604F984` (P2). `G` is
  `0x0604F384`. So the two counters are at `0x0604F668` and `0x0604FA68`.
- Stock Bison's time-over route ended with `+0xE6=07` and `+0xE4=00`
  (EXP-0041). `+0xE6` looks like a win count. Time-over wins do not raise
  `+0xE4`.
- `demo_trace.py` (EXP-0041) and `observe.py` (EXP-0026) take
  `watch A-B`, which logs bus writes. `fight.py` (EXP-0025) presses buttons
  frame by frame.

**Tech Stack:** Python 3 through `./invenv.sh`. Night Warriors Deluxe
disassembler `../night_warriors_deluxe/tools/sh2/disasm.py` at `876cd71`
(read-only), as in EXP-0042. Mednafen 1.32.1 agent build via
`research/experiments/EXP-0025/launch.sh`.

## Global Constraints

- Open EXP-0044 for this work and set CAM-011 `IN_PROGRESS` only when
  Task 1 starts. Keep at most one experiment `IN_PROGRESS`.
- Every unattended Mednafen run passes `-sound.volume 0` (`launch.sh` does).
- Answer the stock question on the stock image first, with a stock
  fighter. Then repeat it on the default image with Cammy.
- Checkpoints are build-specific. Make new ones for each image. Do not
  restore an EXP-0043 default-image checkpoint into the stock image.
- Evidence (logs, checkpoints, screenshots) goes in
  `local/evidence/EXP-0044/`. Generated files go in `build/EXP-0044/`.
- Record each rejected hypothesis in `research_log.md`.
- No binary change is planned. If Task 4 shows the counter is unreachable
  for Cammy, stop and ask Colin. Do not patch the trigger.

## Decisions fixed by this plan

- The question is "what writes the counter", not "what the arcade manual
  says". Published move or FAQ lists are leads only.
- One hypothesis per run. The win method (time over, KO, super finish,
  perfect) is the variable, and everything else stays matched: the same
  fighter, opponent, checkpoint and cartridge.
- The P2 counter at `0x0604FA68` is watched in every run too, at no extra
  cost. It is not part of the acceptance.

## Task 1: Static writer list (no emulator)

**Hypothesis:** the writers of slot `+0xE4` can be found by first reading
how the rival check accesses it, then searching for the same access
pattern everywhere else.

- [x] Hash `build/EXP-0041/files/0.BIN` and check it against the stock
      catalog (SRC-001). If it does not match, extract a fresh stock
      `0.BIN` first.
- [x] Disassemble `0x0602431C` to the function's `rts`. Record exactly how
      it reads `+0xE4`. Candidates:
      - a `0x00E4` literal added to the slot pointer;
      - GBR-relative `mov.b @(0xE4,GBR)` (`C4E4`);
      - an absolute literal `0x0604F668` or `0x0604FA68`;
      - a pointer to `+0xE0` with a small displacement.
- [x] Scan all of `0.BIN` for every instance of that access pattern and its
      write form:
      - `C0E4` for a GBR write;
      - `mov.b Rm,@(R0,Rn)` with `R0` = `0xE4`;
      - the absolute literals.
      List each hit's PC and function.
- [x] Read each write site enough to name its condition (what it compares
      and what increments).
- **Decision:** if one write site has a readable condition (for example
      "KO by super combo"), take that as the Task 2 hypothesis. If the
      writer is in an overlay or reached indirectly, go to Task 2 with
      "KO win" as the hypothesis.

## Task 2: Dynamic writer, stock image, stock fighter

**Hypothesis:** a normal KO win (not time over) writes `+0xE4`.

- [x] Boot the stock image (no cart) through `launch.sh`. Pick stock Bison
      (EXP-0041's control fighter). Save a checkpoint at the first fight
      once the round is live.
- [x] Control run: `win` (time over) from the checkpoint, with
      `watch 0604F668-0604F668` and `watch 0604FA68-0604FA68`. Expect no
      write. A write here would mean the counter counts something else.
- [x] Test run: the same checkpoint. Set the CPU's life words
      (`0x0604F9E0`) to 1 but leave the timer alone, then land a standing
      jab with `fight.py`. Expect a logged write from a Task 1 PC and
      `+0xE4` = 1 after the round.
- [x] If the KO does not write it, change only the finish in order, one
      run each, and stop at the first write:
      1. super-combo finish;
      2. perfect round, with P1 not hit;
      3. a match won 2–0.
- **Decision:** the first finish that writes the counter is the
      hypothesis for Task 3. If none of them does, record the negative,
      list what the counter is not, and ask Colin before going further.

## Task 3: Confirm the rule

- [x] From the same checkpoint, repeat the winning finish once. The
      counter should rise each time by the same amount.
- [x] Check whether anything resets it: a loss, a continue, or a round
      lost inside a won match. Use one run for each that the rule makes
      relevant. (EXP-0044: a round lost inside a won match does not reset
      it but sets `+0xD3` = `FF`. A continue was not rerun; EXP-0043 run C
      already showed that it sets `G+0x1C` and `+0xD3`, which block the
      check.)
- [x] Write the rule as "`+0xE4` rises by N when …, resets when …", with
      the writer PC and the evidence runs.

## Task 4: Cammy, default image, no poke

- [x] On the builder's default image (`--cammy-demo final`, with
      CAM-009), play a Cammy Arcade run that meets the rule before
      Dhalsim's mid-boss point, with no poke. Run it with no cart, then
      with 4 MiB.
- [x] Expect `+0xE4` ≥ 5, `rival-check` choosing `0F`, the five Dhalsim
      records, then the fight. These should match the EXP-0043 run A draws
      (`x()` filter) and screenshots.
- [x] Control: a matched run that stops short of the rule gets no Dhalsim
      scene. This replaces EXP-0043's poked D with a natural one.
- **Decision:** if Cammy's slot never reaches 5 under the stock rule (for
      example, the writer skips `1E`), record it and stop. Do not change
      the image. A fix is a new task for Colin to approve.

## Task 5: Ledger and closeout

- [x] Fill in EXP-0044 README with commands, hashes, the observed tables
      and a conclusion.
- [x] Record the rule in `docs/discoveries.md` (new D-number, citing the
      writer PC).
- [x] Update the CAM-009 follow-up row in `docs/known_unknowns.md`.
- [x] Mark CAM-011 done in `TASKS.md`. Update the CAM-009 text: replace
      "the natural trigger is unknown" with the result.
- [x] Run the tests and ruff on any changed Python. Commit and push.

## Acceptance (CAM-011)

- The PC of the instruction that writes `+0xE4` in stock play, and the
  condition it tests, both from static reading and a logged watchpoint.
- A matched stock control: time over does not write it, and the
  identified finish does.
- With Cammy on the default image with no poke, either the Dhalsim scene
  is reached with no cart and 4 MiB, or a recorded reason why it cannot
  be.

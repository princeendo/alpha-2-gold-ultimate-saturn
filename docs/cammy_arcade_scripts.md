# Cammy Arcade Scripts

Colin supplied these texts on 2026-12-07 for CAM-006 to CAM-010. They are
the source wording. The Dhalsim and Bison exchanges and the ending are
in the builder's default image, not in the v0.1.0 release (CAM-006,
CAM-008, CAM-009). The Shin Akuma exchange is stock text in her overlay in
both; only the default image reaches it (CAM-010). Line breaks follow the supplied text, except
where a section says it is rewrapped. A pre-fight record shows at most
three lines of 32 characters ([EXP-0041](../research/experiments/EXP-0041/README.md)).

## Decisions (2026-12-07)

- The mid-boss and Shin Akuma use the stock trigger conditions unchanged.
  Cammy's mid-boss is Dhalsim.
- The Shin Akuma scene uses the generic exchange that stock fighters see.
  EXP-0041 found its stock text in every fighter overlay at record-list
  +`0x80`: "Who are you?!" / "I am power made fleash!" / "Fell how weak
  you truly are!". In the default image it was shown to Cammy as P1 with no
  cart and 4 MiB (CAM-010, [EXP-0066](../research/experiments/EXP-0066/README.md); emulator only).
- Pre-fight lines may be rewrapped to the stock line length. The wording
  is kept.
- A code change may give Cammy's pre-fight scenes more records than the
  four stock slots, so the Bison and Dhalsim exchanges keep their wording
  (five records each at 32 characters, EXP-0041). Colin chose this over
  shortened wording on 2026-12-07.
- The ending text may be edited as needed. Agreed fixes: "Psycho" for
  "Pyscho", and "exceeded expectations" for "succeeded expectations".
- Original three-panel layout: panel 1 (jolt) carries the scream and the first
  narration, panel 2 (programmed) Bison's limiter line and the second
  narration, and panel 3 (ready) the closing line.

## Mid-boss: Dhalsim (CAM-009)

In the image (CAM-009, [EXP-0043](../research/experiments/EXP-0043/README.md)):
the builder's default image shows this exchange before Cammy's Dhalsim
fight, as five records, one per speaker turn. The lines are rewrapped to at
most 32 characters, with the wording kept. This is `DHALSIM_TURNS` in
`research/experiments/EXP-0042/demo_data.py`. Emulator only; a physical
Saturn has not been checked.

```text
Cammy:   Target in range...
         Master of Yoga: Dhalsim...
Cammy:   Standing by to measure his
         fighting data...  Commencing...
Dhalsim: Is she an assassin of Shadaloo?
         Her aura is disturbing...
Dhalsim: Her eyes...  They are not human.
         They are just like... a machine.
Cammy:   Your words...  Useless!
         And now I will extract your
         fighting data from you!
```

As supplied:

```text
Cammy:   Target in range... Master of Yoga: Dhalsim...
         Standing by to measure his fighting data...  Commencing...
Dhalsim: Is she an assassin of Shadaloo?  Her aura is disturbing...
         Her eyes...  They are not human.   They are just like... a machine.
Cammy:   Your words...  Useless!
         And now I will extract your fighting data from you!
```

## Final: M. Bison (CAM-008)

In the image (CAM-008, [EXP-0042](../research/experiments/EXP-0042/README.md)):
the builder's default image shows this exchange before Cammy's final, as
five records, one per speaker turn. The lines are rewrapped to at most 32
characters, with the wording kept. This is `TURNS` in
`research/experiments/EXP-0042/demo_data.py`. Emulator only; a physical
Saturn has not been checked.

```text
Bison:   Impressive!  Most impressive!!
         But it's just too annoying to
         see a mere copy of myself.
Cammy:   A copy?!  Am I...  A copy... of
         Master Bison...?!
Bison:   That's right.  We have the same
         DNA.  You're only a copy of me.
Cammy:   !!
Bison:   But, you are a worthless defect!
         And now I will break you!
```

As supplied:

```text
Bison:   Impressive!  Most impressive!!
         But it's just too annoying to see a mere copy of myself.
Cammy:   A copy?!  Am I...  A copy... of Master Bison...?!
Bison:   That's right.  We have the same DNA.  You're only a copy of me.
Cammy:   !!
Bison:   But, you are a worthless defect!  And now I will break you!
```

## Ending (CAM-006)

[CAM-036](../research/experiments/EXP-0083/README.md) retains the twelve
corrected messages. 01B shows the jolt (1–2), 02D starts as Bison stands
up (3–5), 03C starts at the white light (6–9) and 04D shows Cammy awaiting
orders (10–12). The slide labels below belong to the original script.

As supplied:

```text
[Slide 1] "Yaaaaaaaaaahhhh!!"

Suddenly, Cammy is hit in the head by a bolt of electric current.
Bison stands up, with the gloating smile of matchless evil.

[Slide 2] "Cammy... you were never meant to be this powerful. Time to use the Pyscho Limiter we placed inside you... "

Everything is wrapped in a white light. This meeting... Her recovered memories. Cammy gets a new memory implant recovered from the Shadaloo base, finally knowing her true power as an assassin...

[Slide 3] "This experiment has truly succeeded expectations! Begin M Project release preparations. Muhahaha!! She could destroy an entire country alone!"
```

A stock ending message is three 36-character lines
([EXP-0039](../research/experiments/EXP-0039/README.md)), so the
text is split into messages in the default image (CAM-006,
[EXP-0054](../research/experiments/EXP-0054/README.md), `ending.py`).

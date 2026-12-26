# EXP-0115 — An AI for partners without one, and three more faults

Tasks: DRA-017, DRA-018, DRA-019
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the checks below.

Colin asked for an AI for the partners that have none and for the shared super meter to
show in mixed teams. While testing 0.7.2 on a Saturn they also reported three things about
Ken with M. Bison as the partner (2026-12-25).

| Request or report | Cause | Change |
|---|---|---|
| Cammy, Evil Ryu, the other Sakura, Gen's other style and the classic versions do not fight as partners | Their files have no CPU scripts, nor the CPU's version of the move code, so the base fighter's scripts would not run | Our own AI, which plays the partner's pad ([partner_ai.py](../EXP-0093/partner_ai.py)) |
| A classic P1 with a modern partner has a super meter that cannot be seen | The game draws it only if P1 has supers (`0x060256D4`, `0x06025BB8`) | Both tests are changed as the fight loads, if only the partner has supers |
| The partner's projectile has the wrong colours | A fighter has five colour rows, one for the body and four for effects. The partner had the first only, and their objects were drawn with P1's (`70` to `74`) | What the partner's objects put on the drawing list is pointed at rows `7A` and `6A`, filled with the partner's own colours when needed |
| An opponent who is the partner's fighter changes the partner's colours | EXP-0098 let the opponent keep theirs | The partner keeps theirs. The opponent takes a set that neither P1 nor the partner has |
| When P1 falls and then the partner, P1 gives the losing cry | The game asks sound `63` of P1 for a lost round (`0x0601FF36`) | It is the partner's if P1 fell first |

## The AI

Each frame it holds a pad, as a person would. It picks a short script of inputs by
distance: walk, jump in, throw, low kicks, and each fighter's own special moves, done with
their real motions. It guards three times in four when the opponent strikes nearby, answers
jumps, and spends a level of the meter if the fighter has supers. Pad 2 still takes over
once it is used. The game reads buttons from the pad's own memory (`0x06053934`), so the
AI's are put there while the partner is updated and the real ones are put back after.

It is weakest with fighters who need to be close or to charge: classic Zangief did not land
a special move in 1200 frames, and the other Chun-Li did two. It does not learn,
follow the difficulty setting, or plan combos.

## Result

Mednafen, 4 MiB, `-sound.volume 0`; the debugger set lives, and the opponent where named.

The builds differ in the colours only: `ai2` has the AI and the meter, `ai5` all five
changes, and `ai6` another row for effects.

| Check | Build | Result |
|---|---|---|
| The AI with nobody at the pads, 1200 to 1800 frames, life dealt and taken | `ai2` | Ryu with classic Ken: 109 and 111. Classic Ken with Evil Ryu: 50 and 31 |
| The same | `ai5` | Ken with Evil Ryu: 60 and 75. Ken with Cammy, against Zangief: 23 and 95. Ken with Classic Cammy: 63 and 17. Classic Ken with classic Bison, against Zangief: 0 and 143 |
| The same | `ai6` | Ryu with classic Bison, against Rolento: 53 and 57. Ken with classic Zangief: 33 and 81. Ken with the other Chun-Li: 28 and 102 |
| Meter with classic Ken as P1 | `ai4`, `ai5` | Shown with Ryu as the partner, hidden with two classics |
| Ken and M. Bison against M. Bison | `ai5`, `ai6` | The partner is red and the opponent black, in rounds 1 and 2. The partner's shot has Bison's colours |
| Three Kens (P1 classic) | `ai5` | Yellow, red and purple |
| That shot in flight, then the pause menu | `ai5` | Fail: dark in the menu, wrong after it |
| The same | `ai6` | Pass in the menu |
| Both partners fall, P1 first | `ai5` | The game asks sound `63` of P1; the partner's own clip is played |
| Both fall, the partner first | `ai5` | P1's cry |
| Ryu's course with classic Ken, assisted | `ai5` | Pass: all eight fights, 294 to 299 loops in 300 frames, and on to the ending |

Of the partners the AI plays, the other Sakura, Gen's other style and classic Ryu, Dhalsim
and Sagat were not watched. P1 stood still in these fights, so the partner was alone.

Two builds before the last were wrong, and only pictures showed it:

- The table of colours had grown from 64 to 480 bytes a fighter and ran into the partner's
  artwork, which loads after it. It has its own place now (`0x02570000`), and the build
  checks that the code still fits.
- The first row for effects was `7F`, which no saved fight used. The pause menu loads its
  own colours into `67`, `68`, `79` and `7B` to `7F`, so a shot in flight went dark and
  stayed wrong. `7A` is outside that list, and the game draws with it only in the opening
  lines.

## Limits

- The partner's effects have two rows. A third kind of effect in the same frame keeps
  P1's colours. `6A` is also the pause menu's white (EXP-0114).
- The classic versions and Cammy have two colour sets, not six. Three of the same one on
  the screen cannot all differ.
- The AI presses pad 2's default buttons. If pad 2's layout is changed in the options, its
  moves change with it.

## Reproduction

The image is built as in [EXP-0114](../EXP-0114/README.md#reproduction). Then:

```sh
export QA=EXP-0115 GOLD_IMAGE=path/to/build
bash research/experiments/EXP-0093/start.sh watch
./invenv.sh python research/experiments/EXP-0115/watch.py \
    local/evidence/EXP-0115/watch 00 01+1 1800
```

[watch.py](watch.py) counts what the partner does with nobody at the pads.
[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.

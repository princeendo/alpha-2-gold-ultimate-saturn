# EXP-0119 — The faults of the 0.7.4 console run

Task: DRA-014, DRA-020 to DRA-022
Status: Causes found and fixed in Mednafen. Not run on a console.
Confidence: CONFIRMED in Mednafen for the causes and fixes. That the colour copy is what
the video shows is a strong HYPOTHESIS until a console runs the fix.

Colin ran 0.7.4 on a Saturn on 2026-12-26 and sent a video of Ken and M. Bison against
Chun-Li. The faults: strips that blip in and out, classic Ken filling the shared super
meter, a partner who goes silent after P1 loses, and classic Cammy as the partner with a
green beret and the wrong colours on her cloak.

## 1. The strips (DRA-014)

In the video each is one screen line of broken dots, for one frame, across background and
fighters alike (frames 173, 181, 404, 864 and 896 of 1205). That is colour memory written
while the picture is drawn. Mednafen does not show such dots.

The stock queue `0x06010300` copies all 4 KB of colours in the vertical blank. Our code ran
first: it waited for the second CPU and then sent the partner's artwork, so the queue
sometimes began after the blank. The two are now the other way round. The artwork goes to
sprite memory, which has no such fault.

The two timing faults of [EXP-0117](../EXP-0117/README.md) are real, but they are not what
Colin saw.

| Build | Fight | Colour copies | Of them while drawing |
|---|---|---|---|
| 0.7.4 | Ken and Bison, Sakura | 122 | 18, to line 30 |
| 0.7.4 | Zangief | 81 | 9, to line 38 |
| 0.7.4 | Sodom | 116 | 9, to line 64 |
| Fixed | Ken and classic Ryu, Sodom | 186 | 0 |
| Fixed | Classic Ryu and classic Cammy, Rolento | 169 | 0 |
| Fixed | Ken and Bison, Sakura | 243 | 0 |
| Fixed | Ken and Bison, Zangief | 238 | 0 |

## 2. Who fills the meter (DRA-020)

The game gives a hit to a side, so a hit by the partner was counted as P1's. A slot test
alone would have stopped M. Bison's hits from filling the meter as well. Now a byte says that
the partner's hits are being checked, and a fighter without supers adds nothing, whoever
of the two that is. With classic Ken and M. Bison every gain that is left is M. Bison's, from
hitting or being hit.

## 3. The silent partner (DRA-021)

The sounds of a knockout (`2C`, `2D`) play on the driver's channel 2 with priority `08`.
The partner's voice uses that channel with priority `10`, so the driver drops it until they
have rung out. The stock game never needs a voice then, since a knockout ends the round.
Once P1 is out the partner now takes channel 1, P1's own.

Voices matched to recordings with [at.py](../EXP-0107/at.py), best score of the right
fighter's clip (heard: 0.3 to 0.8):

| Shoryuken or Cannon Spike after P1 fell | First | Second | Third |
|---|---|---|---|
| Classic Ryu, before | not heard | not heard | 0.60 |
| Classic Ryu, after | 0.37 | 0.64 | 0.65 |
| Classic Cammy, after | 0.60 | 0.79 | 0.40 |

The request was made and the clip was whole in sound memory each time, before and after.

## 4. Classic Cammy as the partner (DRA-022)

- **Beret.** [EXP-0051](../EXP-0051/README.md)'s routine tells a side by its sprite memory
  and knew only P1's and P2's. The partner's is known now, and the reds are loaded for them.
- **Cloak, worn.** It is drawn in the second colour row after the body's. The partner's body
  has row `1E`, the last but one of its 32, so the count went round to row `00`, the
  stage's. This held for any partner's pose with parts in other rows. The body is now drawn
  as P1's and then given the partner's rows, as their effects already were.
- **Cloak, thrown.** It took the red of Cammy's first colours. With a green suit it is now
  the blue of the second, as it is for P1. Cammy in pink keeps the red.

## The change

All in the partner's code of `DRAMA.Z`, in Dramatic Battle only
([dramatic.py](../EXP-0093/dramatic.py), [contact.py](../EXP-0091/contact.py)).

| Location | Before | New | Purpose |
|---|---|---|---|
| `0x0600E720`, our routine `leave` | our wait, then `0x06010300` | `0x06010300`, then our wait | Colours first |
| `0x060807B4`, a pointer | `0x0600BBA0` | the routine `credit` | Who made the hit |
| `0x060A00DC`, a byte | unused | 1 while the partner's hits are checked | For `credit` |
| `0x06011E98`, a pointer | `0x060498DC` | the routine `beret` | The partner's beret |
| `0x0605463C` and `+0x1000`, 10 bytes | not set for the partner | `801F 801A 8015 8010 800A` | Its reds |
| the third's drawing, two pointers | `0x0600F650`, `0x0600F696` | `body_open`, `body_close` | Their own rows |
| a voice's row, first halfword | 2 | 1 once P1 is out | The free channel |

## Result

Track 1 of the final build (`strips5`) is `7bbbd331…a36dd`, 492,337,104 bytes. 234 tests of
this mode pass, and each fix has one that failed before it. The timing, sound, pictures,
Arcade and the course below are from `strips4` (`36f227f6…3fffa`), which differs only in that
classic Cammy, who has Cammy's number and a mark of her own, still filled the meter.

| Check | Build | Result |
|---|---|---|
| Classic Cammy and M. Bison: who fills the meter | `strips5` | She adds 0, M. Bison 0 to 31 |
| Classic Ryu and classic Cammy: red beret standing, crouching and jumping | `strips4` | Pass |
| Both Cammys as the partner: the cloak worn and thrown | `strips3` | One colour each |
| Arcade, Ken against Sakura, 600 frames | `strips4` | 600 game loops |
| Ken's course with M. Bison, assisted (the debugger set lives) | `strips4` | Eight fights and on to the ending, 288 to 300 loops in 300 frames |

Colin also confirmed on the console: M. Bison's projectile, the partner's colours after a
pause, the speed of throws, "You win", the meter shown and hidden as asked, and Evil Ryu's AI.

## What is not known

- Whether the strips are gone on a console. Mednafen can only show when the copy happens.
- The cry of a partner who falls first may be cut short by the knockout's sound, on the
  same channel. It was not measured.
- A pose with parts in three or more other rows has only two free rows. None was seen.

## A mistake to avoid

On the default pad A, B and C are kicks. The first runs pressed them for Shoryukens and took
the cries of fighters being hit for their voices.

## Reproduction

The build is as in [EXP-0114](../EXP-0114/README.md#reproduction). The scripts are in the
evidence folder: `cl2.py` for the copies, `mt2.py` and `me2.py` for the meter, `rec.py` with
`GOLD_SOUNDRECORD` for the voices, `cc.py` and `be.py` for Cammy.

[evidence.tsv](evidence.tsv) lists the logs, pictures and recordings. They stay local, as
does the video.

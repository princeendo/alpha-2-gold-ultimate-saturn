# EXP-0125 — "Ultimate" on the loading screen

Task: ULT-002
Status: mock-up made on 2026-12-27; it waits for Colin's approval. No disc byte is changed.

[relief.py](relief.py) reads the stock `NOWLOAD` files and makes a picture. What "GOLD"
covers comes from the same stone: the bars of the "2" from further left on the same line, and
the rest mirrored from the left side. The word has the letters and the slope of the title's
option C, a little further apart, because at this size they ran together. It is carved in the
stock colours: a light edge at the top left, a dark one at the bottom right.

## Not known yet

- How many new tiles it needs. The stock screen has 387.

## Reproduction

```sh
uv run --no-project --with pillow python research/experiments/EXP-0125/relief.py \
    build/EXP-0073/files build/EXP-0125/relief.png
```

[evidence.tsv](evidence.tsv) lists the pictures. They stay local.

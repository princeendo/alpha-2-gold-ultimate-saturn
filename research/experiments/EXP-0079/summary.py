"""Join both regions with the layer tests documented in README.md."""

import csv
from collections import Counter

import numpy as np
from dense import out

groups = {
    "animation": "00.03 05.02 05.03 06.03 08.02 08.03 09.02 0D.04 0D.05 10.04",
    "palette": "09.01 0A.03 0A.04 0B.02",
    "placement": "05.01 07.04 09.04 0D.06",
    "framing": "00.05 00.06",
    "edge": "01.02 06.01",
    "art": "0E.06",
}
labels = {key: g for g, keys in groups.items() for key in keys.split()}


def read(game):
    rows = {}
    for p in out.glob(game + "-*/stats"):
        for _, name, t, x, y, size, n, _ in csv.reader(p.read_text().splitlines()):
            rows[name] = (t, x, y, size, n, p.parent / (name + ".npy"))
    return rows


asia, japan = read("sfz2al"), read("sfz2alj")
assert asia.keys() == japan.keys() and len(asia) == 39
totals = Counter()
with (out / "results.csv").open("w") as f:
    print("file,asia,japan,x,y,pixels,unequal,primary", file=f)
    for name, (t, x, y, size, n, path) in sorted(asia.items()):
        jt, *args, jpath = japan[name]
        assert args == [x, y, size, n]
        assert np.array_equal(np.load(path), np.load(jpath)), name
        key = name[:2] + "." + name[-6:-4]
        label = "exact timing" if n == "0" else labels[key]
        totals[label] += 1
        print(name, t, jt, x, y, size, n, label, sep=",", file=f)
print(totals)

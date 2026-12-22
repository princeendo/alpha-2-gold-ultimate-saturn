set -eu
e=research/experiments/EXP-0079
for g in sfz2al sfz2alj; do
  for i in $(seq 0 14) 16; do echo "$g $i"; done
done | xargs -n2 -P6 ./invenv.sh --with pillow python "$e/dense.py"
for i in $(seq 0 14) 16; do echo sfz2al "$i"; done |
  xargs -n2 -P6 ./invenv.sh --with pillow python "$e/phase.py"
for script in layers tiles show summary; do
  ./invenv.sh --with pillow python "$e/$script.py"
done

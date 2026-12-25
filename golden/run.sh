#!/bin/sh
# Every number in golden-geometry-paper.md, in about five minutes on two cores.
# pip install numpy scipy networkx torch scikit-learn
set -e
cd "$(dirname "$0")"
python3 facts.py
gcc -O3 -march=native -o rot rot.c -lm
for bits in 16 24 32; do ./rot $bits 3000000; done
python3 exact.py
python3 splines.py
python3 loose.py
python3 e8.py

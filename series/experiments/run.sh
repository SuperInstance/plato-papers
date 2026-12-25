#!/bin/sh
# Every figure and every number of the six papers, in about two and a half minutes on two cores.
# pip install numpy scipy matplotlib torch scikit-learn
set -e
cd "$(dirname "$0")"
for p in p1_rooms p2_cells p3_networks p4_zoom p5_clock p6_log; do
    echo "== $p"
    "${PYTHON:-python3}" $p.py
done

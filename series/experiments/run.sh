#!/bin/sh
# Every figure and every number of the eight papers, in about seven minutes on two cores.
# pip install numpy scipy matplotlib torch scikit-learn mpmath sympy
set -e
cd "$(dirname "$0")"
for p in p1_rooms p2_cells p2_bits p3_networks p4_zoom p5_clock p6_log p7_show p8_best_push p8_proof p8_both rooms_count tables; do
    echo "== $p"
    "${PYTHON:-python3}" $p.py
done

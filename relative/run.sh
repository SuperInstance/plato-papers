#!/bin/sh
# Every number in relationships-first-paper.md, in about a minute.
# Needs golden/mlp.pt: run golden/run.sh, or python3 golden/splines.py there, first.
set -e
cd "$(dirname "$0")"
python3 weights.py
python3 zoom.py
python3 pilot.py

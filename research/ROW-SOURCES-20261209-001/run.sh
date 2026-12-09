#!/bin/sh
# Part 1 (rowmark.py) and Part 2 (depth.py) on the 32 stages of the 16-to-12 census, eight at a time.
# Run from the repository root: sh research/ROW-SOURCES-20261209-001/run.sh
D=research/ROW-SOURCES-20261209-001
mkdir -p $D/out/mark $D/out/depth
cat $D/jobs.txt | xargs -P 8 -L 1 sh -c 'prlimit --as=4294967296 .venv/bin/python -B research/ROW-SOURCES-20261209-001/rowmark.py "$0" research/ROW-SOURCES-20261209-001/out/mark/$1 > research/ROW-SOURCES-20261209-001/out/mark/${1%.json}.log 2>&1'
cat $D/jobs.txt | xargs -P 8 -L 1 sh -c 'prlimit --as=4294967296 .venv/bin/python -B research/ROW-SOURCES-20261209-001/depth.py "$0" research/ROW-SOURCES-20261209-001/out/depth/$1 > research/ROW-SOURCES-20261209-001/out/depth/${1%.json}.log 2>&1'
echo all done

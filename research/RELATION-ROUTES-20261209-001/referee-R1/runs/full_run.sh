#!/bin/sh
# Referee R1: my reader on every history, two processes at a time, each under 8 GB and 20 minutes.
R=research/RELATION-ROUTES-20261209-001/referee-R1
xargs -P 2 -L 1 sh -c 'timeout 1200 prlimit --as=8589934592 .venv/bin/python -B '$R'/refcmp.py "$0" "$1" "$2" > "${2%.json}.log" 2>&1' < $R/runs/full_jobs.txt
echo done

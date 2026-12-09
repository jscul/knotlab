#!/bin/sh
# Part 2b (after the run, on the advisor's close check): the mended census on all 16 histories, 12 at a time.
D=research/TWO-PINS-20261209-001
( for h in A_s0 A_s2 A_s6 A_s8 A_s9 A_s10 A_s15 A_s16 W_s1 W_s3 W_s4 W_s6 W_s7 W_s8 W_s9 W_s10; do echo $h; done ) | \
  xargs -P 12 -I{} sh -c "prlimit --as=8589934592 .venv/bin/python -B $D/two_native2.py {} $D/out/native2_{}.json > $D/out/native2_{}.log 2>&1"
echo "done $(date -u)"

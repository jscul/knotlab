#!/bin/bash
# Referee R1: run the brute-force jobs two at a time, each capped at 8 GB, from the repository root.
cd /home/jscul/p-vs-np-contact-first
D=research/FOLLOW-FOUR-20261208-001/referee-R1
cat $D/brute_jobs.txt | xargs -P 2 -L 1 bash -c 'timeout 1200 prlimit --as=8589934592 .venv/bin/python -B '$D'/brute4.py $0 $1 $2 '$D'/brute/$3.json > '$D'/brute/$3.log 2>&1'
echo all done > $D/brute/run.log

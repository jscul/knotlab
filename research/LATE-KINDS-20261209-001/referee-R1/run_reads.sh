#!/bin/sh
# Referee R1 reads: two processes at a time, one BLAS thread each, 8 GB address cap, 25-minute timeout per run.
# Usage (repo root): sh research/LATE-KINDS-20261209-001/referee-R1/run_reads.sh SEED SIZES [SAMPLE SEED]
R=research/LATE-KINDS-20261209-001/referee-R1
H=research/LATE-KINDS-20261209-001/histories
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
tag=$(echo "$2" | tr ',' '_')
timeout 1500 prlimit --as=8589934592 .venv/bin/python -B $R/ref_reader.py $H/A_$1.json.gz $R/ref_A$1_$tag${3:+_s$3}.json $2 $3 $4 > $R/ref_A$1_$tag${3:+_s$3}.log 2>&1

#!/bin/bash
cd "$(dirname "$0")"
for s in $(seq 0 5); do
  timeout 1800 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B census.py 6 $s 6 > ../out/census6_$s.json 2> ../out/census6_$s.err &
done
wait

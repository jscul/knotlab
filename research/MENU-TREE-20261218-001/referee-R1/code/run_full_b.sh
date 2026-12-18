#!/bin/bash
cd "$(dirname "$0")"
printf "201 knotpair\n202 knotpair\n203 small\n204 small\n205 block\n206 block\n" | xargs -P 3 -L 1 sh -c 'timeout 1300 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B runs.py full $0 $1 > ../out/full_$0_$1.json 2> ../out/full_$0_$1.err'

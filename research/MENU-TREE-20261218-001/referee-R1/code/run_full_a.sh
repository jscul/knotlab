#!/bin/bash
cd "$(dirname "$0")"
printf "101 keep\n102 keep\n103 keep\n104 keep\n105 keep\n106 keep\n" | xargs -P 3 -L 1 sh -c 'timeout 1300 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B runs.py full $0 $1 > ../out/full_$0_$1.json 2> ../out/full_$0_$1.err'

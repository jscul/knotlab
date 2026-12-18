#!/bin/bash
cd "$(dirname "$0")"
printf "1\n3\n4\n6\n9\n11\n12\n13\n14\n15\n" | xargs -P 3 -I{} sh -c 'timeout 1200 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B cases.py {} > ../out/cases_{}.json 2> ../out/cases_{}.err'

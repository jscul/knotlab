#!/bin/bash
cd "$(dirname "$0")"
seq 11 18 | xargs -P 8 -I{} sh -c 'timeout 1300 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B deep_search.py {} 25 45 > ../out/deep_{}.json 2> ../out/deep_{}.err'
seq 21 28 | xargs -P 8 -I{} sh -c 'timeout 1300 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B relay_search.py {} 4000 > ../out/relay_{}.json 2> ../out/relay_{}.err'

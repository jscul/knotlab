#!/bin/bash
cd "$(dirname "$0")"
seq 2 16 | xargs -P 3 -I{} sh -c 'timeout 1200 /home/jscul/p-vs-np-contact-first/.venv/bin/python -B runs.py rep {} > ../out/rep_{}.json 2> ../out/rep_{}.err'

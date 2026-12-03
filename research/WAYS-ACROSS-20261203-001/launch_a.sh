#!/bin/bash
cd /home/jscul/p-vs-np-contact-first/research/WAYS-ACROSS-20261203-001
exec /usr/bin/time -f "%es %MKB" ../../.venv/bin/python -B run_a.py > a.log 2>&1

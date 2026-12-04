"""prefix27.py: the gate on the prefixes of the 27-tower stage that the nine-tower check does not cover.
TOWERS-JOINED-20261203-001.  The towers with their holdings (as a whole; each tower's 19 prefixes are those read at nine
towers), then every prefix through the 36 upper laws and the 19 births of the upper holding.
Usage: prefix27.py OUT.json"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joined as jn
import among as am
t0 = time.time()
laws, births, upper, uhold, outs, groups, O, k = jn.build(27, 'P6', 'P6')
base = [x for L in laws for x in L] + [x for B in births for x in B]
out = {'towers with their holdings through the gate': am.faithful(base)}
rest = upper + uhold
first = None
for i in range(1, len(rest) + 1):
    if not am.faithful(base + rest[:i]):
        first = i; break
out['upper prefixes read'] = len(rest)
out['first refused upper birth'] = first
out['seconds'] = round(time.time() - t0, 1)
json.dump(out, open(HERE / sys.argv[1], 'w'), indent=1); print(out)

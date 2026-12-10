import json, time, sys
import numpy as np
from g3lib import enumerate_states
base = '/home/jscul/p-vs-np-contact-first/research/FAMILY-SHAPE-20261210-001/runs/files/'
for tag in ['21_4', '27_4', '27_5', '27_7']:
    d = json.load(open(base + f'draw_{tag}.json'))
    t0 = time.time(); ns = []
    for j in range(3):
        S = enumerate_states(d['stages'][j], d['n']); ns.append(len(S))
    print(tag, ns, round(time.time() - t0, 2))

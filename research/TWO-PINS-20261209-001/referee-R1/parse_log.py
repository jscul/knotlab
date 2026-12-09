"""Referee R1: summarise a ref_native log (for runs cut by the 20-minute limit before writing their JSON).
Run from the repository root: .venv/bin/python research/TWO-PINS-20261209-001/referee-R1/parse_log.py LOG...
"""
import ast
import re
import sys
from collections import Counter

for path in sys.argv[1:]:
    L = open(path).read().splitlines()
    print('==', path, '|', L[0][:160])
    for part in ('seeded', 'control', 'overlap'):
        n = nr = lab = unl = b = mb = sb = 0
        forms = Counter()
        for l in L:
            if not l.startswith(part + ' '):
                continue
            m = re.match(r"\w+ (\([^)]*\)) (\([^)]*\)) (\{.*\}) ([0-9.]+)$", l)
            d = ast.literal_eval(m.group(3)); n += 1
            forms.update(d['implied_by_form'])
            if part == 'overlap':
                continue
            nr += d['new_rank'] == d['labels']['new_rank_study']
            x = d['labels']
            lab += x['n'] == x['forced'] == x['value_ok'] == x['independent'] and x['n'] + x['unlabelled_study'] == d['new_rank']
            unl += d['labelable_rank'] == x['n']
            b += d['b394_pair'] == bool(d['study_b394']); mb += d['b394_pair']; sb += bool(d['study_b394'])
        if n:
            print(f'  {part}: {n} pin pairs | new rank equal {nr} | labels right {lab} | no labelable dimension left {unl} | '
                  f'B394 equal {b} (referee {mb}, study {sb}) | three-condition implied knots by form {dict(forms)}')
    print('  last line:', L[-1][:60])

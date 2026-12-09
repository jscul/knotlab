"""Referee R1, check 6: the 219 five-name sets with every part free found by the referee's census, grouped into distinct
facts. A fact is a pin with one width-3 parity modulo W (single forced names and tied pairs); its five-name sets are its
choices of one name per tied class. Reports how many facts there are, how many of each fact's choices have every part
free, and which facts the authors' grading (first name of each class, at most four parities per pin) reached.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/PINNED-PARITY-20261209-001/referee-R1/check6_facts.py
"""
from collections import Counter
from itertools import product
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcore as R  # noqa: E402

OUTDIR = HERE.parent / 'out'


def main():
    free = {}
    for law in ('A', 'W'):
        for h, v in json.loads((HERE / f'census/census_{law}.json').read_text()).items():
            for g in v['free_sets_mine']:
                free.setdefault((h, tuple(g['pin'])), set()).add(tuple(g['set']))
    recorded = set()
    for f in OUTDIR.glob('*_r200.json'):
        h = f.name.split('_r')[0]
        for r in json.loads(f.read_text())['rows']:
            for g in r['graded']:
                if g['parts_free']:
                    recorded.add((h, tuple(g['set'])))
    facts = []
    for (h, pin), sets in sorted(free.items()):
        st = R.Stage(R.prefix_at(R.knot_list(h), 200))
        a, b, kind = pin
        V, _ = R.forced_space(st, [(a, 0), (b, 0 if kind == 'eq' else 1)], random.Random(1))
        an = R.analyse(V, st.n)
        cl = an['classes']
        for q in an['least_vectors']:
            groups = [[st.names[i] for i in cl[g]] for g in range(len(cl)) if q >> g & 1]
            choices = [tuple(sorted({a, b} | set(c))) for c in product(*groups)]
            nfree = sum(c in sets for c in choices)
            if nfree:
                first = tuple(sorted({a, b} | {gr[0] for gr in groups}))
                facts.append({'history': h, 'pin': list(pin), 'classes': groups, 'choices': len(choices), 'free_choices': nfree,
                              'first_choice_free': first in sets, 'recorded_sets': sum((h, c) in recorded for c in choices)})
        st.close()
    out = {'facts': len(facts), 'pins': len(free), 'sets': sum(f['free_choices'] for f in facts),
           'facts by law': dict(Counter(f['history'][0] for f in facts)),
           'facts with every choice free': sum(f['free_choices'] == f['choices'] for f in facts),
           'facts whose first choice is free': sum(f['first_choice_free'] for f in facts),
           'facts with a recorded set': sum(f['recorded_sets'] > 0 for f in facts),
           'choices per fact': dict(sorted(Counter(f['choices'] for f in facts).items())),
           'facts per history': dict(sorted(Counter(f['history'] for f in facts).items())),
           'list': facts}
    (HERE / 'check6_facts.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'list'}, indent=1))
    for f in facts:
        if not f['recorded_sets']:
            print('not reached by the grading:', f['history'], f['pin'], f['classes'], f['free_choices'], '/', f['choices'])


if __name__ == '__main__':
    main()

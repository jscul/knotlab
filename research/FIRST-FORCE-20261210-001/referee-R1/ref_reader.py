"""Referee R1's own reader for FIRST-FORCE-20261210-001 (does not import firstforce.py, analyze_ff.py or trajectory.py).

For one history: regrow it with the frozen grower, take every founding member of every new relation from the relation
study's output (uncapped), and find each member's removers by a forward scan over births with one incremental solver
(minisat22, not the authors' cadical153 bisection). Each allowed word keeps a witness assignment; a word is re-solved only
when the newly written knot has its three names equal under that witness. The scan runs to the making birth; the words at
650 births are then read directly.

Run from the repository root (one law per process):
  prlimit --as=8589934592 .venv/bin/python -B research/FIRST-FORCE-20261210-001/referee-R1/ref_reader.py LAW SEEDS OUT.json
"""
from itertools import product
from pathlib import Path
import json
import sys
import time

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
RR = ROOT / 'research/RELATION-ROUTES-20261209-001/out'


def regrow(law, seed):
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        h = grow_walk.grow(seed, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        h = grow_chance.grow(seed, 650, 0.9)
    return [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]


class Stage:
    def __init__(self, nvars, name='minisat22'):
        self.s = Solver(name=name)
        for v in range(1, nvars + 1):
            self.s.add_clause([v, -v])            # declare every variable

    def add(self, k):
        self.s.add_clause([v + 1 for v in k])
        self.s.add_clause([-(v + 1) for v in k])

    def model(self, S, w):
        a = [(v + 1) if b else -(v + 1) for v, b in zip(S, w)]
        if not self.s.solve(assumptions=a):
            return None
        return [x > 0 for x in [0] + self.s.get_model()]   # index by variable number

    def delete(self):
        self.s.delete()


def scan(start, acc, sets):
    """sets: {key: (S, hi)}. Returns {key: {'w0': words at 0, 'events': [(birth, [removed words])], 'final': words at hi}}."""
    nv = max(max(k) for k in start + acc) + 1
    st = Stage(nv)
    for k in start:
        st.add(k)
    state = {}
    for key, (S, hi) in sets.items():
        W = {}
        for w in product((0, 1), repeat=len(S)):
            m = st.model(S, w)
            if m is not None:
                W[w] = m
        state[key] = {'S': S, 'hi': hi, 'W': W, 'w0': len(W), 'events': []}
    H = max(hi for _, hi in sets.values()) if sets else 0
    for i in range(1, H + 1):
        k = acc[i - 1]
        st.add(k)
        x1, x2, x3 = k[0] + 1, k[1] + 1, k[2] + 1
        for key, d in state.items():
            if i > d['hi']:
                continue
            gone = []
            for w, m in list(d['W'].items()):
                if not (m[x1] == m[x2] == m[x3]):
                    continue                          # the witness still holds: the word stays
                m2 = st.model(d['S'], w)
                if m2 is None:
                    gone.append(w)
                    del d['W'][w]
                else:
                    d['W'][w] = m2
            if gone:
                d['events'].append((i, sorted(gone)))
    st.delete()
    return {key: {'S': d['S'], 'w0': d['w0'], 'events': d['events'], 'final': sorted(d['W'])} for key, d in state.items()}


def words_at(knots, S, nv):
    st = Stage(nv)
    for k in knots:
        st.add(k)
    out = sorted(w for w in product((0, 1), repeat=len(S)) if st.model(S, w) is not None)
    st.delete()
    return out


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    res = []
    for sd in seeds:
        t0 = time.time()
        rr = json.loads((RR / f'rr_{law}_{sd}.json').read_text())[0]
        start, acc = regrow(law, sd)
        assert len(acc) == 650
        sets, meta = {}, {}
        for x in rr['relations_end']:
            if x['old'] or 'made_at' not in x:
                continue
            pin = x['relation'][:3]
            for e in rr['new_kinds']:
                if e['relation'] == x['relation'] and e['made_at'] == x['made_at']:
                    S = e['set']
                    order = list(pin[:2]) + [v for v in S if v not in pin[:2]]
                    key = (tuple(x['relation']), tuple(S))
                    sets[key] = (order, x['made_at'])
                    meta[key] = {'relation': x['relation'], 'set': S, 'order': order, 'made_at': x['made_at'],
                                 'first_forced': x['first_forced'], 'first_change_rr': e.get('first_change'),
                                 'role': e.get('role')}
        t1 = time.time()
        sc = scan(start, acc, sets)
        t2 = time.time()
        nv = max(max(k) for k in start + acc) + 1
        recs = []
        for key, r in sc.items():
            m = meta[key]
            end = words_at(start + acc, m['order'], nv)
            recs.append(dict(m, w0=r['w0'], events=[[b, [''.join(map(str, w)) for w in ws]] for b, ws in r['events']],
                             final=[''.join(map(str, w)) for w in r['final']], end650=[''.join(map(str, w)) for w in end]))
        res.append({'law': law, 'seed': sd, 'sets': recs, 'scan_seconds': round(t2 - t1, 1),
                    'seconds': round(time.time() - t0, 1)})
        print(sd, len(recs), res[-1]['scan_seconds'], res[-1]['seconds'], flush=True)
        Path(outp).write_text(json.dumps(res) + '\n')


if __name__ == '__main__':
    main()

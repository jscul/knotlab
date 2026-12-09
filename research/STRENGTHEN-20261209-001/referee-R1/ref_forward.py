"""Referee R1: Part 2 checks with my own reader (no import of trajectory.py).

For each three-condition set of the layer census on the given histories:
  - the set's words at 150 names (must be the form: 56 words, the eight missed where both pins hold and the parity
    takes the other value) and its five-name parts at the end of the history;
  - the pin triple K (when the pins share a name): the archived gate growth.faithful on the 150-name stage plus K, and my
    own whole-stage triple scan of the same stage (sampled models, then SAT on every pattern not seen), listing each
    unwritten three-name set that loses a pattern; the same scan on the stage without K (must find nothing);
  - the set's words after K is written (on the 150-name stage), and its five-name parts then: which part is a kind;
  - under each single pin and under both pins, the names whose relation to the pinned name is forced (tie classes),
    to test the derivation of the refusal;
  - the study's control set (as stored) read again at 150 names and at the end, with its five-name parts.

  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/ref_forward.py LAW SEEDS OUT.json
"""
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_traj import regrow, add_knot, describe, assume  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'
LAYER = ROOT / 'research/LAYER-SCALE-20261209-001/out'
STUDY = ROOT / 'research/STRENGTHEN-20261209-001/out'
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402  (the archived gate, allowed by the brief)


def solver_of(knots):
    s = Solver(name='m22')
    for k in knots:
        add_knot(s, k)
    return s


def words(s, S):
    return {w for w in product((0, 1), repeat=len(S)) if s.solve(assumptions=assume(S, w))}


def triple_scan(knots, seed=1):
    """Every unwritten three-name set (and every written one beyond its own pattern) that loses a pattern."""
    names = sorted({v for k in knots for v in k})
    n = len(names)
    idx = {v: i for i, v in enumerate(names)}
    s = solver_of(knots)
    if not s.solve():
        return None
    rng = random.Random(seed)
    models = []
    for _ in range(256):
        sub = rng.sample(names, min(len(names), 12))
        ass = [(v + 1) if rng.random() < 0.5 else -(v + 1) for v in sub]
        while not s.solve(assumptions=ass):
            ass = ass[:-1]
        m = s.get_model()
        models.append([m[v] > 0 if v < len(m) else False for v in names])
    held = {tuple(sorted(k)) for k in knots}
    X = np.array(models, dtype=bool)                  # M x n
    lost = set()
    while True:
        cand = []
        for a in range(n - 2):
            A = X[:, a]
            for b in range(a + 1, n - 1):
                ab = A ^ X[:, b]
                C = X[:, b + 1:] ^ A[:, None]          # M x (n-b-1): a xor c
                pats = [(~ab)[:, None] & ~C, (~ab)[:, None] & C, ab[:, None] & ~C, ab[:, None] & C]
                for p, P in enumerate(pats):
                    for j in np.flatnonzero(~P.any(axis=0)):
                        t = (names[a], names[b], names[b + 1 + j])
                        if (p == 0 and t in held) or (t, p) in lost:
                            continue
                        cand.append((t, p))
        if not cand:
            break
        new_models = []
        for t, p in cand[:3000]:                       # check a batch by SAT, then rescan with the new models
            ass = [-(t[0] + 1), (t[1] + 1) if p & 2 else -(t[1] + 1), (t[2] + 1) if p & 1 else -(t[2] + 1)]
            if s.solve(assumptions=ass):
                m = s.get_model()
                new_models.append([m[v] > 0 if v < len(m) else False for v in names])
            else:
                lost.add((t, p))
        if new_models:
            X = np.vstack([X, np.array(new_models, dtype=bool)])
    s.delete()
    return sorted(lost)


def forced_ties(s, pins, names):
    """Names x whose relation to the first pinned name is forced under the given pins (list of (u, v, sign))."""
    base = []
    # pins as assumptions need a reference value: fix u = 0 (the global flip makes this no loss)
    ref = pins[0][0]
    vals = {ref: 0}
    for u, v, sg in pins:
        if u in vals and v not in vals:
            vals[v] = vals[u] ^ sg
        elif v in vals and u not in vals:
            vals[u] = vals[v] ^ sg
    ass = [(x + 1) if b else -(x + 1) for x, b in vals.items()]
    out = {}
    for x in names:
        if x in vals:
            continue
        can0 = s.solve(assumptions=ass + [-(x + 1)])
        can1 = s.solve(assumptions=ass + [x + 1])
        if can0 != can1:
            out[x] = 0 if can0 else 1          # forced value of x when ref = 0, i.e. x xor ref
    return out


def main():
    law, seeds, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
    rows = {}
    for f in RATE.glob(f'rate_{law}_*.json'):
        for r in json.loads(f.read_text())['rows']:
            rows[r['seed']] = r
    layer = {}
    for f in LAYER.glob(f'census_{law}_*.json'):
        for r in json.loads(f.read_text()):
            layer[r['seed']] = r
    study = {}
    for f in STUDY.glob(f'forward_{law}_*.json'):
        for r in json.loads(f.read_text()):
            study[r['seed']] = {tuple(x['set']): x for x in r['sets']}
    out = []
    for sd in seeds:
        t0 = time.time()
        start, acc = regrow(law, sd)
        b150 = rows[sd]['reads']['150']['births']
        kn150 = start + acc[:b150]
        names150 = sorted({v for k in kn150 for v in k})
        s150 = solver_of(kn150)
        send = solver_of(start + acc)
        base_scan = None
        triples_done = {}
        rec = {'law': law, 'seed': sd, 'sets': []}
        for x in layer[sd]['sets']:
            S = x['set']
            P1, P2 = x['P1'], x['P2']
            w = words(s150, S)
            # the form: missed exactly where both pins hold and the parity takes the other value
            pos = {v: i for i, v in enumerate(S)}
            def in_form_miss(word):
                return ((word[pos[P1[0]]] ^ word[pos[P1[1]]]) == P1[2] and (word[pos[P2[0]]] ^ word[pos[P2[1]]]) == P2[2]
                        and (sum(word[pos[v]] for v in x['parity']) % 2) != x['value'])
            form_ok = all((wd not in w) == in_form_miss(wd) for wd in product((0, 1), repeat=6))
            st = describe(w, 6)
            ends = {' '.join(map(str, sub)): len(words(send, list(sub))) for sub in combinations(S, 5)}
            pinned = sorted(set(P1[:2]) | set(P2[:2]))
            entry = {'set': S, 'P1': P1, 'P2': P2, 'form_at_150': form_ok, 'state_150': st, 'five_parts_at_end': ends}
            if len(pinned) == 3:
                K = tuple(pinned)
                entry['K'] = list(K)
                entry['K_written_by_650'] = K in [tuple(k) for k in start + acc]
                if K not in triples_done:
                    gate = bool(growth.faithful(sorted(kn150 + [K])))
                    if base_scan is None:
                        base_scan = triple_scan(kn150)
                    lost = triple_scan(kn150 + [K])
                    triples_done[K] = {'gate_admits': gate, 'scan_lost_patterns': [[list(t), p] for t, p in lost] if lost is not None else 'UNSAT'}
                entry['K_check'] = triples_done[K]
                sK = solver_of(kn150 + [K])
                wK = words(sK, S)
                entry['after_K_state'] = describe(wK, 6)
                entry['after_K_five_parts'] = {' '.join(map(str, sub)): describe(words(sK, list(sub)), 5) for sub in combinations(S, 5)}
                sK.delete()
                # tie structure: under each single pin and under both pins (relation of every name to the shared name)
                shared = [v for v in P1[:2] if v in P2[:2]][0]
                def norm(P):
                    u, v, sg = P
                    return (shared, v if u == shared else u, sg)
                p1, p2 = norm(P1), norm(P2)
                entry['ties_P1'] = forced_ties(s150, [p1], names150)
                entry['ties_P2'] = forced_ties(s150, [p2], names150)
                entry['ties_both'] = forced_ties(s150, [p1, p2], names150)
            ctl = study.get(sd, {}).get(tuple(S), {}).get('control')
            if ctl:
                C = ctl['set']
                entry['control'] = {'set': C, 'state_150': describe(words(s150, C), 6),
                                    'state_end': describe(words(send, C), 6),
                                    'five_parts_at_end': {' '.join(map(str, sub)): len(words(send, list(sub))) for sub in combinations(C, 5)}}
            rec['sets'].append(entry)
        rec['base_scan_lost'] = base_scan if base_scan is None else [[list(t), p] for t, p in base_scan]
        s150.delete(); send.delete()
        rec['seconds'] = round(time.time() - t0, 1)
        out.append(rec)
        print(sd, len(rec['sets']), rec['seconds'], flush=True)
        Path(outp).write_text(json.dumps(out, default=str) + '\n')


if __name__ == '__main__':
    main()

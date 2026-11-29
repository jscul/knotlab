"""Replay the seeded comparison and look up its first five-member bonds independently."""
import argparse
import gzip
import itertools
import json
import random
from collections import Counter, defaultdict, deque
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
CENSUS = next((ROOT / 'artifacts/GROW-COUNT-20261111-001A').glob('*/census.json'))
LABELS = ('uses a cycle under six', 'uses a split distinction', 'uses a pair in three knots',
          'uses a triple with no knot','goes around an unfilled cycle','any')


def load_grouped(name):
    result = defaultdict(list)
    with gzip.open(STUDY/name, 'rt') as f:
        for line in f:
            r = json.loads(line)
            result[r['rule'], r['bias'], r['seed']].append(r)
    return result


def distances(knots):
    adj = defaultdict(set)
    for t in knots:
        for v in t:
            adj[v].update(set(t)-{v})
    table = {}
    for v in adj:
        d = {v:0}
        queue = deque([v])
        while queue:
            u = queue.popleft()
            for w in adj[u]-d.keys():
                queue.append(w)
                d[w] = d[u]+1
        table[v] = d
    return table


class Projections:
    def __init__(self, knots):
        self.solver = Solver()
        self.knots = set(tuple(sorted(t)) for t in knots)
        self.vertices = sorted({v for t in knots for v in t})
        self.masks = defaultdict(int)
        self.bit = 1
        for t in knots:
            self.solver.add_clause([v+1 for v in t])
            self.solver.add_clause([-v-1 for v in t])

    def add_witness(self):
        model = self.solver.get_model()
        for v in self.vertices:
            lit = model[v]
            self.masks[lit] |= self.bit
            self.masks[-lit] |= self.bit << 1
        self.bit <<= 2

    def allowed(self, literals):
        covered = self.masks[literals[0]]
        for lit in literals[1:]:
            covered &= self.masks[lit]
            if not covered:
                break
        if covered:
            return True
        if not self.solver.solve(assumptions=literals):
            return False
        self.add_witness()
        return True

    def full(self, variables):
        # Global complementation lets the first bit be fixed to one.
        lits = [v+1 for v in variables]
        return all(self.allowed((lits[0], *tail)) for tail in itertools.product(
            *((v,-v) for v in lits[1:])))

    def first_bond(self, pair, candidates):
        checked = 0
        proper = {}
        for tail in itertools.combinations(candidates,3):
            f = pair + tail
            checked += 1
            if any(tuple(sorted(t)) in self.knots for t in itertools.combinations(f,3)):
                continue
            if self.full(f):
                continue
            for i in range(len(f)):
                t = tuple(sorted(f[:i]+f[i+1:]))
                if t not in proper:
                    proper[t] = self.full(t)
                if not proper[t]:
                    break
            else:
                return f,checked
        return None,checked


def feature_counts(features):
    return {label:sum(bool(s) if label=='any' else label in s for s in features)
            for label in LABELS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    rows, nulls = load_grouped('rows.jsonl.gz'), load_grouped('null.jsonl.gz')
    data = json.loads(CENSUS.read_text())['runs']
    runs = [r for r in data if r['law'].upper()=='NAE' and len(r['T'])>4]
    if args.pilot:
        runs = [runs[0], next(r for r in runs if r['rule']=='disc')]
    details = []
    out = {'mismatches':[], 'unretained':[], 'bases':details}
    for run in runs:
        key = (run['rule'],run['bias'],run['seed'])
        rlist, nlist = rows[key], nulls[key]
        shortcuts = {(r['x'],r['y']) for r in rlist}
        archived = {(r['x'],r['y']):tuple(r['bond']) for r in nlist}
        dist = distances(run['T'])
        eligible = [(x,y) for x,y in itertools.combinations(sorted(dist),2)
                    if dist[x][y]==3 and (x,y) not in shortcuts]
        sample = random.Random(1000+run['seed']).sample(eligible,min(len(eligible),30))
        reader = Projections(run['T'])
        nchecked = 0
        kept = []
        for x,y in sample:
            near = [v for v in sorted(dist) if v not in (x,y) and min(dist[x][v],dist[y][v])<=2]
            bond,tried = reader.first_bond((x,y),near)
            nchecked += tried
            if bond:
                kept.append((x,y))
            else:
                other,tried_all = reader.first_bond((x,y),[v for v in sorted(dist) if v not in (x,y)])
                out['unretained'].append({'base':key,'pair':[x,y],'global_five':other,'global_candidates':tried_all})
            if bond!=archived.get((x,y)):
                out['mismatches'].append({'base':key,'pair':[x,y],'found':bond,'stored':archived.get((x,y))})
        reader.solver.delete()
        if kept != [(n['x'],n['y']) for n in nlist]:
            out['mismatches'].append({'base':key,'sampling_order':False})
        details.append({'rule':key[0], 'bias':key[1], 'seed':key[2], 'eligible':len(eligible),
                        'sample':len(sample),'retained':len(kept), 'candidates':nchecked,
                        'shortcut_pairs':len(shortcuts),
                        'stored_shortcut_counts':feature_counts([r['bonds'][0]['cores'][0]['used'] for r in rlist]),
                        'stored_null_counts':feature_counts([r['used'] for r in nlist])})
    out['by_rule'] = {}
    for rule in ('free','open','disc'):
        rs = [r for r in details if r['rule']==rule]
        if not rs:
            continue
        nshort = sum(r['shortcut_pairs'] for r in rs)
        nnull = sum(r['retained'] for r in rs)
        out['by_rule'][rule] = {
            'shortcuts':nshort,'drawn':sum(r['sample'] for r in rs),'retained':nnull,
            'eligible':sum(r['eligible'] for r in rs),
            'candidate_tests':sum(r['candidates'] for r in rs),
            'bases_with_shortcuts':sum(r['shortcut_pairs']>0 for r in rs),
            'stored_feature_rates':{k:{
                'shortcut':sum(r['stored_shortcut_counts'][k] for r in rs)/nshort,
                'null_as_published':sum(r['stored_null_counts'][k] for r in rs)/nnull,
                'null_with_shortcut_base_weights':sum(r['shortcut_pairs']*r['stored_null_counts'][k]/r['retained']
                                                      for r in rs)/nshort
            } for k in LABELS}}
    if args.pilot:
        print(out['by_rule'],out['mismatches'])
    else:
        (HERE/'null_sample.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Recompute the prior rank-nine controls by literal hidden incidence fillings."""

import argparse
from collections import Counter
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
PRIOR = RESEARCH / 'PAIR-FORECAST-20261215-001' / 'census'
sys.path.insert(0,str(PRIOR))
from independent_nine import HiddenRead, openings


def counts(tree, tape):
    reader = HiddenRead(tree)
    names = openings(tape)
    assert tuple(map(len,names)) == tuple(reader.live)
    roles = {name:i for i,group in enumerate(names) for name in group}
    by_role = {}
    spectrum = Counter()
    full = 1 << (sum(reader.live)-1)
    for i,j in combinations_with_replacement(range(len(reader.live)),2):
        a,b = reader.live[i],reader.live[j]
        if a == 0 or b == 0 or i == j and a < 2:
            continue
        x,y = (i,0),(j,int(i == j))
        different = keep = 0
        for p,q in ((x,y),(y,x)):
            different += reader.query(ones=(p,),zeros=(q,),count_all=True)
            keep += reader.query(paired_flips=((p,q),),ones=(p,),zeros=(q,),count_all=True)
        loss = different-keep
        assert loss >= 0
        by_role[i,j] = full-different, loss
        spectrum[loss] += comb(a,2) if i == j else a*b
    missing = reader.query(count_all=True)
    actual = {(a,b):by_role[tuple(sorted((roles[a],roles[b])))]
              for a,b in combinations(sorted(roles),2)}
    return missing,actual,tuple(v for _,v in sorted(spectrum.items()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--pilot',action='store_true')
    args = p.parse_args()
    previous = [json.loads(raw) for raw in (PRIOR/'collisions-nine.jsonl').read_text().splitlines()]
    current = [json.loads(raw) for raw in Path(__file__).with_name('controls.jsonl').read_text().splitlines()]
    by_tree = {}
    checked = 0
    for case in current:
        line = case.get('prior_line')
        if line is None:
            continue
        row = previous[line-1]
        readings = []
        for tree,tape in zip(row['states'],row['tapes']):
            key = json.dumps(tree)
            if key not in by_tree:
                by_tree[key] = counts(tree,tape)
            readings.append(by_tree[key])
        (m,l,ls),(n,r,rs) = readings
        assert [m,n] == row['missing_totals']
        assert (ls,rs) == tuple(map(tuple,case['order_multiplicities']))
        f = {int(a):b for a,b in row['correspondence'].items()}
        assert all(v[0] == r[tuple(sorted((f[a],f[b])))][0] for (a,b),v in l.items())
        assert ls != rs
        checked += 1
        if args.pilot:
            break
    print('direct literal control',checked,'pairs',len(by_tree),'trees')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Exact rank-three common-setting checks under one named correspondence."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, islice, product
from math import comb, prod
from pathlib import Path
import argparse
import json
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(RESEARCH/'PAIR-FORECAST-20261215-001'/'census'))
from literal import run_tape


def bitset(values):
    return sum(1 << k for k in values)


class Opening:
    def __init__(self):
        self.tape = ((1,2),(3,4),(9,10))
        actual = run_tape(self.tape)
        self.groups = actual.groups
        self.sizes = actual.sizes
        self.H = frozenset(actual.missing)
        self.role = actual.role
        self.M = sum(prod(comb(n,k) for n,k in zip(self.sizes,row)) for row in self.H)
        assert self.groups == (tuple(range(5,9)),tuple(range(11,15)),tuple(range(15,21)),tuple(range(21,27)))
        explicit = {row for row in product(*(range(n+1) for n in self.sizes))
                    if row[2] not in (0,6) and row[3] not in (0,6) and sum(row)%2
                    and (row[0] not in (0,4) or row[2]%2 == 0)
                    and (row[1] not in (0,4) or row[3]%2 == 0)}
        assert explicit == self.H
        self.f = {name: name if name < 15 else name + (6 if name < 21 else -6) for name in self.role}

    @lru_cache(maxsize=None)
    def slices(self,roles):
        """Fixed exterior weights, actual exterior multiplicity, and all marked fillings."""
        remaining = tuple(n - roles.count(j) for j,n in enumerate(self.sizes))
        additions = [
            tuple(sum(k == j and bool(i & (1 << a)) for a,k in enumerate(roles))
                  for j in range(len(self.sizes)))
            for i in range(1 << len(roles))
        ]
        out = []
        for exterior in product(*(range(n+1) for n in remaining)):
            fills = tuple(mask for mask,row in enumerate(additions)
                          if tuple(a+b for a,b in zip(exterior,row)) in self.H)
            if fills:
                mass = prod(comb(n,k) for n,k in zip(remaining,exterior))
                out.append((exterior,mass,fills,bitset(fills)))
        return tuple(out)

    @lru_cache(maxsize=None)
    def pair_stats(self,roles):
        success = loss = unequal = 0
        meets = False
        for _,mass,words,fill in self.slices(roles):
            for x in words:
                stays = bool(fill & (1 << (x ^ 3)))
                meets |= stays
                if x in (1,2):
                    unequal += mass
                    if stays:
                        success += mass
                    else:
                        loss += mass
        return success,loss,unequal,meets

    @lru_cache(maxsize=None)
    def interactions(self,roles,p,q):
        counts = Counter()
        witnesses = {}
        for exterior,mass,words,fill in self.slices(roles):
            for x in words:
                if not (fill & (1 << (x ^ p)) and fill & (1 << (x ^ q))):
                    continue
                both = bool(fill & (1 << (x ^ p ^ q)))
                unequal = (x & p).bit_count() == 1 and (x & q).bit_count() == 1
                outcomes = []
                if unequal:
                    outcomes.append('genuine_common')
                    if not (p & q):
                        outcomes.append('genuine_joint' if both else 'genuine_failure')
                if not both:
                    outcomes.append('double_flip_failure')
                for label in outcomes:
                    counts[label] += mass
                    witnesses.setdefault(label,(exterior,x))
        return counts,witnesses

    def intervention(self,p,q):
        involved = tuple(sorted(set(p)|set(q)))
        roles = tuple(self.role[n] for n in involved)
        a,b = sorted(bitset(involved.index(n) for n in pair) for pair in (p,q))
        return involved,self.interactions(roles,a,b)

    def named_witness(self,involved, raw):
        exterior,x = raw
        ones = {v for i,v in enumerate(involved) if x & (1 << i)}
        for group,k in zip(self.groups,exterior):
            remainder = [v for v in group if v not in involved]
            ones.update(remainder[:k])
        return sorted(ones)

    def missing(self,ones):
        return tuple(sum(n in ones for n in group) for group in self.groups) in self.H

    def transport(self,p):
        return tuple(sorted(self.f[n] for n in p))


def detail(model,p,q,label):
    pp,qq = model.transport(p),model.transport(q)
    shapes = (p,q),(pp,qq)
    exhibit = []
    for a,b in shapes:
        involved,(weights,witnesses) = model.intervention(a,b)
        evidence = dict(pairs=[a,b],marked_groups=tuple(model.role[n] for n in involved),
                        matching_base_count=weights[label])
        if weights[label]:
            ones = set(model.named_witness(involved,witnesses[label]))
            changed = (ones,ones.symmetric_difference(a),ones.symmetric_difference(b),
                       ones.symmetric_difference(a).symmetric_difference(b))
            bits = tuple(model.missing(s) for s in changed)
            unequal = tuple(sum(n in ones for n in pair)==1 for pair in (a,b))
            assert all(bits[:3])
            if label in ('genuine_failure','double_flip_failure'):
                assert not bits[3]
            if label in ('genuine_failure','genuine_joint','genuine_common'):
                assert all(unequal)
            evidence.update(all_other_letters_zero=True, ones=sorted(ones),
                            missing_before_and_after=bits,unequal_initially=unequal)
        exhibit.append(evidence)
    return exhibit


def replay(pilot):
    model = Opening()
    P = tuple(combinations(sorted(model.role),2))
    n = len(model.role)
    pair_mismatch = Counter()
    pair_positive = Counter()
    first = {}
    for p in P:
        q = model.transport(p)
        a,b = (model.pair_stats(tuple(model.role[n] for n in pair)) for pair in (p,q))
        for i,label in enumerate(('genuine_success','genuine_loss','C','double_flip_success')):
            if label != 'C':
                pair_positive[label] += bool(a[i])
            match = bool(a[i])==bool(b[i]) if label != 'C' else a[i]==b[i]
            if not match:
                pair_mismatch[label] += 1
        if a[1] != b[1]:
            pair_mismatch['exchange_effect'] += 1
            first.setdefault('exchange_effect',dict(pairs=[p,q],loss_words=[a[1],b[1]],
                d=[str(Fraction(x[1],model.M)) for x in (a,b)],
                C=[(1 << (n-1))-x[2] for x in (a,b)]))

    seen = Counter()
    differences = Counter()
    positive = Counter()
    candidates = combinations(P,2)
    if pilot:
        candidates = islice(candidates,pilot)
    for p,q in candidates:
        real = 'overlap' if set(p).intersection(q) else 'disjoint'
        seen[real] += 1
        _,(a,_) = model.intervention(p,q)
        _,(b,_) = model.intervention(model.transport(p),model.transport(q))
        labels = ['genuine_common','double_flip_failure']
        if real == 'disjoint':
            labels.extend(('genuine_joint','genuine_failure'))
        for label in labels:
            key = real+'_'+label
            positive[key] += bool(a[label])
            if bool(a[label]) != bool(b[label]):
                differences[key] += 1
                if key not in first:
                    first[key] = detail(model,p,q,label)
    if not pilot:
        assert seen == {'disjoint':3*comb(n,4),'overlap':3*comb(n,3)}
    return dict(rank=3,tape=model.tape,groups=model.groups,match=model.f,
                missing_words=model.M,pairs=len(P),probes=seen,pilot=pilot,
                different_pairs=pair_mismatch,different_interventions=differences,
                positive_pairs=pair_positive,positive_interventions=positive,first=first)


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--pilot',type=int)
    print(json.dumps(replay(args.parse_args().pilot),indent=2))


if __name__ == '__main__':
    main()

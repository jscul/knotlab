#!/usr/bin/env python3
"""Direct finite replay of the registered same-input recognition comparison."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cached_property
from itertools import combinations, product
import json
from math import comb, prod
import sys
from time import perf_counter


PAY_RELEASE = ((1,2),(3,9),(4,10),(5,11),(6,12),(7,8),(13,14))
SIX = tuple(range(1,7))


@dataclass(frozen=True)
class Relation:
    groups: tuple[tuple[int,...],...]
    rows: frozenset[tuple[int,...]]

    @cached_property
    def roles(self):
        return {name:i for i,g in enumerate(self.groups) for name in g}

    @cached_property
    def sizes(self):
        return tuple(map(len,self.groups))

    @cached_property
    def words(self):
        return sum(prod(comb(n,w) for n,w in zip(self.sizes,row)) for row in self.rows)

    def missing(self,ones):
        return tuple(sum(n in ones for n in g) for g in self.groups) in self.rows

    def section(self,pair):
        """At each remaining weight row append the mask of missing hidden fillings."""
        x,y = pair
        assert x != y
        i,j = self.roles[x],self.roles[y]
        remain = list(self.sizes)
        remain[i] -= 1
        remain[j] -= 1
        out = defaultdict(int)
        for row in self.rows:
            for a,b in product((0,1),repeat=2):
                shorter = list(row)
                shorter[i] -= a
                shorter[j] -= b
                if 0 <= shorter[i] <= remain[i] and 0 <= shorter[j] <= remain[j]:
                    out[tuple(shorter)] |= 1 << (2*a+b)
        return out,tuple(remain)

    def offer(self,pair):
        settings,_ = self.section(pair)
        return 9 in settings.values() or 6 in settings.values()

    def pay(self,pair,issued):
        assert len(issued)==6 and not set(issued).intersection(self.roles)
        groups = tuple(tuple(n for n in g if n not in pair) for g in self.groups)
        settings,_ = self.section(pair)
        rows = set()
        # Try the four literal hidden inputs allowed by the fresh primitive.
        for weight in range(7):
            accepted = sum(1 << (2*a+b) for a,b in product((0,1),repeat=2)
                           if (weight+a+b)%2 or weight+a+b in (0,8))
            rows.update(row+(weight,) for row,mask in settings.items() if mask & accepted == accepted)
        return Relation(groups+(tuple(issued),),frozenset(rows))

    def parity_slices(self,issue):
        i = self.groups.index(tuple(issue))
        out = defaultdict(set)
        for row in self.rows:
            out[row[:i]+row[i+1:]].add(row[i])
        sectors = {}
        for outside,weights in out.items():
            parity = next(iter(weights))%2
            assert weights == {w for w in range(1,6) if w%2==parity}
            sectors[outside] = parity
        return sectors


def mixed_six(names,parity):
    return Relation((tuple(names),),frozenset((i,) for i in range(1,6) if i%2==parity))


def fresh(start):
    return tuple(range(start,start+6))


def release():
    seed = Relation((tuple(range(1,9)),),frozenset((w,) for w in (2,4,6)))
    for j,pair in enumerate(PAY_RELEASE):
        seed = seed.pay(pair,fresh(9+6*j))
        assert seed.rows
    expected = frozenset((0,0)+w+(a,b) for w in product(range(1,6),repeat=4)
                         if sum(w)%2==1 for a,b in product((2,4),repeat=2))
    assert seed.rows == expected
    assert seed.groups[-2:] == (fresh(39),fresh(45))
    return dict(tape=PAY_RELEASE,groups=seed.groups,rows=len(seed.rows),missing=seed.words)


def section_receipt(rel,pair):
    ss,sizes = rel.section(pair)
    counts = Counter()
    base = {}
    for exterior,mask in sorted(ss.items()):
        n = prod(comb(s,w) for s,w in zip(sizes,exterior))
        for label,test in [('00',1),('11',8),('equal',9),('opposite',6)]:
            if mask & test == test:
                counts[label] += n
                base.setdefault(label,exterior)
    return dict(counts=dict(counts),example_exterior_weights=base)


def interference(rel,x,b,c):
    p,q = (x,b),(x,c)
    marked = (x,b,c)
    roles = [rel.roles[n] for n in marked]
    remain = [tuple(n for n in g if n not in marked) for g in rel.groups]
    count = 0
    witness = None
    for rest in product(*(range(len(g)+1) for g in remain)):
        def has(bits):
            word = list(rest)
            for a,loc in zip(bits,roles):
                word[loc] += a
            return tuple(word) in rel.rows
        for base in product((0,1),repeat=3):
            a,d,e = base
            if has(base) and has((1-a,1-d,e)) and has((1-a,d,1-e)) and not has((a,1-d,1-e)):
                count += prod(comb(len(g),w) for g,w in zip(remain,rest))
                if witness is None:
                    witness = sorted([n for g,w in zip(remain,rest) for n in g[:w]]
                                     +[n for n,bit in zip(marked,base) if bit])
    if witness is not None:
        v = set(witness)
        assert rel.missing(v) and rel.missing(v ^ set(p)) and rel.missing(v ^ set(q))
        assert not rel.missing(v ^ set(p) ^ set(q))
    return dict(pairs=(p,q),base_count=count,example_ones=witness)


def transposition_preserves(rel,pair):
    x,y = pair
    i,j = rel.roles[x],rel.roles[y]
    if i == j:
        return True
    for row in rel.rows:
        for a,b in ((0,1),(1,0)):
            if 0 <= row[i]-a < rel.sizes[i] and 0 <= row[j]-b < rel.sizes[j]:
                swapped = list(row)
                swapped[i] += b-a
                swapped[j] += a-b
                if tuple(swapped) not in rel.rows:
                    return False
    return True


def block(start,issue,next_name,*,rename=None):
    """Apply the common four moves, preserving any exterior present in start."""
    e,f,g,h = (fresh(next_name+6*k) for k in range(4))
    targets = ((issue[0],issue[1]),(issue[2],issue[3]),(e[0],e[1]),(issue[4],e[2]))
    if rename is not None:
        targets = tuple(tuple(rename(v) for v in p) for p in targets)
        e,f,g,h = (tuple(rename(v) for v in group) for group in (e,f,g,h))
    return play(start,targets,(e,f,g,h))


def play(start,targets,outputs):
    stages = []
    for pair,issued in zip(targets,outputs,strict=True):
        start = start.pay(pair,issued)
        assert start.rows
        stages.append(start)
    return stages,outputs[1],outputs[2]


def all_cross(rel,f,g):
    return sum(rel.offer((a,b)) for a in f for b in g)


def inside_menu(rel,inside):
    # Actual pairs of groups are tested once, with the all-name result expanded.
    by_role = defaultdict(list)
    for name in inside:
        if name in rel.roles:
            by_role[rel.roles[name]].append(name)
    groups = [tuple(sorted(v)) for _,v in sorted(by_role.items())]
    menu = set()
    for i,gi in enumerate(groups):
        for j in range(i,len(groups)):
            gj = groups[j]
            pairs = tuple(combinations(gi,2)) if i==j else tuple(product(gi,gj))
            if pairs and rel.offer(pairs[0]):
                menu.update(tuple(sorted(p)) for p in pairs)
    return menu


def internal_comparison(source,slice_blocks):
    """Verify every fixed exterior, and the full relation retaining all its names."""
    issue = fresh(19)
    sectors = source.parity_slices(issue)
    stages,f,g = block(source,issue,25)
    ext = len(source.groups)-1
    inside = set(range(19,49))
    for k,rel in enumerate(stages):
        by_outside = defaultdict(set)
        for row in rel.rows:
            by_outside[row[:ext]].add(row[ext:])
        assert by_outside.keys() == sectors.keys()
        for exterior,t in sectors.items():
            assert by_outside[exterior] == slice_blocks[t][k].rows
        menu = inside_menu(rel,inside)
        trusted = set().union(*(inside_menu(slice_blocks[t][k],inside) for t in set(sectors.values())))
        assert menu == trusted
    return dict(supported_exterior_weight_rows=dict(Counter(sectors.values())),
                before=all_cross(stages[2],f,g),after=all_cross(stages[3],f,g),
                p=(f[0],g[0]),outside_groups=source.groups[:-1])


def complete_exteriors(source,common_names):
    """Expand only the twelve unchanged local names for same-setting comparisons."""
    outside = [n for group in source.groups[:-1] for n in group]
    private = sorted(set(outside)-set(common_names))
    order = tuple(common_names)+tuple(private)
    assert len(order) == 12
    offsets = {n:i for i,n in enumerate(order)}
    sectors = source.parity_slices(fresh(19))
    readings = {}
    for row,t in sectors.items():
        choices = [tuple(combinations(group,w)) for group,w in zip(source.groups[:-1],row)]
        for settings in product(*choices):
            mask = sum(1 << offsets[n] for group in settings for n in group)
            assert readings.setdefault(mask,t) == t
    return order,readings


def compare_exteriors(sources):
    common = sorted(set.intersection(*(set(n for g in s.groups[:-1] for n in g) for s in sources.values())))
    support = {label:complete_exteriors(source,common) for label,source in sources.items()}
    out = {}
    for a,b in combinations(support,2):
        oa,x = support[a]
        ob,y = support[b]
        shared = x.keys() & y.keys()
        assert all(x[k]==y[k] for k in shared)
        out[f'{a}-{b}'] = dict(order=[oa,ob],same_exterior_parities=dict(Counter(x[k] for k in shared)),
                              left_only=dict(Counter(x[k] for k in x.keys()-y.keys())),
                              right_only=dict(Counter(y[k] for k in y.keys()-x.keys())))
    return out


def cross_independent_two_blocks(slices):
    tables = {}
    # Independently check that the fifth move carries out the odd test.
    for t,stages in slices.items():
        tables[t] = stages[-1].pay((31,37),fresh(49))
        assert bool(tables[t].rows) == bool(t)
    result = {}
    for t in (0,1):
        rel = mixed_six(SIX,t).pay((1,2),fresh(7)).pay((3,4),fresh(13))
        sectors = defaultdict(set)
        for r,a,b in {row[-3:] for row in rel.rows}:
            sectors[r,a%2,b%2].add((a,b))
        for (_,a,b),rows in sectors.items():
            assert rows == set(product((k for k in range(1,6) if k%2==a),
                                       (k for k in range(1,6) if k%2==b)))
        before = sorted(sectors)
        # Both four-write blocks are legal at both entrances. The first
        # fifth payment retains exactly sectors in which its source is odd.
        after_first = [(r,a,b) for r,a,b in before if tables[a].rows]
        assert after_first
        second = any(tables[b].rows for r,a,b in after_first)
        assert second == bool(t)
        result[t] = dict(sectors_before=before,after_first_attempt=after_first,
                         second_attempt=second,original_names_spent=[1,2,3,4],retained=[5,6],
                         successful_internal_payments=11)
    return result


def outside_filter(sources,slices):
    """Take the established odd-only trial on intact C before returning to U."""
    result = {}
    C,U = fresh(13),fresh(19)
    for label in ('AA','BB'):
        source = sources[label]
        stages,f,g = block(source,C,25)
        after = stages[-1].pay((f[0],g[0]),fresh(49))
        assert after.rows
        at = source.groups.index(C)
        keep = tuple(k for k in range(len(source.groups)) if k != at)
        contracted = {tuple(row[k] for k in keep) for row in after.rows}
        expected = {outside for outside,p in source.parity_slices(C).items() if p == 1}
        assert contracted == expected
        status = set(after.parity_slices(U).values())
        assert status == ({0} if label=='AA' else {0,1})
        next_trial = any(slices[p][-1].offer((31,37)) for p in status)
        assert next_trial == (label=='BB')
        result[label] = dict(U_before=[0,1],U_after=sorted(status),
                            outside_projection_rows=len(contracted),
                            U_test_after_its_four_writes=next_trial)
    return result


def run(pilot):
    seed = mixed_six(SIX,0)
    pre = seed.pay((1,2),fresh(7))
    assert pre.words == 432
    first = pre.pay((5,6),fresh(13))
    check = section_receipt(first,(3,4))
    if pilot:
        stage,f,g = block(mixed_six(fresh(19),0),fresh(19),25)
        return dict(AA=first.words,R=check,even_FG=[all_cross(stage[2],f,g),all_cross(stage[3],f,g)])
    seeds = {}
    for t in (0,1):
        source = mixed_six(fresh(19),t)
        stages,f,g = block(source,fresh(19),25)
        assert [all_cross(stages[2],f,g),all_cross(stages[3],f,g)] == [36,36*t]
        seeds[t] = stages
        # Move the same pattern to different slots in U.
        alt,af,ag = block(source,tuple(reversed(fresh(19))),25)
        assert [all_cross(alt[2],af,ag),all_cross(alt[3],af,ag)] == [36,36*t]
        renamed = Relation((tuple(1000-n for n in fresh(19)),),source.rows)
        mats,rf,rg = block(renamed,fresh(19),25,rename=lambda n:1000-n)
        assert mats[-1].rows == stages[-1].rows and all_cross(mats[-1],rf,rg)==36*t
    prior_types = Counter()
    for q in combinations((5,6,*fresh(7)),2):
        typ = 'AB' if q[0]<7<=q[1] else 'AA' if q[1]<7 else 'BB'
        after = pre.pay(q,fresh(13))
        assert after.rows
        r = section_receipt(after,(3,4))
        u = after.pay((3,4),fresh(19))
        statuses = set(u.parity_slices(fresh(19)).values())
        assert (bool(r['counts'].get('equal')),transposition_preserves(pre,q),statuses) == (
            typ!='AB',typ!='AB',{0} if typ=='AB' else {0,1})
        prior_types[typ] += 1
    assert prior_types == {'AA':1,'AB':12,'BB':15}
    disjoint = []
    for pair,expect in (((5,7),[0]),((8,9),[0,1])):
        u = pre.pay(pair,fresh(13)).pay((3,4),fresh(19))
        status = sorted(set(u.parity_slices(fresh(19)).values()))
        assert status == expect
        disjoint.append(dict(competing_pair=pair,U_parities=status))
    assert not set(disjoint[0]['competing_pair']).intersection(disjoint[1]['competing_pair'])
    source_data = {}
    for adverse in (False,True):
        sources = {}
        checks = {}
        for typ,q,w in [('AA',(5,6),5640),('AB',(5,7),5580),('BB',(7,8),6432)]:
            after = pre.pay(q,fresh(13))
            assert after.words == w
            p = (9,10) if adverse else (3,4)
            r = section_receipt(after,p)
            issue = after.pay(p,fresh(19))
            sources[typ] = issue
            i = interference(after,3,11,13)
            assert bool(i['base_count']) == (typ!='AB')
            d = internal_comparison(issue,seeds)
            assert bool(r['counts'].get('opposite'))
            assert (d['before'],d['after']) == (36,0 if typ=='AB' and not adverse else 36)
            assert bool(r['counts'].get('equal')) == bool(d['after'])
            assert bool(r['counts'].get('00')) and bool(r['counts'].get('11'))
            assert not issue.missing(set())
            # A wrong total parity extends every U word to an allowed word.
            outside_name = next(n for n in issue.roles if n < 19)
            for mask in range(64):
                ones = {n for k,n in enumerate(fresh(19)) if mask & (1 << k)}
                if len(ones)%2:
                    ones.add(outside_name)
                assert not issue.missing(ones)
            checks[typ] = dict(q=q,source_words=w,old_swap=transposition_preserves(pre,q),I=i,p=p,
                               R=r,U_and_permissions=d,allowed_U_words=64)
        source_data['B_pair' if adverse else 'same_A_pair'] = dict(results=checks,exteriors=compare_exteriors(sources))
        if not adverse:
            source_data['outside_C_filter'] = outside_filter(sources,seeds)
    return dict(release=release(),candidate_counts=prior_types,disjoint_alternatives=disjoint,readings=source_data,
                two_copy_four_names=cross_independent_two_blocks(seeds))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args = ap.parse_args()
    start = perf_counter()
    print(json.dumps(run(args.pilot),indent=2))
    print(f'seconds {perf_counter()-start:.5f}',file=sys.stderr)

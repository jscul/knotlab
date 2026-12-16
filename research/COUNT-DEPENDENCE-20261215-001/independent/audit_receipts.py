"""Post-run check of the archived openings, named counts and transition weights."""
import argparse
from collections import Counter
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / 'SAME-LAW-ODDS-20261215-001' / 'independent'
sys.path.insert(0, str(PREVIOUS))
from relation import canonical_relation, project
from readings import read_table, signatures


def named_counts(code):
    sizes = code['group_sizes']
    classes = range(len(sizes))
    on_names = tuple(i for i in classes for _ in range(sizes[i]))
    positives = set(map(tuple, code['true_role_entries']))
    pair = {(i,j):(0,*sorted((i,j))) in positives for i,j in product(classes, repeat=2)}
    overlap = {(i,j,k):(1,i,*sorted((j,k))) in positives for i,j,k in product(classes, repeat=3)}
    disjoint = {}
    for i,j,k,l in product(classes, repeat=4):
        p,q = sorted((i,j)),sorted((k,l))
        disjoint[i,j,k,l] = (2,*min(p,q),*max(p,q)) in positives
    return (
        sum(pair[a,b] for a,b in combinations(on_names,2)),
        sum(overlap[a,b,c]+overlap[b,a,c]+overlap[c,a,b] for a,b,c in combinations(on_names,3)),
        sum(disjoint[a,b,c,d]+disjoint[a,c,b,d]+disjoint[a,d,b,c] for a,b,c,d in combinations(on_names,4)),
    )


def check_archived(prior, current):
    assert len(prior['representatives']) == len(current['states'])
    for old,new in zip(prior['representatives'],current['states'],strict=True):
        groups,table = project(10,(1,3,7,9),old['history'])
        (shape,words),_ = canonical_relation(groups,table)
        code = new['relation_code']
        assert list(shape) == code['group_sizes']
        assert words == zlib.decompress(bytes.fromhex(code['missing_table_zlib_hex']))
        assert old['named_histories'] == new['named_histories']
        profile = Counter(signatures(shape,read_table(shape,words)))
        assert sorted((*p,n) for p,n in profile.items()) == list(map(tuple,old['indexed_profile']))


def check_transitions(parent, child):
    totals = Counter()
    assert len(parent['states']) == len(parent['outgoing'])
    for state,archive in zip(parent['states'],parent['outgoing'], strict=True):
        assert state['id'] == archive['parent']
        groups = state['relation_classes_on_names']
        which = {a:i for i,g in enumerate(groups) for a in g}
        seen = set()
        eligible = 0
        for (p,q),weight,target in archive['choices']:
            i,j = sorted((which[p], which[q]))
            assert p != q and (i,j) not in seen
            seen.add((i,j))
            assert weight == (comb(len(groups[i]),2) if i==j else len(groups[i])*len(groups[j]))
            if target is not None:
                totals[target] += state['named_histories'] * weight
                eligible += weight
        assert sum(w for _,w,_ in archive['choices']) == comb(len(which),2)
        assert eligible == state['eligible_reversals']
    assert dict(totals) == {s['id']:s['named_histories'] for s in child['states']}


def audit(depth):
    with (HERE / 'receipts.jsonl').open() as src:
        rows = [json.loads(line) for line in src][:depth+1]
    with (PREVIOUS / 'census.jsonl').open() as src:
        prior = [r for line in src if (r:=json.loads(line))['width']==10 and r['forbidden']==[1,3,7,9]]
    for old,current in zip(prior,rows):
        assert old['rank']==current['rank']
        check_archived(old,current)
    for parent,child in zip(rows,rows[1:]):
        check_transitions(parent,child)
    for r in rows:
        for s in r['states']:
            assert named_counts(s['reading_code']) == (s['eligible_reversals'],s['overlap_I'],s['disjoint_I'])
            assert s['total_I']==s['overlap_I']+s['disjoint_I']
    print('Receipt audit through stage',depth,'passed. Relations by stage:',[len(r['states']) for r in rows])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth', type=int, choices=range(6), default=5)
    audit(parser.parse_args().depth)

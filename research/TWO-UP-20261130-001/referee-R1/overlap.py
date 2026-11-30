"""Search over actual both/either values, permitting raw carriers of different readings to overlap."""
import argparse
import json
from collections import Counter
from itertools import combinations, product
from time import perf_counter

from upper_readings import HERE, STUDY, alternatives_of_four, cells, chain_states, pair_columns, pairs_of, truth


def triples(n, require_distinct=True):
    patterns = [tuple(pairs_of(p)) for p in json.loads((STUDY/'out/twoup.json').read_text())[str(n)]['patterns listed']]
    pairs = sorted({p for pattern in patterns for p in pattern})
    states = chain_states(n)
    whole = (1 << len(states)) - 1
    raw = truth(states, {c for p in pairs for c in p})
    columns = pair_columns(raw, pairs)
    desc = sorted(columns)
    both = [i for i, (_, op) in enumerate(desc) if op == 'both']
    either = [i for i, (_, op) in enumerate(desc) if op == 'either']
    clauses = set()
    stats = Counter()
    for a in both:
        x, y = desc[a][0]
        for b, c in combinations(either, 2):
            ds = (desc[a], desc[b], desc[c])
            if require_distinct and len({v for p, _ in ds for v in p}) != 6:
                continue
            stats['eligible upper triples'] += 1
            f, g, h = (columns[d] for d in ds)
            if f & g & h:
                continue
            image = cells(whole, (f, g, h))
            if not all(image[:7]):
                continue
            stats['seven words except 111'] += 1
            if not (g & h & raw[x] and g & h & raw[y]):
                continue
            clauses.add(tuple(sorted([a,b,c])))
    stats['both members essential'] = len(clauses)
    return stats, clauses, desc, columns, whole


def scan(n, require_distinct=True):
    stats, clauses, desc, cols, whole = triples(n, require_distinct)
    stats['alternating upper configurations'] = 0
    witness = None
    for four in alternatives_of_four(clauses):
        six = sorted(set().union(*map(set, four)))
        stats['alternating upper configurations'] += 1
        distinct = len({c for i in six for c in desc[i][0]})
        if distinct == 12:
            stats['twelve distinct agreement carriers'] += 1
        elif require_distinct:
            continue
        inner_pairs = [tuple(p) for p in combinations(six,2) if not any(set(p)<=set(t) for t in four)]
        assert sorted(len(p) for p in inner_pairs)==[2,2,2]
        if not all(desc[i][1] == desc[j][1] for i,j in inner_pairs):
            continue
        other = [tuple(sorted(t)) for t in product(*inner_pairs) if tuple(sorted(t)) not in four]
        if any(not (cols[desc[a]] & cols[desc[b]] & cols[desc[c]]) for a,b,c in other):
            continue
        stats['other four triples attain 111'] += 1
        for k, (a,b) in enumerate(inner_pairs):
            if desc[a][1] == 'both':
                continue
            vs = []
            for h, (i,j) in enumerate(inner_pairs):
                u, v = cols[desc[i]], cols[desc[j]]
                vs.append(u & v if h==k else u | v)
            if not all(cells(whole, vs)[:7]):
                continue
            stats['different top both role with seven words'] += 1
            if witness is None:
                witness={'descriptors': [desc[i] for i in six],
                         'top groups': [[six.index(i),six.index(j)] for i,j in inner_pairs],
                         'top both':k,'lower triples':[[six.index(i) for i in t] for t in four]}
    return {'counts':stats, 'first candidate before testing locality, flattening and law necessity':witness}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args = ap.parse_args()
    fixture = {(0,2,4), (0,3,5), (1,2,5), (1,3,4)}
    assert len(list(alternatives_of_four(fixture))) == 1
    assert all(not list(alternatives_of_four(fixture - {t})) for t in fixture)
    start=perf_counter()
    print('eight-knot timing',scan(8),scan(8,False),perf_counter()-start)
    if not args.pilot:
        data={}
        for n in (8,9,10,11):
            data[n]={'distinct lower carriers':scan(n), 'allow repeated lower carriers':scan(n,False)}
            print(n,data[n]['allow repeated lower carriers']['counts'],flush=True)
        (HERE/'overlap.json').write_text(json.dumps(data,indent=2)+'\n')

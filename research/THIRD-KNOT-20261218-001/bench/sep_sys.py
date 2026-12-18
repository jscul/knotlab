"""(a-sys): do tables under W0 differ between systems with equal labelled hank data?  (preregistration, part (a))

Systems: connected multi-hypergraphs of spent names on R knots, names of two or three distinct holders, each knot holding
1..MAXDEG spent names (its other places available, one holder each), at least one three-holder name.
usage: python -B sep_sys.py R MAXDEG [SAMPLE SEED]      (SAMPLE: draw that many systems with the seed; else all)
       python -B sep_sys.py example                      (the advisor's four-knot example)
"""
import sys, os, json, time, itertools, random
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from systems import System, hank_data, W0


def enumerate_systems(R, maxdeg):
    types = list(itertools.combinations(range(R), 2)) + list(itertools.combinations(range(R), 3))
    deg = [0] * R
    ms = []
    out = []

    def connected():
        par = list(range(R))

        def f(a):
            while par[a] != a:
                par[a] = par[par[a]]; a = par[a]
            return a
        for t in ms:
            for v in t[1:]:
                par[f(v)] = f(t[0])
        return len({f(v) for v in range(R)}) == 1

    def rec(i):
        if i == len(types):
            if all(d >= 1 for d in deg) and any(len(t) == 3 for t in ms) and connected():
                out.append(tuple(ms))
            return
        t = types[i]
        k = 0
        while True:
            rec(i + 1)
            if any(deg[v] + 1 > maxdeg for v in t):
                break
            for v in t:
                deg[v] += 1
            ms.append(t); k += 1
        for _ in range(k):
            ms.pop()
            for v in t:
                deg[v] -= 1
    rec(0)
    return out


def build(R, names):
    holders = {}
    for j, t in enumerate(names):
        holders[('s', j)] = t
    deg = [sum(v in t for t in names) for v in range(R)]
    avail = set()
    for v in range(R):
        for i in range(8 - deg[v]):
            holders[('a', v, i)] = (v,)
            avail.add(('a', v, i))
    return holders, avail


def run(R, systems_list, label):
    t0 = time.time()
    groups = defaultdict(list)
    for names in systems_list:
        holders, avail = build(R, names)
        groups[hank_data(R, holders, avail)].append(names)
    multi = [g for g in groups.values() if len(g) > 1]
    sep = 0
    example = None
    tables_computed = 0
    for g in multi:
        keys = {}
        for names in g:
            holders, avail = build(R, names)
            s = System(R, holders, avail, W0)
            tables_computed += 1
            keys.setdefault(s.key(), []).append((names, s.words_missing()))
        if len(keys) > 1:
            sep += 1
            if example is None or len(g[0]) < len(example[0][0]):
                example = [v[0] for v in keys.values()][:2]
    print(json.dumps(dict(test='a-sys', label=label, knots=R, systems=len(systems_list), groups=len(groups),
                          groups_with_two_or_more=len(multi), systems_in_them=sum(len(g) for g in multi),
                          separating_groups=sep, tables_computed=tables_computed,
                          example=[dict(names=[list(t) for t in e[0]], missing_words=e[1]) for e in example] if example else None,
                          seconds=round(time.time() - t0, 1))), flush=True)


def example():
    # knots 1..4 of the advisor's example are 0..3 here
    A = ((0, 1, 2), (1, 2, 3), (0, 3))
    B = ((0, 1, 3), (0, 2, 3), (1, 2))
    out = {}
    for lab, names in (('A', A), ('B', B)):
        holders, avail = build(4, names)
        s = System(4, holders, avail, W0)
        out[lab] = dict(hank=hank_data(4, holders, avail), key=s.key(), words=s.words_missing())
    same_hank = out['A']['hank'] == out['B']['hank']
    same_table = out['A']['key'] == out['B']['key']
    # one word that tells them apart: one letter of knot 2 (index 1) set, the rest zero except two letters per knot
    print(json.dumps(dict(test='advisor example', same_labelled_hanks=same_hank, same_table=same_table,
                          missing_words=[out['A']['words'], out['B']['words']])), flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'example':
        example()
    else:
        R, md = int(sys.argv[1]), int(sys.argv[2])
        allsys = enumerate_systems(R, md)
        if len(sys.argv) > 3:
            n, seed = int(sys.argv[3]), int(sys.argv[4])
            rng = random.Random(seed)
            chosen = rng.sample(allsys, min(n, len(allsys)))
            run(R, chosen, f'sample {n} of {len(allsys)}, seed {seed}, degree <= {md}')
        else:
            run(R, allsys, f'all, degree <= {md}')

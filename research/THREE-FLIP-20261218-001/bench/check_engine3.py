"""THREE-FLIP-20261218-001, step 1 (continued): engine checks beyond the referee's tapes.

(a) Classes, rank, F/T partners and the knot graph against the referee's span engine at sampled states, and d against the
    referee's plain BFS at every birth, for the menus FT, TF, F, FTn, TnF, blind (rejection mode, named draw), FT and TF
    with the pair draw, and FT at cap four; seeds 101..102, 300 births (cap four: 200).
(b) The rejection draws have the exact law: at fixed states, the exact chance of every ordered pair under the named draw
    (1/|eligible| * 1/|partners|), the witness draw (1/|eligible| * w/sum w) or the pair draw (uniform over allowed
    unordered pairs) against 200,000 draws; a
    chi-square statistic and its degrees of freedom are reported.
usage: python -B check_engine3.py OUT.json
"""
import sys, os, json, random, time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, '..', '..', 'FLIP-MENU-20261218-001', 'referee-R1')
sys.path.insert(0, HERE)
from engine3 import Engine, Drawer, steps
sys.path.insert(0, os.path.join(REF, 'code'))
import engine as R
from r1_probe3 import menus as ref_menus


def ref_partition(s):
    sp = R.Span(s)
    cls = defaultdict(set)
    for n in s.live:
        cls[sp.canon(R._chi(s.holders[n]))].add(n)
    return sorted((k == 0, tuple(sorted(v))) for k, v in cls.items()), sp.rank()


def check_state(e, s):
    part, rk = ref_partition(s)
    mine = sorted((c.key == 0, tuple(sorted(c.names))) for c in e.cls.values())
    if part != mine or rk != e.rank or sorted(s.live) != e.live:
        return False
    F, T = ref_menus(s)
    for n in s.live:
        if sorted(F[n]) != e.adj_names(n, 'F') or sorted(T[n]) != e.adj_names(n, 'T'):
            return False
    g = R.knot_graph(s)
    return [set(a) for a in g] == [set(a) for a in e.adj]


def run_a(menu, seed, P, cap=3, draw='named'):
    e = Engine(cap)
    dr = Drawer(e, menu, seed, mode='reject', draw=draw)
    s = R.St(cap)
    bad_d = bad_s = states = 0
    for k in range(P):
        if k % 10 == 0 or k < 20:
            states += 1
            bad_s += not check_state(e, s)
        x, y, src = dr.next_pair()
        d1 = steps(e.adj, e.holders[x], e.holders[y])
        d2 = R.dist(R.knot_graph(s), s.holders[x], s.holders[y])
        bad_d += d1 != d2
        e.birth(x, y)
        s.birth(x, y)
    states += 1
    bad_s += not check_state(e, s)
    return dict(menu=menu, seed=seed, births=P, cap=cap, draw=draw, states_checked=states, states_disagree=bad_s,
                d_disagree=bad_d, fallback_F=dr.fallback_F)


def exact_law(e, menu, draw):
    """Exact chance of each ordered pair (x, y) under the draw, menu in force at this state."""
    dr = Drawer(e, menu, 0)
    m = dr.current_menu()
    if draw in ('named', 'witness'):
        elig = [n for n in e.live if e.adj_names(n, m)]
        p = {}
        for x in elig:
            part = e.adj_names(x, m)
            a = e.key(x)
            w = [1 if (draw == 'named' or e.key(y) == a) else len(e.cls[a ^ e.key(y)].names) for y in part]
            for y, wy in zip(part, w):
                p[(x, y)] = 1 / len(elig) * wy / sum(w)
        return p
    pairs = set()
    for x in e.live:
        for y in e.adj_names(x, m):
            pairs.add((min(x, y), max(x, y)))
    return {pr: 1 / len(pairs) for pr in pairs}


def run_b(menu, draw, seed, births, N=200000):
    e = Engine(3)
    dr = Drawer(e, menu, seed, mode='reject', draw=draw)
    for k in range(births):
        x, y, _ = dr.next_pair()
        e.birth(x, y)
    p = exact_law(e, menu, draw)
    dr2 = Drawer(e, menu, seed + 1000, mode='reject', draw=draw)
    cnt = Counter()
    for i in range(N):
        x, y, _ = dr2.next_pair()
        cnt[(x, y) if draw != 'pair' else (min(x, y), max(x, y))] += 1
    outside = sum(v for k, v in cnt.items() if k not in p)
    chi = sum((cnt.get(k, 0) - N * q) ** 2 / (N * q) for k, q in p.items())
    return dict(menu=menu, draw=draw, births=births, outcomes=len(p), draws=N, outside_menu=outside,
                chi2=round(chi, 1), dof=len(p) - 1, z=round((chi - (len(p) - 1)) / (2 * (len(p) - 1)) ** 0.5, 2))


if __name__ == '__main__':
    t0 = time.time()
    out = dict(a=[], b=[])
    ok = True
    for menu in ('FT', 'TF', 'F', 'FTn', 'TnF', 'blind'):
        for seed in (101, 102):
            r = run_a(menu, seed, 300)
            out['a'].append(r)
            ok &= r['states_disagree'] == 0 and r['d_disagree'] == 0
            print(r, round(time.time() - t0, 1), flush=True)
    for menu, draw in (('FT', 'pair'), ('TF', 'pair'), ('FT', 'witness'), ('TF', 'witness')):
        r = run_a(menu, 103, 300, draw=draw)
        out['a'].append(r)
        ok &= r['states_disagree'] == 0 and r['d_disagree'] == 0
        print(r, round(time.time() - t0, 1), flush=True)
    for seed in (104, 105):
        r = run_a('FT', seed, 200, cap=4)
        out['a'].append(r)
        ok &= r['states_disagree'] == 0 and r['d_disagree'] == 0
        print(r, round(time.time() - t0, 1), flush=True)
    for menu, draw, births in (('FT', 'named', 12), ('TF', 'named', 12), ('FT', 'pair', 10), ('TF', 'pair', 10),
                               ('FT', 'named', 1), ('TF', 'named', 0), ('FT', 'witness', 12), ('TF', 'witness', 12)):
        r = run_b(menu, draw, 7, births)
        out['b'].append(r)
        ok &= r['outside_menu'] == 0 and abs(r['z']) < 4
        print(r, round(time.time() - t0, 1), flush=True)
    out['all_ok'] = ok
    out['seconds'] = round(time.time() - t0, 1)
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
    print('ALL OK' if ok else 'PROBLEM', out['seconds'])

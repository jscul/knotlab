"""(a-hist) and (b): the variant's own histories under L1 through DEPTH births, name for name.  (preregistration)

One history per choice of holder classes at each birth (names with equal holder lists are exchangeable; the lowest names
are taken); only L1-legal births are followed.  At every state: the table, the menu, one-letter differences, Lemma A's
condition, the labelled hank data.  At every state below DEPTH, every candidate birth: L1 against L2, by names spent.
usage: python -B sep_hist.py DEPTH [CAP]
"""
import sys, os, json, time
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(100000)
import variant as vt
from systems import hank_data
from sep_hist_lib import knot_names, full_knots, lemma_a

DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 4
CAP = int(sys.argv[2]) if len(sys.argv) > 2 else 3


def classes(s):
    by = defaultdict(list)
    for v in sorted(s.live):
        by[tuple(s.holders[v])].append(v)
    return sorted(by.items())


stats = {b: defaultdict(int) for b in range(DEPTH + 1)}
groups = {b: defaultdict(lambda: dict(tables=defaultdict(list), menus=set())) for b in range(DEPTH + 1)}
lvl2 = defaultdict(int)
incomplete_example = {}
t0 = time.time()


def visit(s):
    b = s.births
    adj, single = s.menu()
    live = sorted(s.live)
    L = len(live)
    deg = sum(bin(adj[v]).count('1') for v in live)
    complete = deg == L * (L - 1)
    la = lemma_a(s)
    la2 = lemma_a(s, strong=True)
    st = stats[b]
    st['states'] += 1
    st['complete'] += complete
    st['lemma_a'] += la
    st['lemma_a_but_incomplete'] += la and not complete
    st['lemma_a_strong'] += la2
    st['lemma_a_strong_but_incomplete'] += la2 and not complete
    st['illegal_name_pairs'] += (L * (L - 1) - deg) // 2
    if not complete and b not in incomplete_example:
        incomplete_example[b] = dict(pairs=s.pairs, illegal=(L * (L - 1) - deg) // 2, names=L,
                                     full_knots=full_knots(s),
                                     illegal_pairs=[(x, y) for x in live for y in live if x < y and not adj[x] >> y & 1][:12])
    st['one_letter'] += bool(single)
    st['empty_menu'] += deg == 0
    st['three_holder'] += any(len(hs) >= 3 for hs in s.holders.values())
    holders = {nm: tuple(hs) for nm, hs in s.holders.items()}
    key = hank_data(b + 1, holders, s.live)
    g = groups[b][key]
    g['tables'][s.h].append(s.pairs)
    g['menus'].add(tuple(adj[v] for v in live))
    if b == DEPTH:
        return
    cl = classes(s)
    for i in range(len(cl)):
        for j in range(i, len(cl)):
            na, nb = cl[i][1], cl[j][1]
            if i == j:
                if len(na) < 2:
                    continue
                x, y = na[0], na[1]
            else:
                x, y = na[0], nb[0]
            l1 = bool(adj[x] >> y & 1)
            nxt = s.copy().birth(x, y)
            l2 = bool(nxt.h)
            spends = sum(len(s.holders[v]) + 1 >= CAP for v in (x, y))
            lvl2[(spends, l1, l2)] += 1
            if l1:
                visit(nxt)


visit(vt.State(cap=CAP))
for b in range(DEPTH + 1):
    gs = groups[b]
    multi = [g for g in gs.values() if sum(len(v) for v in g['tables'].values()) > 1]
    tsep = [g for g in multi if len(g['tables']) > 1]
    msep = [g for g in multi if len(g['menus']) > 1]
    ex = None
    if tsep:
        g = min(tsep, key=lambda g: len(g['tables']))
        ex = []
        for v in list(g['tables'].values())[:2]:
            r = vt.State(cap=CAP)
            for x, y in v[0]:
                r.birth(x, y)
            ex.append(dict(pairs=v[0], histories=len(v), missing_words=vt.count_words(r.h, r.live)))
    row = dict(test='a-hist', cap=CAP, births=b, knots=b + 1, **stats[b], groups=len(gs),
               groups_with_two_or_more=len(multi), histories_in_them=sum(sum(len(v) for v in g['tables'].values()) for g in multi),
               table_separating_groups=len(tsep), menu_separating_groups=len(msep), example=ex,
               incomplete_example=incomplete_example.get(b),
               seconds=round(time.time() - t0, 1))
    print(json.dumps(row), flush=True)
print(json.dumps(dict(test='b', cap=CAP, depth=DEPTH,
                      L1_vs_L2={f'spends {k[0]}, L1 {int(k[1])}, L2 {int(k[2])}': v for k, v in sorted(lvl2.items())})),
      flush=True)

"""Claim 1 at word level: count-level tables and legal pairs (eng.py) against explicit word tables (words_engine.py),
for several rules, on every state through three payments and on a sample of four-payment states.  W0 also against words.py."""
import sys, os, json, random, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, SEED, all_histories, legal, wmask, is_knot, FULL
from words_engine import WState

RULES = {'W0': wmask([0, 1, 3, 5, 7, 8]), 'odd': wmask([1, 3, 5, 7]), '0,2,3,5,7': wmask([0, 2, 3, 5, 7]),
         '1,2,4,6,7': wmask([1, 2, 4, 6, 7]), '0,1,3,4,6': wmask([0, 1, 3, 4, 6]), '1,3,4,6,8': wmask([1, 3, 4, 6, 8]),
         '{1}': wmask([1]), '{2}': wmask([2]), '1,2,5,6': wmask([1, 2, 5, 6]), '0,4,8': wmask([0, 4, 8])}
depth = int(sys.argv[1]) if len(sys.argv) > 1 else 3
hs = all_histories(depth)
rng = random.Random(20261218)
keys = [k for k in hs if len(k) <= 3]
if depth >= 4:
    keys += rng.sample([k for k in hs if len(k) == 4], 4)
bad = 0; n = 0
for name, W in RULES.items():
    for key in keys:
        st = hs[key]
        if depth >= 4 and len(key) == 4 and name not in ('W0', '0,2,3,5,7', '{2}'):
            continue
        ws = WState(W)
        # pay: for knot pair (a, b) choose the first living name of a and of b (distinct)
        for a, b in key:
            ia = [i for i, (k, _) in enumerate(ws.names) if k == a]
            ib = [i for i, (k, _) in enumerate(ws.names) if k == b]
            x = ia[0]; y = ib[1] if a == b else ib[0]
            ws.pay(x, y)
        miss_w = ws.count_table(list(st.l))
        miss_c = ~st.allowed_direct(W)
        ok_t = np.array_equal(miss_w, miss_c)
        ok_l = True
        if len(ws.names) <= 20:
            lw = ws.legal_names()
            lg = legal(miss_c, st.l)
            for i, j in itertools.combinations(range(len(ws.names)), 2):
                a, b = ws.names[i][0], ws.names[j][0]
                if ((i, j) in lw) != bool(lg[a, b]):
                    ok_l = False
        n += 1
        bad += not (ok_t and ok_l)
        if not (ok_t and ok_l):
            print('MISMATCH', name, key, ok_t, ok_l, flush=True)
    print(name, 'is_knot', is_knot(W), 'checked', len(keys), flush=True)
print('word-level checks', n, 'mismatches', bad)

# W0 against the law itself (words.py through fflib), on law histories through three payments and the draws
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))
from fflib import state as law_replay, missing_bitmap, law
from histories import histories, DRAWS
W0 = RULES['W0']
bad = 0; cnt = 0
for pairs in histories(3) + DRAWS:
    if pairs and pairs[-1] == 'refused':
        continue
    h = law_replay(pairs)
    names = sorted(law.labels(h))
    bm = missing_bitmap(h, names)
    knot_of = [law.issue(x) for x in names]
    # build the referee's state from the issuers
    st = SEED
    for k, (x, y) in enumerate(pairs):
        st = st.pay(*sorted((law.issue(x), law.issue(y))))
    miss_c = ~st.allowed_direct(W0)
    nn = len(names)
    idx = np.arange(1 << nn)
    cv = np.zeros((st.R, idx.size), dtype=np.int64)
    for j in range(nn):
        cv[knot_of[j]] += (idx >> j) & 1
    pred = miss_c[tuple(cv)]
    ok_t = np.array_equal(pred, bm)
    adj = law.menu(h)[0]
    lg = legal(miss_c, st.l)
    ok_m = all(bool(adj[x] >> y & 1) == bool(lg[law.issue(x), law.issue(y)]) for x in names for y in names if x < y)
    cnt += 1; bad += not (ok_t and ok_m)
print('W0 vs words.py states', cnt, 'mismatches', bad)

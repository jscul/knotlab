"""Prediction 3 and a check of the menu: the scan's W0 tables and legal pairs against the law's own engine."""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))
from scan import law_state, W0
from fflib import state, missing_bitmap, law
from histories import histories, DRAWS

cases = [h for h in histories(3)] + DRAWS
bad = 0
for pairs in cases:
    if pairs and pairs[-1] == 'refused':
        continue
    h = state(pairs)
    names = sorted(law.labels(h))
    st = law_state(pairs)
    miss = st.missing(W0)
    nw = st.words_missing(miss)
    bm = missing_bitmap(h, names)
    lg = st.legal(miss)
    adj = law.menu(h)[0]
    issue = law.issue
    ok_menu = True
    for x in names:
        for y in names:
            if x < y:
                a, b = issue(x), issue(y)
                if bool(adj[x] >> y & 1) != lg[a][b]:
                    ok_menu = False
    # exact word-level check of the table
    idx = {x: k for k, x in enumerate(names)}
    ok_tab = True
    W = np.nonzero(bm)[0]
    for w in W[:2000]:
        cv = [0] * st.R
        for x in names:
            if w >> idx[x] & 1:
                cv[issue(x)] += 1
        if not miss[st.box.index(tuple(cv))]:
            ok_tab = False
    same_count = (nw == int(bm.sum()))
    bad += not (ok_menu and ok_tab and same_count)
    print(json.dumps(dict(pairs=pairs, words_scan=nw, words_law=int(bm.sum()), table_ok=ok_tab and same_count, menu_ok=ok_menu)), flush=True)
print('states with a mismatch:', bad)

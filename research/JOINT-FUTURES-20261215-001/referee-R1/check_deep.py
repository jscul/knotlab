"""Claim 2, equal answers => equal executable sequences, checked deeper than the full
language tables allow: for each class of tables with equal answers, follow every common
executable prefix with all the class's states side by side (decision diagrams, so equal
tables are equal nodes); compare their menus; stop a branch as soon as all the states
coincide (identical tables have identical futures).  Branches still open at the depth
limit or beyond the node cap are reported as not run."""
import json, sys, time
import numpy as np
import rlaw, blaw

def run(N, q, D, node_cap):
    t0 = time.time()
    tables = rlaw.k2_tables(N)
    Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tables], dtype=bool)
    QB = rlaw.QuestionBank(N)
    Qp = np.packbits(QB.evaluate(Hb), axis=1)
    classes = {}
    for k in range(len(tables)):
        classes.setdefault(Qp[k].tobytes(), []).append(k)
    law = blaw.Law(q)
    names0 = list(range(1, N + 1))
    seeds = [law.from_words(names0, [w for w in range(1 << N) if (h >> w) & 1]) for h in tables]
    st = dict(N=N, q=q, depth_limit=D, node_cap=node_cap, classes=len(classes), classes_examined=0,
              prefixes_followed=0, menu_disagreements=0, open_branches_at_depth_limit=0,
              open_by_depth={}, capped=False, example_disagreement=None)
    def rec(names, states, k, nxt_label, prefix):
        if st['prefixes_followed'] >= node_cap:
            st['capped'] = True
            return
        st['prefixes_followed'] += 1
        states = sorted(set(states))
        if len(states) == 1:
            return
        st['open_by_depth'][k] = st['open_by_depth'].get(k, 0) + 1
        menus = [law.menu(f, names) for f in states]
        if any(m != menus[0] for m in menus[1:]):
            st['menu_disagreements'] += 1
            if st['example_disagreement'] is None:
                st['example_disagreement'] = dict(prefix=prefix)
            return
        if k == D:
            st['open_branches_at_depth_limit'] += 1
            return
        F = list(range(nxt_label, nxt_label + q))
        for a, b in menus[0]:
            nstates = [law.pay(f, a, b, F) for f in states]
            nnames = [x for x in names if x not in (a, b)] + F
            rec(nnames, nstates, k + 1, nxt_label + q, prefix + [(a, b)])
    for key, mem in classes.items():
        if len(mem) < 2:
            continue
        st['classes_examined'] += 1
        rec(names0, [seeds[k] for k in mem], 0, N + 1, [])
    st['seconds'] = round(time.time() - t0, 1)
    st['open_by_depth'] = {str(k): v for k, v in sorted(st['open_by_depth'].items())}
    return st

if __name__ == '__main__':
    N, q, D, cap = map(int, sys.argv[1:5])
    r = run(N, q, D, cap)
    print(r, file=sys.stderr)
    print(json.dumps(r, indent=1))

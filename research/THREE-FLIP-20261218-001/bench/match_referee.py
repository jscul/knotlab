"""THREE-FLIP-20261218-001, step 1: match the referee's probe before any evidence run.

(1) The 16 F-or-T tapes and 16 blind tapes at 100 births of `referee-R1/code/r1_probe3.py`: this engine in 'exact' mode
    (the referee's random calls) against the referee's own loop, pair for pair and d for d, and against the counts in
    `referee-R1/out/r1_probe3.json`.
(2) At every state of those F-or-T tapes: the syndrome classes (as sets of names, zero class marked) and every name's F
    and T partners, against the referee's span engine and `menus`.
(3) `r1_probe3_growth.py`: mean steps apart and the largest, at 25, 50, 100, 200 births, seeds 1..4, against
    `referee-R1/out/r1_probe3_growth.json`.
usage: python -B match_referee.py OUT.json
"""
import sys, os, json, random, time
from collections import Counter, defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, '..', '..', 'FLIP-MENU-20261218-001', 'referee-R1')
sys.path.insert(0, HERE)
from engine3 import Engine, Drawer, steps
sys.path.insert(0, os.path.join(REF, 'code'))
import engine as R
from r1_probe3 import menus as ref_menus


def ref_tape(seed, P=100):
    rng = random.Random(seed)
    s = R.St(3)
    pairs, ds = [], []
    for k in range(P):
        F, T = ref_menus(s)
        adj = {n: F[n] | T[n] for n in s.live}
        elig = [n for n in sorted(s.live) if adj[n]]
        x = rng.choice(elig)
        y = rng.choice(sorted(adj[x]))
        ds.append(R.dist(R.knot_graph(s), s.holders[x], s.holders[y]))
        pairs.append((x, y))
        s.birth(x, y)
    return pairs, ds


def ref_blind(seed, P=100):
    rng = random.Random(seed)
    b = R.St(3)
    pairs, ds = [], []
    for k in range(P):
        live = sorted(b.live)
        x = rng.choice(live)
        y = rng.choice([v for v in live if v != x])
        ds.append(R.dist(R.knot_graph(b), b.holders[x], b.holders[y]))
        pairs.append((x, y))
        b.birth(x, y)
    return pairs, ds


def my_tape(seed, menu, P=100, check_states=False):
    e = Engine(3)
    dr = Drawer(e, menu, seed, mode='exact')
    pairs, ds = [], []
    bad_states = 0
    states = 0
    ref = R.St(3) if check_states else None
    for k in range(P):
        if check_states:
            states += 1
            if not same_state(e, ref):
                bad_states += 1
        x, y, src = dr.next_pair()
        ds.append(steps(e.adj, e.holders[x], e.holders[y]))
        pairs.append((x, y))
        e.birth(x, y)
        if check_states:
            ref.birth(x, y)
    if check_states:
        states += 1
        if not same_state(e, ref):
            bad_states += 1
    return pairs, ds, states, bad_states


def same_state(e, s):
    """Classes and F, T partners of every available name agree with the referee's span engine."""
    if sorted(s.live) != e.live:
        return False
    sp = R.Span(s)
    cls = defaultdict(set)
    for n in s.live:
        cls[sp.canon(R._chi(s.holders[n]))].add(n)
    ref_part = sorted((k == 0, tuple(sorted(v))) for k, v in cls.items())
    my_part = sorted((c.key == 0, tuple(sorted(c.names))) for c in e.cls.values())
    if ref_part != my_part:
        return False
    if sp.rank() != e.rank:
        return False
    F, T = ref_menus(s)
    for n in s.live:
        if sorted(F[n]) != e.adj_names(n, 'F'):
            return False
        if sorted(T[n]) != e.adj_names(n, 'T'):
            return False
    # the knot graph
    g = R.knot_graph(s)
    if [set(a) for a in g] != [set(a) for a in e.adj]:
        return False
    return True


def apart(adj, K):
    tot = cnt = mx = 0
    for a in range(K):
        d = {a: 0}
        q = deque([a])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w not in d:
                    d[w] = d[u] + 1
                    q.append(w)
        for b, v in d.items():
            if b > a:
                tot += v
                cnt += 1
                mx = max(mx, v)
    return round(tot / cnt, 3), mx, cnt == K * (K - 1) // 2


if __name__ == '__main__':
    t0 = time.time()
    out = {}
    refj = json.load(open(os.path.join(REF, 'out', 'r1_probe3.json')))
    short = lambda d: sum(1 for v in d if v in (1, 2)) / len(d)
    rows = []
    all_ok = True
    for seed in range(1, 17):
        rp, rd = ref_tape(seed)
        mp, md, states, bad = my_tape(seed, 'FT', check_states=True)
        bp, bd = ref_blind(seed)
        mbp, mbd, _, _ = my_tape(seed, 'blind')
        jr = refj['F or T']['tapes'][seed - 1]
        jd = {int(k): v for k, v in jr['d'].items()}
        row = dict(seed=seed,
                   ft_pairs_equal=(rp == mp), ft_d_equal=(rd == md),
                   ft_d_hist_equal_json=(dict(Counter(md)) == jd),
                   ft_short=round(short(md), 2), json_short=jr['short'],
                   blind_pairs_equal=(bp == mbp), blind_d_equal=(bd == mbd),
                   blind_short=round(short(mbd), 2), json_blind_short=jr['blind_short'],
                   states_checked=states, states_disagree=bad)
        ok = (row['ft_pairs_equal'] and row['ft_d_equal'] and row['ft_d_hist_equal_json'] and
              row['ft_short'] == jr['short'] and row['blind_pairs_equal'] and row['blind_d_equal'] and
              row['blind_short'] == jr['blind_short'] and bad == 0)
        row['ok'] = ok
        all_ok &= ok
        rows.append(row)
        print(row, round(time.time() - t0, 1), flush=True)
    out['probe3_tapes'] = rows
    # growth
    gj = json.load(open(os.path.join(REF, 'out', 'r1_probe3_growth.json')))
    grow = {}
    marks = {25, 50, 100, 200}
    for seed in range(1, 5):
        for menu, lab in (('FT', 'FT'), ('blind', 'blind')):
            e = Engine(3)
            dr = Drawer(e, menu, seed, mode='exact')
            row = {}
            for k in range(1, 201):
                x, y, _ = dr.next_pair()
                e.birth(x, y)
                if k in marks:
                    row[str(k)] = list(apart(e.adj, e.K))
            ref = gj[f'{lab} seed {seed}']
            eq = all(row[m] == ref[m] for m in ref)
            grow[f'{lab} seed {seed}'] = dict(mine=row, equal=eq)
            all_ok &= eq
            print(lab, seed, row, eq, round(time.time() - t0, 1), flush=True)
    out['probe3_growth'] = grow
    out['all_match'] = all_ok
    out['seconds'] = round(time.time() - t0, 1)
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
    print('ALL MATCH' if all_ok else 'MISMATCH', out['seconds'])

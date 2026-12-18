"""Referee R1: my engine against the FLIP-MENU referee's probe (r1_probe3.py, its engine.py) and its JSON outputs.

(1) The 16 F-or-T tapes and 16 blind tapes at 100 births with the probe's own random calls: pair for pair and d for d.
(2) At every state of those F-or-T tapes: my partition into classes (both pivot rules) against the probe's span engine,
    the zero class, and every name's F and T partners.
(3) The probe's steps apart at 25, 50, 100, 200 births (seeds 1..4) against r1_probe3_growth.json.
usage: python -B r_match_probe.py OUT.json
"""
import sys, os, json, random
from collections import Counter, defaultdict, deque
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r_engine import Eng, steps
PROBE = os.path.join(HERE, '..', '..', '..', 'FLIP-MENU-20261218-001', 'referee-R1')
sys.path.insert(1, os.path.join(PROBE, 'code'))
import engine as ref_engine            # the FLIP-MENU referee's engine (not the study's bench)
import r1_probe3 as ref_probe


def my_tape_exact(seed, mode, P, pivot='high', check=False):
    rng = random.Random(seed)
    e = Eng(3, pivot)
    pairs, ds, bad_states = [], [], 0
    st = ref_engine.St(3) if check else None
    for k in range(P):
        if mode == 'blind':
            live = sorted(e.live)
            x = rng.choice(live)
            y = rng.choice([v for v in live if v != x])
        else:
            if check:
                Fr, Tr = ref_probe.menus(st)
                mine_ok = compare_state(e, st, Fr, Tr)
                bad_states += not mine_ok
            elig = [n for n in sorted(e.live) if e.partners(n, 'FT')]
            if not elig:
                break
            x = rng.choice(elig)
            y = rng.choice(sorted(e.partners(x, 'FT')))
        ds.append(steps(e.adj, e.holders[x], e.holders[y]))
        pairs.append((x, y))
        e.birth(x, y)
        if check:
            st.birth(x, y)
    return pairs, ds, bad_states, e


def compare_state(e, st, Fr, Tr):
    sp = ref_engine.Span(st)
    cls = defaultdict(set)
    for n in st.live:
        cls[sp.canon(ref_engine._chi(st.holders[n]))].add(n)
    ref_part = {frozenset(v) for v in cls.values()}
    ref_zero = frozenset(cls.get(0, ()))
    my_part, my_zero = e.partition()
    if ref_part != my_part or ref_zero != my_zero or set(st.live) != set(e.live):
        return False
    if sp.rank() != e.rank:
        return False
    for n in e.live:
        if e.F_part(n) != Fr[n]:
            return False
        if e.partners(n, 'T') != Tr[n]:
            return False
    return True


def mean_apart(e):
    tot = cnt = mx = 0
    for a in range(e.K):
        d = {a: 0}
        q = deque([a])
        while q:
            u = q.popleft()
            for w in e.adj[u]:
                if w not in d:
                    d[w] = d[u] + 1
                    q.append(w)
        for b, v in d.items():
            if b > a:
                tot += v; cnt += 1; mx = max(mx, v)
    return round(tot / cnt, 3), mx


def main():
    out = {}
    pj = json.load(open(os.path.join(PROBE, 'out', 'r1_probe3.json')))
    rows = []
    for seed in range(1, 17):
        # the probe's own loop
        ref_ds, _ = ref_probe.tape(seed, 'FT')
        ref_bd = ref_probe.blind(seed)
        # its pairs: rerun its loop and record them
        rng = random.Random(seed)
        s = ref_engine.St(3)
        ref_pairs = []
        for k in range(100):
            F, T = ref_probe.menus(s)
            adj = {n: F[n] | T[n] for n in s.live}
            elig = [n for n in sorted(s.live) if adj[n]]
            x = rng.choice(elig)
            y = rng.choice(sorted(adj[x]))
            ref_pairs.append((x, y))
            s.birth(x, y)
        mp, md, bad_hi, ehi = my_tape_exact(seed, 'FT', 100, 'high', check=True)
        mp2, md2, _, elo = my_tape_exact(seed, 'FT', 100, 'low')
        bp, bd, _, _ = my_tape_exact(seed, 'blind', 100)
        js = pj['F or T']['tapes'][seed - 1]
        row = dict(seed=seed, ft_pairs=mp == ref_pairs, ft_d=md == ref_ds, low_pivot_same_tape=(mp2 == mp and md2 == md),
                   low_high_partition_end=elo.partition() == ehi.partition(),
                   d_hist_json=dict(sorted(Counter(md).items())) == {int(k): v for k, v in js['d'].items()},
                   blind_d=bd == ref_bd, blind_short=round(sum(1 for v in bd if v in (1, 2)) / 100, 4),
                   blind_short_json=js['blind_short'], states_bad=bad_hi)
        rows.append(row)
        print(row, flush=True)
    out['probe_tapes'] = rows
    out['all_probe_ok'] = all(r['ft_pairs'] and r['ft_d'] and r['low_pivot_same_tape'] and r['low_high_partition_end'] and
                              r['d_hist_json'] and r['blind_d'] and r['states_bad'] == 0 and
                              r['blind_short'] == r['blind_short_json'] for r in rows)
    gj = json.load(open(os.path.join(PROBE, 'out', 'r1_probe3_growth.json')))
    g = {}
    ok = True
    for seed in range(1, 5):
        for mode in ('FT', 'blind'):
            rng = random.Random(seed)
            e = Eng(3)
            row = {}
            for k in range(1, 201):
                if mode == 'FT':
                    elig = [n for n in sorted(e.live) if e.partners(n, 'FT')]
                    x = rng.choice(elig)
                    y = rng.choice(sorted(e.partners(x, 'FT')))
                else:
                    live = sorted(e.live)
                    x = rng.choice(live)
                    y = rng.choice([v for v in live if v != x])
                e.birth(x, y)
                if k in (25, 50, 100, 200):
                    row[str(k)] = list(mean_apart(e))
            ref = gj[f'{mode} seed {seed}']
            same = all(abs(row[k][0] - ref[k][0]) < 1e-9 and row[k][1] == ref[k][1] for k in row)
            ok &= same
            g[f'{mode} seed {seed}'] = dict(mine=row, same_as_json=same)
    out['growth'] = g
    out['growth_ok'] = ok
    print('probe ok', out['all_probe_ok'], 'growth ok', ok)
    json.dump(out, open(sys.argv[1], 'w'), indent=1)


if __name__ == '__main__':
    main()

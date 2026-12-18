"""MEMORY-LIFETIME-20261218-001, added after the freeze (a recorded deviation): at every descendant draw of
three rebuilt runs (branch 1 seeds 1 and 7, branch 2 seed 1; first 800 draws), do all descendant names have a
partner, and does the largest starting part's share of eligible names equal its share of names?  Prints; the
output is kept in out/eligcheck.txt."""
import sys, json
sys.path.insert(0, '.')
import cont
for b, seed in ((1, 1), (1, 7), (2, 1)):
    r = cont.Run(b, seed); r.paying_now = 0
    j = max(range(len(r.start_sizes)), key=lambda i: r.start_sizes[i])
    worst = 0; inel = 0; n = 0; diff = 0.0
    while r.t < 800:
        row = r.draw()
        if not row['descendants']:
            continue
        tot = [0] * len(r.start_sizes); el = [0] * len(r.start_sizes)
        for i in r.descendant_factors():
            adj, deg = r.w.menus()[i][0], r.w.menus()[i][1]
            for x in adj:
                tot[r.start_part[x]] += 1; el[r.start_part[x]] += bool(deg[x])
        k = sum(tot) - sum(el)
        inel += k > 0; worst = max(worst, k); n += 1
        diff = max(diff, abs(el[j] / sum(el) - tot[j] / sum(tot)))
    print('branch', b, 'seed', seed, 'descendant draws', n, 'draws with a descendant name lacking a partner', inel, 'most such names', worst, 'largest gap between eligible share and name share', round(diff, 4))

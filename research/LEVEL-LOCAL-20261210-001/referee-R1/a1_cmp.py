"""Referee: exact comparison of my word counts with the authors' stored a1 (sets from 75, 150) and the emergent-rate win (from 100, 300)."""
import json, glob
mine = {}
for f in glob.glob('research/LEVEL-LOCAL-20261210-001/referee-R1/a1_grid_A*.json'):
    mine.update(json.load(open(f)))
cells = agree = 0; bad = []
for tag, r in mine.items():
    seed = tag.split('_')[1]
    a1 = json.load(open(f'research/LEVEL-LOCAL-20261210-001/out/a1_A_{seed}.json'))['result']
    win = json.load(open(f'research/EMERGENT-RATE-20261210-001/out/win_A_{seed}.json'))['reads']
    for N in ('150', '300', '600', '1200'):
        for s in (75, 100, 150, 300):
            m = r[N] and r[N][f'from {s}']
            src = a1 if s in (75, 150) else win
            t = src.get(N) and src[N]['windows'].get(f'from {s}')
            t = t and t['words']
            if m is None and t is None:
                continue
            cells += 1; agree += m == t
            if m != t: bad.append((tag, N, s, m, t))
    # births per size
    for N in ('150', '300', '600', '1200'):
        assert r[N]['births'] == a1[N]['births'], (tag, N)
print('histories', len(mine), 'cells', cells, 'exactly equal', agree, 'differ', bad[:5])

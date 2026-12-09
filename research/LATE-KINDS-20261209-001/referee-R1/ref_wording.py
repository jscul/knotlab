"""Referee R1, item 5: recompute the finding's quoted numbers from the stored reads and histories (own code).
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_wording.py
"""
import glob, gzip, json, math
from collections import Counter, defaultdict
D = 'research/LATE-KINDS-20261209-001'
med = lambda v: sorted(v)[len(v) // 2] if v else None
out = {}
reps = defaultdict(list); own = Counter(); rb = Counter()
carried = []
for sample in ('big', 'small'):
    for f in sorted(glob.glob(f'{D}/out/read_{sample}_*_*.json')):
        r = json.load(open(f)); arm = r['arm']
        reads = r['reads']
        for N, rd in reads.items():
            N = int(N)
            for x in rd['kinds']:
                if x['family'] != 'held':
                    continue
                lo = min(x['set'])
                if lo >= 10:
                    own[(arm, 'sets lo>=10')] += 1; own[(arm, 'own lo>=10')] += x['kind_own']
                elif N == 1200:
                    own[(arm, '1200 sets lo<10')] += 1; own[(arm, '1200 own lo<10')] += x['kind_own']
                if N == 1200:
                    own[(arm, '1200 sets')] += 1
                if x.get('representative'):
                    reps[arm].append((sample, r['seed'], N, x))
            # carried representatives: same representative set at N/2
            if str(N // 2) in reads:
                prev = {tuple(x['set']): x for x in reads[str(N // 2)]['kinds'] if x.get('representative')}
                for x in rd['kinds']:
                    if x.get('representative') and tuple(x['set']) in prev:
                        carried.append((arm, N, x['cause old first']['knots'], prev[tuple(x['set'])]['cause old first']['knots']))
out['own'] = {f'{k[0]} {k[1]}': v for k, v in own.items()}
for arm, v in reps.items():
    late = [t for t in v if min(t[3]['set']) >= math.ceil(t[2] / 16)]
    ratios = [t[3]['m_star'] / min(t[3]['set']) for t in v if min(t[3]['set']) >= 10]
    out[f'{arm} reps'] = {'all': len(v), 'big': sum(1 for t in v if t[0] == 'big'),
                          'reach back 0 share (all)': sum(1 for t in v if t[3]['reach_back'] == 0) / len(v),
                          'reach back 0 share (big)': sum(1 for t in v if t[0] == 'big' and t[3]['reach_back'] == 0) / max(1, sum(1 for t in v if t[0] == 'big')),
                          'late16 reps (big)': sum(1 for t in late if t[0] == 'big'),
                          'late16 reach back distribution (big)': dict(Counter(t[3]['reach_back'] for t in late if t[0] == 'big')),
                          'max reach back': max(t[3]['reach_back'] for t in v),
                          'm*/oldest for oldest>=10: min, 5%, median': [min(ratios), sorted(ratios)[len(ratios) // 20], med(ratios)] if ratios else None,
                          'oldest - m* max (oldest>=10)': max((min(t[3]['set']) - t[3]['m_star'] for t in v if min(t[3]['set']) >= 10), default=None)}
# carried causes: same size?
c = defaultdict(list)
for arm, N, now, before in carried:
    c[(arm, N)].append((now, before))
out['carried representative causes (median now, median before, share equal)'] = {
    f'{k[0]} {k[1]}': [med([a for a, b in v]), med([b for a, b in v]), sum(1 for a, b in v if a == b) / len(v), len(v)] for k, v in c.items()}
# sets on names >= 150 at 1200 readable at 600, new; histories gaining a new pinned parity wholly on names >= 150
new150 = Counter(); hist150 = 0
for f in sorted(glob.glob(f'{D}/out/read_big_A_*.json')):
    r = json.load(open(f)); rd = r['reads']['1200']; prev = r['reads']['600']
    before = {(tuple(sorted(x['pair'])), x['class']) for x in prev['kinds'] if x['family'] == 'held'}
    got = False
    by = defaultdict(list)
    for x in rd['kinds']:
        if x['family'] != 'held':
            continue
        by[(tuple(sorted(x['pair'])), x['class'])].append(x)
        if min(x['set']) >= 150 and 'kind_before' in x:
            new150['readable'] += 1; new150['new'] += not x['kind_before']
    for k, xs in by.items():
        if any(min(x['set']) >= 150 for x in xs) and not any(x.get('kind_before') for x in xs):
            got = True
    hist150 += got
out['sets >=150 at 1200 readable at 600 / new'] = dict(new150)
out['histories with a new pinned parity wholly on names >=150 at 1200'] = hist150
# gate: old offers by youngest band (all names in the older half: youngest band >= 1)
g = Counter()
for p in sorted(glob.glob(f'{D}/histories/*.json.gz')):
    arm = p.split('/')[-1].split('_')[0]
    h = json.loads(gzip.decompress(open(p, 'rb').read()))
    for row in h['offers']:
        if row[0] != 'old':
            continue
        ok, young, old, cnt = (row[1], row[4], row[5], row[6]) if len(row) == 7 else (row[1], row[2], row[3], row[4])
        for k in (f'{arm} youngest>=1' if young >= 1 else f'{arm} youngest 0', f'{arm} oldest>=4' if old >= 4 else f'{arm} oldest<4'):
            g[(k, 'n')] += cnt; g[(k, 'r')] += cnt * (1 - int(ok))
out['gate shares'] = {k: round(g[(k, 'r')] / g[(k, 'n')], 3) for k in sorted({k for k, _ in g})}
json.dump(out, open(f'{D}/referee-R1/ref_wording.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))

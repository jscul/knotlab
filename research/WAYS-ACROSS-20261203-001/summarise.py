"""summarise.py: the predictions of README.md read against a.json, b.json and towers.json.  WAYS-ACROSS-20261203-001.
Writes summary.json."""
import json, gzip, collections
from math import comb, tan, pi
from pathlib import Path
HERE = Path(__file__).resolve().parent
A = json.load(gzip.open(HERE / 'a.json.gz', 'rt')); B = json.load(open(HERE / 'b.json')); B32 = json.load(open(HERE / 'b_round32.json')); T = json.load(open(HERE / 'towers.json'))
S = {}
read = [r for r in A if 'not reached' not in r]
S['stages read'] = len(read); S['stages not reached'] = [(r['start'], r['law'], r['round'], r['not reached']) for r in A if 'not reached' in r]

# P1
p1 = collections.defaultdict(lambda: [0, 0, 0])
for r in read:
    k = (r['law'], r['row']); bad = r['p1']['knots whose holder steps differ from their round']
    p1[k][0] += 1; p1[k][1] += (bad > 0); p1[k][2] += bad
S['P1 stages, stages with a knot off its round, knots off, by law and row'] = {f'{a} {b}': v for (a, b), v in sorted(p1.items())}
S['P1 L1 first knot off its round'] = [(r['start'], r['round'], r['p1']['first']) for r in read if r['law'] == 'L1' and r['p1']['first']][:6]

# P2
p2 = collections.Counter((r['law'], r['row'], r.get('P2 every extra member, every e')) for r in read if r['m'])
S['P2 stages by law, row, exact match'] = {f'{a} {b} {c}': n for (a, b, c), n in sorted(p2.items(), key=str)}

# P3 exact ratio at m = 3 from the formula, and the limit
def ratio(m, s, e):
    N = 1 + comb(e + m - 2, m - 1); F = comb(s + m - 1, m - 1) - comb(s - e + m - 1, m - 1) + m - 1
    return F / N
S['P3 m = 3, share 1/90: exact ratio at (s, e)'] = {f'{s},{e}': round(ratio(3, s, e), 2) for s, e in ((90, 1), (900, 10), (9000, 100), (90000, 1000))}
S['P3 m = 3, limit at share 1/90 (2/a - 1)'] = 179
S['P3 rods at one degree, cot(a/2)'] = round(1 / tan(pi / 360), 2)
S['P3 rods in shares of the pole-to-equator distance, d = 3, (d - 1)(2/pi)/a at a = 1/90'] = round(2 * (2 / pi) * 90, 2)
S['P3 m = 4, share 1/10: exact ratio at s = 1000, e = 100 (fixed-share limit 271; leading term 3/a^2 = 300)'] = round(ratio(4, 1000, 100), 1)

# P4 balanced sources, at the largest round of each start (L0)
p4 = {}
for r in read:
    if r['law'] != 'L0' or r['row'] not in ('row 1', 'row 2', 'five mutually sharing'):
        continue
    for nm, v in r['sources'].items():
        if nm.startswith('balanced'):
            nf = v['near, far, widest by e']
            p4.setdefault((r['row'], r['round']), set()).add(tuple(round(f / n, 3) for e, n, f, w in nf[1:7]))
S['P4 balanced source F/N at e = 1..6 (L0), by row and round'] = {f'{a} round {b}': sorted(v) for (a, b), v in sorted(p4.items())}
S['P4 limit m/C(2m-2, m-1)'] = {3: 3 / comb(4, 2), 4: 4 / comb(6, 3), 5: 5 / comb(8, 4)}
p4x = {}
for r in read:
    if r['law'] != 'L0' or r['row'] not in ('row 1', 'row 2', 'five mutually sharing'):
        continue
    for nm, v in r['sources'].items():
        if nm.startswith('pure sum') or (nm.startswith('extra') and 'holder' not in nm):
            nf = v['near, far, widest by e']; s = r['round'] - 1
            p4x.setdefault((r['row'], r['round'], nm.split()[0]), set()).add(tuple(round(f / n * (e / s) ** ((r['m'] or 3) - 2), 3) for e, n, f, w in nf[2:12:3]))
S['P4 corner sources: F/N x (e/s)^(m - 2) at e = 2, 5, 8, 11 (tends to m - 1)'] = {f'{a} round {b} {c}': sorted(v) for (a, b, c), v in sorted(p4x.items())}

# P5
p5 = collections.Counter()
for r in read:
    if r['law'] == 'L0':
        for k, n in r['P5 holder minus twice witnessed, by witnessed steps'].items():
            w, d = map(int, k.split(':'))
            p5[d] += n
S['P5 holder minus twice witnessed, over every extra source and member (L0)'] = dict(sorted(p5.items()))
p5b = collections.Counter()
for r in read:
    if r['law'] == 'L0':
        for k, n in r['P5 holder minus twice witnessed, by witnessed steps'].items():
            w, d = map(int, k.split(':'))
            if d != 0:
                p5b[(r['row'], w == r['round'] + 1 or w, d)] += n
S['P5 the departures (row, witnessed steps, difference): count'] = {str(k): v for k, v in sorted(p5b.items(), key=str)[:20]}

# P6
p6 = collections.defaultdict(lambda: [0, 0, []])
for r in read:
    k = (r['law'], r['row']); a, b = r['P6 parts read from an end: near = far = e + 1']
    p6[k][0] += a; p6[k][1] += b; p6[k][2].append(r['parts'])
S['P6 ends with near = far = e + 1, ends read, parts per stage'] = {f'{a} {b}': [v[0], v[1], sorted(set(v[2]))] for (a, b), v in sorted(p6.items())}

# P7 rows 3 and 4 from an extra member
p7 = {}
for r in read:
    if r['row'] in ('row 3', 'row 4') and r['law'] == 'L0':
        for nm, v in r['sources'].items():
            if nm.startswith('extra') and 'holder' not in nm:
                s = r['round'] - 1; pr = v['profile']
                p7.setdefault((r['row'], r['round']), set()).add((tuple(pr[:8]), tuple(round(f / n * e / s, 3) for e, n, f, w in v['near, far, widest by e'][2:12:3])))
S['P7 rows 3, 4 (L0): count at exactly k from an extra, and F/N x e/s at e = 2, 5, 8, 11 (tends to 2)'] = {f'{a} round {b}': sorted(v) for (a, b), v in sorted(p7.items())}

# added after the close consultation: m read from the stage, not supplied: the degree of the count at exactly k steps
# from an extra member (k = 1 .. s + 1; the least d whose d-th differences are constant and nonzero), plus two
def degree(seq):
    v = list(seq)
    for d in range(len(v)):
        if len(v) >= 2 and len(set(v)) == 1 and v[0] != 0:
            return d
        v = [v[i + 1] - v[i] for i in range(len(v) - 1)]
        if not v:
            return None
    return None
mest = collections.Counter()
for r in read:
    for nm, v in r['sources'].items():
        if nm.startswith('extra') and 'holder' not in nm:
            pr = v['profile']; s_ = r['round'] - 1
            d = degree(pr[1:s_ + 2]) if s_ >= 3 else None
            mest[(r['law'], r['row'], r['m'], None if d is None else d + 2, r['parts'] == 1)] += 1
S['m read from the stage (law, row, m supplied, m read = degree + 2, one part): extra sources'] = {str(k): n for k, n in sorted(mest.items(), key=str)}
# the widest window against the farthest
ww = collections.Counter()
for r in read:
    if r['law'] != 'L0' or not r['m']:
        continue
    m = r['m']
    for nm, v in r['sources'].items():
        if nm.startswith('extra') and 'holder' not in nm:
            nf = v['near, far, widest by e']
            for e, n, f, w in nf[1:-1]:
                ww[(w == nf[e + 1][2] - (m - 1)) if e + 1 < len(nf) else None] += 1
S['widest window W(e) = F(e + 1) - (m - 1), extra sources, L0, rows 1, 2 and five-knot (True: holds)'] = {str(k): n for k, n in ww.items()}
S['P3 exact fixed-share limit (1 - (1 - a)^(m - 1))/a^(m - 1)'] = {'m = 3, a = 1/90': round((1 - (1 - 1/90) ** 2) / (1/90) ** 2, 2), 'm = 4, a = 1/10': round((1 - 0.9 ** 3) / 0.001, 1)}
S['P3 m = 3 at the share 1/90 where it is a whole number of steps: s = 90, 180, 270'] = {s_: round(ratio(3, s_, s_ // 90), 2) for s_ in (90, 180, 270, 900)}

S['Part B'] = B; S['Part B, first run (four-chain roster at round 32)'] = B32
S['Part C'] = T
json.dump(S, open(HERE / 'summary.json', 'w'), indent=1, default=str)
for k, v in S.items():
    if not k.startswith('Part'):
        print(k, '::', json.dumps(v, default=str)[:900])

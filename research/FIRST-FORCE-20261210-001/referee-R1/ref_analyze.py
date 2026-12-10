"""Referee R1: checks and comparisons from the own reader's removers (ref_*.json) and the regrown histories (hist_*.json).
Does not import the authors' modules; reads their out/ff_*.json only to compare.
  .venv/bin/python -B research/FIRST-FORCE-20261210-001/referee-R1/ref_analyze.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent
FF = HERE.parent / 'out'
SEEDFILES = {'A': ['ref_A_part1.json', 'ref_A_part2.json'], 'walk': ['ref_walk.json']}
HISTFILES = {'A': ['hist_A_part1.json', 'hist_A_part2.json'], 'walk': ['hist_walk.json']}


class Hist:
    def __init__(self, start, acc):
        self.start = [tuple(k) for k in start]
        self.acc = [tuple(k) for k in acc]
        self.born = {}
        seen = {v for k in self.start for v in k}
        for i, k in enumerate(self.acc, 1):
            for v in k:
                if v not in seen:
                    self.born[v] = i
                    seen.add(v)
        self.fresh = {i for i in range(1, len(self.acc) + 1) if any(self.born.get(v) == i for v in self.acc[i - 1])}
        self.old = [i for i in range(1, len(self.acc) + 1) if i not in self.fresh]
        self.inc = defaultdict(list)                      # name -> [(birth of knot, knot)], start knots at 0
        for k in self.start:
            for v in k:
                self.inc[v].append((0, k))
        for i, k in enumerate(self.acc, 1):
            for v in k:
                self.inc[v].append((i, k))

    def distance(self, i, S, k):
        """Bond distance from S to the nearest name of knot k on the knots written before birth i."""
        target = set(k)
        if target & set(S):
            return 0
        dist = {v: 0 for v in S}
        front = list(S)
        lvl = 0
        while front:
            lvl += 1
            nxt = []
            for u in front:
                for j, kk in self.inc[u]:
                    if j >= i:
                        break
                    for w in kk:
                        if w not in dist:
                            dist[w] = lvl
                            if w in target:
                                return lvl
                            nxt.append(w)
            front = nxt
        return 99

    def describe(self, i, order):
        k = self.acc[i - 1]
        pin, tri = set(order[:2]), set(order[2:])
        S = set(order)
        res = False
        for n in k:
            b = self.born.get(n)
            if b is not None and b < i:
                cnt = sum(1 for j, _ in self.inc[n] if j < i)
                if cnt == 1:
                    par = set(self.acc[b - 1]) - {n}
                    if not ((set(k) - {n}) & par):
                        res = True
        return {'birth': i, 'held': len(set(k) & S), 'pin': len(set(k) & pin), 'triple': len(set(k) & tri),
                'both_pin': pin <= set(k), 'distance': self.distance(i, order, k), 'resolvent': res,
                'fresh': i in self.fresh}


def shares(ws):
    n = len(ws)
    if not n:
        return {'n': 0}
    f = lambda c: round(sum(1 for w in ws if c(w)) / n, 4)   # noqa: E731
    return {'n': n, 'distance 0': f(lambda w: w['distance'] == 0), 'distance 1': f(lambda w: w['distance'] == 1),
            'distance 2+': f(lambda w: w['distance'] >= 2), 'pin name': f(lambda w: w['pin'] > 0),
            'both pin names': f(lambda w: w['both_pin']), 'triple name': f(lambda w: w['triple'] > 0),
            'resolvent': f(lambda w: w['resolvent']), 'fresh': f(lambda w: w['fresh']),
            'two names of the set': f(lambda w: w['held'] >= 2)}


def boot(groups, rng, draws=2000):
    """groups: {seed: (a_list_of_0/1, b_list_of_0/1)}; pooled share a, b, a-b, a/b with percentile intervals over histories."""
    hs = [v for v in groups.values() if v[0] and v[1]]
    A = sum(sum(x[0]) for x in hs) / sum(len(x[0]) for x in hs)
    B = sum(sum(x[1]) for x in hs) / sum(len(x[1]) for x in hs)
    d, r = [], []
    for _ in range(draws):
        smp = [hs[rng.randrange(len(hs))] for _ in hs]
        a = sum(sum(x[0]) for x in smp) / sum(len(x[0]) for x in smp)
        b = sum(sum(x[1]) for x in smp) / sum(len(x[1]) for x in smp)
        d.append(a - b)
        r.append(a / b if b else float('inf'))
    d.sort(); r.sort()
    lo, hi = int(0.025 * draws), int(0.975 * draws) - 1
    return {'histories': len(hs), 'a': round(A, 4), 'b': round(B, 4), 'diff': round(A - B, 4),
            'diff_95': [round(d[lo], 3), round(d[hi], 3)], 'ratio': round(A / B, 2) if B else None,
            'ratio_95': [round(r[lo], 2), round(r[hi], 2)] if B else None}


def losing_form(missing):
    """Is the missing set {pin relation r on positions 0,1} x {parity c on positions (0,2,3,4)}? Return (r, c) or None."""
    ws = [tuple(int(ch) for ch in w) for w in missing]
    rs = {w[0] ^ w[1] for w in ws}
    cs = {w[0] ^ w[2] ^ w[3] ^ w[4] for w in ws}
    if len(ws) == 8 and len(rs) == 1 and len(cs) == 1:
        return rs.pop(), cs.pop()
    return None


def main():
    rng = random.Random(7)
    res = {}
    for law in ('A', 'walk'):
        recs = []
        for f in SEEDFILES[law]:
            p = HERE / 'out' / f
            if p.exists():
                recs += json.loads(p.read_text())
        H = {}
        for f in HISTFILES[law]:
            p = HERE / 'out' / f
            if p.exists():
                H.update(json.loads(p.read_text()))
        theirs = {}
        for f in FF.glob(f'ff_{law}_*.json'):
            for r in json.loads(f.read_text()):
                for s in r['sets']:
                    theirs[(r['seed'], tuple(s['relation']), tuple(s['set']))] = s
        chk = Counter()
        rows = []          # one per founding member (all, uncapped)
        for r in recs:
            sd = r['seed']
            if str(sd) not in H:
                continue
            h = Hist(H[str(sd)]['start'], H[str(sd)]['acc'])
            for s in r['sets']:
                order = s['order']
                full = {''.join(map(str, (a, b, c, d, e))) for a in (0, 1) for b in (0, 1) for c in (0, 1) for d in (0, 1) for e in (0, 1)}
                missing = sorted(full - set(s['final']))
                chk['sets'] += 1
                chk['w0 == 32'] += s['w0'] == 32
                chk['24 words at the making birth'] += len(s['final']) == 24
                chk['same words at 650 births'] += s['final'] == s['end650']
                lf = losing_form(missing)
                chk['missing words are the 8 losing words (pin x parity with the first pin name)'] += lf is not None
                if lf is not None:
                    chk['pin code relation[2] equals (a xor b) on the missing words (1 = unequal pin)'] += lf[0] == s['relation'][2]
                removed = [w for _, ws in s['events'] for w in ws]
                chk['removed words are exactly the missing words'] += sorted(removed) == missing
                comp = lambda w: ''.join('1' if ch == '0' else '0' for ch in w)   # noqa: E731
                chk['every removal closed under complement'] += all(set(ws) == {comp(w) for w in ws} for _, ws in s['events'])
                births = [b for b, _ in s['events']]
                chk['last removal at the making birth'] += bool(births) and births[-1] == s['made_at']
                chk['first forced == making birth'] += s['first_forced'] == s['made_at']
                if s['first_forced'] < s['made_at']:
                    chk['first forced < making birth; first forced birth is a removal of this set'] += s['first_forced'] in births
                    chk['first forced < making birth'] += 1
                rem = [dict(h.describe(b, order), lost=len(ws), rank=j + 1, of=len(births)) for j, (b, ws) in enumerate(s['events'])]
                for x in rem:
                    if x['held'] >= 3:
                        chk['a remover holding 3 names of the set (impossible)'] += 1
                    if x['both_pin'] and lf is not None and lf[0] == 1:
                        chk['a remover holding both pin names under an unequal pin (impossible)'] += 1
                    if x['fresh']:
                        k = h.acc[x['birth'] - 1]
                        nb = [v for v in k if h.born.get(v) == x['birth']]
                        chk['fresh-birth removers'] += 1
                        chk['fresh-birth remover whose newborn is in the set'] += bool(set(nb) & set(order))
                        chk['fresh-birth remover that is the set\'s first change'] += x['rank'] == 1
                last = births[-1] if births else None
                before = [i for i in h.old if i < last and i not in births][-2:]
                after = [i for i in h.old if i > last and i not in births][:2]
                c1 = [h.describe(i, order) for i in before + after]
                c2 = []
                for x in rem:
                    b = x['birth']
                    bb = [i for i in h.old if i < b and i not in births][-2:]
                    aa = [i for i in h.old if i > b and i not in births][:2]
                    c2.append([h.describe(i, order) for i in bb + aa])
                c3 = []
                for x in rem:
                    b = x['birth']
                    c3.append([h.describe(i, order) for i in h.old if abs(i - b) <= 10 and i != b and i not in births])
                key = (sd, tuple(s['relation']), tuple(s['set']))
                t = theirs.get(key)
                if t is not None:
                    chk['sets also read by the authors'] += 1
                    chk['authors: same removers and words lost'] += [(x['birth'], x['lost']) for x in t['removers']] == [(x['birth'], x['lost']) for x in rem]
                    same = all(x['distance'] == y['distance'] and (x['pin_names'] > 0) == (y['pin'] > 0) and x['triple_names'] == y['triple']
                               and x['both_pin_names'] == y['both_pin'] and x['resolvent_route'] == y['resolvent'] and x['fresh'] == y['fresh']
                               for x, y in zip(t['removers'], rem))
                    chk['authors: same remover features'] += same
                    samec = [x['birth'] for x in t['matched_non_removers']] == [y['birth'] for y in c1] and all(
                        x['distance'] == y['distance'] and x['pin_names'] == y['pin'] and x['triple_names'] == y['triple']
                        and x['resolvent_route'] == y['resolvent'] for x, y in zip(t['matched_non_removers'], c1))
                    chk['authors: same matched non-removers and features'] += samec
                rows.append({'seed': sd, 'relation': tuple(s['relation']), 'set': tuple(s['set']), 'made_at': s['made_at'],
                             'first_event': births[0] if births else None, 'rem': rem, 'c1': c1, 'c2': c2, 'c3': c3,
                             'read_by_authors': t is not None, 'pin_equal': lf is not None and lf[0] == 0})
        out = {'checks': dict(chk), 'founding_members': len(rows),
               'relations': len({(x['seed'], x['relation']) for x in rows}), 'histories': len({x['seed'] for x in rows})}

        def tables(R, tag):
            last = [x['rem'][-1] for x in R if x['rem']]
            allr = [w for x in R for w in x['rem']]
            allr_old = [w for w in allr if not w['fresh']]
            c1 = [w for x in R for w in x['c1']]
            c2 = [w for x in R for ws in x['c2'] for w in ws]
            c2_old = [w for x in R for y, ws in zip(x['rem'], x['c2']) if not y['fresh'] for w in ws]
            c3 = [w for x in R for ws in x['c3'] for w in ws]
            t = {'removers per set': dict(sorted(Counter(len(x['rem']) for x in R).items())),
                 'words taken by the last remover': dict(sorted(Counter(x['rem'][-1]['lost'] for x in R if x['rem']).items())),
                 'last removers': shares(last), 'all removers': shares(allr), 'all removers, old writes only': shares(allr_old),
                 'C1 authors control (around the last remover)': shares(c1),
                 'C2 control around each remover': shares(c2), 'C3 all old writes within 10 births of each remover': shares(c3)}
            byrank = {}
            for j in (1, 2, 3, 4):
                rr_ = [w for x in R for w in x['rem'] if w['rank'] == j and not w['fresh']]
                cc_ = [w for x in R for y, ws in zip(x['rem'], x['c2']) if y['rank'] == j and not y['fresh'] for w in ws]
                if rr_:
                    byrank[str(j)] = {'removers d0': shares(rr_)['distance 0'], 'n': len(rr_), 'C2 d0': shares(cc_)['distance 0'],
                                      'median birth': sorted(w['birth'] for w in rr_)[len(rr_) // 2]}
            t['distance 0 by remover rank (old writes; C2 control)'] = byrank
            bins = [(0, 150), (150, 300), (300, 450), (450, 651)]
            byb = {}
            for lo, hi in bins:
                rr_ = [w for w in allr_old if lo <= w['birth'] < hi]
                cc_ = [w for x in R for y, ws in zip(x['rem'], x['c2']) if not y['fresh'] and lo <= y['birth'] < hi for w in ws]
                if rr_:
                    byb[f'{lo}-{hi - 1}'] = {'n removers': len(rr_), 'removers d0': shares(rr_)['distance 0'], 'C2 d0': shares(cc_)['distance 0']}
            t['distance 0 by birth of the remover (old writes; C2)'] = byb
            g = defaultdict(lambda: ([], []))
            for x in R:
                if x['rem']:
                    g[x['seed']][0].append(int(x['rem'][-1]['distance'] == 0))
                for w in x['c1']:
                    g[x['seed']][1].append(int(w['distance'] == 0))
            t['boot: last remover vs C1'] = boot(g, rng)
            g = defaultdict(lambda: ([], []))
            for x in R:
                for w in x['rem']:
                    g[x['seed']][0].append(int(w['distance'] == 0))
                for w in x['c1']:
                    g[x['seed']][1].append(int(w['distance'] == 0))
            t['boot: all removers vs C1 (the finding headline)'] = boot(g, rng)
            g = defaultdict(lambda: ([], []))
            for x in R:
                for y, ws in zip(x['rem'], x['c2']):
                    if y['fresh']:
                        continue
                    g[x['seed']][0].append(int(y['distance'] == 0))
                    for w in ws:
                        g[x['seed']][1].append(int(w['distance'] == 0))
            t['boot: all removers (old writes) vs C2 (matched to each remover)'] = boot(g, rng)
            g = defaultdict(lambda: ([], []))
            for x in R:
                for y, ws in zip(x['rem'], x['c3']):
                    if y['fresh']:
                        continue
                    g[x['seed']][0].append(int(y['distance'] == 0))
                    for w in ws:
                        g[x['seed']][1].append(int(w['distance'] == 0))
            t['boot: all removers (old writes) vs C3 (window of 10)'] = boot(g, rng)
            # by relation (each relation once; the last remover is the making write, shared by its founding members)
            rel = defaultdict(list)
            for x in R:
                if x['rem']:
                    rel[(x['seed'], x['relation'])].append(x)
            mean_d0 = sum(sum(m['rem'][-1]['distance'] == 0 for m in ms) / len(ms) for ms in rel.values()) / len(rel)
            any_d0 = sum(any(m['rem'][-1]['distance'] == 0 for m in ms) for ms in rel.values()) / len(rel)
            mean_d2 = sum(sum(m['rem'][-1]['distance'] >= 2 for m in ms) / len(ms) for ms in rel.values()) / len(rel)
            founder = []
            for ms in rel.values():
                fm = min(ms, key=lambda m: (m['first_event'], m['set']))
                founder.append(fm['rem'][-1]['lost'])
            t['by relation'] = {'relations': len(rel), 'distance 0 (mean over members)': round(mean_d0, 4),
                                'distance 0 (any member)': round(any_d0, 4), 'distance 2+ (mean over members)': round(mean_d2, 4),
                                'founder last remover took 2 words': round(sum(1 for v in founder if v == 2) / len(founder), 4),
                                'founder last remover took 8 words': round(sum(1 for v in founder if v == 8) / len(founder), 4)}
            # one making write per relation: distinct (seed, birth)
            dw = {}
            for x in R:
                if x['rem']:
                    dw.setdefault((x['seed'], x['rem'][-1]['birth']), x['rem'][-1])
            t['last removers by distinct write'] = shares(list(dw.values()))
            # both pin names under equal pins only
            t['removers holding both pin names: under equal pins / all'] = [
                sum(1 for x in R for w in x['rem'] if w['both_pin'] and x['pin_equal']), sum(1 for x in R for w in x['rem'] if w['both_pin'])]
            return t

        if not rows:
            continue
        out['all founding members (uncapped)'] = tables(rows, 'all')
        out['the authors\' capped sample'] = tables([x for x in rows if x['read_by_authors']], 'capped')
        res[law] = out
        print(law, json.dumps(out['checks']), flush=True)
    (HERE / 'ref_analysis.json').write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()

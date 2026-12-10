"""Referee R1, Part 1: recount from the late-kinds study's stored reads with my own code (no import of the authors').
Per history and size: relations (distinct kind events under held pins), their GF(2) rank per pin, kind sets, forced
pinned parities and kind events from the tally, least-name witnesses, old writes, new relations; pin-by-pin check of
kind events <= forced-parity events; pooled ratios per doubling with my own bootstrap (seed 7, 4000 draws), medians and
leave-k-out. Writes part1.json beside this file."""
from collections import defaultdict
from pathlib import Path
import gzip, json, math, random, statistics, sys

ROOT = Path(__file__).resolve().parents[3]
LK = ROOT / 'research/LATE-KINDS-20261209-001'
OUT = Path(__file__).resolve().parent / 'part1.json'
SIZES = ['150', '300', '600', '1200']


def gf2_rank(rows):
    piv = {}
    r = 0
    for v in rows:
        while v:
            hb = v.bit_length() - 1
            if hb in piv:
                v ^= piv[hb]
            else:
                piv[hb] = v; r += 1; break
    return r


def stage_prefix(start, acc, N):
    names = set(x for k in start for x in k)
    for i, k in enumerate(acc):
        if len(names | set(k)) > N:
            return i, names
        names |= set(k)
    return None, None


def old_write_count(start, acc, births):
    names = set(x for k in start for x in k)
    c = 0
    for k in acc[:births]:
        if set(k) <= names:
            c += 1
        names.update(k)
    return c


def one(arm, path):
    d = json.loads(path.read_text())
    h = json.loads(gzip.open(LK / f"histories/{arm}_{d['seed']}.json.gz").read())
    start, acc = [tuple(k) for k in h['start']], [tuple(k) for k in h['accepted']]
    row = {'seed': d['seed'], 'sizes': {}}
    prev = None
    for N in SIZES:
        r = d['reads'].get(N)
        if r is None:
            continue
        b, names = stage_prefix(start, acc, int(N))
        assert b == r['births'], (arm, d['seed'], N, b, r['births'])
        held = [k for k in r['kinds'] if k['family'] == 'held']
        events = set(tuple(k['event']) for k in held)
        sets = set(tuple(sorted(k['set'])) for k in held)
        pins = defaultdict(list)
        for e in events:
            pins[(e[0], e[1], e[2])].append(e[3:])
        rk = 0
        for pin, trips in pins.items():
            lab = {}
            vecs = []
            for t in trips:
                v = 0
                for c in t:
                    v |= 1 << lab.setdefault(c, len(lab))
                vecs.append(v)
            rk += gf2_rank(vecs)
        forced = kev = pinreads = 0
        for key, t in r['tally'].items():
            if key.split()[0] == 'held':
                forced += t[3]; kev += t[5]; pinreads += t[0]
        # pin by pin, from the stored pin rows (fields: family,a,b,rel,forced,tied,events,kind_events,...)
        viol = sum(1 for p in r['pins'] if p[0] == 'held' and p[7] > p[6])
        held_pin_events = sum(p[6] for p in r['pins'] if p[0] == 'held')
        least = sum(1 for e in events if tuple(sorted((e[0], e[1]) + tuple(e[3:]))) in sets)
        # kinds per event: how many kind sets a relation carries
        row['sizes'][N] = dict(names=r['names'], knots=r['knots'], held_pins=r['held_pins'], births=r['births'],
                               old_writes=old_write_count(start, acc, r['births']), relations=len(events),
                               kind_events_tally=kev, rank=rk, kind_sets=len(sets), forced=forced,
                               forced_from_pin_rows=held_pin_events, pin_violations=viol, least=least,
                               new=len(events - prev) if prev is not None else None, pin_reads=pinreads,
                               stage_names=len(names))
        prev = events
    return row


def ratio(rows, q, a, b, rng, draws=4000):
    pr = [(r['sizes'][a][q], r['sizes'][b][q]) for r in rows if a in r['sizes'] and b in r['sizes']]
    s1, s2 = sum(x for x, _ in pr), sum(y for _, y in pr)
    bs = []
    for _ in range(draws):
        idx = [rng.randrange(len(pr)) for _ in pr]
        x = sum(pr[i][0] for i in idx); y = sum(pr[i][1] for i in idx)
        if x:
            bs.append(y / x)
    bs.sort()
    out = {'n': len(pr), 'pooled': s2 / s1 if s1 else None,
           'ci': [bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]] if bs else None,
           'median': statistics.median([y / x for x, y in pr if x]) if any(x for x, _ in pr) else None}
    if q == 'relations':
        order = sorted(range(len(pr)), key=lambda i: pr[i][1], reverse=True)
        for k in (1, 3, 5):
            keep = [pr[i] for i in order[k:]]
            sx = sum(x for x, _ in keep)
            out[f'drop{k}'] = sum(y for _, y in keep) / sx if sx else None
    return out


def main():
    rng = random.Random(7)
    res = {}
    for arm in 'AWDT':
        rows = [one(arm, p) for p in sorted(LK.glob(f'out/read_big_{arm}_*.json'))]
        means = {}
        for N in SIZES:
            rs = [r['sizes'][N] for r in rows if N in r['sizes']]
            m = {q: sum(x[q] for x in rs) / len(rs) for q in rs[0] if q != 'new' or N != '150'}
            m['histories'] = len(rs)
            m['kind_share'] = sum(x['relations'] for x in rs) / max(1, sum(x['forced'] for x in rs))
            m['forced_per_held_pin'] = sum(x['forced'] for x in rs) / sum(x['held_pins'] for x in rs)
            m['relations_per_100_knots'] = 100 * sum(x['relations'] for x in rs) / sum(x['knots'] for x in rs)
            m['rank_over_relations'] = sum(x['rank'] for x in rs) / max(1, sum(x['relations'] for x in rs))
            m['least_over_relations'] = sum(x['least'] for x in rs) / max(1, sum(x['relations'] for x in rs))
            m['tally_mismatch'] = sum(1 for x in rs if x['relations'] != x['kind_events_tally'])
            m['pin_row_forced_mismatch'] = sum(1 for x in rs if x['forced'] != x['forced_from_pin_rows'])
            m['pin_violations'] = sum(x['pin_violations'] for x in rs)
            means[N] = m
        dbl = {}
        for a, b in zip(SIZES, SIZES[1:]):
            dbl[f'{a}->{b}'] = {q: ratio(rows, q, a, b, rng) for q in ('relations', 'rank', 'kind_sets', 'forced', 'knots', 'least', 'names')}
            pr = [(r['sizes'][a]['relations'], r['sizes'][b]['relations'], r['sizes'][a]['names'], r['sizes'][b]['names'])
                  for r in rows if a in r['sizes'] and b in r['sizes']]
            s1, s2 = sum(p[0] for p in pr), sum(p[1] for p in pr)
            n1, n2 = sum(p[2] for p in pr), sum(p[3] for p in pr)
            dbl[f'{a}->{b}']['local_exponent_in_names'] = math.log(s2 / s1) / math.log(n2 / n1) if s1 else None
        res[arm] = {'histories': len(rows), 'means': means, 'doublings': dbl,
                    'per_history': rows}
    OUT.write_text(json.dumps(res, indent=1, default=float) + '\n')
    for arm in 'AWDT':
        print('==', arm, res[arm]['histories'])
        for N, m in res[arm]['means'].items():
            print(N, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()})
        for k, v in res[arm]['doublings'].items():
            print(k, {q: ({kk: (round(vv, 3) if isinstance(vv, float) else ([round(z, 3) for z in vv] if isinstance(vv, list) else vv)) for kk, vv in x.items()} if isinstance(x, dict) else round(x, 3) if x else x) for q, x in v.items()})


if __name__ == '__main__':
    main()

"""The late-kinds decision and readings, from the reads (out/read_*.json) and the histories (histories/*.json.gz).

Run from the repository root:
  .venv/bin/python -B research/LATE-KINDS-20261209-001/analyze_lk.py > research/LATE-KINDS-20261209-001/out/analyze.log
Writes research/LATE-KINDS-20261209-001/analysis.json.
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import math
import random

HERE = Path(__file__).resolve().parent
SIZES = (150, 300, 600, 1200)
RATIOS = (16, 8, 4, 2)
DRAWS = 2000
GAMMA = 0.32   # knots on names 0 to 9 grow as N^0.32 on the 8 stored law-A histories (measured before the freeze)
SLOPES = {'self-similar (0)': 0.0, 'held by the first names (gamma - 1)': GAMMA - 1, 'bound to the start (-1)': -1.0}


def load():
    reads = {}
    for p in sorted((HERE / 'out').glob('read_*.json')):
        _, sample, arm, seed = p.stem.split('_')
        reads[(arm, int(seed), sample)] = json.loads(p.read_text())
    return reads


def history(arm, seed):
    return json.loads(gzip.decompress((HERE / 'histories' / f'{arm}_{seed}.json.gz').read_bytes()))


def parities(rd, s, family='held'):
    """Pinned parities (pin, class) with a set of the family wholly on names >= s."""
    return {(tuple(sorted(x['pair'])), x['class']) for x in rd['kinds'] if x['family'] == family and min(x['set']) >= s}


CACHE = {}


def parts(rows, N, r_, den='held'):
    """Per history read at N: (late pinned parities at ratio r_, the denominator above ceil(N/r_))."""
    out = []
    for r in rows:
        key = (id(r), N, r_, den)
        if key not in CACHE:
            rd = r['reads'].get(str(N))
            CACHE[key] = None if rd is None else (len(parities(rd, math.ceil(N / r_))), rd['density'][str(r_)][den])
        if CACHE[key] is not None:
            out.append(CACHE[key])
    return out


def rho(ps):
    d = sum(p[1] for p in ps)
    return sum(p[0] for p in ps) / d if d else float('nan')


def slope(points):
    pts = [(math.log(N), math.log(v)) for N, v in points if v > 0]
    if len(pts) < 2:
        return None
    mx = sum(p[0] for p in pts) / len(pts); my = sum(p[1] for p in pts) / len(pts)
    return sum((p[0] - mx) * (p[1] - my) for p in pts) / sum((p[0] - mx) ** 2 for p in pts)


def boot(fn, samples, rng):
    """95% interval of fn over resamples of the histories within each sample (a list of lists of rows)."""
    vals = []
    for _ in range(DRAWS):
        v = fn([[rows[rng.randrange(len(rows))] for _ in rows] for rows in samples])
        if v is not None and not math.isnan(v):
            vals.append(v)
    vals.sort()
    if len(vals) < DRAWS // 2:
        return None
    return [vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]]


def med(xs):
    return sorted(xs)[len(xs) // 2] if xs else None


def main():
    reads = load()
    rng = random.Random(0)
    big = {arm: [r for (a, _, smp), r in reads.items() if a == arm and smp == 'big'] for arm in ('A', 'T', 'W', 'D')}
    small = [r for (a, _, smp), r in reads.items() if a == 'A' and smp == 'small']
    res = {'histories': {arm: len(v) for arm, v in big.items()} | {'A small': len(small)},
           'short': {f'{r["arm"]} {r["seed"]}': r['short'] for r in reads.values() if r['short']},
           'stalled': sorted(f'{r["arm"]} {r["seed"]}' for r in reads.values() if r['stalled'])}

    def rows_at(arm, N):
        return big['A'] + small if arm == 'A' and N <= 300 else big[arm]

    # rho by arm, size and ratio, with both denominators
    table = {}
    for arm in big:
        for N in SIZES:
            for r_ in RATIOS:
                ps, ph = parts(rows_at(arm, N), N, r_), parts(rows_at(arm, N), N, r_, 'held_hub')
                if ps:
                    table[f'{arm} {N} {r_}'] = {'histories': len(ps), 'holding': sum(1 for p in ps if p[0]),
                                                'pinned_parities': sum(p[0] for p in ps),
                                                'held_pairs': sum(p[1] for p in ps), 'rho': rho(ps),
                                                'held_pairs_on_a_first_name_knot': sum(p[1] for p in ph),
                                                'rho_first_name_knot': rho(ph)}
    res['rho'] = table

    # the decision: slope of log rho against log N over 300, 600, 1200 (big law-A histories), r = 16 and 8
    dec = {}
    for r_ in (16, 8):
        for label, sizes in (('300-1200', (300, 600, 1200)), ('150-1200', SIZES)):
            def fn(smp, sizes=sizes, r_=r_):
                return slope([(N, rho(parts(smp[0], N, r_))) for N in sizes])
            b = fn([big['A']])
            iv = boot(fn, [big['A']], rng)
            near = min(SLOPES, key=lambda k: abs(SLOPES[k] - b)) if b is not None else None
            excluded = [k for k, v in SLOPES.items() if iv and not iv[0] <= v <= iv[1]]
            dec[f'{r_} {label}'] = {'slope': b, 'interval': iv, 'nearest': near, 'excluded': excluded}
        # secondary: C = rho(1200) / rho(150), pooled at 150 and paired on the big histories
        for label, lo_rows in (('pooled', big['A'] + small), ('paired', big['A'])):
            def fc(smp, r_=r_):
                lo = rho(parts(smp[1], 150, r_))
                return rho(parts(smp[0], 1200, r_)) / lo if lo > 0 else None
            dec[f'{r_} C {label}'] = {'C': fc([big['A'], lo_rows]), 'interval': boot(fc, [big['A'], lo_rows], rng)}

        def fh(smp, r_=r_):
            return slope([(N, rho(parts(smp[0], N, r_, 'held_hub'))) for N in (300, 600, 1200)])
        dec[f'{r_} slope per pair on a first-name knot'] = {'slope': fh([big['A']]),
                                                             'interval': boot(fh, [big['A']], rng)}
    res['decision'] = dec

    # arms against law A: rho ratio at each size, r = 16 and 8, and each arm's own slope
    comp = {}
    for arm in ('T', 'W', 'D'):
        if not big[arm]:
            continue
        for N in SIZES:
            for r_ in (16, 8):
                def fr(smp, N=N, r_=r_):
                    a = rho(parts(smp[1], N, r_))
                    return rho(parts(smp[0], N, r_)) / a if a > 0 else None
                comp[f'{arm}/A {N} {r_}'] = {'ratio': fr([big[arm], big['A']]),
                                             'interval': boot(fr, [big[arm], big['A']], rng)}
        for r_ in (16, 8):
            def fs(smp, r_=r_):
                return slope([(N, rho(parts(smp[0], N, r_))) for N in (300, 600, 1200)])
            comp[f'{arm} slope {r_}'] = {'slope': fs([big[arm]]), 'interval': boot(fs, [big[arm]], rng)}
    res['arms_against_A'] = comp

    # the read clock in births: thresholds at the names present after births(N) / r births
    clock = {}
    for arm in big:
        for N in SIZES:
            for r_ in (16, 8):
                k = d = 0
                for r in rows_at(arm, N):
                    rd = r['reads'].get(str(N))
                    if rd is None:
                        continue
                    h = history(r['arm'], r['seed'])
                    seen = {v for t in h['start'] for v in t}
                    for t in h['accepted'][:rd['births'] // r_]:
                        seen |= set(t)
                    s = len(seen)
                    k += len(parities(rd, s))
                    kn = [tuple(sorted(t)) for t in h['start'] + h['accepted'][:rd['births']]]
                    d += len({p for t in kn for p in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])) if p[0] >= s})
                clock[f'{arm} {N} {r_}'] = {'pinned_parities': k, 'held_pairs': d, 'rho': k / d if d else None}
    for arm in big:
        for r_ in (16, 8):
            clock[f'{arm} slope {r_}'] = slope([(N, clock[f'{arm} {N} {r_}']['rho'] or 0) for N in (300, 600, 1200)])
    res['births_clock'] = clock

    # the generator table: pinned parities at N, new since N/2 or carried, by the band of their oldest name
    gen = defaultdict(Counter)
    for arm in big:
        for N in (300, 600, 1200):
            for r in big[arm]:
                rd = r['reads'].get(str(N))
                if rd is None or str(N // 2) not in r['reads']:
                    continue
                by = defaultdict(list)
                for x in rd['kinds']:
                    if x['family'] == 'held':
                        by[(tuple(sorted(x['pair'])), x['class'])].append(x)
                for key, xs in by.items():
                    lo = max(min(x['set']) for x in xs)
                    band = 'below 10' if lo < 10 else min(5, int(math.log2(N / lo)))
                    new = not any(x.get('kind_before') for x in xs)
                    gen[f'{arm} {N}'][f'band {band} {"new" if new else "carried"}'] += 1
    res['generator'] = {k: dict(v) for k, v in gen.items()}

    # pins at two steps, above ceil(N/16) and ceil(N/8)
    two = {}
    for arm in big:
        for N in SIZES:
            for r_ in (16, 8):
                read = found = total = 0
                for r in rows_at(arm, N):
                    rd = r['reads'].get(str(N))
                    if rd is None or not rd['two_step_read']:
                        continue
                    read += sum(t[0] for key, t in rd['tally'].items()
                                if key.startswith('two_step') and 0 < int(key.split()[2]) <= r_) // 2
                    found += len(parities(rd, math.ceil(N / r_), 'two_step'))
                    total += rd['density'][str(r_)]['two_step']
                if read:
                    two[f'{arm} {N} {r_}'] = {'pins_read': read, 'pinned_parities': found, 'per_pin': found / read,
                                              'pairs_above': total, 'estimate': found / read * total}
    res['two_step'] = two

    # (a) exposure and (c2) density: held pin reads by the younger pin name's band (and fan), words of other events
    expo, words = defaultdict(lambda: [0] * 7), defaultdict(Counter)
    for arm in big:
        for N in SIZES:
            for r in rows_at(arm, N):
                rd = r['reads'].get(str(N))
                if rd is None:
                    continue
                for key, t in rd['tally'].items():
                    fam, rel, tier, young, fan = key.split()
                    if fam != 'held':
                        continue
                    for k in (f'{arm} {N} band {young}', f'{arm} {N} band {young} fan {fan}'):
                        expo[k] = [u + v for u, v in zip(expo[k], t)]
                    for wc, c in rd['other_words'].get(key, {}).items():
                        words[f'{arm} {N} band {young}'][wc] += c
    res['pin_reads_by_band'] = {'fields': ['pin reads', 'relation not allowed', 'with a forced parity',
                                           'forced-parity events', 'with a kind', 'kind events', 'forced names'],
                                'rows': dict(expo)}
    res['other_event_words'] = {k: dict(v) for k, v in words.items()}

    # (c1) the gate by age: refusal share of old offers by epoch and the youngest (or oldest) name's band
    gate = defaultdict(Counter)
    for arm in big:
        for r in big[arm] + (small if arm == 'A' else []):
            for row in history(r['arm'], r['seed'])['offers']:
                if row[0] != 'old':
                    continue
                if len(row) == 7:
                    _, ok, reason, epoch, young, old, cnt = row
                    keys = [f'{arm} epoch {epoch} youngest {young}', f'{arm} epoch {epoch} oldest {old}']
                else:
                    _, ok, young, old, cnt = row
                    keys = [f'{arm} pooled youngest {young}', f'{arm} pooled oldest {old}']
                for k in keys:
                    gate[k]['offers'] += cnt
                    gate[k]['refused'] += cnt * (1 - ok)
    res['gate'] = {k: dict(v, share=v['refused'] / v['offers']) for k, v in gate.items()}

    # new, lasting, own knots by the oldest name's band; reach back, m* and causes of the representatives
    life, rep = defaultdict(Counter), defaultdict(list)
    for arm in big:
        for N in SIZES:
            for r in rows_at(arm, N):
                rd = r['reads'].get(str(N))
                if rd is None:
                    continue
                for x in rd['kinds']:
                    if x['family'] != 'held':
                        continue
                    lo = min(x['set'])
                    band = 'below 10' if lo < 10 else min(5, int(math.log2(N / lo)))
                    key = f'{arm} {N} band {band}'
                    life[key]['sets'] += 1
                    if 'kind_before' in x:
                        life[key]['before read'] += 1; life[key]['new'] += not x['kind_before']
                    if 'kind_after' in x:
                        life[key]['after read'] += 1; life[key]['lasts'] += x['kind_after']
                    life[key]['own knots'] += x['kind_own']
                    if x.get('representative'):
                        c1, c2 = x['cause old first'], x['cause young first']
                        rep[key].append({'oldest name': lo, 'reach back': x['reach_back'], 'm*': x['m_star'],
                                         'cause knots': [c1['knots'], c2['knots']],
                                         'cause names': [c1['names'], c2['names']],
                                         'cause oldest name': [c1['oldest_name'], c2['oldest_name']],
                                         'cause knots on names below 10': [c1['knots_on_first_ten'],
                                                                           c2['knots_on_first_ten']]})
    res['life'] = {k: dict(v) for k, v in life.items()}
    summary = {}
    for k, v in rep.items():
        summary[k] = {'pinned parities': len(v), 'median m*': med([u['m*'] for u in v]),
                      'median m* over oldest name': med([u['m*'] / u['oldest name'] for u in v if u['oldest name']]),
                      'reach back 0': sum(1 for u in v if u['reach back'] == 0),
                      'median cause knots (old first)': med([u['cause knots'][0] for u in v]),
                      'median cause names (old first)': med([u['cause names'][0] for u in v]),
                      'median cause knots (young first)': med([u['cause knots'][1] for u in v]),
                      'cause holding a knot on names below 10 (old first)':
                          sum(1 for u in v if u['cause knots on names below 10'][0]),
                      'median cause oldest name (old first)': med([u['cause oldest name'][0] for u in v])}
    res['representatives'] = summary
    res['representative_rows'] = dict(rep)

    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps({k: res[k] for k in ('histories', 'short', 'decision')}, indent=1, default=str))
    for k, v in table.items():
        print(k, v)
    print(json.dumps(res['generator'], indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()

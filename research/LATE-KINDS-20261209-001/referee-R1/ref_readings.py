"""Referee R1, item 4: the readings recomputed from stored reads and histories (own code).
- generator table two ways: 'new' as the study codes it (no N-set of the pinned parity a kind at N/2) and as a pinned
  parity absent from the N/2 read altogether;
- lasting (N -> 2N) and new-since-N/2 shares at set level, all and late (r = 16);
- the gate: refusal share of old offers by the oldest name's band, pooled, and within epoch where the tally has it;
- pin reads with a kind by the younger name's band (held, law A big), from the tallies.
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_readings.py
"""
from collections import Counter, defaultdict
import glob
import gzip
import json
import math

D = 'research/LATE-KINDS-20261209-001'


def band(N, lo):
    return 'below 10' if lo < 10 else min(5, int(math.floor(math.log2(N / lo))))


def main():
    res = {}
    reads = {}
    for f in sorted(glob.glob(f'{D}/out/read_big_*_*.json')):
        r = json.load(open(f)); reads[(r['arm'], r['seed'])] = r
    gen = defaultdict(Counter)
    for (arm, seed), r in reads.items():
        for N in (300, 600, 1200):
            rd, rh = r['reads'].get(str(N)), r['reads'].get(str(N // 2))
            if rd is None or rh is None:
                continue
            before = {(tuple(sorted(x['pair'])), x['class']) for x in rh['kinds'] if x['family'] == 'held'}
            by = defaultdict(list)
            for x in rd['kinds']:
                if x['family'] == 'held':
                    by[(tuple(sorted(x['pair'])), x['class'])].append(x)
            for key, xs in by.items():
                lo = max(min(x['set']) for x in xs)
                b = band(N, lo)
                new_study = not any(x.get('kind_before') for x in xs)
                new_pp = key not in before
                gen[f'{arm} {N}']['pinned parities'] += 1
                gen[f'{arm} {N}']['new (study)'] += new_study
                gen[f'{arm} {N}']['new (absent at N/2)'] += new_pp
                gen[f'{arm} {N}']['study new but present at N/2'] += new_study and not new_pp
                gen[f'{arm} {N}'][f'band {b} new (study)'] += new_study
                gen[f'{arm} {N}'][f'band {b} carried (study)'] += not new_study
                late = lo >= math.ceil(N / 16)
                gen[f'{arm} {N}']['late16'] += late
                gen[f'{arm} {N}']['late16 new (study)'] += late and new_study
                gen[f'{arm} {N}']['late16 new (absent at N/2)'] += late and new_pp
                gen[f'{arm} {N}']['below 10 new (absent at N/2)'] += lo < 10 and new_pp
                gen[f'{arm} {N}']['below 10 new (study)'] += lo < 10 and new_study
    res['generator'] = {k: dict(v) for k, v in gen.items()}
    # per-history: new pinned parities at 1200 with oldest name below 10 (thread prediction: on >= half the big A)
    cnt = Counter()
    for (arm, seed), r in reads.items():
        if arm != 'A':
            continue
        rd, rh = r['reads']['1200'], r['reads']['600']
        before = {(tuple(sorted(x['pair'])), x['class']) for x in rh['kinds'] if x['family'] == 'held'}
        by = defaultdict(list)
        for x in rd['kinds']:
            if x['family'] == 'held':
                by[(tuple(sorted(x['pair'])), x['class'])].append(x)
        hit_s = any(max(min(x['set']) for x in xs) < 10 and not any(x.get('kind_before') for x in xs) for xs in by.values())
        hit_p = any(max(min(x['set']) for x in xs) < 10 and k not in before for k, xs in by.items())
        # "on names below 10": any set of the pinned parity with oldest name < 10
        hit_any = any(min(min(x['set']) for x in xs) < 10 and not any(x.get('kind_before') for x in xs) for xs in by.values())
        cnt['histories'] += 1; cnt['new, youngest-oldest set below 10 (study new)'] += hit_s
        cnt['new, youngest-oldest set below 10 (absent at 600)'] += hit_p
        cnt['new, some set below 10 (study new)'] += hit_any
    res['new at 1200 below 10, histories'] = dict(cnt)
    # set-level lasting and new shares
    life = defaultdict(Counter)
    for (arm, seed), r in reads.items():
        for N, rd in r['reads'].items():
            N = int(N)
            for x in rd['kinds']:
                if x['family'] != 'held':
                    continue
                for tag in ('all', 'late16') if min(x['set']) >= math.ceil(N / 16) else ('all',):
                    k = f'{arm} {N} {tag}'
                    if 'kind_after' in x:
                        life[k]['after read'] += 1; life[k]['lasts'] += x['kind_after']
                    if 'kind_before' in x:
                        life[k]['readable at N/2'] += 1; life[k]['new'] += not x['kind_before']
    res['life'] = {k: dict(v, lasts_share=(v['lasts'] / v['after read'] if v['after read'] else None),
                           new_share=(v['new'] / v['readable at N/2'] if v['readable at N/2'] else None))
                   for k, v in sorted(life.items())}
    # the gate
    gate = defaultdict(Counter)
    for p in sorted(glob.glob(f'{D}/histories/*.json.gz')):
        arm = p.split('/')[-1].split('_')[0]
        seed = int(p.split('_')[-1].split('.')[0])
        h = json.loads(gzip.decompress(open(p, 'rb').read()))
        big = (arm, seed) in reads
        for row in h['offers']:
            if row[0] != 'old':
                continue
            if len(row) == 7:
                _, ok, reason, epoch, young, old, c = row
            else:
                _, ok, young, old, c = row; epoch = None
            grp = 'ge4' if old >= 4 else 'le1' if old <= 1 else 'mid'
            for k in (f'{arm} {"big" if big else "small"} pooled oldest {grp}',
                      f'{arm} {"big" if big else "small"} epoch {epoch} oldest {grp}'):
                gate[k]['offers'] += c; gate[k]['refused'] += c * (1 - int(ok))
            if epoch is not None:
                gate[f'{arm} epoch {epoch} youngest {young}']['offers'] += c
                gate[f'{arm} epoch {epoch} youngest {young}']['refused'] += c * (1 - int(ok))
                gate[f'{arm} reason {reason}'][f'{"ok" if ok else "refused"}'] += c
    res['gate'] = {k: dict(v, share=v['refused'] / v['offers'] if v.get('offers') else None) for k, v in sorted(gate.items())}
    # pin reads with a kind by younger name band (law A big, held)
    pr = defaultdict(lambda: [0, 0, 0])
    for (arm, seed), r in reads.items():
        if arm != 'A':
            continue
        for N, rd in r['reads'].items():
            for key, t in rd['tally'].items():
                fam, rel, tier, young, fan = key.split()
                if fam != 'held':
                    continue
                k = f'{N} band {young}'
                pr[k][0] += t[0]; pr[k][1] += t[4]; pr[k][2] += t[2]
    res['pin reads (law A big, held): [reads, with a kind, with a forced parity]'] = {
        k: v + [v[1] / v[0]] for k, v in sorted(pr.items())}
    json.dump(res, open(f'{D}/referee-R1/ref_readings.json', 'w'), indent=1)
    print(json.dumps(res['generator'], indent=1))
    print(json.dumps(res['new at 1200 below 10, histories'], indent=1))
    for k, v in res['life'].items():
        if k.startswith('A') or k.startswith('T'):
            print(k, v)
    for k, v in res['gate'].items():
        if 'pooled' in k or ('epoch' in k and 'oldest' in k):
            print(k, v)


if __name__ == '__main__':
    main()

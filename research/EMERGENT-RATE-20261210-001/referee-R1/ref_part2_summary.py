"""Referee R1: summarise my fixed-set reads (part2_a.json + part2_b.json) and compare with the study's out/win_*.json."""
from pathlib import Path
import json, statistics
HERE = Path(__file__).resolve().parent
mine = {}
for f in ('part2_a.json', 'part2_b.json'):
    p = HERE / f
    if p.exists():
        mine.update(json.loads(p.read_text()))
S = ('150', '300', '600', '1200')
n = bad = lemma_bad = lemma_n = six_bad = pairs_bad = 0
for key, rec in mine.items():
    th = json.loads((HERE.parent / f'out/win_{key}.json').read_text())
    for N in S:
        a, b = rec.get(N), th['reads'].get(N)
        if (a is None) != (b is None):
            bad += 1; print('size mismatch', key, N); continue
        if a is None:
            continue
        for wn, x in a['windows'].items():
            y = b['windows'][wn]
            if (x is None) != (y is None):
                bad += 1; print('window mismatch', key, N, wn); continue
            if x is None:
                continue
            n += 1
            if not (x['words'] == y['words'] and all(x['C'][str(k)] == y['closure_sizes'][str(k)] for k in (2, 3, 4, 5))
                    and x['knots_inside'] == y['knots_inside']):
                bad += 1; print('MISMATCH', key, N, wn)
            if x['subset_of_previous_size'] is not None:
                lemma_n += 1
                lemma_bad += x['subset_of_previous_size'] is False
            six_bad += not x['inside_show_six']
            pairs_bad += x['C']['2'] != 65536
print(f'histories {len(mine)}; window reads compared {n}; mismatches {bad}; R_W(later) subset of R_W(earlier): '
      f'{lemma_n - lemma_bad} of {lemma_n}; inside knots not showing six words: {six_bad}; windows with a pair seeing '
      f'something (C_2 < 2^16): {pairs_bad}')
for arm in 'AWDT':
    ks = sorted(k for k in mine if k.startswith(arm + '_'))
    if not ks:
        continue
    print('==', arm, len(ks), 'histories')
    for wn in ('first 16', 'from 100', 'from 300'):
        for N in S:
            xs = [mine[k][N]['windows'][wn] for k in ks if mine[k].get(N) and mine[k][N]['windows'].get(wn)]
            if not xs:
                continue
            m = {t: round(sum(x[t] for x in xs) / len(xs), 3) for t in ('three', 'four', 'five', 'wider', 'total', 'knots_inside')}
            m['five+wider>0'] = sum(1 for x in xs if x['five'] + x['wider'] > 1e-9)
            m['share five+wider'] = round(sum(x['five'] + x['wider'] for x in xs) / max(1e-12, sum(x['total'] for x in xs)), 3)
            m['share wider'] = round(sum(x['wider'] for x in xs) / max(1e-12, sum(x['total'] for x in xs)), 3)
            m['no knot inside'] = sum(1 for x in xs if x['knots_inside'] == 0)
            print(f'  {wn} @ {N}: n={len(xs)}', m)
        # rises
        for a, b in zip(S, S[1:]):
            pr = [(mine[k][a]['windows'][wn]['total'], mine[k][b]['windows'][wn]['total']) for k in ks
                  if mine[k].get(a) and mine[k].get(b) and mine[k][a]['windows'].get(wn) and mine[k][b]['windows'].get(wn)]
            if pr:
                up = sum(1 for x, y in pr if y > x + 1e-9); eq = sum(1 for x, y in pr if abs(y - x) <= 1e-9)
                down = sum(1 for x, y in pr if y < x - 1e-9)
                print(f'    {wn} {a}->{b}: rise {up}, equal {eq}, fall {down} of {len(pr)}; median gain {statistics.median(y - x for x, y in pr):.3f}')
        every = [k for k in ks if all(mine[k].get(N) and mine[k][N]['windows'].get(wn) for N in S)]
        if every:
            ok = sum(1 for k in every if all(mine[k][b]['windows'][wn]['total'] > mine[k][a]['windows'][wn]['total'] + 1e-9 for a, b in zip(S, S[1:])))
            print(f'    {wn}: rose at every doubling on {ok} of {len(every)}')
        kin = [k for k in ks if mine[k].get('150') and mine[k].get('1200') and mine[k]['150']['windows'].get(wn)
               and mine[k]['1200']['windows'][wn]['knots_inside'] != mine[k]['150']['windows'][wn]['knots_inside']]
        if kin:
            print(f'    {wn}: knots inside changed from 150 to 1200 on', kin)
    print('  stage at "150":', sorted({(mine[k]['150']['names'], mine[k]['150']['births']) for k in ks})[:3])

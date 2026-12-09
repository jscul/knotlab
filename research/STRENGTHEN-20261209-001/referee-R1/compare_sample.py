"""Referee R1: compare my Part 3 replay (out/sample_*.json) with the study's (../out/sample_*.json), and score the frozen
prediction "a 30-word set loses a further pair by 150 more often than a free set of its band loses its first" by band.

  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/compare_sample.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json

R = Path(__file__).resolve().parent / 'out'
O = Path(__file__).resolve().parents[1] / 'out'


def main():
    res = {}
    for law, parts in (('A', ['A1', 'A2']), ('walk', ['W', 'W0'])):
        mine = {r['seed']: r for p in parts if (R / f'sample_{p}.json').exists() for r in json.loads((R / f'sample_{p}.json').read_text())}
        theirs = {r['seed']: r for f in sorted(O.glob(f'sample_{law}_*.json')) for r in json.loads(f.read_text())}
        c = Counter()
        band = defaultdict(Counter)
        for sd, m in mine.items():
            t = theirs[sd]
            c['histories'] += 1
            c['names_equal'] += m['names_below_40'] == t['names_below_40']
            c['sample_equal'] += m['sample'] == t['sample']
            c['forward_equal'] += m['forward_100_to_150'] == t['forward_100_to_150']
            km = [{k: x[k] for k in ('set', 'state_100', 'allowed_100', 'exposure_100')} for x in m['kinds_below_40']]
            c['kinds_equal'] += km == t['kinds_below_40']
            c['kinds'] += len(km)
            c['kinds_at_24_at_150'] += sum(x['at_150'] == 24 for x in m['kinds_below_40'])
            for key, v in m['forward_by_band'].items():
                w0, b, what = key.split('|')
                band[(int(w0), int(b))][what] += v
        # band-matched: expected losses of 30-word sets at the free sets' first-loss share of their band
        out = {}
        for w0 in (30, 28, 26):
            obs = exp = n = 0
            for (w, b), cnt in band.items():
                if w != w0:
                    continue
                f = band.get((32, b), Counter())
                if not (f['lost'] + f['unchanged']):
                    continue
                share_free = f['lost'] / (f['lost'] + f['unchanged'])
                k = cnt['lost'] + cnt['unchanged']
                n += k; obs += cnt['lost']; exp += k * share_free
            out[w0] = {'sets_in_bands_with_free_sets': n, 'losing_observed': obs, 'losing_at_free_share_of_band': round(exp, 1),
                       'observed_share': round(obs / n, 4) if n else None, 'band_matched_free_share': round(exp / n, 4) if n else None}
        f_all = sum(v['lost'] for (w, b), v in band.items() if w == 32), sum(v['lost'] + v['unchanged'] for (w, b), v in band.items() if w == 32)
        res[law] = {'counts': dict(c), 'band_matched_first_loss': out, 'free_pooled': f_all,
                    'by_band': {f'{w}|{b}': dict(v) for (w, b), v in sorted(band.items())}}
    (R / 'compare_sample.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'by_band'} for k, v in res.items()}, indent=1))


if __name__ == '__main__':
    main()

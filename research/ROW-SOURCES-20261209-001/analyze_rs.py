"""Tallies of the no-plant test and the depth recursion, written to analysis.json. Run from the repository root:
  .venv/bin/python -B research/ROW-SOURCES-20261209-001/analyze_rs.py
"""
from collections import Counter
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    names = [l.split()[1] for l in (HERE / 'jobs.txt').read_text().split('\n') if l.strip()]
    res = {'part1': Counter(), 'part2': Counter(), 'passing_rows': [], 'writes': {}}
    copy16 = set()
    for n in names:
        cu = json.loads((ROOT / 'research/COPY-UP-20261208-001/out' / n).read_text())
        for r in cu['results']:
            if any(p.get('tests', {}).get('b394_end_to_end') for p in r['plants']):
                copy16.add((n, tuple(r['set'])))
    unheld_pass = set(); depth_rows = {}
    for n in names:
        m = json.loads((HERE / 'out/mark' / n).read_text())
        for r in m['results']:
            k = 'held' if r['held'] else 'unheld'
            res['part1']['rows ' + k] += 1
            npass = sum(bool(c.get('passes')) for c in r['candidates'])
            res['part1'][f'{k} rows passing'] += r['passes']
            res['part1']['rows with two or more passing knots'] += npass >= 2
            if r['passes']:
                res['passing_rows'].append([n, r['set'], r['write'], k])
                res['writes'].setdefault(f"{n} {r['write']}", []).append(k)
                if not r['held']:
                    unheld_pass.add((n, tuple(r['set'])))
        d = json.loads((HERE / 'out/depth' / n).read_text())
        for r in d['results']:
            depth_rows[(n, tuple(r['set']))] = r
    res['part1']['unheld passing equals the copy study\'s 16'] = unheld_pass == copy16
    res['part1']['copy study rows'] = len(copy16)
    res['part1']['passing writes'] = len(res['writes'])
    passing = {(p[0], tuple(p[1])) for p in res['passing_rows']}
    for key, r in depth_rows.items():
        group = 'passing' if key in passing else 'not passing'
        for v, x in r['by_value'].items():
            res['part2'][f'{group}: v={v} depth {x["depth"]} {x["status"]}'] += 1
        res['part2'][f'{group}: rows'] += 1
        res['part2'][f'{group}: rho >= 2 for some value'] += any(x['depth'] >= 2 for x in r['by_value'].values())
        res['part2'][f'{group}: joined for both values'] += all(x['status'] == 'joined' for x in r['by_value'].values())
    # by writes, for the passing ones: the largest depth over the write's rows and values
    bw = {}
    for (n, S), r in depth_rows.items():
        if (n, S) in passing:
            w = f"{n} {r['write']}"
            bw[w] = max(bw.get(w, 0), max(x['depth'] for x in r['by_value'].values()))
    res['passing_writes_largest_depth'] = bw
    res['part1'] = dict(res['part1']); res['part2'] = dict(sorted(res['part2'].items()))
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'passing_rows'}, indent=1)[:6000])


if __name__ == '__main__':
    main()

"""Referee R1: compare the referee's regrown reads (ref_*.json) with the study's stored rows (out/rate_*.json, read as data),
history by history and read by read: stall status, births, the read stage (births and names), and the sets of the kind
with class and pin. Also cross-checks the referee's direct reads of every set either reader listed.
Usage (repository root): .venv/bin/python -B research/KIND-RATE-20261209-001/referee-R1/compare.py REF1.json [REF2.json ...]
"""
from pathlib import Path
import json
import sys

D = Path(__file__).resolve().parents[1] / 'out'


def key(x):
    pair = x['pair'] if x['class'] == 'neq' else sorted(x['pair'])
    return (tuple(x['set']), x['class'], tuple(pair))


def main():
    stored = {}
    for f in D.glob('rate_*.json'):
        d = json.loads(f.read_text())
        for r in d['rows']:
            stored[(d['law'], r['seed'])] = r
    tot = {'histories': 0, 'growing': 0, 'reads': 0, 'reads_equal': 0, 'sets_mine': 0, 'sets_theirs': 0,
           'stage_mismatch': 0, 'stall_mismatch': 0, 'only_mine': [], 'only_theirs': [], 'label_diff': [],
           'holding_150_mine': 0, 'holding_150_theirs': 0, 'mine_direct_not24': 0}
    for p in sys.argv[1:]:
        d = json.loads(Path(p).read_text())
        law = d['law']
        for r in d['rows']:
            s = stored[(law, r['seed'])]
            tot['histories'] += 1
            if r['stalled'] != s['stalled'] or r['births'] != s['births']:
                tot['stall_mismatch'] += 1
            if not r['stalled']:
                tot['growing'] += 1
            for N, v in r['reads'].items():
                sv = s['reads'][str(N)]
                if ('sets' in v) != ('sets' in sv):
                    tot['stage_mismatch'] += 1; continue
                if 'sets' not in v:
                    continue
                if v['births'] != sv['births'] or v['names'] != sv['names'] or v['knots'] != sv['knots']:
                    tot['stage_mismatch'] += 1
                tot['reads'] += 1
                m = {tuple(x['set']): key(x) for x in v['sets']}
                t = {tuple(x['set']): key(x) for x in sv['sets']}
                tot['sets_mine'] += len(m); tot['sets_theirs'] += len(t)
                if str(N) == '150':
                    tot['holding_150_mine'] += bool(m); tot['holding_150_theirs'] += bool(t)
                if m == t:
                    tot['reads_equal'] += 1
                for S in set(m) - set(t):
                    tot['only_mine'].append([law, r['seed'], N, list(S), m[S][1], list(m[S][2])])
                for S in set(t) - set(m):
                    tot['only_theirs'].append([law, r['seed'], N, list(S), t[S][1], list(t[S][2])])
                for S in set(m) & set(t):
                    if m[S] != t[S]:
                        tot['label_diff'].append([law, r['seed'], N, list(S), m[S][1:], t[S][1:]])
                for S in m:
                    if r['direct'][str(N)][' '.join(map(str, S))] != 24:
                        tot['mine_direct_not24'] += 1
    print(json.dumps(tot, indent=1))


if __name__ == '__main__':
    main()

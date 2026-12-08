"""Tallies of the copy study, written to analysis.json. Run from the repository root after the jobs:
  .venv/bin/python -B research/COPY-UP-20261208-001/analyze_cu.py
"""
from collections import Counter
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def arm(n):
    return 'closed 94' if 'closed' in n else 'open 94' if 'open' in n else 'one law 9/10' if 'c0.9' in n else 'one law 1/2'


def main():
    T = Counter(); by_arm = Counter(); b394 = []; first_fail = []; gate_ctl = Counter(); half = Counter(); dele = Counter()
    for line in (HERE / 'jobs.txt').read_text().split('\n'):
        if not line.strip():
            continue
        out = line.split()[1]
        d = json.loads((ROOT / out).read_text())
        for r in d['results']:
            k = r['kind']; T['rows ' + k] += 1; by_arm[(arm(out), k)] += 1
            if 'part_a' in r:
                T['part A: ' + r['part_a']['one_knot_carries']] += 1
            plants = r['plants']; legal = [p for p in plants if p.get('legal')]
            T['plants ' + k] += len(plants)
            T['rows with a legal copy ' + k] += bool(legal)
            for p in plants:
                for w in ('write1', 'write2', 'write3'):
                    if w in p and not p[w][0]:
                        T[f'{k} {w} refused: {p[w][1]}'] += 1
                if k == 'held' and 'write3' in p:
                    gate_ctl['held plants reaching the closing'] += 1
                    gate_ctl['closing refused'] += not p['write3'][0]
            if k == 'one-one':
                T['one-one rows whose every legal copy keeps 16'] += bool(legal) and all(p.get('target_missing') == [] for p in legal)
            good = [p for p in legal if p.get('target_class') == [0, 2] and p.get('target_parts_free')]
            T['rows with a (0,2) copy ' + k] += bool(good)
            for p in good:
                t = p.get('tests')
                if not t:
                    continue
                T['tested copies'] += 1
                ok = t['first_delete_write_restores_all'] and t['first_reimpose_row_removes_them']
                T['first test passed'] += ok
                if not ok:
                    first_fail.append([out, r['set'], p['copy_through'], p['u']])
                half[str(t['half_reimpose_removes'])] += 1
                for nb, c in t['deletion_restores'].items():
                    dele[f'knots restoring {nb} pairs'] += c
                T['copies with a one-pair Q to test'] += any(q['one_pair_implied_knot'] for q in t['second'])
                if t['b394_end_to_end']:
                    b394.append([out, r['set'], p['copy_through'], p['u'], [q for q in t['second'] if q.get('b394')]])
    res = {'totals': dict(T), 'by_arm': {f'{a} {k}': v for (a, k), v in sorted(by_arm.items())}, 'gate_control': dict(gate_ctl),
           'half_reimposition': dict(half), 'deletion_table': dict(dele), 'first_test_failures': first_fail[:50],
           'b394_end_to_end': b394}
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'first_test_failures'}, indent=1)[:5000])


if __name__ == '__main__':
    main()

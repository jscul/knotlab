"""Referee R1, Part 1: compare own recomputation (p1/*.json) with the study's out/mark/*.json, and tally the plant check.
Run from the repository root:
  .venv/bin/python -B research/ROW-SOURCES-20261209-001/referee-R1/p1compare.py
"""
from collections import Counter
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HERE, ROOT, STUDY   # noqa: E402


def main():
    names = [l.split()[1][:-5] for l in (STUDY / 'jobs.txt').read_text().split('\n') if l.strip()]
    C = Counter(); diffs = []; passing = []; writes = {}
    copy16 = set()
    for n in names:
        cu = json.loads((ROOT / 'research/COPY-UP-20261208-001/out' / (n + '.json')).read_text())
        for r in cu['results']:
            if any(p.get('tests', {}).get('b394_end_to_end') for p in r['plants']):
                copy16.add((n, tuple(r['set'])))
    for n in names:
        mine = json.loads((HERE / 'p1' / (n + '.json')).read_text())['rows']
        theirs = json.loads((STUDY / 'out/mark' / (n + '.json')).read_text())['results']
        assert len(mine) == len(theirs), n
        tk = {tuple(r['set']): r for r in theirs}
        for r in mine:
            key = tuple(r['set']); t = tk[key]
            kind = 'held' if r['held'] else 'unheld'
            C['rows'] += 1; C['rows ' + kind] += 1
            C['row reading verified'] += r['row_ok']
            C['write is the stored birth'] += r['write_is_stored_birth']
            C['write index ' + str(r['write_index'])] += 1
            C['write not in P'] += r['write_not_in_P']
            if r['held'] != t['held']:
                diffs.append((n, key, 'held'))
            if r['passes'] != t['passes']:
                diffs.append((n, key, 'passes'))
            tc = {tuple(c['carrier']): c for c in t['candidates']}
            if set(tc) != {tuple(c['carrier']) for c in r['candidates']}:
                diffs.append((n, key, 'candidate set'))
            npass = 0
            for c in r['candidates']:
                o = tc.get(tuple(c['carrier']), {})
                C['candidates'] += 1
                if c['Q_one_pair'] != o.get('Q_one_pair') or sorted(c['Q_missing']) != sorted(o.get('Q_missing', [])):
                    diffs.append((n, key, tuple(c['carrier']), 'Q'))
                if not c['Q_one_pair']:
                    continue
                C['one-pair candidates'] += 1
                C['one-pair Q is the carrier pair'] += c['Q_pair_is_carrier_pair']
                for f_, g in (('S1', 'S1'), ('S2', 'S2'), ('rel_on_P', 'relation_before_write'),
                              ('rel_without_carrier', 'relation_without_carrier'), ('passes', 'passes')):
                    if c[f_] != o.get(g):
                        diffs.append((n, key, tuple(c['carrier']), f_))
                C['S2 equals relation without carrier'] += c['S2'] == c['rel_without_carrier']
                C['all four premises satisfiable without carrier'] += c['premises_without_carrier'] == 4
                npass += c['passes']
                if c['passes']:
                    C['passing knots with relation on P'] += c['rel_on_P']
                    C['passing knots with relation without carrier'] += c['rel_without_carrier']
                # plant check: the copy study's second test on unchecked plants vs S1 and S2
                for p in c.get('plants', []):
                    C['plants'] += 1
                    C['plants ' + kind] += 1
                    C['plant target is the four a=b,h=k words, every part free'] += (p['target'] == ['0000', '0011', '1100', '1111'] and p['target_free'])
                    C['plant: deleting the write restores'] += p['del_write']
                    C['plant: deleting the closing restores'] += p['del_closing']
                    C['plant: del carrier == S1'] += p['del_carrier'] == c['S1']
                    C['plant: reimpose Q == S2'] += p['reimpose_Q'] == c['S2']
                    agree = p['second_test'] == c['passes']
                    C['plant: second test == no-plant test'] += agree
                    C[f'plant ({kind}): second test == no-plant test'] += agree
                    if not agree:
                        diffs.append((n, key, tuple(c['carrier']), 'plant', p['through'], p['u']))
            C['rows with two or more passing knots'] += npass >= 2
            if r['passes']:
                passing.append((n, key, kind))
                writes.setdefault((n, tuple(r['write'])), set()).add(kind)
                C['passing ' + kind] += 1
    unheld = {(n, k) for n, k, kind in passing if kind == 'unheld'}
    res = {'tallies': dict(sorted(C.items())), 'differences_from_study': diffs[:50], 'n_differences': len(diffs),
           'unheld passing equals copy study 16': unheld == copy16, 'copy16': len(copy16),
           'passing writes': len(writes),
           'writes only held': sum(v == {'held'} for v in writes.values()),
           'writes only unheld': sum(v == {'unheld'} for v in writes.values()),
           'writes both': sum(v == {'held', 'unheld'} for v in writes.values()),
           'held writes': sum('held' in v for v in writes.values()),
           'unheld writes': sum('unheld' in v for v in writes.values()),
           'passing by stage': dict(Counter(n for n, _, _ in passing)),
           'passing writes by stage': dict(Counter(n for n, _ in writes))}
    (HERE / 'p1compare.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()

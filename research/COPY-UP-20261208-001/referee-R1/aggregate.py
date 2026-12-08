"""Referee R1: tally the per-stage rechecks in stages/*.json into aggregate.json.
Run from the repository root:  .venv/bin/python -B research/COPY-UP-20261208-001/referee-R1/aggregate.py
"""
from collections import Counter
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def main():
    T = Counter(); fail = Counter(); b394 = []; diffs = []; per_write = {}; partA_writes = {}
    files = sorted((HERE / 'stages').glob('*.json'))
    for f in files:
        for r in json.loads(f.read_text()):
            k = r['kind']; T['rows ' + k] += 1
            T['plants ' + k] += r['n_plants']; T['legal plants ' + k] += r['n_legal']
            T['rows with a legal copy ' + k] += r['n_legal'] > 0
            T['w1 refused ' + k] += r['w1_refused']
            T['reached closing ' + k] += r['reached_closing']; T['closing refused (bad fan) ' + k] += r['refused_closings']
            T['P+write faithful (archived) ' + k] += bool(r['faithful_P_plus_write'])
            T['closings checked by archived reader ' + k] += len(r['archived_faithful_on_closings'])
            T['of which accepted ' + k] += sum(r['archived_faithful_on_closings'])
            if not r['gate_agree']:
                T['own bad-fan disagrees with Held.bad_fan'] += 1
            if not r['all_before_closing_16']:
                T['target not 16 before closing'] += 1
            if r['diff_vs_study']:
                diffs.append([f.stem, r['set'], r['diff_vs_study']])
            if k == 'held' and r.get('held_closing_faithful') is not None:
                T['held closing checked by archived reader'] += 1
                T['held closing accepted by archived reader'] += bool(r['held_closing_faithful'])
            if k == 'one-one':
                T['one-one rows every legal copy keeps 16'] += r['n_legal'] > 0 and r['legal_target_sets'] == [[]]
            if k in ('held', 'unheld'):
                T['partA ' + r['partA']] += 1
                partA_writes.setdefault(r['partA'], set()).add((f.stem, r['birth']))
                T['premise holds all four signs'] += all(r['premise_t_forced'].values())
            if k == 'unheld':
                T['unheld rows: every legal target = a=b with h=k, parts free'] += all(
                    tuple(x[0]) == ('0000', '0011', '1100', '1111') and x[1] for x in r['legal_targets'])
                T['unheld tested copies'] += len(r['tests'])
                T['first test passed'] += sum(t['first_delete_write_restores_all'] and t['first_reimpose_row_removes'] for t in r['tests'])
                T['half = 0011,1100'] += sum(t['half'] == ['0011', '1100'] for t in r['tests'])
                T['unheld rows: b394 outcome constant over copies'] += len(r['b394_outcomes_over_copies']) <= 1
                onepair = [q for q in r['Q'].values() if q['one_pair']]
                T['unheld rows with a one-pair Q'] += bool(onepair)
                if r['b394_any']:
                    T['b394 rows'] += 1; T['b394 copies'] += r['b394_copies']
                    per_write.setdefault((f.stem, r['birth']), []).append(r['set'])
                    passing = set()
                    for t in r['tests']:
                        for qk, q in t['second'].items():
                            if q and q['pass4']:
                                passing.add(qk)
                    for qk in passing:
                        qi = r['Q'][qk]
                        b394.append({'stage': f.stem, 'birth': r['birth'], 'set': r['set'], 'Q': qi['Q'],
                                     'six_name_on_P': qi['six_name_on_P'], 'six_name_on_P_minus_carrier': qi['six_name_on_P_minus_carrier'],
                                     'Q_before_write': qi['Q_before_write'], 'carrier_in_lower': qi['carrier_in_lower'],
                                     'carrier_index': qi['carrier_index'], 'partA': r['partA'],
                                     'reimpose_each_cut': all(t['second'][qk]['reimpose_Q_cut_write'] and t['second'][qk]['reimpose_Q_cut_carrier'] for t in r['tests']),
                                     'legal_copies': r['n_legal']})
                elif onepair and r['tests']:
                    t = r['tests'][0]
                    reasons = []
                    for qk, q in t['second'].items():
                        if q:
                            reasons.append(tuple(c for c in ('del_write', 'del_carrier', 'reimpose_Q_both_deleted', 'del_closing') if not q[c]))
                    # the row's best Q: fewest failed conditions
                    best = min(reasons, key=len)
                    fail[' & '.join(best) if best else 'none failed?'] += 1
                    for qk, q in t['second'].items():
                        if q:
                            T['one-pair Qs on failing rows'] += 1
                            T['  with six-name relation on P'] += r['Q'][qk]['six_name_on_P']
                    T['failing rows with a one-pair Q'] += 1
    res = {'stages': len(files), 'totals': dict(T), 'failure_of_best_Q_on_failing_rows': dict(fail),
           'partA_distinct_writes': {k: len(v) for k, v in partA_writes.items()},
           'b394_rows_by_write': {f'{s} birth {b}': v for (s, b), v in per_write.items()}, 'b394_rows': b394,
           'diffs_vs_study': diffs}
    (HERE / 'aggregate.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'b394_rows'}, indent=1, default=str))
    for x in b394:
        print(x)


if __name__ == '__main__':
    main()

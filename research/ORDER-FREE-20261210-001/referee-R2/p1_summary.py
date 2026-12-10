"""Referee R2, point 1: tallies of my own re-orders (p1_orders.py outputs) beside the study's `ord:` records.
Run from the repository root:  .venv/bin/python -B .../referee-R2/p1_summary.py OUT.json IN.json [IN.json ...]
"""
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from longrun import load_results  # noqa: E402

HERE = Path(__file__).resolve().parents[1]


def main():
    data = {}
    for p in sys.argv[2:]:
        data.update(json.loads(Path(p).read_text()))
    rr = load_results(str(HERE / 'runs/reread'))
    out = {'stages': sorted(data), 'per_stage': {}}
    sp = defaultdict(list)
    pooled = defaultdict(lambda: [0, 0])
    per_stage_share = defaultdict(list)
    core_last = defaultdict(lambda: [0, 0])
    same = defaultdict(lambda: [0, 0])
    ff_index = defaultdict(list)
    gate_fail = defaultdict(int)
    unheld = defaultdict(int)
    none = defaultdict(int)
    fresh = defaultdict(int)
    core_sizes = []
    core_forces = 0
    for name, rec in data.items():
        theirs = rr[f'ord:{name}']['result']
        ks_mine = sorted(tuple(k['set']) for k in rec['kinds'])
        ks_theirs = sorted(tuple(sorted(k['set'])) for k in theirs['kinds'])
        law_t = theirs['orders']['law']
        law_m = rec['orders']['law']
        ps = {'kinds': len(ks_mine), 'kind_sets_equal_record': ks_mine == ks_theirs,
              'law_spearman_mine_record': [law_m['spearman'], law_t['spearman_rank_degree']],
              'law_kinds_on_first10_mine_record': [law_m['kinds_on_first10'], law_t['kinds_on_first10']]}
        # law first-forcing: same write as the record?
        idx_t = {tuple(sorted(k['set'])): f for k, f in zip(theirs['kinds'], law_t['forcing'])}
        ps['law_first_forcing_equal_record'] = sum(
            1 for k, f in zip(rec['kinds'], law_m['forcing'])
            if idx_t[tuple(k['set'])]['index'] == f['index'] and idx_t[tuple(k['set'])]['knot'] == f['knot'])
        out['per_stage'][name] = ps
        nk = len(rec['kinds'])
        for k in rec['kinds']:
            core_sizes.append(len(k['core']))
            core_forces += k['core_forces']
        shares = defaultdict(list)
        for o, r in rec['orders'].items():
            t = o.rstrip('0123456789')
            if r is None:
                none[t] += 1
                continue
            sp[t].append(r['spearman'])
            pooled[t][0] += r['kinds_on_first10']
            pooled[t][1] += nk
            shares[t].append(r['kinds_on_first10'] / nk if nk else None)
            if t == 'uni':
                continue
            gate_fail[t] += r['gate_failed_prefixes'] > 0
            unheld[t] += r['unheld_positions'] > 0
            for i, f in enumerate(r['forcing']):
                core_last[t][0] += f['is_core_last']
                core_last[t][1] += 1
                ff_index[t].append(f['index'] / rec['knots'])
                fresh[t] += f['fresh']
                if t != 'law':
                    same[t][0] += f['knot'] == law_m['forcing'][i]['knot']
                    same[t][1] += 1
        if nk:
            for t, x in shares.items():
                per_stage_share[t].append(mean(x))
    out['spearman_mean'] = {t: mean(x) for t, x in sp.items()}
    out['kinds_on_first10_pooled'] = {t: [a, b, a / b if b else None] for t, (a, b) in pooled.items()}
    out['kinds_on_first10_per_stage_mean'] = {t: mean(x) for t, x in per_stage_share.items()}
    out['first_forcing_is_core_last'] = {t: [a, b, a / b] for t, (a, b) in core_last.items()}
    out['law_first_forcing_write_recurs'] = {t: [a, b, a / b] for t, (a, b) in same.items()}
    out['first_forcing_place_median'] = {t: median(x) for t, x in ff_index.items()}
    out['first_forcing_fresh'] = dict(fresh)
    out['orders_with_gate_failure'] = dict(gate_fail)
    out['orders_with_unheld_knot'] = dict(unheld)
    out['orders_none'] = dict(none)
    out['core_size'] = {'median': median(core_sizes), 'min': min(core_sizes), 'max': max(core_sizes),
                        'n': len(core_sizes), 'core_alone_forces': core_forces}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()

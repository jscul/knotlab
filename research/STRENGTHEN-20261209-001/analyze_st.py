"""Tally the strengthening study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/STRENGTHEN-20261209-001/analyze_st.py
"""
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
import json

D = Path(__file__).resolve().parent / 'out'


def label(t, n=5):
    if t['allowed'] == 2 ** n:
        return 'free'
    if t['implied_knot']:
        return f"k{t['conditions']}" if t['conditions'] is not None else f"implied, {t['allowed']} words, not affine"
    return f"part constrained, {t['allowed']} words"


def main():
    res = {}
    for law in ('A', 'walk'):
        # Part 1: the kinds' trajectories up to the 150-name read
        rows = [r for f in sorted(D.glob(f'kinds_{law}_*.json')) for r in json.loads(f.read_text())]
        paths = Counter(); steps = Counter(); lost = Counter(); in_set = Counter(); first_state = Counter()
        through_weaker = 0; direct = 0; via_constrained = 0; n = 0; after = Counter()
        union = Counter(); dele = Counter(); fresh = Counter(); writes = []; mism = 0; forced_defects = Counter()
        for r in rows:
            for s in r['sets']:
                tr = [t for t in s['trajectory'] if t['birth'] <= r['b150']]
                later = [t for t in s['trajectory'] if t['birth'] > r['b150']]
                n += 1
                seq = ['free'] + [label(t) for t in tr]
                paths[' > '.join(seq)] += 1
                writes.append(len(tr))
                for t in tr:
                    lost[t['lost']] += 1; in_set[t['knot_in_set']] += 1
                    steps[label(t)] += 1
                    fresh[t['fresh_birth']] += 1
                    ub = t.get('union_before')
                    union['not read (over 8 names)' if ub is None else ('implied knot' if ub['implied_knot'] else 'not an implied knot')] += 1
                    if t['knot_in_set'] == 3:
                        forced_defects['writing knot holds three names of the kind'] += 1
                for d in s['deletions_at_150']:
                    dele['more than its own loss' if d['words_back'] > d['own_loss'] else ('none' if d['words_back'] == 0 else
                         ('its own loss' if d['words_back'] == d['own_loss'] else 'part of its own loss'))] += 1
                if any(s['direct_here'][N] != s['direct_stored'][N] for N in s['direct_here'] if s['direct_stored'].get(N) is not None):
                    mism += 1
                before = seq[:-1]
                if len(before) == 1:
                    direct += 1
                elif any(x.startswith('part constrained') for x in before[1:]):
                    via_constrained += 1
                else:
                    through_weaker += 1
                first_state[seq[1] if len(seq) > 1 else 'none'] += 1
                for t in later:
                    after[label(t)] += 1
        res[law] = {
            'kinds': n, 'formed_in_one_write_from_free': direct, 'formed_through_weaker_implied_knots_only': through_weaker,
            'passed_through_a_constrained_part': via_constrained,
            'first_state_after_free': dict(first_state.most_common()),
            'words_lost_per_write': dict(sorted(lost.items())), 'writing_knot_names_in_set': dict(sorted(in_set.items())),
            'states_reached': dict(steps.most_common()), 'top_paths': dict(paths.most_common(12)),
            'states_after_150_to_650': dict(after.most_common()),
            'writes_per_kind_mean': round(sum(writes) / len(writes), 3) if writes else None,
            'set_plus_writing_knot_before_each_write': dict(union),
            'writing_knot_a_fresh_birth': dict(fresh),
            'deleting_each_writing_knot_at_150': dict(dele),
            'direct_counts_differing_from_stored': mism,
            'forced_cell_defects': dict(forced_defects),
            'histories': len(rows),
        }
        # Part 3: case-control rates
        srows = [r for f in sorted(D.glob(f'sample_{law}_*.json')) for r in json.loads(f.read_text())]
        state_share = defaultdict(Counter); kinds_by = defaultdict(Counter); total_sets = 0
        for r in srows:
            nsets = comb(r['names_below_40'], 5); total_sets += nsets
            tot = sum(r['sample'].values())
            for key, c in r['sample'].items():
                st, band = key.split('|')
                state_share[st][int(band)] += c / tot * nsets
            for k in r['kinds_below_40']:
                kinds_by[k['state_100']][k['exposure_100'] // 20 * 20] += 1
        rates = {}
        for st in sorted(set(state_share) | set(kinds_by)):
            nk = sum(kinds_by[st].values()); ns = sum(state_share[st].values())
            rates[st] = {'kinds_at_150_in_this_state_at_100': nk, 'estimated_sets_in_state': round(ns), 'rate': (nk / ns) if ns else None,
                         'by_exposure': {b: {'kinds': kinds_by[st][b], 'sets': round(state_share[st][b]),
                                             'rate': (kinds_by[st][b] / state_share[st][b]) if state_share[st][b] else None}
                                         for b in sorted(set(state_share[st]) | set(kinds_by[st]))}}
        res[law]['case_control'] = rates
        fw = Counter()
        for r in srows:
            for key, c in r.get('forward_100_to_150', {}).items():
                fw[key] += c
        res[law]['sample_forward_100_to_150'] = dict(sorted(fw.items()))
        # Part 2: forward from the three-condition sets
        frows = [r for f in sorted(D.glob(f'forward_{law}_*.json')) for r in json.loads(f.read_text())]
        fs = [s for r in frows for s in r['sets']]
        res[law]['forward'] = {
            'sets': len(fs),
            'changed_by_650': sum(bool(s['trajectory']) for s in fs),
            'still_implied_after_change': sum(bool(s['trajectory']) and s['trajectory'][-1]['implied_knot'] for s in fs),
            'tightened_to_fewer_conditions': sum(any((t['conditions'] or 9) < 3 and t['implied_knot'] for t in s['trajectory']) for s in fs),
            'a_five_part_reaching_24_or_fewer': sum(min(s['five_parts_at_end'].values()) <= 24 for s in fs),
            'control_sets': sum(1 for s in fs if s['control']),
            'control_changed_by_650': sum(bool(s['control']['trajectory']) for s in fs if s['control']),
            'control_state_150': dict(Counter(label(s['control']['state_150'], 6) for s in fs if s['control'])),
            'control_a_five_part_reaching_24_or_fewer': sum(min(s['control']['five_parts_at_end'].values()) <= 24 for s in fs if s['control']),
            'pin_triples': dict(Counter(f"admitted {s['pin_triple']['admitted_at_150']}, written {s['pin_triple']['written_by_650']}"
                                        for s in fs if s.get('pin_triple'))),
            'distinct_pin_triples': len({tuple(s['pin_triple']['triple']) + (r['seed'],) for r in frows for s in r['sets'] if s.get('pin_triple')}),
        }
    assert res['A']['histories'] == 146 and res['walk']['histories'] == 41, 'a job lost histories'
    assert res['A']['kinds'] == 1259 and res['walk']['kinds'] == 140, 'kinds missing'
    (D.parent / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1)[:8000])


if __name__ == '__main__':
    main()

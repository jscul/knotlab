"""Referee R1, claim 3: chance per raw draw and expected ready draws, from my own counts.

Held pairs and width at each checkpoint come from my own stage rebuild (rlib loader); the ready writes are the probe's
records (checked in claims 1-2); raw draws per stretch come from my replay (replay_<tape>.json reproduces rawdraws/,
checked: matches_rawdraws). Three conventions for the stretch a checkpoint's chance covers: the next stretch (the
author's), the previous stretch, and the mean of both. Also tallies the record-level statements of finding.md.
"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rlib import load_tape, base_reading  # noqa: E402
from replay import replay  # noqa: E402

STUDY = HERE.parent
TAPES = (('A', 2, 100), ('A', 6, 100), ('A', 8, 100), ('A', 2, 200), ('B47', 1, 100))


def main():
    out, pooled = [], Counter()
    all_records = all_distinct = 0
    actual_total = actual_compat = 0
    cps_with_ready = 0
    for law, seed, W in TAPES:
        start, births, _ = load_tape(law, seed)
        lower, upper, first = base_reading(start, births, W)
        first_birth = first - len(start)          # index of the first upper knot among the births
        at, _, _ = replay(start, births, seed)    # raw draw count at each accepted birth (1-based count)
        rows, distinct, pairs = [], {}, set()
        hz = []
        for i in range(1, 11):
            d = json.loads(gzip.decompress((STUDY / 'probes' / f'{law}_s{seed}_W{W}_cp{i:02d}.json.gz').read_bytes()))
            cp = d['checkpoint_result']
            lo, hi = d['stretch']
            knots = lower + upper[:hi]
            n = max(max(k) for k in knots) + 1
            held = {p for a, b, c in knots for p in ((a, b), (a, c), (b, c))}
            ready = sorted({tuple(r['write']) for r in cp['ready']})
            h = sum(sum(p in held for p in ((a, b), (a, c), (b, c))) / len(held) * 0.9 / n for a, b, c in ready)
            # raw draws: birth index b (0-based in births) is drawn at count at[b]
            end = first_birth + hi                 # births made so far (upper[:hi] plus the lower's births)
            nxt = min(end + (hi - lo), len(at))
            draws_next = at[nxt - 1] - at[end - 1] if nxt > end else 0
            prev_start = first_birth + lo
            draws_prev = at[end - 1] - (at[prev_start - 1] if prev_start > 0 else 0)
            hz.append((h, draws_next, draws_prev))
            for r in cp['ready']:
                distinct.setdefault(tuple(r['write']), []).append(i)
                pairs.add(tuple(sorted(r['outputs'])))
            all_records += len(cp['ready'])
            cps_with_ready += bool(cp['ready'])
            pooled.update({k: v for k, v in cp['tally'].items() if k not in ('parts', 'live_parts')})
            for a_ in d['actual_writes']:
                actual_total += 1
                actual_compat += a_['tally'].get('compatible_pairs', 0) > 0
            rows.append({'checkpoint': i, 'births': hi, 'names_mine': n, 'names_theirs': cp['names'],
                         'held_pairs_mine': len(held), 'held_pairs_theirs': cp['held_pairs'], 'ready': len(ready),
                         'hazard_mine': h, 'hazard_theirs': cp['hazard_per_raw_draw'],
                         'draws_next_stretch': draws_next, 'draws_prev_stretch': draws_prev})
        e_next = sum(h * dn for h, dn, dp in hz)
        e_prev = sum(h * dp for h, dn, dp in hz)
        consecutive = all(v == list(range(v[0], v[0] + len(v))) for v in distinct.values())
        held_counts = Counter(len(v) for v in distinct.values())
        nz = [r['hazard_mine'] for r in rows if r['hazard_mine'] > 0]
        out.append({'tape': f'{law}_s{seed}_W{W}', 'rows': rows, 'expected_next': e_next, 'expected_prev': e_prev,
                    'expected_mean': (e_next + e_prev) / 2,
                    'hazard_range': [min(nz), max(nz)] if nz else None,
                    'checkpoints_with_ready': sum(r['ready'] > 0 for r in rows), 'distinct': len(distinct),
                    'output_pairs': len(pairs), 'ready_checkpoints_consecutive': consecutive,
                    'checkpoints_per_distinct_write': dict(held_counts),
                    'raw_draws_total': at[-1], 'raw_draws_after_base': at[-1] - (at[first_birth - 1] if first_birth else 0),
                    'hazard_match': all(abs(r['hazard_mine'] - r['hazard_theirs']) < 1e-15 for r in rows),
                    'names_match': all(r['names_mine'] == r['names_theirs'] for r in rows),
                    'held_match': all(r['held_pairs_mine'] == r['held_pairs_theirs'] for r in rows)})
        print(out[-1]['tape'], 'E next %.5f prev %.5f mean %.5f' % (e_next, e_prev, (e_next + e_prev) / 2),
              'hazard', out[-1]['hazard_range'], 'cps', out[-1]['checkpoints_with_ready'], 'distinct', len(distinct),
              'pairs', len(pairs), 'consecutive', consecutive, 'match', out[-1]['hazard_match'], out[-1]['names_match'],
              out[-1]['held_match'], flush=True)
    tot = pooled['pairs']
    summary = {'records': all_records, 'checkpoints_with_ready': cps_with_ready,
               'distinct_total': sum(t['distinct'] for t in out), 'output_pairs_total': sum(t['output_pairs'] for t in out),
               'pair_tests': tot, 'compatible': pooled['compatible_pairs'],
               'share': {k: round(pooled[k] / tot, 4) for k in ('joined_impossible_on_base', 'joined_impossible_via_upper',
                                                                 'joined_panel_not_full_before', 'name_clash')},
               'actual_writes_tested': actual_total, 'actual_writes_reaching_a_compatible_pair': actual_compat,
               'pooled': dict(pooled)}
    print(json.dumps(summary), flush=True)
    (HERE / 'claim3.json').write_text(json.dumps({'tapes': out, 'summary': summary}, indent=1) + '\n')


if __name__ == '__main__':
    main()

"""Replay a prepared four-law first layer with nine genuine read distinctions.

Only the recorded round engine is reused. The reading enumerates assignments
to the entire before/after stage. Each case contains a single completed round.
"""

import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import resource
import time

from role_audit import solve


ROOT = Path(__file__).resolve().parents[3]
ENGINE = (ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/'
          'PARTS-MEET-AGAIN-20261124-001A-E001_meet_again/pm.py')
START = [(0, 2, 4), (0, 3, 5), (1, 2, 5), (6, 7, 8)]
READ = [(0, 1, 6), (2, 3, 7), (4, 5, 8)]
COVER = [*START[:3], (1, 3, 4)]


def word_counts(laws, n):
    law_masks = [sum(1 << x for x in law) for law in laws]
    block_masks = [sum(1 << x for x in b) for b in READ]
    counts = Counter()
    for assignment in range(1 << n):
        if all((assignment & mask) not in (0, mask) for mask in law_masks):
            word = ''.join('1' if (assignment & b).bit_count() >= 2 else '0' for b in block_masks)
            counts[word] += 1
    return dict(sorted(counts.items()))


def run(pm, floor):
    state = pm.from_stars(START)
    rule = pm.Law(take='MET', treatment='CANCEL-OFFSHOOT', release='RELEASE', fillers=False,
                  no_offshoot=False, knot_law='nae', closing='IMPLIED', choice='OLDEST', ration=floor)
    initial = word_counts(state.places, len(state.holders))
    record = pm.round_step(state, rule)
    assert not record['stalled'] and not record['residual_stall']
    all_ternary = [tuple(law) for law in state.places if len(law) == 3]
    seen = set(tuple(sorted(law)) for law in all_ternary)
    born = [tuple(state.places[i]) for i, t in enumerate(state.made) if t and len(state.places[i]) == 3]
    ages = [1] * len(born)
    return {'fresh_count': floor, 'start': START, 'three_blocks_read': READ,
            'four_law_cover': COVER, 'before': initial, 'after': word_counts(state.places, len(state.holders)),
            'after_removing_three_parent_birth': word_counts([law for i, law in enumerate(state.places)
                                                             if len(state.parents[i]) != 3], len(state.holders)),
            'cover_present': all(tuple(sorted(law)) in seen for law in COVER), 'laws_after': state.places,
            'knots_after': len(state.places), 'distinctions_after': len(state.holders),
            'births': [{'knot': k, 'parents': ps, 'round': age, 'places': state.places[k]}
                       for k, (ps, age) in enumerate(zip(state.parents, state.made)) if age],
            'only_ternary_births_selected': {'laws': born, 'fixed_rounds': ages,
                      'outside_allowed': solve(born, 6000, fixed=ages, fresh_floor=int(floor[-1]))['status'],
                      'outside_forbidden': solve(born, 6000, fixed=ages, fresh_floor=int(floor[-1]),
                                                 outside=False)['status']}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true')
    p.add_argument('--output', required=True, type=Path)
    opts = p.parse_args()
    start = time.monotonic()
    spec = importlib.util.spec_from_file_location('recorded_meeting_rule', ENGINE)
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    cases = [run(pm, f) for f in (('FLOOR0',) if opts.pilot else ('FLOOR0', 'FLOOR1'))]
    out = {'engine_source': str(ENGINE.relative_to(ROOT)), 'pilot': opts.pilot,
           'cases': cases, 'seconds': round(time.monotonic() - start, 4),
           'peak_resident_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    opts.output.write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps([{k: c[k] for k in ('fresh_count', 'cover_present', 'before', 'after')} for c in cases]))


if __name__ == '__main__':
    main()

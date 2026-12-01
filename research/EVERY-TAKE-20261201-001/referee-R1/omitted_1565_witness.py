"""Check explicit prior control rosters on censored one-take departures."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from actual_states import RawStates
from crossing import stage_crossings
from replay_growth import grow


HERE = Path(__file__).resolve().parent
START = 1565


def control_candidates():
    source = HERE.parents[1] / 'ONE-BLOCK-20261201-001' / 'referee-R1' / 'crossing_completion.json'
    rosters = set()
    for row in json.loads(source.read_text())['rows']:
        if row['key'][0] == 'MN' and row['key'][1] == START:
            rosters.update(tuple(sorted(tuple(sorted(block)) for block in triple))
                           for triple in row['strict_triples'])
    assert rosters
    return sorted(rosters)


def word_value(state, triple):
    return sum((sum((state >> v) & 1 for v in block) >= 2) << i for i, block in enumerate(triple))


def ambiguity(raw, block):
    vote = raw.lower(block)
    witnesses = []
    for law in raw.laws:
        for assignment in range(1, (1 << len(law)) - 1):
            pins = [(v + 1) * (1 if (assignment >> i) & 1 else -1) for i, v in enumerate(law)]
            zero = raw.witness([*pins, -vote])
            if zero is None:
                continue
            one = raw.witness([*pins, vote])
            if one is None:
                continue
            assert sum((zero >> v) & 1 for v in block) < 2 <= sum((one >> v) & 1 for v in block)
            assert all(((zero ^ one) >> v) & 1 == 0 for v in law)
            witnesses.append((hex(zero), hex(one)))
            break
        else:
            return None
    return witnesses


def target(departure, candidates):
    started = perf_counter()
    growth = grow(START, mode='DEV', deviation=departure)
    stage = growth.stages.get(12)
    if stage is None:
        return {'start': START, 'departure': departure, 'status': 'unread: growth stopped',
                'rounds_done': max(growth.stages)}

    raw = RawStates(stage.rows)
    outcomes, passes, check_blocks = Counter(), [], {}
    try:
        for triple in candidates:
            all_names = set(v for block in triple for v in block)
            assert len(triple) == 3 and len(all_names) == 9 and all(len(block) == 3 for block in triple)
            if not all_names <= set(raw.raw_names) or any(pair in raw.conflicts
                                                          for block in triple for pair in combinations(block, 2)):
                outcomes['failed structural test'] += 1
                continue
            readings = [raw.lower(b) for b in triple]
            words = {}
            for word in range(4):
                state = raw.witness([t if (word >> j) & 1 else -t for j, t in enumerate(readings)])
                if state is not None:
                    other = state ^ raw.full
                    assert raw.valid(other) and word_value(state, triple) == word
                    assert word_value(other, triple) == word ^ 7
                    words.update({word: hex(state), word ^ 7: hex(other)})
            if set(words) != set(range(1, 7)):
                outcomes['failed six-word test'] += 1
                continue
            for block in triple:
                if block not in check_blocks:
                    check_blocks[block] = ambiguity(raw, block)
            if any(check_blocks[b] is None for b in triple):
                outcomes['failed single-law ambiguity'] += 1
                continue
            outcomes['strict'] += 1
            passes.append({'triple': triple, 'six_word_witnesses': words})
    finally:
        raw.close()

    crossings = stage_crossings(row['triple'] for row in passes)
    return {
        'start': START, 'departure': departure, 'status': 'tested explicit candidate rosters', 'rounds_done': 12,
        'stage_hash': stage.stage_hash, 'distinctions': stage.n_distinctions, 'rows': stage.rows,
        'candidate_outcomes': dict(outcomes), 'checked_strict_triples': passes,
        'ambiguity_witnesses_by_block': [
            {'block': block, 'witness_pairs': check_blocks[block]}
            for block in sorted({b for row in passes for b in row['triple']})
        ],
        'crossings_among_checked_triples': crossings, 'seconds': perf_counter() - started,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', type=int, nargs=2, action='append', required=True)
    args = parser.parse_args()
    candidates = control_candidates()
    for take, alt in args.case:
        print(json.dumps(target((take, alt), candidates), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()

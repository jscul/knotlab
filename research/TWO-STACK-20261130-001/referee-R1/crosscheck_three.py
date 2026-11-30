"""Apply the other counting method to the three-holder witness independently."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from carriers import recount, equal_word_counts, UPPER_LAWS, project

HERE = Path(__file__).resolve().parent


def top(word):
    return sum(int(((word >> (3*i)) & 7).bit_count() >= 2) << i for i in range(3))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    pilot = parser.parse_args().pilot
    start = perf_counter()
    data = json.loads((HERE / 'three_carrier.json').read_text())
    laws = data['laws']
    size = 16 if pilot else 512
    states, readings, added = recount(laws, 9, size)
    if pilot:
        print('Prefix', size, 'seconds', perf_counter() - start)
    else:
        image = set(readings)
        assert image == {w for w in range(512) if all(project(w, k) in range(1,7) for k in UPPER_LAWS)}
        assert len(states) == data['allowed_states']
        assert Counter(map(top,readings)) == {int(k): v for k,v in data['top_counts'].items()}
        for i, row in enumerate(added):
            own = tuple(v//3 for v in laws[i])
            total = equal_word_counts(row, top)
            local = equal_word_counts(row, lambda w: project(w, own))
            joint = [sum(n for w,n in enumerate(row) if top(w) == project(w,own) == e) for e in (0,7)]
            for counts,key in ((total, 'top_equal_counts_by_deleted_law'),
                               (local, 'own_upper_equal_counts_by_deleted_law'),
                               (joint, 'equal_at_top_and_own_upper_by_deleted_law')):
                assert counts == [data[key][i][e] for e in ('0','7')]
        constrained = [k for k in combinations(range(9), 3) if len({project(w,k) for w in image}) < 8]
        assert set(constrained) == set(UPPER_LAWS)
        result = {'assignments_accounted_for': 2**27, 'allowed_states': len(states), 'middle_words': len(image),
                  'all_middle_triples_checked': 84, 'only_constrained_middle_triples': constrained,
                  'raw_law_deletion_histograms_matched_top_own_and_joint': len(added)}
        (HERE/'crosscheck_three.json').write_text(json.dumps(result, indent=2)+'\n')
        print(json.dumps(result))

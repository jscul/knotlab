"""Check the producer's supplied physical witnesses directly and compare independent layers."""

from hashlib import sha256
from pathlib import Path
import json

from physical import develop, gate, menu, structure


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / 'WEAVE-MEMORY-20261206-001A'


def census_rows():
    translate = {(False, 'none', False): 'bare', (False, 'local', False): 'local',
                 (False, 'none', True): 'no_fifths', (False, 'local', True): 'both',
                 (True, 'none', False): 'strict', (True, 'local', False): 'strict_local',
                 (True, 'none', True): 'strict_no_fifths', (True, 'local', True): 'strict_both'}
    data = json.loads((HERE / 'boundary_12.json').read_text())
    lookup = {translate[r['strict'], r['priority'], r['no_adjacent_fifths']]: r for r in data}
    lookup['primitive_both'] = lookup['strict_both']
    for mode, filename in (('global', 'global_15.json'), ('global_both', 'global_guard_15.json')):
        lookup[mode] = json.loads((HERE / filename).read_text())
    return lookup


def check():
    independent = census_rows()
    result = {}
    for path in sorted(SOURCE.glob('search_*.json')):
        raw = path.read_bytes()
        data = json.loads(raw)
        rule = data['rule']
        args = (rule['strict'], rule['priority'], rule['no_fifths'])
        kw = {'adjacency': rule['adjacency'], 'readiness': rule['readiness']}
        witnesses = {}
        for kind, receipt in data['certificates'].items():
            rows = [tuple(t) for t in [[0, 1, 2], *receipt['writes']]]
            assert sorted(rows) == list(map(tuple, receipt['end']))
            for i, t in enumerate(rows[1:], 1):
                assert t in menu(rows[:i], *args, **kw)
            truth = [gate(rows[:i]) for i in range(1, len(rows) + 1)]
            assert menu(rows, *args, **kw) == sorted(tuple(v['offer']) for v in receipt['full_next_menu']
                                                      if isinstance(v['verdict'], list))
            stated = receipt['observable']
            _, _, ends, counts = structure(rows)
            if kind == 'locked_six':
                assert set(stated['names']) == {v for v in ends if counts[v] == 6}
            elif kind == 'incompatible_fifths':
                v, w = stated['shared_pair']
                assert counts[v] == counts[w] == 5 and w in ends[v]
                assert set((v, *ends[v])) != set((w, *ends[w]))
            elif kind == 'stranded_fifth':
                v = stated['name']
                required = tuple(stated['required_closing'])
                assert counts[v] == 5 and required == tuple(sorted((v, *ends[v])))
                assert required not in menu(rows, *args, **kw)
                assert all(counts[x] == k for x, k in zip(stated['blocking_pair'], stated['blocking_counts_before']))
            elif kind == 'coincident_development':
                actual = {tuple(sorted((a, b))) for a, b, _ in develop(rows)}
                assert set(map(tuple, stated['same_position'])) <= actual
            elif kind == 'empty_menu':
                assert not menu(rows, *args, **kw)
            else:
                raise ValueError(kind)
            witnesses[kind] = {'knots':len(rows), 'final_binary_states':truth[-1]}
        mode = data['mode']
        matched = 0
        if mode in independent:
            for a, b in zip(data['complete_layers'], independent[mode]['levels']):
                assert (a['knots'], a['classes']) == (b['knots'], b['boundary_words'])
                matched += 1
        result[mode] = {'source_sha256': sha256(raw).hexdigest(), 'physical_witnesses':witnesses,
                        'physical_count_equals_independent_boundary_count_through':matched}
    return result


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))

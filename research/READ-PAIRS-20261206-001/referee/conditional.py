"""Check the local conditional action and all physical denominators independently of the view census."""

from collections import Counter, defaultdict
from itertools import permutations
import json

from history import readings


def local_suggestion(payer, rows_at):
    required = set()
    for center, near in (payer, payer[::-1]):
        local = rows_at[center]
        if len(local) == 5:
            in_link = Counter(v for t in local for v in t if v != center)
            ends = {v for v, k in in_link.items() if k == 1}
            assert len(ends) == 2 and near in ends
            other, = ends - {near}
            required.add(other)
    return required


def full(roles, distinct, limit=578):
    counts, snapshots, first_old = Counter(), {}, None
    rows_at = defaultdict(list)
    for rows, candidates, wanted, names in readings(roles, limit, distinct=distinct):
        step = len(rows)
        for u in rows[-1]:
            rows_at[u].append(rows[-1])
        counts['prefixes'] += 1
        counts['singly_held'] += len(candidates)
        counts['enabled'] += len(wanted)
        counts['idle'] += len(candidates) - len(wanted)
        active_old, idle_old = {}, {}
        for p in candidates:
            suggestions = local_suggestion(p, rows_at)
            two_fives = all(len(rows_at[u]) == 5 for u in p)
            counts['two_fives'] += int(two_fives)
            if p in wanted:
                actual = wanted[p]
                assert suggestions == (set() if actual is None else {actual})
                inc = rows_at[p[0]] + rows_at[p[1]]
                names_one = {v for t in inc for v in t}
                if actual is None:
                    counts['active_fresh'] += 1
                else:
                    counts['active_old'] += 1
                    assert actual in names_one and len(inc) > 0
                    active_old[p] = tuple(sorted((*p, actual)))
                    if first_old is None:
                        first_old = {'knots':step, 'payer':p, 'third':actual, 'rows':rows,
                                     'endpoint_knot_counts':[len(rows_at[u]) for u in p],
                                     'other_boundary_names':sorted(suggestions),
                                     'root_one_names':sorted(names_one)}
            elif suggestions:
                counts['idle_with_a_five'] += 1
                z, = suggestions
                idle_old[p] = tuple(sorted((*p, z)))
        assert sorted(active_old.values()) == sorted(idle_old.values())
        counts['alternative_idle_payer_same_old_triple'] += len(idle_old)
        if step in (8, 18, 32, 98, 242, 578):
            snapshots[step] = {'names':len(names),'last_boundary_size':len(candidates), 'cumulative':dict(counts)}
    assert counts['two_fives'] == 0
    assert counts['enabled'] == limit + (0 if distinct else 3)
    assert counts['enabled'] == counts['active_old'] + counts['active_fresh']
    return {'roles':roles, 'distinct_start':distinct, 'nested_panels':snapshots,'first_old':first_old}


if __name__ == '__main__':
    reports = [full(roles, False) for roles in permutations(range(3))]
    assert all(r['nested_panels'] == reports[0]['nested_panels'] for r in reports)
    print(json.dumps({'uniform':reports, 'distinct':full((0, 1, 2), True)}, indent=2))

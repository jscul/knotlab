"""Referee selected route and literal lower states without opening upper proposals."""

from argparse import ArgumentParser
from time import perf_counter

from pysat.solvers import Minisat22

from earlier import ARTIFACTS, file_sha, names, object_sha, prepare, read, save
from directed_cost import DirectedCosts
from faithful_replay import realizes
from job import cases, paths
from measured_projection import clauses, project
from pair_bank import STRATA


def strict_refusals(geometry, lower, roles, rows):
    decisions = []
    with Minisat22(bootstrap_with=clauses(lower)) as sat:
        for raw in rows:
            if raw['stratum'] != STRATA[0] or not raw.get('failed_pre_top_criteria'):
                continue
            a, b = (prepare(roles[i]) for i in raw['ordered_role_ids'])
            x = raw['shared']
            xbit = 1 << x
            flipped = bool((a.ones ^ b.ones) & xbit)
            direct = geometry.score(x, tuple(names(a.observed)), tuple(names(b.observed)), literal=True)
            assert direct['all_cross_pairs_every_cheapest_through_x']
            signed = tuple(map(tuple, raw['signed']['nominated_original_pins']))
            fixed = signed + a.a_intact_reverse + tuple((u, v ^ flipped) for u, v in b.a_intact_reverse)
            domains = {v: {b for u, b in fixed if u == v} for v, _ in fixed}
            clashes = sorted(v for v, sign in domains.items() if len(sign) == 2)
            live = not clashes and sat.solve(assumptions=[v + 1 if b else -v - 1 for v, b in fixed])
            assert live == raw['signed']['earlier_A_intact_context']
            assert flipped != raw['signed']['part_outputs_aligned']
            if not live:
                assert not sat.solve(assumptions=[v + 1 if not b else -v - 1 for v, b in fixed])
            decisions.append({'position': raw['position'], 'shared': x, 'forced_output_alignment': not flipped,
                              'signed_earlier_pins_in_either_orientation_possible': live,
                              'contradictory_original_pins': clashes, 'known_literal_refusals': raw['failed_pre_top_criteria']})
    return decisions


def verify_cell(cell):
    began = perf_counter()
    roles_path, docket_path = paths(cell)
    sides, docket = read(roles_path), read(docket_path)
    assert docket['bank_artifact_sha256'] == file_sha(roles_path)
    rows = tuple(map(tuple, sides['base']))
    n = sides['n']
    assert object_sha(rows) == sides['base_sha256'] == docket['base_sha256']
    g = DirectedCosts(rows)
    recorded = []
    for index in docket['fixed_upper_search_positions']:
        raw = docket['docket'][index - 1]
        assert raw['position'] == index and not raw['failed_pre_top_criteria']
        a, b = (prepare(sides['roles'][i]) for i in raw['ordered_role_ids'])
        x = raw['shared']
        assert a.observed & b.observed == 1 << x and not a.cut_mask & b.cut_mask
        route = g.score(x, tuple(names(a.observed)), tuple(names(b.observed)), literal=True)
        if raw['originals'].get('route_checks'):
            assert [list(line) for line in route['checks']] == raw['originals']['route_checks']['checks']
        assert set(raw['originals']['axes']) == set(names(a.observed | b.observed))
        single = [project(rows, tuple(names(side.observed)), ()) for side in (a, b)]
        joint = project(rows, tuple(raw['originals']['axes']), (), fallback=1 << 15)
        assert all(proof['status'] == 'exact' for proof in single)
        assert joint['status'] in ('exact', 'unresolved')
        assert joint['status'] == 'exact' or route['all_cross_pairs_some_cheapest_through_x'] or raw['originals']['status'] == 'full'
        checked = []
        sign = tuple(map(tuple, raw['signed']['nominated_original_pins']))
        for group, cut in ((raw['signed']['originals_hex'], None),
                           (raw['signed']['A_context_originals_hex'], None),
                           *((r['actual_originals'], r['index']) for r in raw['signed']['literal_cut_states_hex'])):
            one, two = map(lambda word: int(word, 16), group)
            assert one ^ two == (1 << n) - 1
            assert all(one >> v & 1 == value and two >> v & 1 == 1-value for v, value in sign)
            target = rows if cut is None else rows[:cut] + rows[cut + 1:]
            assert realizes(target, one) and realizes(target, two)
            if cut is not None:
                assert not realizes((rows[cut],), one) and not realizes((rows[cut],), two)
            checked.append(cut)
        assert len(set(checked) - {None}) == 16 and len(checked) == 18
        recorded.append({'position': index, 'stratum': raw['stratum'], 'route': route,
                         'individual': single, 'joint': joint, 'original_omissions_checked_both_signs': checked[2:],
                         'original_states_checked': 36})
    strict = strict_refusals(g, rows, sides['roles'], docket['docket'])
    return {'cell': cell, 'docket_sha256': file_sha(docket_path), 'rows': recorded,
            'strict_signed_refusals': strict, 'seconds': perf_counter() - began}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--cell', choices=[name for name, _ in cases()])
    args = cli.parse_args()
    cells = (args.cell,) if args.cell else tuple(name for name, _ in cases())
    for cell in cells:
        check = verify_cell(cell)
        path = ARTIFACTS / 'sources' / f'{cell}-qualified-audit.json.gz'
        save(path, check)
        print(cell, len(check['rows']), 'seconds', round(check['seconds'], 3), file_sha(path), flush=True)


if __name__ == '__main__':
    main()

"""Recount the growth opportunities and test a fixed sample with distinction ages.

The only study inputs are the recorded middle representatives and result logs.
Each block orders its omitted members by first occurrence. The per-cover parity
uses increasing names for the two included members. Every parity is retained.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import resource
import time

import z3


HERE = Path(__file__).resolve().parent
RAW = HERE.parent / 'out'
SEED = 20261201


def block_patterns(n):
    patterns = [()]
    for _ in range(n):
        patterns = [p + (j,) for p in patterns
                    for j in range(min(3, max(p, default=-1) + 2))]
    return patterns


def candidate_rows(upper):
    triples = [tuple(slot + 3 * group for group, slot in enumerate(t)) for t in upper]
    through = [[i for i, triple in enumerate(triples) if b in triple] for b in range(9)]
    for patterns in itertools.product(*(block_patterns(len(cs)) for cs in through)):
        # Two members if every cover in this block omits the same member, three otherwise.
        used = sum((2 if len(set(p)) == 1 else 3) for p in patterns if p)
        if used < 4 * len(triples) + 1:
            continue
        members = { (c, b): [3 * b + x for x in range(3) if x != omitted]
                    for b, (cs, p) in enumerate(zip(through, patterns))
                    for c, omitted in zip(cs, p) }
        choices = []
        for c, triple in enumerate(triples):
            tables = [[], []]
            for bits in itertools.product((0, 1), repeat=3):
                law = tuple(members[c, b][v] for b, v in zip(triple, bits))
                tables[sum(bits) % 2].append(law)
            choices.append(tables)
        for parity in itertools.product((0, 1), repeat=len(triples)):
            laws = [law for tables, p in zip(choices, parity) for law in tables[p]]
            yield used, patterns, parity, laws


def can_order(laws, max_take=1):
    """Exact for the relaxation that only limits third-or-later selected holdings.

    If a last law would have at most max_take such holdings, removing it only
    decreases the other counts. Greedy deletion reaches the largest remainder
    on which every law has more than max_take places held by at least three laws.
    A nonempty remainder itself contradicts any chronological order.
    """
    counts = Counter(x for law in laws for x in law)
    remainder = list(range(len(laws)))
    while remainder:
        eligible = [j for j in remainder if sum(counts[x] >= 3 for x in laws[j]) <= max_take]
        if not eligible:
            break
        deleting = set(eligible)
        for j in eligible:
            counts.subtract(laws[j])
        remainder = [j for j in remainder if j not in deleting]
    return remainder


def role_problem(laws, max_take, fresh_floor, timeout_ms, outside=True):
    """Project a distinction's first two ages, allowing its holders to be outside.

    The first two holders are either starts together or one round apart. A
    visible law present at their age must be the corresponding unique holder,
    except that two visible starts may share. Any remaining occurrence is a
    take strictly after the second age. An outside first or second holder needs
    no explicit knot and omitted starts are unrestricted. A singleton can have
    its (unseen) second holder after the last recorded round. Whole-subset mode
    only requires that the first two holders be visible when they exist; it does
    not impose the engine's condition on candidates for a take.
    """
    holders = defaultdict(list)
    for i, law in enumerate(laws):
        for x in law:
            holders[x].append(i)
    solver = z3.Solver()
    solver.set(timeout=timeout_ms)
    age = [z3.Int(f'r{i}') for i in range(len(laws))]
    first = {x: z3.Int(f'f{x}') for x in holders}
    second = {x: z3.Int(f's{x}') for x in holders}
    solver.add(*(a >= 0 for a in age))
    for x, js in holders.items():
        f, s = first[x], second[x]
        solver.add(f >= 0, z3.Or(z3.And(f == 0, s == 0), s == f + 1))
        solver.add(*(age[j] >= f for j in js))
        started_twice = s == 0
        first_here = [age[j] == f for j in js]
        second_here = [age[j] == s for j in js]
        if len(js) >= 2:
            solver.add(z3.Implies(z3.Not(started_twice), z3.AtMost(*first_here, 1)))
            solver.add(z3.Implies(z3.Not(started_twice), z3.AtMost(*second_here, 1)))
        if len(js) >= 3:
            solver.add(z3.Implies(started_twice, z3.AtMost(*first_here, 2)))
        if not outside:
            solver.add(z3.Or(*first_here))
            if len(js) == 1:
                solver.add(s > age[js[0]], *(s > a for a in age))
            else:
                solver.add(z3.Implies(started_twice, z3.AtLeast(*first_here, 2)), z3.Or(*second_here))
    for j, law in enumerate(laws):
        eligible = [age[j] == second[x] for x in law]
        later = [age[j] > second[x] for x in law]
        solver.add(z3.Implies(age[j] > 0, z3.Or(*eligible)))
        solver.add(z3.AtMost(*later, max_take))
        if fresh_floor:
            solver.add(z3.Implies(age[j] > 0, z3.Or(*(age[j] == first[x] for x in law))))
    for i, j in itertools.permutations(range(len(laws)), 2):
        both = sorted(set(laws[i]) & set(laws[j]))
        if len(both) < 2:
            continue
        supplies = [z3.And(age[i] == first[x], age[j] == second[x]) for x in both]
        solver.add(z3.Implies(age[j] > 0, z3.AtMost(*supplies, 1)))
        for x, supply in zip(both, supplies):
            solver.add(z3.Implies(z3.And(age[j] > 0, supply),
                                  z3.And(*(age[j] <= second[y] for y in both if y != x))))
    return solver, age, first, second


def verify_witness(laws, ages, moments, max_take, fresh_floor, outside):
    """Read a returned assignment directly, without a solver."""
    assert len(ages) == len(laws) and min(ages) >= 0
    origin = {}
    for x, (first, second) in moments.items():
        owners = [k for k, law in enumerate(laws) if x in law]
        times = [ages[k] for k in owners]
        assert first >= 0 and min(times) >= first
        if second == 0:
            assert first == 0 and times.count(0) <= 2
            assert outside or times.count(0) == 2
        else:
            assert second == first + 1 and times.count(first) <= 1 and times.count(second) <= 1
            if not outside:
                assert first in times and (second in times or (len(owners) == 1 and second > max(ages)))
        origin[x] = next((k for k in owners if ages[k] == first), None)
    takes = []
    for law, t in zip(laws, ages):
        taken = [x for x in law if t > moments[x][1]]
        assert len(taken) <= max_take
        takes.append(len(taken))
        if t == 0:
            assert not taken
            continue
        receipts = [x for x in law if t == moments[x][1]]
        made = [x for x in law if t == moments[x][0]]
        assert receipts and len(made) >= fresh_floor and len(receipts + made + taken) == len(law)
        parents = [origin[x] for x in receipts if origin[x] is not None]
        assert len(parents) == len(set(parents))
        assert all(x not in laws[parent] for parent in parents for x in taken)
    return takes


def solve(laws, timeout_ms, *, max_take=1, fresh_floor=0, outside=True, fixed=None, want_witness=False):
    begin = time.monotonic()
    solver, age, first, second = role_problem(laws, max_take, fresh_floor, timeout_ms, outside)
    if fixed is not None:
        solver.add(*(a == n for a, n in zip(age, fixed)))
    result = solver.check()
    row = {'status': str(result), 'seconds': round(time.monotonic() - begin, 4)}
    if result == z3.unknown:
        row['reason'] = solver.reason_unknown()
    if result == z3.sat and want_witness:
        model = solver.model()
        row['rounds'] = [model.eval(a).as_long() for a in age]
        row['first_and_second_ages'] = {
            x: [model.eval(first[x]).as_long(), model.eval(second[x]).as_long()] for x in first}
        row['verified_takes_per_law'] = verify_witness(laws, row['rounds'], row['first_and_second_ages'],
                                                     max_take, fresh_floor, outside)
    return row


def inventory(pilot=False, keep_survivors=False):
    raw_classes = json.loads((RAW / 'minimal.json').read_text())['classes']
    opportunity = {}
    picked = defaultdict(list)
    survivors = []
    for ci, entry in enumerate(raw_classes):
        if entry['size'] > 6 or (pilot and ci not in (0, 1, 10)):
            continue
        groups = Counter()
        rows = candidate_rows(entry['representative'])
        if pilot:
            rows = itertools.islice(rows, 12)
        for used, patterns, parity, laws in rows:
            remainder = can_order(laws)
            label = (used, len(remainder))
            groups[label] += 1
            if keep_survivors and not remainder:
                survivors.append((ci, used, patterns, parity, laws))
            key = (ci, used, bool(remainder))
            serial = json.dumps([ci, patterns, parity, SEED], separators=(',', ':')).encode()
            digest = hashlib.sha256(serial).hexdigest()
            best = picked[key]
            if len(best) < 2 or digest < best[-1][0]:
                best.append((digest, patterns, parity, laws, remainder))
                best.sort()
                del best[2:]
        opportunity[ci] = [{'used': d, 'remaining_laws': n, 'cases': v}
                           for (d, n), v in sorted(groups.items())]
    return opportunity, picked, survivors


def controls(timeout_ms):
    cover = [(0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4)]
    probes = [
        ('one four-law cover, all four knots supplied as starts', cover, [0, 0, 0, 0], {}),
        ('one four-law cover, three starts and a birth with three parents', cover, [0, 0, 0, 1], {}),
        ('same rounds, a birth must make a fresh distinction', cover, [0, 0, 0, 1], {'fresh_floor': 1}),
        ('three selected laws sharing a distinction, every start outside',
         [(0, 1, 2), (0, 3, 4), (0, 5, 6)], [1, 1, 1], {}),
        ('same birth rounds without outside holders',
         [(0, 1, 2), (0, 3, 4), (0, 5, 6)], [1, 1, 1], {'outside': False}),
        ('three starts with one distinction held by all three',
         [(0, 1, 2), (0, 3, 4), (0, 5, 6)], [0, 0, 0], {}),
        ('one birth taking two distinctions shared by the two starts', [(0, 1, 2), (0, 1, 3), (0, 1, 4)], [0, 0, 1], {}),
        ('same ages after allowing two takes', [(0, 1, 2), (0, 1, 3), (0, 1, 4)], [0, 0, 1], {'max_take': 2}),
    ]
    return [dict(description=name, laws=laws, fixed_rounds=fixed, settings=kwargs,
                 **solve(laws, timeout_ms, fixed=fixed, want_witness=True, **kwargs))
            for name, laws, fixed, kwargs in probes]


def deposited_counts(opportunity):
    records = []
    for ci, grouped in opportunity.items():
        if not grouped:
            continue
        log = RAW / f'enumerate4_{ci}.log'
        saved = [json.loads(line) for line in log.read_text().splitlines() if line.strip()]
        if len(saved) != 1 or saved[0]['class'] != ci:
            raise ValueError(f'Unexpected results in {log.name}')
        line = saved[0]
        hits_file = RAW / f'enumerate4_hits_{ci}.json'
        hits = json.loads(hits_file.read_text())
        fresh_count = sum(g['cases'] for g in grouped)
        records.append({'class': ci, 'fresh_inventory': fresh_count, 'recorded_count': line['carriers read'],
                        'count_matches': fresh_count == line['carriers read'], 'admitted': line['admitted'],
                        'unknown': line['unknown'], 'hit_records': len(hits),
                        'result_record_matches': len(hits) == line['unknown'] + line['admitted']})
    return records


def two_take_comparisons(timeout_ms, pilot):
    middle = json.loads((RAW / 'minimal.json').read_text())['classes']
    classes = (0,) if pilot else (0, 1, 10, 12, 13, 14, 16)
    cases = []
    for ci in classes:
        # Same first generated carrier in each occupied middle class, under each setting.
        used, omissions, parities, laws = next(candidate_rows(middle[ci]['representative']))
        answers = [dict(max_takes=t, **solve(laws, timeout_ms, max_take=t, want_witness=True))
                   for t in (1, 2)]
        cases.append({'class': ci, 'used': used, 'laws': laws, 'omissions': omissions,
                      'parity': parities, 'cases': answers})
    return cases


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--pilot', action='store_true')
    args.add_argument('--survivors', action='store_true',
                      help='Solve every row left by the one-take ordering test.')
    args.add_argument('--two-takes', action='store_true', help='Paired checks of the one-take setting.')
    args.add_argument('--timeout-ms', type=int, default=6000)
    args.add_argument('--output', required=True, type=Path)
    args = args.parse_args()
    begin = time.monotonic()
    if args.two_takes:
        cases = two_take_comparisons(args.timeout_ms, args.pilot)
        values = {'pilot': args.pilot, 'timeout_ms': args.timeout_ms, 'cases': cases,
                  'seconds': round(time.monotonic() - begin, 4),
                  'peak_resident_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        args.output.write_text(json.dumps(values, indent=2) + '\n')
        print(json.dumps([[r['class'], *[s['status'] for s in r['cases']]] for r in cases]))
        return
    # Finding survivors in all classes takes under two seconds on the timed run.
    opportunity, picked, survivors = inventory(args.pilot and not args.survivors, args.survivors)
    inventory_seconds = round(time.monotonic() - begin, 4)
    if args.survivors:
        if args.pilot:
            survivors = [next(c for c in survivors if c[0] == ci)
                         for ci in sorted({c[0] for c in survivors})]
        solved = [dict(class_index=ci, used=d, omissions=p, parity=bits,
                       **solve(laws, args.timeout_ms)) for ci, d, p, bits, laws in survivors]
        result = {'pilot': args.pilot, 'timeout_ms': args.timeout_ms, 'rows': solved,
                  'totals': dict(Counter(r['status'] for r in solved)),
                  'seconds_for_inventory': inventory_seconds,
                  'seconds': round(time.monotonic() - begin, 4),
                  'peak_resident_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        args.output.write_text(json.dumps(result, separators=(',', ':')) + '\n')
        print(json.dumps({k: v for k, v in result.items() if k != 'rows'}))
        return
    chosen = []
    for key, best in sorted(picked.items()):
        for digest, patterns, parity, laws, remainder in best:
            ci, used, has_remainder = key
            chosen.append({'class': ci, 'used': used, 'law_count': len(laws),
                           'remainder': remainder, 'selection_digest': digest,
                           'omissions': patterns, 'parity': parity, 'laws': laws})
    tested = []
    if args.pilot:
        # Time one case per middle layer size, retaining the full run's solver settings.
        chosen = [next(c for c in chosen if c['law_count'] == n) for n in (16, 20, 24)]
    for case in chosen:
        tested.append(dict(**case, **solve(case['laws'], args.timeout_ms)))
    extra = controls(args.timeout_ms)
    result = {'sample_rule': 'Two least SHA-256 digests of [class, omission partitions, parity, seed] as compact JSON per (class, used member count, nonempty remainder) stratum.',
              'seed': SEED, 'pilot': args.pilot, 'solver_timeout_ms': args.timeout_ms,
              'all_rows_by_class': opportunity, 'sampled_rows': tested, 'controls': extra,
              'comparison_to_growth_logs': [] if args.pilot else deposited_counts(opportunity),
              'seconds_for_inventory': inventory_seconds,
              'seconds': round(time.monotonic() - begin, 4),
              'peak_resident_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'rows': sum(r['cases'] for rows in opportunity.values() for r in rows),
                      'ordering_survivors': sum(r['cases'] for rows in opportunity.values() for r in rows
                                                if r['remaining_laws'] == 0),
                      'sample': dict(Counter(c['status'] for c in tested)),
                      'sample_seconds': [c['seconds'] for c in tested],
                      'controls': [x['status'] for x in extra], 'seconds': result['seconds']}))


if __name__ == '__main__':
    main()

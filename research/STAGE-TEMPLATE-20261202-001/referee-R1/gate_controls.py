"""Two checks on the height-two experiment, using only its written patterns and raw rows.

Test each possible final cover of the strict pattern's class for an admissible
addition. Also keep a complete stage's initial offer eligibility but remove
its outside constraints. The latter counterfactual isolates a schedule change.
Run from any directory with the repository Python, -B, and OMP_NUM_THREADS=1.
"""
import argparse
import itertools as it
import json
import random
import resource
import time
from functools import lru_cache
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
PATTERNS = {
    'P6': ('000', '111', '222', '001', '112', '220'),
    'S6': ('000', '001', '110', '111', '220', '222'),
    'F5': ('000', '011', '022', '101', '210'),
    'C7': ('000', '001', '010', '111', '212', '221', '222'),
    'N7': ('000', '001', '002', '010', '020', '100', '200'),
    'T7': ('000', '002', '012', '111', '211', '212', '222'),
}
PATTERNS = {name: tuple(tuple(map(int, law)) for law in pattern) for name, pattern in PATTERNS.items()}
SLOTS = tuple(it.product(range(3), repeat=3))
PERMS = tuple(it.permutations(range(3)))


def relabelled(pattern):
    members = set()
    for place_permutation in PERMS:
        for slot_maps in it.product(PERMS, repeat=3):
            members.add(frozenset(tuple(slot_maps[g][law[g]] for g in place_permutation) for law in pattern))
    return members


def actual(prefix, slots):
    # One-based independent Boolean variables, with three blocks per group.
    return tuple(1 + g * 9 + 3 * prefix[g] + slots[g] for g in range(3))


def faithful(laws):
    """Exact restriction of the registered criterion to three fixed groups.

    Set two groups uniformly opposite to free all within-group words, all
    pairs, and all triples using at most two groups (free the repeated group).
    Group constants realize all six unequal words on any one-per-group triple.
    Only 000 on an unlisted triple needs checking, since complementation gives
    111. If two of its entries share no law, set those two to 0, their peers
    in the two groups to 1 and the entire third group to 0: this realizes 000.
    """
    covered_xy = set()
    z_by_x = {}
    z_by_y = {}
    clauses = []
    for x, y, z in laws:
        covered_xy.add((x, y))
        z_by_x.setdefault(x, set()).add(z)
        z_by_y.setdefault(y, set()).add(z)
        clauses.extend(((x, y, z), (-x, -y, -z)))
    with Solver(bootstrap_with=clauses) as solver:
        for x, y in covered_xy:
            for z in z_by_x[x] & z_by_y[y]:
                if (x, y, z) not in laws and not solver.solve(assumptions=[-x, -y, -z]):
                    return False
    return True


def terminal_cell(pattern, hole, members, limit):
    outside = {actual(other, law) for other in pattern if other != hole for law in pattern}
    candidates = sorted((m for m in members if hole in m), key=lambda m: sorted(m))
    stats = {'compatible with retained own law': len(candidates), 'tested': 0,
             'fail gate': 0, 'pass and extendible': 0, 'terminal': 0,
             'all 27 local laws together pass': faithful(outside | {actual(hole, t) for t in SLOTS})}
    original = frozenset(pattern)
    for member in candidates[:limit]:
        stats['tested'] += 1
        stage = outside | {actual(hole, law) for law in member}
        if not faithful(stage):
            stats['fail gate'] += 1
            continue
        admissible = (triple for triple in SLOTS if triple not in member
                      and faithful(stage | {actual(hole, triple)}))
        if member == original:
            extensions = list(admissible)
            stats['admissible additions to exact named return'] = len(extensions)
            first = next(iter(extensions), None)
        else:
            first = next(admissible, None)
        stats['terminal' if first is None else 'pass and extendible'] += 1
    return stats


# Independent truth tables for the gate on the local three blocks.
LOCAL_VARS = [tuple(3*g + triple[g] for g in range(3)) for triple in SLOTS]
ALL_STATES = (1 << 512) - 1
MONO = [sum(1 << i for i in range(512) if len({(i >> v) & 1 for v in law}) == 1)
        for law in LOCAL_VARS]
PLACE_MASK = [sum(1 << v for v in law) for law in LOCAL_VARS]


@lru_cache(65536)
def local_admits(laws, states):
    return all((laws >> idx) & 1 or bool(states & mono) for idx, mono in enumerate(MONO))


def local_run(order, own, held):
    laws = 1 << own
    states = ALL_STATES ^ MONO[own]
    while True:
        before = laws
        for idx in order:
            if (laws >> idx) & 1 or not (held & PLACE_MASK[idx]):
                continue
            proposed = laws | (1 << idx)
            allowed = states & ~MONO[idx]
            if local_admits(proposed, allowed):
                laws, states = proposed, allowed
                held |= PLACE_MASK[idx]
        if laws == before:
            return laws


def ref_rows(name, empty):
    suffix = '_empty' if empty else ''
    path, = OUT.glob(f'template_{name}_h2_G_own{suffix}_s*.json')
    return json.loads(path.read_bytes())['rows']


def eligibility(name, limit):
    pattern = PATTERNS[name]
    wanted = sum(1 << SLOTS.index(t) for t in pattern)
    results = []
    for hole in pattern:
        outside_and_own = {actual(p, law) for p in pattern if p != hole for law in pattern} | {actual(hole, hole)}
        held = set(it.chain.from_iterable(outside_and_own))
        mask = sum(1 << (3*g + x) for g in range(3) for x in range(3)
                   if 1 + 9*g + 3*hole[g] + x in held)
        results.append({'hole': list(hole), 'initially held local distinctions': mask.bit_count(),
                        'weight': 0, 'founder': 0, 'eligibility matched': 0, 'template': 0,
                        'matched only vs template': 0, 'template only vs matched': 0,
                        'founder row disagreements': 0})
    for empty_row, full_row in list(zip(ref_rows(name, True), ref_rows(name, False), strict=True))[:limit]:
        seed = empty_row['seed']
        index = seed % len(pattern)
        assert (seed, index) == (full_row['seed'], full_row['cover index'])
        hole = pattern[index]
        own = SLOTS.index(hole)
        order = [i for i in range(27) if i != own]
        random.Random(seed).shuffle(order)
        # Outside laws hold every slot in any block used by another prefix:
        # every pattern checked here uses all slots in each group.
        initial = PLACE_MASK[own]
        for g in range(3):
            if any(other != hole and other[g] == hole[g] for other in pattern):
                initial |= 7 << (3*g)
        row = results[index]
        assert initial.bit_count() == row['initially held local distinctions']
        founder = local_run(order, own, PLACE_MASK[own])
        matched = local_run(order, own, initial)
        contain_founder = founder & wanted == wanted
        contain_matched = matched & wanted == wanted
        contain_full = full_row['holds the removed cover']
        row['weight'] += 1
        row['founder'] += contain_founder
        row['eligibility matched'] += contain_matched
        row['template'] += contain_full
        row['matched only vs template'] += contain_matched and not contain_full
        row['template only vs matched'] += contain_full and not contain_matched
        row['founder row disagreements'] += (
            contain_founder != empty_row['holds the removed cover']
            or founder.bit_count() != empty_row['laws on the blocks']
            or (founder == wanted) != empty_row['the removed cover by name'])
    return results


def implied_on_intact_hub(limit):
    """Read the decision's proposed same-slot consequence on the intact N7 stage."""
    pattern = PATTERNS['N7']
    full = {actual(prefix, law) for prefix in pattern for law in pattern}
    group_members = [range(1+9*g, 10+9*g) for g in range(3)]
    results = []
    for offer in [law for law in SLOTS if law not in pattern][:limit]:
        with_offer = full | {actual(pattern[0], offer)}
        clauses = [clause for law in with_offer for clause in (law, tuple(-x for x in law))]
        forced = []
        with Solver(bootstrap_with=clauses) as solver:
            for candidate in it.product(*group_members):
                if candidate not in with_offer and not solver.solve(assumptions=[-x for x in candidate]):
                    forced.append(candidate)
        destinations = {prefix: actual(prefix, offer) in forced for prefix in pattern[1:]}
        results.append({'offered slots': list(offer), 'number of previously unheld implied triples': len(forced),
                        'same slots among six other covers': [list(p) for p, yes in destinations.items() if yes],
                        'implied triples as (prefix, slots)': [
                            [list((x-1) % 9 // 3 for x in triple), list((x-1) % 3 for x in triple)]
                            for triple in forced]})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true', help='use first two targets and first eight seeds per case')
    args = parser.parse_args()
    limit = 2 if args.pilot else None
    start = time.perf_counter()
    terminal = {}
    for name in ('P6', 'S6', 'F5', 'C7'):
        pattern = PATTERNS[name]
        members = relabelled(pattern)
        terminal[name] = [dict(hole=list(hole), **terminal_cell(pattern, hole, members, limit)) for hole in pattern]
    terminal_time = time.perf_counter() - start
    eligibility_counts = {name: eligibility(name, 8 if args.pilot else None) for name in PATTERNS}
    eligibility_time = time.perf_counter() - start - terminal_time
    intact = implied_on_intact_hub(limit)
    result = {'intact N7, same-slot claim for one offered law': intact,
              'terminal candidates, height two, own law': terminal,
              'G containment, same gate on local laws with two choices of initially held distinctions': eligibility_counts,
              'terminal seconds': round(terminal_time, 3),
              'eligibility seconds': round(eligibility_time, 3),
              'intact hub seconds': round(time.perf_counter() - start - terminal_time - eligibility_time, 3),
              'maximum RSS KiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if args.pilot:
        print(json.dumps({k: v for k, v in result.items() if isinstance(v, (int, float))}))
    else:
        (HERE / 'gate_controls.json').write_text(json.dumps(result, indent=2) + '\n')
        for name, rows in terminal.items():
            print(name, {k: sum(r[k] for r in rows) for k in ('tested', 'fail gate', 'pass and extendible', 'terminal')})
        for name, rows in eligibility_counts.items():
            print(name, [sum(r[k] for r in rows) for k in ('founder', 'eligibility matched', 'template',
                          'matched only vs template', 'template only vs matched', 'founder row disagreements')])
        print(result['terminal seconds'], result['eligibility seconds'], result['maximum RSS KiB'])


if __name__ == '__main__':
    main()

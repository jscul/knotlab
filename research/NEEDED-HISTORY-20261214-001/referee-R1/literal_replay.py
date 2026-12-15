"""Reconstruct the needed-history tapes and challenge their shortest replays."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path[:0] = [str(RESEARCH / name / 'referee-R1') for name in (
    'SINGLE-KEEPER-20261214-001', 'UNAIDED-CONTROL-20261214-001')]
from replay_literal import fresh, LiteralDiagram, SEED, State, truth_table_validation
from small_factored_literal import Factor, factor_after_payment
from law import IllegalMove


def draw_pair(rng, state):
    parts = [sorted(part.names) for part in state.parts]
    names = [name for part in parts if len(part) >= 2 for name in part]
    x = names[rng.randrange(len(names))]
    names = next(part for part in parts if x in part)
    y = x
    while y == x:
        y = names[rng.randrange(len(names))]
    return x, y


def case_tape(seed, horizon, root):
    state = State.seed()
    rng = Random(seed)
    members = set()
    pairs, inside, transitions = [], [], []
    was_narrow = False
    for birth in range(1, horizon + 1):
        x, y = pair = draw_pair(rng, state)
        emitted = fresh(birth)
        state.step(x, y, emitted)
        pairs.append(pair)
        if birth < root:
            continue
        if birth == root or {x, y} <= members:
            members.update(emitted)
            if birth != root:
                inside.append(birth)
        members.difference_update(pair)
        narrow, _, _ = read_closure(state, members)
        if narrow != was_narrow:
            transitions.append((birth, narrow))
        was_narrow = narrow
    return pairs, inside, transitions


def read_closure(state, live, literal=None):
    relevant = {state.part_of(name) for name in live}
    all_pure = [part for part in relevant if part.names <= live]
    mixed = sorted((min(part.names & live), min(part.names - live))
                   for part in relevant if part.names - live)
    if literal is not None:
        assert all(literal[name].positions.keys() == state.part_of(name).names for name in live)
        if mixed:
            x, y = mixed[0]
            assert literal[x] is literal[y] and literal[x].has_flips((x, y))
    return bool(live) and not mixed, sorted(len(part) for part in all_pure), mixed[:1]


def ancestry(pairs, inside, target):
    births = set(inside)
    parents, forebears, longest = {}, {}, {}
    for birth in inside:
        sources = {(n - 9) // 6 + 1 for n in pairs[birth - 1] if n >= 9}
        earlier = parents[birth] = sorted(sources & births)
        forebears[birth] = {birth}.union(*(forebears[issuer] for issuer in earlier))
        best = max((longest[issuer] for issuer in earlier), key=len, default=[])
        longest[birth] = best + [birth]
    return parents, forebears[target], longest[target]


def closed_sets(inside, issuers, smaller_than):
    for mask in range(1 << len(inside)):
        if mask.bit_count() >= smaller_than:
            continue
        keep = {birth for bit, birth in enumerate(inside) if mask >> bit & 1}
        if all(keep.issuperset(issuers[birth]) for birth in keep):
            yield keep


def replay(pairs, root, drop, literal_check=False, keep_part_masks=False):
    state = State.seed()
    owners = None
    if literal_check:
        diagram = LiteralDiagram()
        initial = Factor({name: name for name in SEED}, diagram, diagram.primitive(SEED))
        owners = dict.fromkeys(SEED, initial)
    members, dead, used, transitions = set(), set(), set(), []
    peak = splits = 0
    for birth, pair in enumerate(pairs, 1):
        x, y = pair
        issued = fresh(birth)
        if birth in drop or x in dead or y in dead:
            dead.update(issued)
            continue
        try:
            move = state.step(x, y, issued)
        except IllegalMove:
            return {'legal': False, 'first_illegal': birth, 'payers': pair}
        used.add(birth)
        if owners is not None:
            assert x in owners and y in owners and owners[x] is owners[y], (birth, pair)
            old = owners[x]
            assert old.has_flips(pair), (birth, pair)
            factors, count = factor_after_payment(old, pair, issued, move.parts)
            splits += len(factors) > 1
            peak = max(peak, count)
            del owners[x], owners[y]
            for factor in factors:
                owners.update(dict.fromkeys(factor.positions, factor))
        if birth < root:
            continue
        if birth == root or {x, y} <= members:
            members.update(issued)
        members.difference_update(pair)
        is_narrow, pure_sizes, mixed_pair = read_closure(state, members, owners)
        if is_narrow != (transitions[-1][1] if transitions else False):
            transitions.append((birth, is_narrow))
    result = {'legal': True, 'target_executed': len(pairs) in used, 'narrow': is_narrow,
              'transitions': transitions, 'live_count': len(members), 'pure_part_sizes': pure_sizes,
              'mixed_pair': mixed_pair, 'paid': len(used), 'skipped_users': len(pairs)-len(used)-len(drop)}
    if owners is not None:
        result.update(literal_splits=splits, literal_peak_nodes=peak)
    if keep_part_masks:
        assert is_narrow
        result['pure_part_masks'] = sorted(state.part_of(name).name_mask for name in members
                                           if min(state.part_of(name).names) == name)
    return result


def run(case, max_births=None, literal_scenario=None):
    seed, target, root = (case[k] for k in ('seed', 't', 'closure'))
    horizon = min(target, max_births) if max_births is not None else target
    assert horizon >= root
    start = perf_counter()
    pairs, inside, transitions = case_tape(seed, horizon, root)
    cases = {'all': set()}
    output = {'seed': seed, 'target': target, 'root': root, 'horizon': horizon,
              'inside': inside, 'tape_sha256': sha256(json.dumps(pairs).encode()).hexdigest(),
              'full_transitions': transitions}
    if horizon == target:
        assert transitions[0] == (target, True), output
        issuers, forced, longest = ancestry(pairs, inside, target)
        asserted = set(case['kept'])
        cases.update(asserted=set(inside) - asserted, forced=set(inside) - forced)
        output.update(issuers=issuers, forced=sorted(forced), longest_chain=longest,
                      asserted=sorted(asserted), forced_equals_asserted=forced == asserted)
        allowed = list(closed_sets(inside, issuers, len(asserted)))
        output['smaller_closed_keeping_target'] = sum(target in keep for keep in allowed)
        assert output['smaller_closed_keeping_target'] == 0
        attempts = []
        for keep in sorted(allowed, key=lambda k: (len(k), sorted(k))):
            result = replay(pairs, root, set(inside) - keep)
            attempts.append({'kept': sorted(keep), **result})
        output['smaller_closed_omitting_target'] = attempts
        works = next((row for row in attempts if row['legal'] and row['narrow']), None)
        if works is not None:
            cases['least_without_target'] = set(inside) - set(works['kept'])
        else:
            cases['without_target'] = (set(inside) - forced) | {target}
    if literal_scenario is not None:
        if literal_scenario not in cases:
            raise ValueError(f'scenario {literal_scenario} unavailable in seed {seed}')
        drop = cases[literal_scenario]
        output.update(literal_scenario=literal_scenario, literal_drop=sorted(drop),
                      literal=replay(pairs, root, drop, literal_check=True))
    else:
        output['exact'] = {name: replay(pairs, root, drop) for name, drop in cases.items()}
    output.update(seconds=round(perf_counter() - start, 3), peak_rss_kib=getrusage(RUSAGE_SELF).ru_maxrss)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--prefix', type=int)
    parser.add_argument('--literal')
    args = parser.parse_args()
    sys.setrecursionlimit(25000)
    path = HERE.parent / 'results' / 'needed_top_check.json'
    case, = (row for row in json.loads(path.read_text()) if row['seed'] == args.seed)
    output = run(case, args.prefix, args.literal)
    if args.literal:
        output['truth_table_validation'] = truth_table_validation()
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()

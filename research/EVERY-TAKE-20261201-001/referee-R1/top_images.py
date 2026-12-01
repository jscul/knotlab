"""Determine actual upper images of all groupings on selected nine-block rosters."""

import argparse
from collections import Counter
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import resource
from time import monotonic

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ALL_NINE = set(range(9))


def partitions():
    for a, b in combinations(range(1,9), 2):
        g = (0,a,b)
        left = sorted(ALL_NINE.difference(g))
        for x,y in combinations(left[1:],2):
            h = (left[0],x,y)
            yield g, h, tuple(sorted(set(left).difference(h)))


GROUPINGS = list(partitions())
ALL_GROUPS = (1 << len(GROUPINGS)) - 1


def bitmask(items):
    return sum(1 << i for i in items)


def make_word_cover():
    masks = [[bitmask(g) for g in p] for p in GROUPINGS]
    result = []
    for word in range(512):
        cover = [0] * 4
        for k, grouping in enumerate(masks):
            top = sum(((word & g).bit_count() >= 2) << i for i, g in enumerate(grouping))
            cover[min(top, 7 ^ top)] |= 1 << k
        result.append(cover)
    return result


COVER = make_word_cover()


def law_clauses(laws):
    return [row for law in laws for row in ([x+1 for x in law],[-x-1 for x in law])]


def majority_rows(variables, output):
    return [row for a,b in combinations(variables,2) for row in ([-a,-b,output],[a,b,-output])]


def checked_witness(solver, raw_mask, law_masks):
    state = bitmask(x-1 for x in solver.get_model() if x > 0) & raw_mask
    assert all(0 < (state & mask) < mask for mask in law_masks)
    return state


def make_rng(stage_key, name):
    return random.Random(f'20261204/{stage_key}/{name}')


def initial_states(laws, names, rng, count=128):
    full = bitmask(names)
    masks = [bitmask(law) for law in laws]
    bank = set()
    with Solver(bootstrap_with=law_clauses(laws)) as sat:
        for _ in range(12 * count):
            if len(bank) >= count:
                break
            assigned = rng.sample(names, max(1,len(names)//3))
            guesses = [(x+1) if rng.getrandbits(1) else -x-1 for x in assigned]
            sat.set_phases([(x+1) if rng.getrandbits(1) else -x-1 for x in names])
            if sat.solve(assumptions=guesses):
                state = checked_witness(sat,full,masks)
                bank.add(min(state, state ^ full))
    if not bank:
        raise ValueError('The stage yielded no allowed complete state in the initial draws.')
    return sorted(bank)


def draw_roster(names, meets, rng, concentrated, fixed=()):
    full = bitmask(names)
    used = bitmask(x for b in fixed for x in b)
    roster = list(fixed)
    for _ in range(9 - len(fixed)):
        block = []
        forbidden = used
        for _ in range(3):
            candidates = [x for x in names if (1 << x) & full & ~forbidden]
            if not candidates:
                return None
            if concentrated and used:
                ranking = [(meets[x] & used).bit_count() for x in candidates]
                best = max(ranking)
                candidates = [x for x,v in zip(candidates,ranking) if v == best]
            chosen = rng.choice(candidates)
            block.append(chosen)
            used |= 1 << chosen
            forbidden |= meets[chosen] | (1 << chosen)
        roster.append(tuple(sorted(block)))
    return tuple(sorted(roster))


def lower_word(state, masks):
    return sum(((state & b).bit_count() >= 2) << i for i,b in enumerate(masks))


def all_images(laws, roster, bank):
    masks = [bitmask(b) for b in roster]
    observed = [0] * 4
    middle_words = set()

    def apply(raw):
        word = lower_word(raw, masks)
        if word in middle_words:
            return
        middle_words.add(word)
        for v, witnessed in enumerate(COVER[word]):
            observed[v] |= witnessed

    for raw in bank:
        apply(raw)
        if all(o == ALL_GROUPS for o in observed):
            return Counter({15:280}), 0, 0, []
    raw_names = sorted({x for law in laws for x in law})
    raw_mask, law_masks = bitmask(raw_names), [bitmask(law) for law in laws]
    n = max(raw_names)+1
    clauses = law_clauses(laws)
    for i,g in enumerate(roster):
        clauses.extend(majority_rows([x+1 for x in g],n+1+i))
    upper = {}
    for j,g in enumerate(combinations(range(9),3)):
        upper[g] = n+10+j
        clauses.extend(majority_rows([n+1+x for x in g],upper[g]))
    sat_calls = unsat = 0
    with Solver(bootstrap_with=clauses) as sat:
        for word in range(4):
            todo = ALL_GROUPS & ~observed[word]
            while todo:
                bit = todo & -todo
                ix = bit.bit_length()-1
                assumptions = [upper[g] if word & (1 << i) else -upper[g] for i,g in enumerate(GROUPINGS[ix])]
                sat_calls += 1
                if sat.solve(assumptions=assumptions):
                    raw = checked_witness(sat, raw_mask, law_masks)
                    literal = lower_word(raw, masks)
                    top = sum(((literal & bitmask(g)).bit_count() >= 2) << i for i,g in enumerate(GROUPINGS[ix]))
                    assert top == word
                    apply(raw)
                    assert observed[word] & bit
                    todo &= ~observed[word]
                else:
                    unsat += 1
                    todo ^= bit
    images = Counter()
    constrained = []
    for i,g in enumerate(GROUPINGS):
        signature = sum(bool(o & (1 << i)) << j for j,o in enumerate(observed))
        images[signature] += 1
        if signature != 15:
            constrained.append(dict(grouping=g, complementary_pairs=signature))
    return images, sat_calls, unsat, constrained


def read_cases(path):
    with gzip.open(path,'rt') as f:
        for line in f:
            row = json.loads(line)
            yield row['stage'], row['refs']


def study(laws, refs, quota):
    start = monotonic()
    names = sorted({x for law in laws for x in law})
    meets = {x:0 for x in names}
    for law in laws:
        for x in law:
            meets[x] |= bitmask(law)
    key = hashlib.sha1(json.dumps(sorted([sorted(law) for law in laws])).encode()).hexdigest()[:16]
    bank = initial_states(laws,names,make_rng(key,'raw states'))
    result = dict(stage_hash=key, refs=refs, laws=len(laws), distinctions=len(names), witness_pairs=len(bank),
                  witness_sha256=hashlib.sha256(json.dumps(bank).encode()).hexdigest())
    for name in ('uniform eligible additions','most previous distinctions held by a common law'):
        rng = make_rng(key,name)
        sampled = set()
        totals = Counter()
        whole = Counter()
        constrained = []
        for _ in range(4*quota):
            if len(sampled) >= quota:
                break
            totals['draws'] += 1
            roster = draw_roster(names,meets,rng,name != 'uniform eligible additions')
            if roster is None or roster in sampled:
                continue
            assert len(set(x for b in roster for x in b)) == 27
            assert all(len(set(b) & set(law)) <= 1 for b in roster for law in laws)
            sampled.add(roster)
            images, calls, unsat, short = all_images(laws,roster,bank)
            totals['rosters'] += 1
            totals['all_280_full_in_initial_bank'] += calls == 0
            totals['upper_queries'] += calls
            totals['excluded_complementary_pairs'] += unsat
            whole.update(images)
            if short:
                constrained.append(dict(roster=roster, groupings=short))
        result[name] = dict(counts=dict(totals), image_masks=dict(sorted(whole.items())),
                            constrained_rosters=constrained)
    result['seconds'] = monotonic()-start
    return result


def positive_control():
    path = HERE.parents[1] / 'ONE-BLOCK-20261201-001/referee-R1/actual_control.json'
    laws = json.loads(path.read_text())['other_route']['laws']
    roster = [tuple(range(i,i+3)) for i in range(0,27,3)]
    bank = initial_states(laws, sorted({x for law in laws for x in law}), make_rng('39','control'), 16)
    images, calls, unsat, short = all_images(laws,roster,bank)
    assert images == Counter({15:270,14:10}) and len(short) == 10
    return dict(archived_raw_laws=len(laws), direct_upper_queries=calls, unsatisfiable=unsat,
                image_masks=dict(sorted(images.items())), constrained_groupings=short)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('feed',type=Path)
    parser.add_argument('--limit',type=int)
    parser.add_argument('--rosters',type=int,default=64)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    begin = monotonic()
    controls = positive_control()
    rows = []
    for i,(laws,refs) in enumerate(read_cases(args.feed)):
        if args.limit is not None and i >= args.limit:
            break
        rows.append(study(laws,refs,args.rosters))
    all_counts, all_images_ = {}, {}
    for name in ('uniform eligible additions','most previous distinctions held by a common law'):
        counts, signatures = Counter(), Counter()
        for r in rows:
            counts.update(r[name]['counts'])
            signatures.update(r[name]['image_masks'])
        all_counts[name] = dict(counts)
        all_images_[name] = dict(sorted(signatures.items()))
    output = dict(stages=len(rows), roster_quota_per_stage_and_sampling=args.rosters,
                  controls=controls, stage_sums=all_counts, image_masks=all_images_, rows=rows,
                  seconds=monotonic()-begin,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    args.output.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k not in ('rows','controls')}))


if __name__=='__main__':
    main()

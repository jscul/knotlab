"""Find the repeated pairs in raw stage laws and check their majority readings."""
import argparse
import gzip
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "out"


def rows(path):
    with gzip.open(path, "rt") as file:
        for line in file:
            yield json.loads(line)


def block(*entries):
    return tuple(sorted(entries))


def roster(*blocks):
    return tuple(sorted(blocks))


def pair_labels(record):
    """Extract actual signs from raw recorded rosters; counts are never an input."""
    by_block = defaultdict(list)
    for item in record:
        blocks = roster(*(block(*b) for b in item["blocks"]))
        names = frozenset(x for b in blocks for x in b)
        for b in blocks:
            by_block[b].append((blocks, names))
    return {tuple(sorted((left, right)))
            for items in by_block.values()
            for (left, first), (right, second) in combinations(items, 2)
            if len(first & second) == 3}


def embeddings(stage, end):
    """Embeddings with distinct raw names, identified under simultaneous u,v swap."""
    triples = tuple(sorted(set(block(*law) for law in stage if len(law) == 3)))
    through = defaultdict(list)
    third = defaultdict(list)
    for law in triples:
        for i in law:
            through[i].append(law)
        for pair in combinations(law, 2):
            third[pair].append(next(x for x in law if x not in pair))

    def extend(prefix, layers, used):
        if len(layers) == end + 1:
            yield (*prefix, tuple(layers))
            return
        left, right = layers[-1]
        oldleft, oldright = layers[-2]
        for u, v in product(third.get(block(left, oldright), ()),
                            third.get(block(right, oldleft), ())):
            if u != v and u not in used and v not in used:
                yield from extend(prefix, [*layers, (u, v)], used | {u, v})

    for first in triples:
        for a, b, c in permutations(first):
            for second in through[b]:
                if a in second or c in second:
                    continue
                u0, v0 = (x for x in second if x != b)
                names = {a, b, c, u0, v0}
                for u1, v1 in product(third[block(a, u0)], third[block(a, v0)]):
                    if u1 != v1 and u1 not in names and v1 not in names:
                        yield from extend((a, b, c), [(u0, v0), (u1, v1)],
                                          names | {u1, v1})


def laws_of(embedding):
    a, b, c, levels = embedding
    u0, v0 = levels[0]
    u1, v1 = levels[1]
    laws = [block(a, b, c), block(b, u0, v0), block(a, u0, u1), block(a, v0, v1)]
    for (u_old, v_old), (u_prev, v_prev), (u, v) in zip(levels, levels[1:], levels[2:]):
        laws.extend([block(u_prev, v_old, u), block(v_prev, u_old, v)])
    return laws


def sign_families(embedding):
    """List pairs by the shared sign choice and the three permissible level indices."""
    a, b, c, levels = embedding
    end = len(levels)-1
    if end < 8:
        return set()
    output = set()
    for sign in (0, 1):
        joint = block(*levels[3], levels[6][sign])
        first = block(c, *levels[1])
        for i, j, k in product(range(6, end+1), range(7, end+1), range(8, end+1)):
            if i == k:
                continue
            other = block(*levels[2], levels[i][1 ^ sign ^ (i % 2)])
            second = block(*levels[4], levels[j][sign ^ (j % 2)])
            last = block(*levels[5], levels[k][1 ^ sign ^ (k % 2)])
            left, right = roster(first, other, joint), roster(joint, second, last)
            assert set(x for g in left for x in g) & set(x for g in right for x in g) == set(joint)
            output.add(tuple(sorted((left, right))))
    assert len(output) == 2 * (end-6)**2 * (end-7)
    return output


def check_readings(stage, rosters, deletions=False):
    """Check structural strictness, all eight words, single-law ambiguity and deletions."""
    named = sorted({x for row in stage for x in row})
    names = {x: i for i, x in enumerate(named, 1)}
    all_blocks = sorted({b for r in rosters for b in r})
    majority = {b: len(names)+i for i, b in enumerate(all_blocks, 1)}
    max_name = len(names) + len(all_blocks)
    cl = []
    for b, output in majority.items():
        for x, y in combinations([names[a] for a in b], 2):
            cl.extend(((output, -x, -y), (-output, x, y)))
    selectors = [max_name + i for i in range(1, len(stage)+1)]
    guarded = []
    raw = []
    for law, activate in zip(stage, selectors):
        args = [names[a] for a in law]
        raw.extend((args, [-x for x in args]))
        guarded.extend(([act, *literal] for act, literal in
                        ((-activate, args), (-activate, [-x for x in args]))))
    lowest = min((len({x for x in b if x in law}) <= 1
                  for law in stage for b in all_blocks), default=True)
    assert lowest and all(len(set(x for b in r for x in b))==9 for r in rosters)
    support = {}
    masks = Counter()
    with Solver(bootstrap_with=cl+guarded) as checking:
        for r in rosters:
            outs = [majority[b] for b in r]
            word_mask = sum(1 << bits for bits in range(8) if checking.solve(assumptions=[
                *selectors, *((t if bits & (1 << j) else -t) for j, t in enumerate(outs))]))
            masks[word_mask] += 1
            if deletions:
                vanished = []
                for i in range(len(stage)):
                    if checking.solve(assumptions=[*(a for j, a in enumerate(selectors) if i!=j),
                                                   *(-t for t in outs)]):
                        vanished.append(i)
                support[r] = frozenset(vanished)
    assert sum(masks.values()) == len(rosters) and not set(masks).difference({126})
    # Two raw states agree on the entire law, and their readings differ.
    doubled = cl + raw + [[p+max_name if p > 0 else p-max_name for p in row] for row in cl+raw]
    local = []
    for i, law in enumerate(stage, 1):
        equal = 2*max_name + i
        local.append(equal)
        for x in law:
            x1 = names[x]
            x2 = x1+max_name
            doubled.extend(([-equal, -x1, x2], [-equal, x1, -x2]))
    with Solver(bootstrap_with=doubled) as checking:
        for test in local:
            for t in majority.values():
                assert checking.solve(assumptions=[test, t, -(t+max_name)])
    return dict(rosters=len(rosters), block_law_ambiguities=len(local)*len(majority),
                projections=dict(masks), deletion_queries=len(rosters)*len(stage) if deletions else 0), support


def check_minimum(stage, sign_pairs, pattern):
    rosters = {r for p in sign_pairs for r in p}
    whole, supports = check_readings(stage, rosters, deletions=True)
    law_set = {block(*law) for law in laws_of(pattern)}
    unique = set.union(*(set(data) for data in supports.values()))
    assert {block(*stage[i]) for i in unique} == law_set
    restricted, _ = check_readings(sorted(law_set), rosters)
    # Release each individually necessary law with every other stage law kept.
    # No subset can force all the same sign rosters while omitting any such law.
    return dict(full_stage=whole, isolated=restricted, laws_needed_for_all=len(unique),
                distribution_individually_needed=dict(Counter(len(s) for s in supports.values())),
                witnesses=[dict(blocks=r, needed_stage_law_indices=sorted(s))
                           for r,s in sorted(supports.items())])


def endpoints(values):
    return sorted({r for p in values for r in p})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    tic=perf_counter()
    stage_rows = [s for s in rows(RAW / "later_stages.jsonl.gz")
                  if s["form"]=="MN" and (not options.pilot or (s["start"], s["round"])==(1598,8))]
    # A raw-structural match is the filter for the expensive full-stage queries.
    matched = {}
    for s in stage_rows:
        t=s["round"]
        patterns = sorted(set(embeddings(s["stage"], t)))
        if patterns:
            key=s["start"],t
            matched[key] = (s, patterns)
    # Read the archived hits for a direct roster-for-roster comparison where supplied.
    saved={}
    for f in sorted((RAW / "later").glob("read_*.jsonl.gz")):
        for row in rows(f):
            key = row["start"], row["round"]
            if row["form"] != "MN" or options.pilot and key!=(1598,8):
                continue
            if row["eligible"] and key in matched:
                saved[key] = pair_labels(row["hits"])
            if row["eligible"] and key not in matched:
                assert row["sign_pairs"]==0
    outcomes=[]
    minimal={}
    for (start,t),(s,patterns) in sorted(matched.items()):
        all_pairs=set().union(*(sign_families(p) for p in patterns))
        assert len(patterns)==1  # up to interchanging u and v
        all_rosters=endpoints(all_pairs)
        checked,_=check_readings(s["stage"],all_rosters)
        if (start,t) in saved:
            assert saved[start,t]==all_pairs
        names={x for law in s["stage"] for x in law}
        outcomes.append(dict(start=start, round=t, stage_size=len(names), stage_law_count=len(s["stage"]),
                             canonical_laws=len(laws_of(patterns[0])), distinct_embeddings=len(patterns),
                             pattern=patterns[0], sign_pairs=len(all_pairs), rosters=checked["rosters"],
                             single_law_ambiguities=checked["block_law_ambiguities"],
                             equals_archived_pairs=(True if (start,t) in saved else None)))
        if t==8:
            minimal[start] = check_minimum(s["stage"],all_pairs,patterns[0])
    out=dict(inputs=dict(stage_rows=len(stage_rows), meaning_of_MN="registered newest choice with release"),
             rounds=[dict(round=t, stages=sum(s["round"]==t for s in stage_rows),
                          containing_pattern=sum(r["round"]==t for r in outcomes),
                          with_pattern_sign=sum(r["round"]==t and r["sign_pairs"]>0 for r in outcomes),
                          original_read_comparisons=sum(r["round"]==t and r["equals_archived_pairs"] is True
                                                        for r in outcomes))
                     for t in sorted({s["round"] for s in stage_rows})],
             runtime_seconds=round(perf_counter()-tic,4), stages=outcomes,
             minimum_at_round_eight=minimal)
    options.output.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({k:v for k,v in out.items() if k in ('rounds','runtime_seconds')}))

if __name__ == "__main__":
    main()

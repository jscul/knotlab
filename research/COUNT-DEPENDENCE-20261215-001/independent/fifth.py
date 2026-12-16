"""Count the fifth stage by full hidden-letter projection, with a second named elimination."""
import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
import json
from math import comb, perm, prod
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / 'SAME-LAW-ODDS-20261215-001' / 'independent'
sys.path.insert(0, str(PREVIOUS))
from relation import canonical_relation, named_pairs, project, source_indices, strides
from readings import exact_reading, read_table, signatures, verify_map
from census import small_controls

WIDTH = 10
FORBIDDEN = (1, 3, 7, 9)


@dataclass
class State:
    history: tuple
    groups: tuple
    histories: int


def eliminate_payment(groups, truth, pair, fresh):
    """Evaluate the four old pair fillings at one fixed word on the rest."""
    shape = tuple(map(len, groups))
    step = strides(shape)
    x, y = pair
    ix = next(i for i,g in enumerate(groups) if x in g)
    iy = next(i for i,g in enumerate(groups) if y in g)
    remaining = tuple(tuple(n for n in g if n != x and n != y) for g in groups)
    old = [range(0, (len(a)+1)*s, s) for a,s in zip(remaining,step)]
    pieces = []
    for mask in range(16):
        # Each hidden assignment must fail the old OR the new physical requirement.
        pieces.append(bytes(all(((mask >> h) & 1) or w+h.bit_count() in FORBIDDEN for h in range(4))
                            for w in range(len(fresh)+1)))
    delta_x, delta_y = step[ix], step[iy]
    projected = []
    for at in map(sum,product(*old)):
        mask = truth[at] + 2*truth[at+delta_x] + 4*truth[at+delta_y] + 8*truth[at+delta_x+delta_y]
        projected.append(pieces[mask])
    return tuple(g for g in remaining if g) + (tuple(fresh),), b''.join(projected)


def same_named(g1, canonical1, g2, canonical2):
    """Two true-class weight tables must agree with the actual named classes aligned."""
    assert canonical1 == canonical2
    lookup = {frozenset(g):i for i,g in enumerate(g2)}
    assert set(lookup) == {frozenset(g) for g in g1}
    order = tuple((lookup[frozenset(g)],) for g in g1)
    if order == tuple((i,) for i in range(len(g1))):
        return
    shape,truth = canonical2
    moved = bytes(map(truth.__getitem__,source_indices(shape,order)))
    assert moved == canonical1[1]


def rolling_history(history):
    groups = (tuple(range(1, WIDTH+1)),)
    truth = bytes(i in FORBIDDEN for i in range(WIDTH+1))
    for j,pair in enumerate(history):
        start = WIDTH+1+j*(WIDTH-2)
        groups,truth = eliminate_payment(groups,truth,pair,range(start,start+WIDTH-2))
        assert any(truth)
        code,groups = canonical_relation(groups,truth)
        truth = code[1]
    return groups,(tuple(map(len,groups)),truth)


def true_totals(shape, answers):
    """Enumerate roles by type; apply the exact stabilizer of each actual question."""
    yes = [0,0,0]
    possible = [0,0,0]
    for (kind,*roles), val in answers.items():
        ordered = prod(perm(shape[g],n) for g,n in Counter(roles).items())
        if kind == 0:
            symmetry = 2 if roles[0] == roles[1] else 1
        elif kind == 1:
            symmetry = 2 if roles[1] == roles[2] else 1
        else:
            symmetry = 2**(int(roles[0]==roles[1]) + int(roles[2]==roles[3]) +
                            int(roles[:2]==roles[2:]))
        assert ordered % symmetry == 0
        weight = ordered // symmetry
        possible[kind] += weight
        if val:
            yes[kind] += weight
    n = sum(shape)
    assert possible == [comb(n,2), 3*comb(n,3), 3*comb(n,4)]
    return tuple(yes)


def word_code(key):
    shape, truth = key
    return {"group_sizes":shape, "missing_table_zlib_hex":zlib.compress(truth).hex()}


def read_code(key):
    shape, rows = key
    return {"group_sizes":shape, "true_role_entries":rows}


def expand(states):
    next_states = {}
    receipts = []
    for parent_id, (key,p) in enumerate(sorted(states.items())):
        fresh_start = WIDTH+1+len(p.history)*(WIDTH-2)
        fresh = tuple(range(fresh_start,fresh_start + WIDTH-2))
        transitions = []
        for pair, ways in named_pairs(p.groups):
            history = (*p.history,pair)
            physical, full = project(WIDTH,FORBIDDEN,history)
            local, sequential = eliminate_payment(p.groups,key[1],pair,fresh)
            assert bool(any(full)) == bool(any(sequential))
            child_key = None
            if any(full):
                child_key, groups = canonical_relation(physical,full)
                second_key, second_groups = canonical_relation(local,sequential)
                same_named(groups,child_key,second_groups,second_key)
                if child_key not in next_states:
                    next_states[child_key] = State(history,groups,0)
                next_states[child_key].histories += p.histories * ways
            transitions.append((pair,ways,child_key))
        assert sum(w for _,w,_ in transitions) == comb(sum(map(len,p.groups)),2)
        receipts.append((parent_id,transitions))
    ids = {key:i for i,key in enumerate(sorted(next_states))}
    return next_states, [
        {"parent":idx, "choices":[[pair,ways,ids.get(key)] for pair,ways,key in steps]}
        for idx,steps in receipts
    ]


def evaluate(rank, states):
    stats = []
    records = []
    measures = Counter()
    for idx,(key,state) in enumerate(sorted(states.items())):
        shape, truth = key
        answers = read_table(shape,truth)
        yes,ov,dis = true_totals(shape,answers)
        profile = signatures(shape,answers)
        # The older independent route counted by named incidence multiplicities.
        assert [sum(p[j] for p in profile) for j in range(4)] == [2*yes,ov,2*ov,4*dis]
        full_code, name_order = exact_reading(state.groups,answers)
        stats.append((yes,ov,dis,profile,full_code,name_order,answers))
        records.append({"id":idx, "history":state.history, "named_histories":state.histories,
                        "eligible_reversals":yes, "overlap_I":ov, "disjoint_I":dis, "total_I":ov+dis,
                        "relation_code":word_code(key), "relation_classes_on_names":state.groups,
                        "reading_code":read_code(full_code), "reading_classes_on_names":name_order})
        measures[full_code] += 1
    sorts = Counter()
    ties = []
    audit = set()
    ordered = sorted(states.items())
    for i,j in combinations(range(len(stats)),2):
        s,o,d,p,r,ordering,answers = stats[i]
        t,u,v,q,w,other_order,other_answers = stats[j]
        # Full canonical comparisons are run even when a coarser invariant separates the pair.
        assert ordered[i][0] != ordered[j][0]
        full_equal = r == w
        if o+d != u+v:
            assert not full_equal
            sorts['total'] += 1
            continue
        audit.update((i,j))
        case = {"states":[i,j], "total_I":o+d, "overlap_disjoint":[[o,d],[u,v]]}
        if (o,d) != (u,v):
            assert not full_equal
            case['first'] = 'overlap_disjoint'
        elif not full_equal:
            case['first'] = 'indexed'
            if s != t:
                case['indexed_certificate'] = 'S_count'
            elif r[0] != w[0]:
                case['indexed_certificate'] = 'reading_transposition_class_sizes'
            elif p != q:
                case['indexed_certificate'] = 'per_name_incidence_profile'
            else:
                case['indexed_certificate'] = 'different_full_reading_codes'
        else:
            case['first'] = 'no_separation'
            mapping = {a:b for g,h in zip(ordering,other_order,strict=True)
                       for a,b in zip(g,h,strict=True)}
            verify_map(ordered[i][1].groups,answers,ordered[j][1].groups,other_answers,mapping)
            case['name_bijection'] = sorted(mapping.items())
        sorts[case['first']] += 1
        ties.append(case)
    for i in sorted(audit):
        key,state = ordered[i]
        g,h = rolling_history(state.history)
        same_named(state.groups,key,g,h)
        ans = read_table(h[0],h[1])
        assert true_totals(h[0],ans) == stats[i][:3]
        assert exact_reading(g,ans)[0] == stats[i][4]
    assert sum(sorts.values()) == comb(len(states),2)
    return {"rank":rank, "population":WIDTH+rank*(WIDTH-4),
            "unnamed_relations":len(states), "indexed_readings":len(measures),
            "named_histories":sum(n.histories for n in states.values()),
            "first_distinguisher":{k:sorts[k] for k in ('total','overlap_disjoint','indexed','no_separation')},
            "ties_in_total":ties, "tie_histories_reprojected":sorted(audit), "states":records}


def census(last):
    seed, raw = project(WIDTH,FORBIDDEN,())
    code,groups = canonical_relation(seed,raw)
    states = {code:State((),groups,1)}
    old = [(1,1),(1,45),(2,5400),(6,1247400),(12,263964960)]
    for rank in range(last+1):
        row = evaluate(rank,states)
        if rank < len(old):
            assert (len(states),row['named_histories']) == old[rank]
        if rank == 4:
            values = {(r['eligible_reversals'],r['overlap_I'],r['disjoint_I']) for r in row['states']}
            assert {(84,504,0),(84,504,210)} <= values
            estimate = sum(r['eligible_reversals']*r['named_histories'] for r in row['states'])
            assert estimate == 52292580480
        if rank == 5:
            assert row['named_histories'] == 52292580480
        if rank < last:
            states,transitions = expand(states)
            row['outgoing'] = transitions
        yield row


def controls():
    small_controls()
    groups = tuple((i,) for i in range(6))
    shape = tuple(map(len,groups))
    raw = bytes(sum(bits)%2==0 for bits in product((0,1),repeat=6))
    reading = read_table(shape,raw)
    a,b = dict(reading),dict(reading)
    a[(1,0,1,2)] = True
    b[(2,0,1,2,3)] = True
    assert true_totals(shape,a) == (15,1,0)
    assert true_totals(shape,b) == (15,0,1)
    assert exact_reading(groups,a)[0] != exact_reading(groups,b)[0]
    print('An altered overlap and altered disjoint entry tie on total and separate on components.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--depth',type=int,choices=range(6),default=4)
    p.add_argument('--controls',action='store_true')
    args = p.parse_args()
    if args.controls:
        controls()
    else:
        for row in census(args.depth):
            print(json.dumps(row,separators=(',',':')),flush=True)

"""Exhaust equal-law, equal-rank classes. No digest ever decides equality."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import comb, perm, prod
import argparse
import hashlib
import json
from pathlib import Path
import resource
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = ROOT / "research" / "BEYOND-EIGHT-20261215-001"
sys.path.insert(0, str(BASE / "cases"))
from search import State, canon, laws, questions
from cross_check import arrangements, read_code, transposition_classes


class Packed(State):
    """Keep the predecessor's section and join logic. Compare 01 vs 10 directly."""
    def __init__(self, arity, forbidden, sizes, rows, history=()):
        super().__init__(arity, forbidden, sizes, rows, history)
        self.masks = {}

    def exterior(self, marked):
        if marked not in self.masks:
            # A mixed-radix box, one bit per admissible unmarked exterior weight tuple.
            bits = 1
            for s, k, step in zip(self.sizes, marked, self.step):
                base = bits
                for j in range(1, s-k+1):
                    bits |= base << (step*j)
            self.masks[marked] = bits
        return self.masks[marked]

    def interchangeable(self, i, j):
        marked = tuple(int(k == i)+int(k == j) for k in range(len(self.sizes)))
        return not (self.exterior(marked) & ((self.bits >> self.step[i]) ^ (self.bits >> self.step[j])))


def lift(v):
    return Packed(v.arity, v.forbidden, v.sizes, v.rows, v.history)


def encode(sizes, rows):
    # This is a complete, lossless membership table on the classes.
    step, length = [], 1
    for size in sizes:
        step.append(length)
        length *= size+1
    mask = bytearray((length+7)//8)
    for row in rows:
        x = sum(t*s for t, s in zip(step, row))
        mask[x//8] |= 1 << (x%8)
    return mask.hex()


def hcode(state):
    blocks = []
    for i in range(len(state.sizes)):
        for b in blocks:
            if state.interchangeable(i, b[0]):
                b.append(i)
                break
        else:
            blocks.append([i])
    if len(blocks) == len(state.sizes) and len(set(state.sizes)) == len(state.sizes):
        order = sorted(range(len(blocks)), key=state.sizes.__getitem__)
        return tuple(sorted(state.sizes)), encode(sorted(state.sizes),
                                                (tuple(w[k] for k in order) for w in state.rows))
    return min((sizes, encode(sizes, (tuple(sum(w[g] for g in u) for u in grouped)
                                      for w in state.rows)))
               for sizes, grouped in arrangements(state, blocks))


def named(state):
    """A labelled representative. Birth labels are never used to compare observations."""
    r = state.arity
    groups = [list(range(1, r+1))]
    history = []
    for h, (i, j) in enumerate(state.history):
        history.append([groups[i].pop(0), groups[j].pop(0)])
        first = r + h*(r-2) + 1
        groups = [g for g in groups if g] + [list(range(first, first+r-2))]
    assert tuple(map(len, groups)) == state.sizes
    return history, groups


def icode(state):
    sizes, table = read_code(state)
    return sizes, ''.join('1' if b else '0' for b in table)


def matching_order(state, code):
    """Recover one name order realizing this exact S,I code, only needed on a tie."""
    _, labels = named(state)
    for sizes, grouped in arrangements(state, transposition_classes(state, numeric=False)):
        names = [[g for g in block for _ in range(state.sizes[g])] for block in grouped]
        bits = []
        for kind, indices in questions(sizes):
            chosen = tuple(names[g][indices[:i].count(g)] for i, g in enumerate(indices))
            bits.append('1' if state.read(kind, canon(kind, chosen)) else '0')
        if (sizes, ''.join(bits)) == code:
            return [v for block in grouped for g in block for v in labels[g]]
    raise AssertionError("inconsistent Boolean code")


def totals(code):
    sizes, bits = code
    checked, yes = Counter(), Counter()
    for (kind, groups), b in zip(questions(sizes), bits, strict=True):
        multiplicity = prod(perm(s, groups.count(k)) for k, s in enumerate(sizes))
        if kind == 'overlap':
            multiplicity //= 1 + (groups[1] == groups[2])
        else:
            multiplicity //= 1 + (groups[0] == groups[1])
            if kind == 'disjoint':
                multiplicity //= 1 + (groups[2] == groups[3])
                multiplicity //= 1 + (groups[:2] == groups[2:])
        checked[kind] += multiplicity
        if b == '1':
            yes[kind] += multiplicity
    n = sum(sizes)
    assert tuple(checked[k] for k in ('single','overlap','disjoint')) == (
        comb(n, 2), 3*comb(n, 3), 3*comb(n, 4))
    return tuple(yes[k] for k in ('single','overlap','disjoint'))


def legal_counts(state):
    for i, j in combinations_with_replacement(range(len(state.sizes)), 2):
        ways = comb(state.sizes[i], 2) if i == j else state.sizes[i]*state.sizes[j]
        if ways:
            child = state.pay(i, j)
            if child:
                yield ways, lift(child)


def add(level, state, mult):
    key = hcode(state)
    if key not in level:
        level[key] = [state, 0, len(level)]
    level[key][1] += mult
    return level[key][2]


def census(r, f, depth):
    level = {}
    add(level, Packed(r, f, (r,), [(w,) for w in f]), 1)
    for rank in range(depth+1):
        items, by_read, children = [], defaultdict(list), {}
        next_count = 0
        for relation, (a, multiplicity, pos) in level.items():
            idx = len(items)
            assert idx == pos
            obs = icode(a)
            signature = totals(obs)
            by_read[obs].append((idx, a))
            history, _ = named(a)
            menu = 0
            transitions = []
            if rank < depth:
                for ways, child in legal_counts(a):
                    child_index = add(children, child, ways*multiplicity)
                    transitions.append([named(child)[0][-1], ways, child_index])
                    menu += ways
                # At rank zero a symmetric seed either admits every offer or has none.
                if rank or menu:
                    assert menu == signature[0]
                next_count += menu*multiplicity
            else:
                menu = signature[0] if rank else None
            items.append(dict(history=history, paths=multiplicity, offered=menu,
                              steps=transitions, missing=a.mass, relation=relation, reading=obs, totals=signature))
        matches = []
        for code, equal in by_read.items():
            for (i, a), (j, b) in combinations(equal, 2):
                left, right = matching_order(a, code), matching_order(b, code)
                matches.append(dict(openings=[i, j], permutation=sorted(zip(left, right))))
        yield dict(r=r, F=f, rank=rank, classes=items, readings=len(by_read),
                   paths=sum(x['paths'] for x in items), matches=matches)
        assert next_count == sum(v[1] for v in children.values())
        level = children
        State.read.cache_clear()


def split_group(s, k, x):
    n = s.sizes[k]
    rows = [w[:k]+(t,w[k]-t)+w[k+1:] for w in s.rows for t in range(x+1) if 0 <= w[k]-t <= n-x]
    return Packed(s.arity, s.forbidden, s.sizes[:k]+(x,n-x)+s.sizes[k+1:], rows)


def controls():
    def initial(r, f):
        return Packed(r, f, (r,), [(t,) for t in f])
    from cross_check import relation_code
    even, odd = initial(4,(0,2,4)), initial(4,(1,3))
    assert hcode(even) != hcode(odd) and icode(even) == icode(odd)
    assert not list(legal_counts(initial(4, (2,)))) and totals(icode(initial(4, (2,))))[0] == 6
    f = (0,2,6,8)
    a = lift(initial(8,f).pay(0,0))
    assert totals(icode(a)) == (66,660,0) and icode(a)[0] == (12,)
    assert a.mass == 48 and not a.interchangeable(0,1)
    b = split_group(a, 0, 2)
    # Move the second fragment past the other origin, changing how the same relation is represented.
    c = Packed(8, f, (2,6,4), [(i,k,j) for i,j,k in b.rows])
    assert hcode(a) == hcode(c) and icode(a) == icode(c)
    assert relation_code(a) == relation_code(c)
    bad = Packed(8, f, a.sizes, set(a.rows)-{(0,1)})
    assert hcode(a) != hcode(bad)
    v, w = lift(a.pay(0,0)), lift(a.pay(0,1))
    assert hcode(v) != hcode(w) and icode(v) != icode(w)
    assert totals(icode(v))[0] == 0 and totals(icode(w))[0] == 15
    assert sum(t for t,_ in legal_counts(a)) == 66
    # Changing just one true I to false, with the rest still arranged alike, must change totals.
    sizes, bits = icode(a)
    loc = next(k for k,(kind,groups) in enumerate(questions(sizes)) if kind == 'overlap')
    assert totals((sizes,bits[:loc]+'0'+bits[loc+1:])) != totals((sizes,bits))
    State.read.cache_clear()
    return {'split_and_permute':'same', 'removed_weight_row':'different',
            'opposite_parity':'same reading, different relation', 'overlap_change':'detected',
            'short_law_offers':[66,0,15], 'four_seed_offers':0}


def run(depth, pilot, destination):
    earlier = json.loads((BASE/'cases/cross.json').read_text())['coverage']
    allowed = list(laws(10, include_frozen=True))
    assert len(allowed) == len(set(allowed)) == 43
    assert [(u['arity'], tuple(u['missing_weights'])) for u in earlier] == allowed
    confirmed = json.loads((BASE/'checks/canonical.json').read_text())
    assert {(u['arity'], tuple(u['missing_weights'])) for u in confirmed
            if u['arity'] <= 10 and u['is_knot']} == set(allowed)
    if pilot:
        assert depth <= 3
        allowed = [a for a in allowed if a[0] in (6,8,10) and a[1] == tuple(range(2,a[0],2))]
    else:
        assert depth == 4 and destination
        validate_sources()
        destination.mkdir(exist_ok=False)
    results = []
    control = controls()
    print(json.dumps(control), flush=True)
    for r, f in allowed:
        start = perf_counter()
        levels = list(census(r, f, depth))
        counts = [len(row['classes']) for row in levels]
        known = next(u for u in earlier if u['arity']==r and tuple(u['missing_weights'])==f)
        assert counts[:4] == known['relations_by_rank'][:depth+1]
        stats = dict(r=r,F=f,counts=counts,matches=sum(len(row['matches']) for row in levels),
                     paths=[row['paths'] for row in levels],
                     seconds=round(perf_counter()-start,6),peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        print(json.dumps(stats), flush=True)
        if not pilot:
            with (destination/'levels.jsonl').open('a') as out:
                for row in levels:
                    print(json.dumps(row,separators=(',',':')),file=out)
        results.append(stats)
    if not pilot:
        (destination/'cost.json').write_text(json.dumps(results,indent=2)+'\n')
        (destination/'controls.json').write_text(json.dumps(control,indent=2)+'\n')


def validate_sources():
    contract = json.loads((HERE/'contract.json').read_text())
    assert contract['status'] == 'Frozen' and contract['evidence_stage'] == 'confirmatory'
    for name,digest in contract['source_sha256'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('source changed: '+name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot',type=int,choices=[1,2,3])
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('assertions are required')
    run(args.pilot or 4, args.pilot is not None, args.output)

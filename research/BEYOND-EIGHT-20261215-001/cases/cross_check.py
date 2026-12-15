"""Compare different anonymous reached relations through the frozen short horizon."""

import argparse
import json
from itertools import combinations_with_replacement, permutations

from search import State, agrees, canon, laws, questions


def transposition_classes(state, numeric):
    classes = []
    for i, size in enumerate(state.sizes):
        for block in classes:
            j = block[0]
            if numeric:
                same = state.pair(*sorted((i, j)))[1] == 0
            else:
                shared = [(g, g, n - (g in (i, j))) for g, n in enumerate(state.sizes)]
                cells = [t for t in shared if t[2]] + [(i, j, 1), (j, i, 1)]
                same = agrees(state, state, cells)
            if same:
                block.append(i)
                break
        else:
            classes.append([i])
    return classes


def arrangements(state, blocks):
    sizes = tuple(sum(state.sizes[g] for g in block) for block in blocks)
    order = tuple(sorted(sizes))
    for perm in permutations(range(len(blocks))):
        if tuple(sizes[i] for i in perm) == order:
            yield order, [blocks[i] for i in perm]


def relation_code(state):
    blocks = transposition_classes(state, numeric=True)
    best = None
    for sizes, grouped in arrangements(state, blocks):
        reduced = {tuple(sum(w[k] for k in block) for block in grouped) for w in state.rows}
        value = sizes, tuple(sorted(reduced))
        if best is None or value < best:
            best = value
    return best


def read_code(state):
    blocks = transposition_classes(state, numeric=False)
    best = None
    for sizes, grouped in arrangements(state, blocks):
        names = [[g for g in block for _ in range(state.sizes[g])] for block in grouped]
        table = []
        for kind, indices in questions(sizes):
            chosen = tuple(names[g][indices[:i].count(g)] for i, g in enumerate(indices))
            table.append(state.read(kind, canon(kind, chosen)))
        value = sizes, tuple(table)
        if best is None or value < best:
            best = value
    return best


def run(arity, forbidden, depth):
    level = [State(arity, forbidden, (arity,), [(s,) for s in forbidden])]
    sizes = []
    for rank in range(depth + 1):
        representatives = {}
        for state in level:
            representatives.setdefault(relation_code(state), state)
        sizes.append(len(representatives))
        measured = {}
        for state in representatives.values():
            key = read_code(state)
            if key in measured:
                old = measured[key]
                return sizes, dict(rank=rank, arity=arity, forbidden=forbidden,
                                   a=old.history, b=state.history,
                                   final_sizes=[old.sizes, state.sizes], masses=[old.mass, state.mass])
            measured[key] = state
        if rank < depth:
            level = []
            for state in representatives.values():
                for i, j in combinations_with_replacement(range(len(state.sizes)), 2):
                    if i != j or state.sizes[i] >= 2:
                        child = state.pay(i, j)
                        if child:
                            level.append(child)
    return sizes, None


def report(args):
    rows = []
    for arity, f in laws(args.max_arity, include_frozen=True):
        if len(rows) >= args.count:
            break
        sizes, hit = run(arity, f, args.depth)
        rows.append(dict(arity=arity, missing_weights=f, relations_by_rank=sizes))
        if hit:
            return dict(coverage=rows, hit=hit)
        # Method caches are per-object and no longer needed by the next fixed law.
        for method in (State.exterior, State.read, State.pair):
            method.cache_clear()
    return dict(coverage=rows, hit=None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth', type=int, default=3)
    parser.add_argument('--count', type=int, default=43)
    parser.add_argument('--max-arity', type=int, default=10)
    print(json.dumps(report(parser.parse_args()), indent=2))

"""Conjoin each literal knot and project, then compare whole missing relations.

This covers all starting settings and both named rivals. For their second
draws it checks the named payer classes specified on the command line.
"""
import argparse
from functools import lru_cache
import json
from itertools import product
from pathlib import Path
import sys
from time import monotonic

from physical import (HERE, children, closed_prepare, issue, ordinary_prepare,
                      pair_classes, refined_desc, world_at)

sys.path.insert(0, str(HERE.parents[1] / "SECOND-KIND-20261214-001/referee-R1"))
from literal_fibers import Decisions, birth as literal_birth, seed


def parity(d, names, target):
    a, b = 1, 0
    for n in sorted(names, reverse=True):
        a, b = d.node(n, a, b), d.node(n, b, a)
    return (a, b)[target]


def mixed(d, group):
    none, all_one = 1, 1
    for n in sorted(group, reverse=True):
        none, all_one = d.node(n, none, 0), d.node(n, 0, all_one)
    return d.conjoin(d.negate(none), d.negate(all_one))


def guard_cut(d, groups):
    names = [n for _, _, _, g in groups for n in g]
    # Both 16-birth preparations have even total.
    root = parity(d, names, 0)
    for k, arm, role, g in groups:
        if role != "guard":
            root = d.conjoin(root, mixed(d, g))
            continue
        local = sorted(n for k0, a0, r0, g0 in groups if (k, arm) == (k0, a0) for n in g0)
        guard = d.negate(d.conjoin(d.negate(mixed(d, g)), parity(d, local, 0)))
        root = d.conjoin(root, guard)
    return root


def relation(d, world):
    root = 1
    for part in world.parts.values():
        root = d.conjoin(root, parity(d, part.names, part.parity))
        for block in part.blocks:
            position = {}
            for i, v in enumerate(block.vars):
                if isinstance(v, tuple):
                    root = d.conjoin(root, mixed(d, v))
                    for n in v:
                        position[n] = i
                else:
                    position[v] = i
            if len(block.words) == 1 << len(block.vars):
                continue
            names = sorted(position)

            @lru_cache(None)
            def read(i, p):
                if i == len(names):
                    return int(p in block.words)
                n = names[i]
                return d.node(n, read(i+1, p), read(i+1, p ^ (1 << position[n])))
            root = d.conjoin(root, read(0, 0))
            read.cache_clear()
    return root


def sample_indices(size, count):
    if count >= size:
        return list(range(size))
    if count == 0:
        return []
    if count == 1:
        return [0]
    return sorted({i * (size-1) // (count-1) for i in range(count)})


def fork(d):
    q = Decisions()
    q.nodes = d.nodes.copy()
    q.unique = d.unique.copy()
    q.negations = d.negations.copy()
    q.conjunctions = d.conjunctions.copy()
    return q


def check(family, bits, nsamp):
    tape, group, common, rival = (closed_prepare if family == "closed" else ordinary_prepare)(bits)
    world = world_at(tape)
    d = Decisions()
    stage = seed(d)
    for x, y in tape:
        assert d.shares_word_after_flip(d.negate(stage.allowed), (x, y))
        stage = literal_birth(d, stage, tuple(sorted((x,y))))
    word_count = d.word_count(d.negate(stage.allowed), stage.live)
    assert guard_cut(d, group) == d.negate(stage.allowed) == relation(d, world)
    first_classes = pair_classes(world, group)
    for pair, _ in first_classes:
        q = fork(d)
        one, _ = children(world, pair, issue(len(tape)+1))
        node = literal_birth(q, stage, tuple(sorted(pair)))
        assert relation(q, one) == q.negate(node.allowed)
        del q
    rows = []
    for name, pair in (("common", common), ("rival", rival)):
        new, _ = children(world, pair, issue(len(tape)+1))
        first = literal_birth(d, stage, tuple(sorted(pair)))
        assert relation(d, new) == d.negate(first.allowed)
        refined = refined_desc(group, pair, issue(len(tape)+1))
        classes = pair_classes(new, refined)
        ix = sample_indices(len(classes), nsamp)
        for i in ix:
            p2, _ = classes[i]
            # Keep the base shared, discard nodes used only by this comparison.
            query = fork(d)
            assert query.shares_word_after_flip(query.negate(first.allowed), p2)
            last, _ = children(new, p2, issue(len(tape)+2))
            second = literal_birth(query, first, tuple(sorted(p2)))
            assert relation(query, last) == query.negate(second.allowed), (bits, name, p2)
            del query
        rows.append({"first": name, "possible_second_classes": len(classes),
                     "compared_classes": len(ix), **({"compared_indices": ix} if len(ix) < len(classes) else {})})
    return {"bits": bits, "missing_words": word_count, "compared_first_classes": len(first_classes),
            "checks_after_first": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("family", choices=["ordinary", "closed"])
    p.add_argument("--sample", type=int, default=10000)
    p.add_argument("--bits", nargs="+", default=["".join(map(str,w)) for w in product((0, 1), repeat=3)])
    args = p.parse_args()
    rows = []
    for word in args.bits:
        start = monotonic()
        rows.append(check(args.family, tuple(map(int, word)), args.sample))
        print(word, "%.3fs" % (monotonic()-start), file=sys.stderr, flush=True)
    print(json.dumps(rows, indent=2))

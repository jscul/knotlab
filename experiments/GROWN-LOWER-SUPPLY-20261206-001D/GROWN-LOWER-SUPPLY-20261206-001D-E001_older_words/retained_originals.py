"""Necessary original words after the older closings in a transported A parent."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter
import gzip
import json

from pysat.solvers import Cadical195, Minisat22


def literal(name, bit):
    return name + 1 if bit else -name - 1


def pinned(word):
    return [literal(k, b) for k, b in word]


def forbidden(word):
    # One clause forbids the assigned word; reversing every sign forbids its complement.
    return tuple(-x for x in pinned(word))


def check_panel(base, parents, axes, cache, words):
    bans = tuple(sorted(tuple(map(tuple, p["old_original_pins"])) for p in parents if p["family"] == "A"))
    if not bans:
        return {"stage": "no_old_A_closing"}
    key = (bans, axes)
    if key in cache:
        return cache[key]
    constraints = [tuple((v + 1) * s for v in row) for row in base for s in (1, -1)]
    for old in bans:
        clause = forbidden(old)
        constraints.extend((clause, tuple(-x for x in clause)))
    queries = 0
    with Cadical195(bootstrap_with=constraints) as candidate:
        prior = words.setdefault(bans, [])
        for sub in prior:
            if all(name in axes for name, _ in sub):
                cache[key] = {"stage": "older_A_word_blocks", "subword": sub}
                return cache[key]
        for mask in range(1 << (len(axes) - 1)):
            word = tuple((name, (mask >> i) & 1) for i, name in enumerate(axes))
            queries += 1
            if candidate.solve(assumptions=pinned(word)):
                continue
            core = list(candidate.get_core())
            for item in tuple(core):
                others = [x for x in core if x != item]
                if not candidate.solve(assumptions=others):
                    core = others
            sub = tuple(sorted((abs(x) - 1, int(x > 0)) for x in core))
            with Minisat22(bootstrap_with=constraints) as second, Minisat22(bootstrap_with=constraints[:2*len(base)]) as original:
                assert all(not second.solve(assumptions=[s*x for x in pinned(sub)]) and
                           original.solve(assumptions=[s*x for x in pinned(sub)]) for s in (1, -1))
            prior.append(sub)
            cache[key] = {"stage": "older_A_word_blocks", "subword": sub}
            return cache[key]
    cache[key] = {"stage": "remains_full_with_old_A_closings", "half_words_tested": queries}
    return cache[key]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    by_cell, results, caches = {}, {}, {}
    start = perf_counter()
    files = sorted(args.folder.glob("sample_distance_stream-*-full-*.json.gz"))
    for path in files[:args.limit or None]:
        raw = path.read_bytes()
        doc = json.loads(gzip.decompress(raw))
        row, = doc["passing_candidates"]
        roster = doc["roster_id"]
        panel = tuple(k for k, _ in row["signed_original_pins"])
        assert row["proper_original_projection_separate_diagnostic"]["status"] == "full"
        cache, words = caches.setdefault(roster, ({}, {}))
        result = check_panel(doc["base"], row["parents"], panel, cache, words)
        by_cell.setdefault(roster, Counter())[result["stage"]] += 1
        results[path.name] = {"sha256": sha256(raw).hexdigest(), **result}
    body = {"cells": by_cell, "files": len(results), "elapsed_seconds": perf_counter()-start, "by_file": results}
    args.output.write_bytes(gzip.compress((json.dumps(body,separators=(",",":"))+"\n").encode(),mtime=0))
    print(json.dumps({k:v for k,v in body.items() if k!="by_file"}),flush=True)


if __name__ == "__main__":
    main()

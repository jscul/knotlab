"""Private source rosters for the two registered bins at support rank 14."""

import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Minisat22


FAMILY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FAMILY / "reading"))
import conditional as study


SUPPORT = (10, 11, 12, 18)
ORDERS = ("descending", "ascending", "full")
OUT = study.OUT.parent / "intervention" / "cores"


def thin(source, order):
    """Try every source index in the named order, retaining its necessity witness."""
    width = max(map(max, source)) + 1
    flags = [width + 1 + i for i in range(len(source))]
    clauses = [
        (-flag, *(sign * (name + 1) for name in law))
        for flag, law in zip(flags, source)
        for sign in (1, -1)
    ]
    unwanted = [
        study.actual._bin_pins(SUPPORT, target) + [study.actual._pin(study.HOLDER, 1 - b)]
        for b, target in enumerate(study.TARGETS)
    ]
    active = set(range(len(source)))
    witnesses = {}
    with Minisat22(bootstrap_with=clauses) as solver:
        for pins in unwanted:
            assert not solver.solve(assumptions=flags + pins)
        for index in sorted(active, reverse=order == "descending"):
            active.remove(index)
            remaining = [flags[j] for j in sorted(active)]
            for b, pins in enumerate(unwanted):
                if solver.solve(assumptions=remaining + pins):
                    state = sum(1 << (lit - 1) for lit in solver.get_model() if 0 < lit <= width)
                    assert ((state >> study.HOLDER) & 1) == 1 - b
                    assert all(((state ^ study.TARGETS[b]) >> x) & 1 == 0 for x in SUPPORT)
                    assert all(0 < sum((state >> x) & 1 for x in source[j]) < 3 for j in active)
                    assert sum((state >> x) & 1 for x in source[index]) in (0, 3)
                    witnesses[index] = {"bin": b, "wrong_sign": 1 - b, "source_state_hex": hex(state)}
                    active.add(index)
                    break
    return sorted(active), witnesses


def pair_receipts(laws, indices, fresh, q):
    """Connect private names only when a retained law uses them together."""
    neighbors = defaultdict(set)
    occurrences = defaultdict(list)
    for law, source_index in zip(laws, indices):
        for a, b in combinations(sorted(set(law) & fresh), 2):
            occurrences[a, b].append(source_index)
            neighbors[a].add(b)
            neighbors[b].add(a)
    component, todo = {q}, [q]
    while todo:
        for name in neighbors[todo.pop()] - component:
            component.add(name)
            todo.append(name)
    repeated = [[a, b, len(hits)] for (a, b), hits in sorted(occurrences.items()) if len(hits) >= 2]
    connected = [pair for pair in repeated if pair[0] in component]
    first = None
    if connected:
        a, b, _ = connected[0]
        first = {"fresh_pair": [a, b], "source_indices": occurrences[a, b]}
    return repeated, connected, first


def build(base, source, age, order, first_fresh):
    if order == "full":
        indices, witnesses = list(range(len(source))), {}
    else:
        indices, witnesses = thin(source, order)
    retained = [source[i] for i in indices]
    hidden = sorted({name for law in retained for name in law} - set(SUPPORT))
    rename = {name: first_fresh + i for i, name in enumerate(hidden)}
    q = rename[study.HOLDER]
    private = [tuple(sorted(rename.get(name, name) for name in law)) for law in retained]
    lower = {tuple(sorted(law)): i for i, law in enumerate(base)}
    hits = sorted(lower[law] for law in private if law in lower)
    repeated, connected, first = pair_receipts(private, indices, set(rename.values()), q)
    standalone = study.direct(private, SUPPORT, study.TARGETS, q, models=True)
    assert standalone["holder_masks"] == [1, 2]
    assert all(name in SUPPORT or name >= first_fresh for law in private for name in law)
    return {
        "source_age": age, "order": order, "support_rank": 14, "support": SUPPORT,
        "source_count": len(source), "source_indices": indices,
        "source_digest": study.actual.digest(source), "fresh_name_map": rename,
        "first_fresh": first_fresh, "private_laws": private, "q": q,
        "literal_lower_hits": hits,
        "wholly_shared_source_indices": [i for i in indices if set(source[i]) <= set(SUPPORT)],
        "repeated_fresh_pairs": repeated, "q_component_repeated_pairs": connected,
        "first_q_component_pair": first,
        "component_definition": "Private names belong together when connected through co-occurrence of private pairs in retained laws.",
        "minimality_witnesses": witnesses,
        "each_source_law_needed_within_this_core": True if order != "full" else None,
        "standalone_holder_masks": standalone["holder_masks"],
        "standalone_checks": standalone,
        "structural_eligible": not hits and bool(repeated),
    }


def save(path, record):
    payload = json.dumps(record, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    if path.exists():
        assert path.read_bytes() == payload, f"different result already present at {path}"
        return
    # The comparison runner may open the receipt as soon as it appears.
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        pending = Path(temporary.name)
        try:
            temporary.write(payload)
            temporary.flush()
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def run(age):
    base, early = study.early_stages()
    pre, through_use = study.later_stages(base, early)
    first_fresh = max(map(max, through_use)) + 1
    source = base + early if age == 198 else pre
    start = perf_counter()
    pilot = study.direct(source, SUPPORT, study.TARGETS, study.HOLDER, models=False)
    assert pilot["holder_masks"] == [1, 2]
    print(f"source {age} bin pilot {perf_counter() - start:.5f}s", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    seen, orders = {}, []
    for order in ORDERS:
        start = perf_counter()
        core = build(base, source, age, order, first_fresh)
        key = tuple(core["source_indices"])
        if order == "full":
            core["each_source_law_needed_within_this_core"] = key in seen
        core["duplicate_of"] = seen.get(key)
        seen.setdefault(key, order)
        path = OUT / f"core-{age}-{order}.json"
        save(path, core)
        orders.append({"order": order, "file": path.name, "duplicate_of": core["duplicate_of"],
                       "structural_eligible": core["structural_eligible"]})
        print(f"{order}: {len(key)} laws, {len(core['fresh_name_map'])} private names, "
              f"{len(core['q_component_repeated_pairs'])} repeated pairs connected to q, "
              f"{perf_counter() - start:.5f}s", flush=True)
    save(OUT / f"roster-{age}.json", {"source_age": age, "support_rank": 14, "orders": orders})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-age", type=int, choices=(198, 347), required=True)
    run(parser.parse_args().source_age)

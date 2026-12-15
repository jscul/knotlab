"""Check seeded draws with independent menus and the original roster order.

The earlier KEPT-CHANGES implementation supplies the insertion order of
the all-A roster only. Every eligibility, legality and support decision is
made by the independent physical-incidence solver used in auto_replay.py.
"""

import argparse
import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import combinations, combinations_with_replacement
from random import Random

from auto_replay import (
    HERE, LEVEL_ONE, OR_MASKS, PANELS, RESEARCH, RESERVED, RESULTS, ALL,
    make_base, menu, pair_classes, permissions, small_functions,
)


ORDER_SOURCE = RESEARCH / "KEPT-CHANGES-20261214-001" / "referee-R1" / "law.py"
sys.path.insert(0, str(ORDER_SOURCE.parent))
from law import State


def original_order(state, first_menu):
    parts = [sorted(part.names) for part in state.parts]
    assert {frozenset(part) for part in parts} == {
        frozenset(n for n in first_menu if mask >> n & 1)
        for mask in set(first_menu.values())
    }, "the order adapter disagrees with the incidence partition"
    return [name for part in parts for name in part]


def ordered_candidates(menus, order, private, seen, always_unpaid):
    names = [n for n in order if n not in private and (not always_unpaid or all(n in m for m in menus))]
    groups = pair_classes(menus, names)
    functions = small_functions(tuple(seen))
    current = len(seen) - 1
    cands = []
    for (left, xs), (right, ys) in combinations_with_replacement(groups.items(), 2):
        same = left == right
        if same and len(xs) < 2:
            continue
        mask = sum(1 << h for h, (x, y) in enumerate(zip(left, right)) if x and x == y)
        support = functions.get(mask)
        if support and len(support[0][0]) == 2 and current in support[0][0]:
            cands.append((xs[0], xs[1] if same else ys[0]))
    return cands


def choose_rival(mode, rng, order, private, probe, menus, sources):
    if mode == "inside":
        live = set(order) - RESERVED
        pool = [pair for start in sources for pair in combinations(
            (n for n in range(start, start + 6) if n in live), 2)]
        rng.shuffle(pool)
        for trial, pair in enumerate(pool, 1):
            if permissions(menus, pair) == ALL:
                return pair, trial, len(pool)
        return None, len(pool), len(pool)
    names = [n for n in order if n not in private and n not in RESERVED and n not in probe]
    for trial in range(1, 4001):
        pair = tuple(rng.sample(names, 2))
        if permissions(menus, pair) == ALL:
            return pair, trial, len(names) * (len(names) - 1) // 2
    return None, 4000, len(names) * (len(names) - 1) // 2


def regrow(mode, always_unpaid, seed, limit, base, private, base_order):
    rng = Random(seed)
    tapes = base
    menus = tuple(map(menu, tapes))
    order_state = base_order.copy()
    sources = [33]
    seen = []
    steps, record = [], []
    first = 9 + 6 * (len(base[0]) - 1)
    for index in range(len(LEVEL_ONE) + limit):
        order = original_order(order_state, menus[0])
        if index < len(LEVEL_ONE):
            probe = LEVEL_ONE[index]
        else:
            cands = ordered_candidates(menus, order, private, seen, always_unpaid)
            row = {"level": index - 1, "candidates": len(cands)}
            record.append(row)
            if not cands:
                break
            rank = rng.randrange(len(cands))
            probe = cands[rank]
            row.update(rank=rank, gate=probe)
        rival, trials, pool = choose_rival(mode, rng, order, private, probe, menus, sources)
        if rival is None:
            if index < len(LEVEL_ONE):
                return {"seed": seed, "failed": "level one rival", "gates": steps}
            row["failed"] = "no rival"
            break
        mask = permissions(menus, probe)
        if index < len(LEVEL_ONE):
            assert mask == OR_MASKS[index]
        start = first + 6 * index
        issued = tuple(range(start, start + 6))
        tapes = tuple(tape + ((probe if mask >> h & 1 else rival) + issued,) for h, tape in enumerate(tapes))
        order_state.step(*tapes[0][-1][:2], issued)
        menus = tuple(map(menu, tapes))
        steps.append({"probe": probe, "rival": rival, "issued": start,
                      "rival_draws": trials, "rival_pool_size": pool})
        sources.append(start)
        seen.append(mask)
    return {"seed": seed, "gates": steps, "record": record, "levels_built": len(steps) - len(LEVEL_ONE)}


def compare(saved, actual):
    context = saved["seed"], len(actual["gates"])
    assert saved.get("levels_built") == actual.get("levels_built"), context
    assert len(saved["gates"]) == len(actual["gates"]), context
    for given, computed in zip(saved["gates"], actual["gates"]):
        assert given == {"probe": list(computed["probe"]), "rival": list(computed["rival"]),
                         "issued": computed["issued"]}, (context, given, computed)
    if "record" in saved:
        assert len(saved["record"]) == len(actual["record"]), context
        for given, computed in zip(saved["record"], actual["record"]):
            assert given["level"] == computed["level"] and given["candidates"] == computed["candidates"], context
            assert tuple(given.get("gate", ())) == computed.get("gate", ()), context


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    base, private = make_base(json.loads((RESULTS / "gadgets_base_3.json").read_bytes()))
    base_order = State.seed()
    for row in base[0][1:]:
        base_order.step(*row[:2], row[2:])
    panels = {}
    for mode, always_unpaid, first_seed, past_seed, limit in PANELS + (("any", True, 101, 121, 8),):
        path = RESULTS / f"auto_ref_{mode}_live{int(always_unpaid)}_{first_seed}_{past_seed}_{limit}.json"
        seeds = range(first_seed, first_seed + 1 if args.pilot else past_seed)
        rows = [regrow(mode, always_unpaid, seed, limit, base, private, base_order) for seed in seeds]
        if path.exists():
            saved = json.loads(path.read_bytes())
            for original, regenerated in zip(saved, rows):
                compare(original, regenerated)
        panels[path.name] = {"saved_draws_verified": path.exists(), "rows": rows,
                             "level_counts": dict(sorted(Counter(r["levels_built"] for r in rows).items()))}
        menu.cache_clear()
        small_functions.cache_clear()
    sources = (HERE / "auto_replay.py", HERE / "auto_rng.py", ORDER_SOURCE)
    print(json.dumps({"panels": panels, "sources_sha256": {
        str(path.relative_to(RESEARCH)): sha256(path.read_bytes()).hexdigest() for path in sources}}, indent=2))


if __name__ == "__main__":
    main()

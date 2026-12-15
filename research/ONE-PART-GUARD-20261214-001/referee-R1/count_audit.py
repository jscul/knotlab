"""Replay the archived sampling streams using the earlier referee's State.

Match the recorded integer-name draw order. Classify a descendant by the
part that paid it. Test all surviving pairs by intersecting the factual and
omitted partitions. Also reproduce the original representative/tag calculation
for comparison.
"""

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import monotonic

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/referee-R1"))
from law import State

sys.path.insert(0, str(RESEARCH / "OFFERED-RETURNS-20261214-001/positive"))
sys.path.insert(0, str(RESEARCH.parent / "tools"))
import sections


def opening(n, order):
    rows, pay, entering = sections.opening()
    groups = [pay("double", entering[i:i + 2]) for i in (0, 2, 4)]
    while len(groups) < n:
        old = groups.pop(0 if order == "breadth" else -1)
        b, left, right = [pay("double", old[i:i + 2]) for i in (0, 2, 4)]
        i = pay("I", b[:2])
        j = pay("J", b[2:4])
        receipt = pay("N", (i[0], j[0]))
        pay("force", (b[4], receipt[1]))
        groups.extend([left, right])
    base = State.seed()
    for row in rows:
        base.step(*row.pair, row.output)
    x, y = groups[0][0], groups[1][0]
    p0 = set(sorted(base.part_of(x).names))
    assert p0 == set().union(*groups)
    start = 9 + 6 * len(rows)
    fresh = set(range(start, start + 6))
    after = base.copy()
    move = after.step(x, y, range(start, start + 6))
    assert sorted(map(len, move.parts)) == [6] * (n - 2) + [16]
    origins = {name: k for k, g in enumerate(groups[2:]) for name in g}
    for name in move.parts[0].names:
        origins[name] = -1
    assert set(origins) == (p0 - {x, y}) | fresh
    return base, after, p0, x, y, fresh, origins


def trial(prepared, rng, horizon, stats):
    base, after, p0, x, y, receipt, roots = prepared
    w, omit = after.copy(), base.copy()
    # Rebuild by exactly the recorded set operations to recover the same draws.
    family = (p0 - {x, y}) | receipt
    origin = roots.copy()
    archive_tag = p0 - {x, y}
    next_name = max(receipt) + 1
    count = old_count = 0
    active = True
    first_use = None
    early_stop = None
    seen_spectators = set()
    for t in range(1, horizon + 1):
        # The seed and every resulting part have at least two names.
        live = [v for v in family if v in w._owners]
        a = rng.choice(live)
        names = sorted(w.part_of(a).names)
        b = a
        while b == a:
            b = rng.choice(names)
        v = tuple(range(next_name, next_name + 6))
        next_name += 6
        paid = w.step(a, b, v)
        assert all(len(p) >= 2 for p in paid.parts)
        family |= set(v)
        label = origin[a]
        assert label == origin[b]
        origin.update(dict.fromkeys(v, label))
        hits_receipt = first_use is None and (a in receipt or b in receipt)
        if hits_receipt:
            first_use = t
            active = False
        # A loss requires two old names in different new parts.
        rest = set(names) - {a, b}
        groups = defaultdict(list)
        if len(paid.parts) > 1:
            for name in rest:
                groups[w.part_of(name)].append(name)
        loss = len(groups) >= 2
        stats["all_actual_losses"] += int(loss)
        if hits_receipt and loss and "first_boundary_loss" not in stats:
            stats["first_boundary_loss"] = {"trial": 1 + sum(stats["direct_hist"].values()),
                                            "family_birth": t, "paid": [a, b]}
        if not active:
            continue
        if not omit.can_meet(a, b):
            early_stop = t
            active = False
            continue
        previous_omit = omit.copy() if loss else None
        omit.step(a, b, v)
        if not loss:
            continue
        # Each pair is factual-before yes and factual-after no. Look for one
        # common omitted-after part containing survivors from two actual parts.
        # An old-name meeting after implies one before, since parts only split.
        overlap = defaultdict(set)
        for piece, old_names in groups.items():
            for m in old_names:
                omitted_piece = omit.part_of(m)
                if omitted_piece is not None:
                    overlap[omitted_piece].add(piece)
        direct = any(len(bits) > 1 for bits in overlap.values())
        leaders = [g[0] for g in groups.values()]
        representative = next(((p, q) for i, p in enumerate(leaders)
                               for q in leaders[i + 1:]
                               if omit.part_of(p) is not None
                               and omit.part_of(p) is omit.part_of(q)), None)
        old_count += int(representative is not None)
        if bool(representative) != direct:
            stats["representative_errors"] += 1
            if "first_missed_link" not in stats:
                pair = next((p, q) for p in rest for q in rest if p < q
                            and w.part_of(p) is not w.part_of(q)
                            and omit.part_of(p) is not None
                            and omit.part_of(p) is omit.part_of(q))
                assert paid.old.can_meet(*pair)
                assert previous_omit.can_meet(*pair) and omit.can_meet(*pair)
                stats["first_missed_link"] = {
                    "trial": 1 + sum(stats["direct_hist"].values()),
                    "family_birth": t, "paid": [a, b], "surviving_pair": pair,
                    "representatives": leaders, "paying_part_size": len(names),
                    "origin": "spectator" if label >= 0 else "sixteen"}
        if representative:
            tagged = bool(set(representative) & archive_tag)
            stats["archive_tagged"] += tagged
            stats["tag_false_positive"] += tagged and label == -1
            stats["tag_false_negative"] += not tagged and label != -1
        if direct:
            count += 1
            if label >= 0:
                seen_spectators.add(label)
                stats["true_spectator"] += 1
                stats["spectator_paying_sizes"][len(names)] += 1
            else:
                stats["sixteen_family"] += 1
    stats["distinct_spectators"] += len(seen_spectators)
    stats["direct_hist"][count] += 1
    stats["archive_hist"][old_count] += 1
    stats["first_use" if first_use is not None else "horizon_first"] += 1
    if early_stop is not None:
        stats["earlier_refusal"] += 1
        stats.setdefault("first_refusal_example", {"trial": sum(stats["direct_hist"].values()),
                                                  "family_birth": early_stop})
        assert first_use is None or early_stop < first_use


def run(order, seed, samples, ns, fixed_horizon=None):
    rng = random.Random(seed)
    report = {}
    for n in ns:
        start = monotonic()
        stats = {k: 0 for k in ("all_actual_losses", "representative_errors",
                 "archive_tagged", "tag_false_positive", "tag_false_negative",
                 "true_spectator", "sixteen_family", "distinct_spectators",
                 "first_use", "horizon_first", "earlier_refusal")}
        for field in ("direct_hist", "archive_hist", "spectator_paying_sizes"):
            stats[field] = Counter()
        prepared = opening(n, order)
        for _ in range(samples):
            trial(prepared, rng, fixed_horizon or 10 * n, stats)
        stats["seconds"] = round(monotonic() - start, 2)
        report[n] = stats
        print(n, "seconds", stats["seconds"], "hist", dict(stats["direct_hist"]),
              "old tag", stats["archive_tagged"], "true spectator", stats["true_spectator"], flush=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("order", choices=["breadth", "depth"])
    parser.add_argument("seed", type=int)
    parser.add_argument("samples", type=int)
    parser.add_argument("sizes", nargs="+", type=int)
    parser.add_argument("--horizon", type=int, help="fixed family births for the separate pilot")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = run(args.order, args.seed, args.samples, args.sizes, args.horizon)
    if args.out:
        out = (HERE / args.out).resolve()
        assert out.parent == HERE
        out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

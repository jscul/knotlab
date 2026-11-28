"""Check the five-knot start, a single change to its join rule, and doubled meetings."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "FORBID-EDITS-20261126-001"
sys.path.insert(0, str(ARCHIVE))
import forbid


def groups_from_meetings(stage, live, require_pair_witness):
    """Enumerate proposed groups directly, including the separate rule for pairs."""
    rows = list(map(set, stage))
    met = [{v for v, other in enumerate(rows) if u != v and row & other}
           for u, row in enumerate(rows)]
    pairs = {p for p in combinations(sorted(live), 2)
             if not require_pair_witness or met[p[0]] & met[p[1]]}
    allowed = []
    for size in range(3, len(live) + 1):
        for group in combinations(sorted(live), size):
            if all(p in pairs for p in combinations(group, 2)) and not set.intersection(
                    *(met[u] for u in group)):
                allowed.append(frozenset(group))
    large = [g for g in allowed if not any(g < other for other in allowed)]
    residual = [frozenset(p) for p in pairs if not any(set(p) <= g for g in large)]
    return sorted(large + residual, key=sorted)


def after_removing_pair_test(old):
    # This local instance retains the ordinary step, implied-law test and fresh-count rule.
    model = forbid.ENGINE.J.S.from_junctions(old)

    def groups(live, cap=None):
        assert cap is None
        return groups_from_meetings(model.bits_of, live, require_pair_witness=False)

    model.groups_among = groups
    proposed = groups(model.live)
    step = model.step(forbid.ENGINE.parity_rule(forbid.ENGINE.J.F.fewest), None)
    assert step is not None and step["new"] == 1
    return proposed, tuple(map(tuple, model.bits_of))


def sign_from_word(stage, failing, order):
    word = [d for u in order for d in stage[u]]
    exchanges = 0
    while word:
        first = word.pop(0)
        mate = word.index(first)
        exchanges += sum(frozenset((first, other)) in failing for other in word[:mate])
        del word[mate]
    return exchanges % 2


def parity_projections(stage):
    """Verify the start and the closing birth admit the full even relation at each knot."""
    masks = [sum(1 << d for d in row) for row in stage]
    counts = [set() for _ in stage]
    total = 0
    for word in range(1 << max(mask.bit_length() for mask in masks)):
        if any((word & mask).bit_count() % 2 for mask in masks):
            continue
        total += 1
        for allowed, mask in zip(counts, masks):
            allowed.add(word & mask)
    observed = [len(s) for s in counts]
    assert observed == [2 ** (len(row) - 1) for row in stage]
    return {"allowed words": total, "even words realized at each knot": observed}


def read_closed(stage):
    holders = defaultdict(set)
    for u, row in enumerate(stage):
        for d in row:
            holders[d].add(u)
    assert all(len(users) == 2 for users in holders.values())
    n = len(stage)
    whole = [p for p in combinations(holders, 2) if holders[p[0]].isdisjoint(holders[p[1]])]
    # The one newborn took every loose distinction. Every unheld pair is eligible at round 0.
    closing = [p for p in whole if any(n - 1 in holders[d] for d in p)]
    failing = {frozenset(p) for p in closing}
    counts = Counter()
    for x, y in closing:
        counts.update(tuple(sorted((a, b))) for a in holders[x] for b in holders[y])
    signs = Counter(sign_from_word(stage, failing, order) for order in permutations(range(n)))
    reader_conflict = None
    for d in holders:
        partners = [x for x in holders if frozenset((x, d)) in failing]
        shared = next(((x, y, min(holders[x] & holders[y])) for x, y in combinations(partners, 2)
                       if holders[x] & holders[y]), None)
        if shared:
            x, y, u = shared
            reader_conflict = {"distinction": d, "two failing partners": [x, y], "knot holding both partners": u}
            break
    subsets = Counter()
    for size in range(n + 1):
        for chosen in combinations(range(n), size):
            subset = set(chosen)
            internal = [p for p in whole if all(holders[d] <= subset for d in p)]
            if not internal:
                subsets["empty choice"] += 1
                continue
            selected = {frozenset(p) for p in internal}
            if any(sum(frozenset((x, y)) in selected for x in stage[a] for y in stage[b]) % 2
                   for a, b in combinations(chosen, 2)):
                subsets["noncommuting"] += 1
            else:
                # Both copies of every selected distinction occur in the closed full word.
                subsets["commuting odd" if sign_from_word(stage, selected, range(n))
                        else "commuting even"] += 1
    return {
        "knots": n,
        "distinctions": len(holders),
        "whole unheld pairs": len(whole),
        "closing pairs": len(closing),
        "knot pairs at odd count": sum(v % 2 for v in counts.values()),
        "sign by order": {"even": signs[0], "odd": signs[1]},
        "obstruction to separated readers": reader_conflict,
        "whole choices on knot subsets": {k: subsets[k] for k in
                                         ("empty choice", "noncommuting", "commuting even", "commuting odd")},
    }


def run():
    census = json.loads((ARCHIVE / "starts.json").read_text())
    n, meetings, loose = census[2408]
    ring = forbid.supports_of((n, meetings, loose))
    live = list(range(n))
    groups = groups_from_meetings(ring, live, require_pair_witness=True)
    model = forbid.ENGINE.J.S.from_junctions(ring)
    assert groups == model.groups_among(live)
    stage, info = forbid.grow(ring, "parity", "ordinary", forbid.ENGINE)
    assert stage is None and info == {"status": "stalled", "shortages": {u: 1 for u in live}}
    proposed, single = after_removing_pair_test(ring)
    assert proposed == [frozenset(live)]
    result = {
        "census start": {"index": 2408, "old holdings": ring, "ordinary groups": list(map(sorted, groups)),
                         "loose per knot": loose, "ordinary first round": info},
        "only the pair test removed at this start": {
            "groups": list(map(sorted, proposed)), "closing inputs": single[-1],
            "closure": read_closed(single)},
    }
    missing = [p for p in combinations(live, 2) if list(p) + [1] not in meetings]
    frequency = []
    witness = None
    for number in range(len(missing) + 1):
        statuses = Counter()
        for additions in combinations(missing, number):
            changed = meetings + [[a, b, 2] for a, b in additions]
            old = forbid.supports_of((n, changed, loose))
            stage, info = forbid.grow(old, "parity", "ordinary", forbid.ENGINE)
            if stage is None:
                statuses[info["status"]] += 1
            elif all(len(users) == 2 for users in forbid.holders(stage).values()):
                statuses["closed in round one"] += 1
                if witness is None:
                    assert len(info["births"]) == 1 and info["births"][0]["parents"] == tuple(live)
                    witness = {"added pairs of old knots, two new shared distinctions at each": additions,
                               "holdings before birth": old, "closing inputs": stage[-1],
                               "groups": list(map(sorted, groups_from_meetings(old, live, True))),
                               "start parity projections": parity_projections(old),
                               "closure parity projections": parity_projections(stage),
                               "closure": read_closed(stage)}
            else:
                statuses["funded and open"] += 1
        frequency.append({"added doubled meetings": number, "first round": dict(statuses)})
    assert witness is not None
    assert witness["closure"]["knot pairs at odd count"] == 0
    assert witness["closure"]["sign by order"] == {"even": 0, "odd": 720}
    assert witness["closure"]["whole choices on knot subsets"]["commuting odd"] == 0
    result.update({"ordinary first rounds under every subset of the five possible additions": frequency,
                   "ordinary closing example with the fewest additions in this family": witness})
    # The earlier comparison in the decision cites a different reason for a stall.
    older = forbid.supports_of(census[6830])
    older_model = forbid.ENGINE.J.S.from_junctions(older)
    live = sorted(u for u in older_model.live if older_model.loose(u))
    ordinary = groups_from_meetings(older, live, True)
    relaxed = groups_from_meetings(older, live, False)
    common = sorted(set.intersection(*(older_model.nbr[u] for u in live)))
    assert ordinary == relaxed == older_model.groups_among(live) and common == [0]
    result["earlier twelve-distinction start with three loose distinctions, index 6830"] = {
        "live knots": live, "knots meeting all live knots": common, "ordinary groups": list(map(sorted, ordinary)),
        "groups after removing the pair test alone": list(map(sorted, relaxed))}
    return result


if __name__ == "__main__":
    (HERE / "join_counts.json").write_text(json.dumps(run(), indent=2) + "\n")

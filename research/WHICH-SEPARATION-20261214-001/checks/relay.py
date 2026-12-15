"""Recheck named alternating rivals by primitive projection and slot symmetry."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "PASS-THE-ODDS-20261214-001/repeat"))
from replay import Decisions, seed


def issuer(name):
    return max(0, (name - 9) // 6 + 1)


def meets(d, allowed, pair):
    return d.shares_word_after_flip(d.negate(allowed), tuple(pair))


def payment(d, allowed, pair, fresh):
    local = d.knot(tuple(sorted((*pair, *fresh))))
    return d.forget(d.conjoin(allowed, local), tuple(pair))


def related(d, allowed, anchor, names):
    by_issue = defaultdict(list)
    for n in sorted(set(names) - {anchor}):
        by_issue[issuer(n)].append(n)
    part = {anchor}
    for group in by_issue.values():
        if meets(d, allowed, (anchor, group[0])):
            part.update(group)
    return part


def copy_diagram(d, allowed):
    out = Decisions()
    @cache
    def fresh_node(key):
        if key < 2:
            return key
        name, low, high = d.nodes[key]
        return out.node(name, fresh_node(low), fresh_node(high))
    root = fresh_node(allowed)
    fresh_node.cache_clear()
    return out, root


def actual(tape, watch):
    d = Decisions()
    start = seed(d)
    live = frozenset(start.live)
    owners = dict.fromkeys(live, (d, start.allowed, live))
    losses, prices = {}, {}
    for rank, (pair, fresh) in enumerate(tape, 1):
        d, allowed, active = owners[pair[0]]
        assert pair[1] in active and meets(d, allowed, pair)
        prices[rank] = Fraction(2, len(owners) * (len(active) - 1))
        old = active - set(pair)
        after = payment(d, allowed, pair, fresh)
        if old and related(d, after, min(old), old) != old:
            losses[rank] = (*copy_diagram(d, allowed), active)
        if rank in watch:
            assert rank in losses and meets(d, allowed, watch[rank]) and not meets(d, after, watch[rank])
        for name in pair:
            del owners[name]
        grown = old | set(fresh)
        missing = d.negate(after)
        remaining = set(grown)
        product = 1
        while remaining:
            part = frozenset(related(d, after, min(remaining), remaining))
            factor = d.forget(missing, grown - part)
            product = d.conjoin(product, factor)
            store = (*copy_diagram(d, d.negate(factor)), part)
            for name in part:
                owners[name] = store
            remaining.difference_update(part)
        assert product == missing
    return losses, prices


def changed(d, local, source, target, active, alternate, tape, watch):
    bdd, root = copy_diagram(d, local)
    live = set(active)
    former = set(active)
    own = None
    for k in range(source, target + 1):
        pair, fresh = tape[k-1]
        pair = alternate if k == source else pair
        if not set(pair).intersection(former):
            continue
        assert set(pair) <= former
        assert set(pair) <= live
        if not meets(bdd, root, pair):
            return "refused", False
        if k == target and not meets(bdd, root, watch[k]):
            return "prior_loss", False
        root = payment(bdd, root, pair, fresh)
        live.difference_update(pair)
        live.update(fresh)
        former.update(fresh)
        if k == source and k in watch:
            own = set(watch[k]) <= live and meets(bdd, root, watch[k])
    if not set(watch[target]) <= former:
        return "loses_watch", False
    saved = meets(bdd, root, watch[target])
    return ("restored" if saved else "loses_watch"), saved and own


def check(case, horizons):
    tape = [((x, y), tuple(fresh)) for _, (x, y, fresh) in case["labeled_history"]]
    watch = {s["rank"]:tuple(s["watch"]) for s in case["stages"]}
    final = sorted(watch)[horizons - 1]
    losses, prices = actual(tape[:final], watch)
    saved_rows = {s["target_birth"]:s["earlier_losses"] for s in case["earlier_rival_census"]}
    totals = Counter()
    for target in sorted(watch)[:horizons]:
        ledger = {s["source_birth"]:s for s in saved_rows[target]}
        assert set(ledger) == {s for s in losses if s < target}
        for source in sorted(ledger):
            d, local, active = losses[source]
            actual_pair = tape[source - 1][0]
            needed = set(watch[target])
            for pair, _ in tape[source:target]:
                needed.update(pair)
            fixed = set(actual_pair) | set(watch.get(source, ())) | needed
            by_orbit, counts, saved, strong = {}, Counter(), [], []
            for pair in combinations(sorted(active), 2):
                if set(pair) == set(actual_pair):
                    continue
                if set(pair).intersection(needed):
                    counts["uses_required_input"] += 1
                    continue
                key = tuple(sorted(n if n in fixed else -1-issuer(n) for n in pair))
                if key not in by_orbit:
                    by_orbit[key] = changed(d, local, source, target, active, pair, tape, watch)
                status, both = by_orbit[key]
                counts[status] += 1
                if status == "restored":
                    saved.append(pair)
                if both:
                    strong.append(pair)
            row = ledger[source]
            assert counts == Counter(row["rivals"]), (source,target,counts,row["rivals"])
            assert saved == list(map(tuple, row["all_saved_rivals"]))
            if source in watch:
                assert strong == list(map(tuple, row["saved_both_designated_watches"]))
            totals.update(counts)
    expected = case["prices"]["steps"][:final - 6]
    for p in expected:
        rank = p["birth"]
        assert prices[rank] == Fraction(p["global"])
        assert Fraction(p["family"]) == prices[rank] * Fraction(8+4*(rank-1),6+4*(rank-7))
    print("through", final, "full spending",case["retire_last_filter_slot"],totals)
    if final == len(tape):
        assert prod(prices[n] for n in range(7, final+1)) == Fraction(case["prices"]["global_from_even_six"])


if __name__ == "__main__":
    ui = ArgumentParser(description=__doc__)
    ui.add_argument("--horizons", type=int, choices=range(1,5), default=4)
    ui.add_argument("--short",action="store_true")
    args = ui.parse_args()
    all_cases = json.loads((HERE.parent / "alternating/results.json").read_text())
    check(all_cases[0 if args.short else 1], args.horizons)

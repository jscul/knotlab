"""Recount earliest bottom readings from the given P6^2 start.

The search uses only the law, the observed allowed words, and the proposal
definitions. A required word absent from the witness sample always goes to an
exact satisfiability test.
"""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations, product
import json
from math import prod
from pathlib import Path
from random import Random

import numpy as np
from pysat.solvers import Solver


OLD = 27
BLOCKS = tuple(tuple(range(i, i + 3)) for i in range(0, OLD, 3))
PARAMETERS = (Fraction(3, 10), Fraction(3, 5))


def tower():
    """One knot for each word i and each choice of a step at its two places."""
    knots = set()
    for first, last, step_first, step_last in product(range(3), range(3), range(2), range(2)):
        a = first * 3 + last
        c = 3 * ((first + step_first) % 3) + (last + step_last) % 3
        knots.add((a, 9 + a, 18 + c))
    return tuple(sorted(knots))


BASE = tower()
BASE_SET = set(BASE)


def gadget(block, output):
    return tuple(tuple(sorted((*pair, output))) for pair in combinations(block, 2))


def clauses(knots):
    for knot in knots:
        yield [x + 1 for x in knot]
        yield [-x - 1 for x in knot]


@cache
def projection_cases(size):
    # One test in each complement pair. When all pairs are free, the only
    # required absent words for a stated unsigned knot are 000 and 111.
    pairs = list(combinations(range(size), 2))
    triples = list(combinations(range(size), 3))
    terms = [(p, w) for p in pairs for w in (0, 1)]
    terms.extend((t, w) for t in triples for w in (0, 1, 2, 3))
    positions = {case: i for i, case in enumerate(terms)}
    assumptions = [tuple((x + 1) * (1 if w >> (len(t) - j - 1) & 1 else -1)
                         for j, x in enumerate(t)) for t, w in terms]
    return pairs, triples, terms, positions, assumptions


@cache
def witness_pool():
    """Witnesses chosen by assigning C first and then extending each A/B pair.

    Include both constant C words as well as varied C words. No frequency in
    this auxiliary sample is used in the birth probability.
    """
    rand = Random(723104)
    rows = []
    c_places = [[c for a, _, c in BASE if a == i] for i in range(9)]
    for j in range(3584):
        first = [None] * 18
        last = [j % 2] * 9 if j < 512 else [rand.randrange(2) for _ in range(9)]
        for i, places in enumerate(c_places):
            choices = [(0, 1), (1, 0)]
            values = {last[c - 18] for c in places}
            if len(values) == 1:
                v = 1 - next(iter(values))
                choices.append((v, v))
            first[i], first[9 + i] = rand.choice(choices)
        row = first + last + [rand.randrange(2), rand.randrange(2), rand.randrange(2)]
        rows.extend((row, [1 - v for v in row]))
    return np.array(rows, dtype=np.bool_)


def allowed_rows(knots):
    rows = witness_pool()
    for a, b, c in knots:
        if (a, b, c) not in BASE_SET:
            rows = rows[(rows[:, a] != rows[:, b]) | (rows[:, a] != rows[:, c])]
    return rows


def first_failure(knots, *, pairs_only=False):
    """Return one missing required word, or None when every word is allowed."""
    size = max(max(knot) for knot in knots) + 1
    _, _, terms, _, assumptions = projection_cases(size)
    with Solver(bootstrap_with=clauses(knots)) as solver:
        if not solver.solve():
            return ((), 0)
        # Unsigned laws are invariant under simultaneous exchange of values.
        # Therefore a nonempty state set makes every distinction open.
        rows = allowed_rows(knots)
        seen_word = {}
        for (t, word), literals in zip(terms, assumptions):
            if len(t) == 3 and pairs_only:
                break
            if word == 0 and t in knots:
                continue
            x, y = t[:2]
            if word == 0 or t not in seen_word:
                if len(t) == 2:
                    seen = 2 * rows[:, x] + rows[:, y]
                else:
                    seen = 4 * rows[:, x] + 2 * rows[:, y] + rows[:, t[2]]
                seen_word[t] = set(np.bincount(seen, minlength=8).nonzero()[0])
            if word not in seen_word[t] and not solver.solve(assumptions=literals):
                return (t, word)
    return None


@cache
def refusal(extras):
    return first_failure(set(BASE).union(extras))


def held_pairs(knots):
    return {p for knot in knots for p in combinations(knot, 2)}


@cache
def relabelings():
    """Relabel the missing A-C pair at each digit, optionally swapping digits."""
    maps = []
    for enter_first, enter_last, exchange_places in product(
            permutations(range(3)), permutations(range(3)), (False, True)):
        mapping = []
        for x in range(OLD):
            role, word = divmod(x, 9)
            first, last = divmod(word, 3)
            if exchange_places:
                first, last = last, first
            if role == 2:
                # A pair is absent at the digit precisely when A = C + 1.
                first = (enter_first[(first + 1) % 3] - 1) % 3
                last = (enter_last[(last + 1) % 3] - 1) % 3
            else:
                first, last = enter_first[first], enter_last[last]
            mapping.append(role * 9 + first * 3 + last)
        mapping.extend(range(OLD, OLD + 3))
        assert {tuple(sorted(mapping[x] for x in t)) for t in BASE} == BASE_SET
        maps.append(mapping)
    for a in range(9):
        swap = list(range(OLD))
        swap[a], swap[9 + a] = swap[9 + a], swap[a]
        assert {tuple(sorted(swap[x] for x in t)) for t in BASE} == BASE_SET
    return tuple(maps)


@cache
def representative(extras):
    """A distinct A/B exchange is also allowed for each paired word."""
    best = None
    for mapping in relabelings():
        mapped = tuple(tuple(mapping[x] for x in t) for t in extras)
        used = {x for t in mapped for x in t}
        fixed = {b for b in used if 9 <= b < 18 and b - 9 not in used}
        paired = [a for a in used if a < 9 and a + 9 in used]
        for interchange in product((False, True), repeat=len(paired)):
            move = {x: x - 9 for x in fixed}
            for a, do_swap in zip(paired, interchange):
                if do_swap:
                    move.update({a: a + 9, a + 9: a})
            named = tuple(sorted(tuple(sorted(move.get(x, x) for x in t)) for t in mapped))
            if best is None or named < best:
                best = named
    return best


def one_fresh_refusals(knots):
    """At a faithful stage a new distinction can cause only new-word losses.

    Given values of two old distinctions u and v, an outside old distinction
    x is forced only if {u,v,x} is a laid knot and u and v agree. A new knot
    {x,y,n} therefore rules out a required word on {u,v,n} precisely when both
    {u,v,x} and {u,v,y} are laid knots. With one overlapping old member, the
    outside member can be forced to n's value only when the overlap takes the
    opposite value. Old pairs stay free, as do pairs involving n.
    """
    thirds = defaultdict(set)
    for t in knots:
        for pair in combinations(t, 2):
            thirds[pair].add(next(x for x in t if x not in pair))
    return {p for xs in thirds.values() for p in combinations(sorted(xs), 2)}


def projection_masks(knots, size):
    """Pack allowed witness rows into bitsets indexed by required words."""
    rows = allowed_rows(knots)
    if len(rows) > 1024:
        rows = rows[np.linspace(0, len(rows) - 1, 1024, dtype=np.intp)]
    vals = np.packbits(np.array([~rows[:, :size].T, rows[:, :size].T]), axis=-1)
    _, _, terms, _, _ = projection_cases(size)
    required = np.empty((len(terms), vals.shape[-1]), dtype=np.uint8)
    for i, (t, word) in enumerate(terms):
        mask = vals[0, t[0]].copy()
        for j, x in enumerate(t[1:], 1):
            mask &= vals[(word >> (len(t) - j - 1)) & 1, x]
        required[i] = mask
    return vals, required


@cache
def acceptance_counts(extras):
    """Census of eligible proposal multiplicities before any redraw."""
    assert refusal(extras) is None
    knots = BASE_SET.union(extras)
    size = max(max(t) for t in knots) + 1
    pairs, triples, terms, positions, assumptions = projection_cases(size)
    anchors = held_pairs(knots)
    forbidden_loose = one_fresh_refusals(knots)
    vals, masks = projection_masks(knots, size)
    # The missing 000 words of currently laid laws are allowed to stay absent.
    # All other words need a witness for each proposed existing-only knot.
    needed = np.ones(len(terms), dtype=np.bool_)
    for law in knots:
        needed[positions[(law, 0)]] = False
    laws = list(clauses(knots))
    accepted, accepted_pair_anchors, pair_anchors_offered, checked_by_sat = 0, 0, 0, 0
    for t in triples:
        if t in knots:
            continue
        n_anchors = sum(p in anchors for p in combinations(t, 2))
        pair_anchors_offered += n_anchors
        all_0 = vals[0, t[0]] & vals[0, t[1]] & vals[0, t[2]]
        all_1 = vals[1, t[0]] & vals[1, t[1]] & vals[1, t[2]]
        survivors = ~(all_0 | all_1)
        missing = needed & ~np.any(masks & survivors, axis=1)
        missing[positions[(t, 0)]] = False
        if missing.any():
            checked_by_sat += 1
            with Solver(bootstrap_with=laws + list(clauses([t]))) as solver:
                if not all(solver.solve(assumptions=assumptions[i]) for i in np.flatnonzero(missing)):
                    continue
        accepted += 1
        accepted_pair_anchors += n_anchors

    return {
        "held_distinctions": size,
        "held_pairs": len(anchors),
        "held_knots": len(knots),
        "existing_only_candidates": len(triples) - len(knots),
        "existing_only_kept": accepted,
        "existing_only_pair_anchors_offered": pair_anchors_offered,
        "existing_only_pair_anchors_kept": accepted_pair_anchors,
        "existing_only_candidates_requiring_sat": checked_by_sat,
        "one_new_candidates": len(pairs),
        "one_new_kept": len(pairs) - len(forbidden_loose),
        "one_new_pair_anchors_kept": len(anchors - forbidden_loose),
        "two_new_kept": size,
    }


def raw_kept(weighting, b, counts):
    m = counts["held_distinctions"]
    if weighting == "one":
        return (counts["existing_only_kept"] * 6 * b**2 / m**3
                + counts["one_new_kept"] * 4 * b * (1 - b) / m**2
                + counts["two_new_kept"] * (1 - b)**2 / m)
    p = counts["held_pairs"]
    return (counts["existing_only_pair_anchors_kept"] * b / (p * m)
            + counts["one_new_pair_anchors_kept"] * (1 - b) / p)


def raw_knot(weighting, b, knots, knot, counts):
    m = counts["held_distinctions"]
    fresh = sum(x >= m for x in knot)
    if weighting == "one":
        if fresh == 2:
            return (1 - b)**2 / m
        if fresh == 1:
            return 4 * b * (1 - b) / m**2
        return 6 * b**2 / m**3
    p = counts["held_pairs"]
    if fresh == 1:
        return (1 - b) / p
    anchors = held_pairs(knots)
    return sum(pair in anchors for pair in combinations(knot, 2)) * b / (p * m)


def order_rate(order, weighting, b):
    prefix = []
    terms = []
    for knot in order:
        state = tuple(sorted(prefix))
        counts = acceptance_counts(representative(state))
        numerator = raw_knot(weighting, b, BASE + state, knot, counts)
        denominator = raw_kept(weighting, b, counts)
        assert numerator > 0 and denominator >= numerator
        terms.append(numerator / denominator)
        prefix.append(knot)
    return prod(terms)


def supported(knots, knot, weighting):
    size = max(max(t) for t in knots) + 1
    fresh = tuple(x for x in knot if x >= size)
    if fresh != tuple(range(size, size + len(fresh))):
        return False
    if weighting == "one":
        return len(fresh) < 3
    return any(pair in held_pairs(knots) for pair in combinations(knot, 2))


def pass_orders(outside, weighting):
    kept = []
    if refusal(representative(tuple(sorted(outside)))) is not None:
        return kept
    for order in permutations(outside):
        extras = []
        for knot in order:
            if not supported(BASE + tuple(extras), knot, weighting):
                break
            extras.append(knot)
            if refusal(representative(tuple(sorted(extras)))) is not None:
                break
        else:
            kept.append(order)
    return kept


def old_output_census(stop=None):
    rows = []
    for block in BLOCKS:
        for output in range(OLD + 1):
            if output in block:
                continue
            g = gadget(block, output)
            status = refusal(tuple(sorted(g)))
            initially_supported = tuple(t for t in g if supported(BASE, t, "pair"))
            rows.append({"block": block, "output": output,
                         "first_gadget_proposals_under_W_pair": initially_supported,
                         "required_word_missing_after_gadget": status})
            if len(rows) == stop:
                return rows
    return rows


def first_refusal(order, *, pairs_only=False):
    for i in range(1, len(order) + 1):
        state = tuple(sorted(order[:i]))
        if pairs_only:
            failure = first_failure(BASE_SET.union(state), pairs_only=True)
        else:
            failure = refusal(state)
        if failure is not None:
            return {"birth": i, "triple_or_pair_and_missing_word": failure}
    return None


def proposal_orders(outside, weighting):
    return [order for order in permutations(outside)
            if all(supported(BASE + order[:i], t, weighting) for i, t in enumerate(order))]


def as_rate(value):
    return {"fraction": str(value), "decimal": float(value)}


def rates(orders, weighting):
    return {str(float(b)): as_rate(sum((order_rate(order, weighting, b) for order in orders), Fraction()))
            for b in PARAMETERS}


def fresh_pair_routes(block):
    """List every first proposal that can start a four-birth fresh-output event.

    The first birth must supply an old pair for the first gadget knot. It can
    place the fresh output with a block member, or place two block members with
    a third old distinction before the fresh output arrives.
    """
    g = gadget(block, OLD)
    options = sorted({tuple(sorted((*p, OLD))) for p in held_pairs(BASE) if set(p).intersection(block)})
    options.extend(sorted({tuple(sorted((*pair, t))) for pair in combinations(block, 2)
                           for t in range(OLD) if t not in block
                           and supported(BASE, tuple(sorted((*pair, t))), "pair")}))
    return [(first, pass_orders((first,) + g, "pair")) for first in options]


def route_audit(census_rows):
    out = {"blocks": [], "named_routes": {}, "totals": {}}
    early_all = {w: [] for w in ("one", "pair")}
    one_fresh = []
    pair_fresh = []
    for block in BLOCKS:
        row = {"block": block, "three_births": {}, "four_births_W_pair_fresh_only": {}}
        for weighting in ("one", "pair"):
            choices = []
            for possible in census_rows:
                if possible["block"] != block or possible["required_word_missing_after_gadget"] is not None:
                    continue
                output = possible["output"]
                g = gadget(block, output)
                orders = pass_orders(g, weighting)
                if orders:
                    choices.append((output, orders))
            existing = [order for o, orders in choices if o < OLD for order in orders]
            fresh = [order for o, orders in choices if o == OLD for order in orders]
            early_all[weighting].extend(existing + fresh)
            if weighting == "one":
                one_fresh.extend(fresh)
            row["three_births"][weighting] = {
                "existing_outputs_with_legal_orders": [o for o, _ in choices if o < OLD],
                "existing_outputs_order_count": len(existing),
                "fresh_output_order_count": len(fresh),
                "existing_output_rate": rates(existing, weighting),
                "fresh_output_rate": rates(fresh, weighting),
                "either_output_rate": rates(existing + fresh, weighting),
            }
        fresh_options = fresh_pair_routes(block)
        fresh_orders = [order for _, orders in fresh_options for order in orders]
        pair_fresh.extend(fresh_orders)
        row["four_births_W_pair_fresh_only"] = {
            "first_knot_and_legal_order_count": [[knot, len(orders)] for knot, orders in fresh_options],
            "order_count": len(fresh_orders),
            "rate": rates(fresh_orders, "pair"),
        }
        out["blocks"].append(row)

    first_block = BLOCKS[0]
    out["named_routes"]["W_one_three_fresh_output_for_block_0_1_2"] = rates(
        pass_orders(gadget(first_block, OLD), "one"), "one")
    out["named_routes"]["W_pair_four_fresh_output_with_first_0_9_27"] = rates(
        pass_orders(((0, 9, 27),) + gadget(first_block, OLD), "pair"), "pair")
    all_pair = early_all["pair"]
    all_one = early_all["one"]
    for w, events in (("one", all_one), ("pair", all_pair)):
        assert len(events) == len(set(events))
        out["totals"][f"W_{w}_three_either_output"] = {"orders": len(events), "rates": rates(events, w)}
    out["totals"]["W_one_three_fresh_output"] = {"orders": len(one_fresh), "rates": rates(one_fresh, "one")}
    assert len(pair_fresh) == len(set(pair_fresh))
    out["totals"]["W_pair_four_fresh_output"] = {"orders": len(pair_fresh), "rates": rates(pair_fresh, "pair")}
    return out


def denominator_trace(order, weighting):
    trace = []
    for i, knot in enumerate(order):
        state = tuple(sorted(order[:i]))
        counts = acceptance_counts(representative(state))
        record = {"kept_before": state, "next_knot": knot, "raw_multiplicities": counts, "by_b": {}}
        for b in PARAMETERS:
            numerator = raw_knot(weighting, b, BASE + state, knot, counts)
            denominator = raw_kept(weighting, b, counts)
            record["by_b"][str(float(b))] = {"raw_knot": str(numerator), "raw_kept": str(denominator),
                                            "conditional_birth": str(numerator / denominator)}
        trace.append(record)
    return {"steps": trace, "rate": rates([order], weighting)}


def enumerate_draws(knots, b, weighting):
    """Crosscheck the raw knot weights by drawing each elementary outcome."""
    size = max(max(knot) for knot in knots) + 1
    base = [(x,) for x in range(size)] if weighting == "one" else sorted(held_pairs(knots))
    options = [(x, b / size) for x in range(size)] + [(None, 1 - b)]
    raw = defaultdict(Fraction)
    for initial in base:
        for draws in product(options, repeat=3 - len(initial)):
            next_name = size
            named = list(initial)
            for value, _ in draws:
                if value is None:
                    named.append(next_name)
                    next_name += 1
                else:
                    named.append(value)
            key = tuple(sorted(named))
            if len(set(key)) == 3 and key not in knots:
                raw[key] += prod(chance for _, chance in draws) / len(base)
    return raw


def controls():
    block = (0, 1, 2)
    names = (9, 18, 19, 21, 22)
    partners = []
    for partner in names:
        first = (0, partner, OLD)
        for order in proposal_orders((first,) + gadget(block, OLD), "pair"):
            partners.append({"partner": partner, "order": order, "registered_refusal": first_refusal(order),
                             "signed_refusal": first_refusal(order, pairs_only=True)})
    old_match = (0, 1, 9)
    assert supported(BASE, old_match, "pair")
    assert first_refusal((old_match,)) is not None
    creates_block_pair = (0, 1, 18)
    assert first_refusal((creates_block_pair,)) is None
    pair_first_orders = proposal_orders((creates_block_pair,) + gadget(block, OLD), "pair")
    pair_first_refusals = [{"order": order, "registered_refusal": first_refusal(order)}
                           for order in pair_first_orders]
    assert pair_first_refusals and all(row["registered_refusal"] for row in pair_first_refusals)

    # Exact gate spot checks independent of the one-fresh counting formula.
    checked = []
    proposal_checks = []
    for state in ((), ((0, 1, 18),), ((0, 9, 27),)):
        knots = BASE_SET.union(state)
        size = max(max(t) for t in knots) + 1
        rejected = one_fresh_refusals(knots)
        count = 0
        for pair in combinations(range(size), 2):
            trial = (*pair, size)
            gate_rejects = first_failure(knots | {trial}) is not None
            assert gate_rejects == (pair in rejected)
            count += 1
        for x in (0, size - 1):
            assert first_failure(knots | {(x, size, size + 1)}) is None
        checked.append({"outside_knots": state, "one_fresh_gate_trials": count,
                        "refused": len(rejected), "two_fresh_gate_trials": 2})
        counts = acceptance_counts(representative(state))
        for weighting, b in product(("one", "pair"), PARAMETERS):
            offered = enumerate_draws(knots, b, weighting)
            assert all(p == raw_knot(weighting, b, knots, t, counts) for t, p in offered.items())
            proposal_checks.append({"outside_knots": state, "weighting": weighting, "b": str(b),
                                    "distinct_nonrepeat_proposals": len(offered),
                                    "proposal_mass_before_gate": str(sum(offered.values()))})
    return {"new_output_partner_routes": partners, "matching_old_output_first_knot": old_match,
            "matching_old_output_first_refusal": first_refusal((old_match,)),
            "initial_knot_creating_block_pair": pair_first_refusals,
            "one_fresh_count_crosschecks": checked, "microdraw_crosschecks": proposal_checks}


def sample_recount():
    """Recount complete bottom gadgets in the names used by stored sample rows."""
    research = Path(__file__).resolve().parents[2]
    folder = research / "TOWER-AMONG-20261203-001" / "out"
    result = {"files": {}, "total": {}}
    total = Counter()
    for source in sorted(folder.glob("a_h*_*.jsonl")):
        if source.stem.endswith("_all"):
            continue
        counts = Counter()
        with source.open() as f:
            for line in f:
                row = json.loads(line)
                end_of_tower = 3 ** (row["h"] + 2)
                compositions = Counter()
                for knot in {tuple(sorted(t)) for t in row["neighbours"]}:
                    for a, b in combinations(knot, 2):
                        if a < end_of_tower and a // 3 == b // 3:
                            output = next(x for x in knot if x != a and x != b)
                            if output // 3 != a // 3:
                                compositions[(a // 3, output)] += 1
                counts[max(compositions.values(), default=0)] += 1
        result["files"][source.name] = dict(sorted(counts.items()))
        total.update(counts)
    result["total"] = dict(sorted(total.items()))
    result["rows"] = sum(total.values())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--pilot", type=int)
    parser.add_argument("--pilot-denominator", action="store_true")
    parser.add_argument("--pilot-controls", action="store_true")
    args = parser.parse_args()
    if args.pilot_denominator:
        t = (0, 1, 18)
        print(json.dumps([acceptance_counts(()), acceptance_counts((t,)),
                          acceptance_counts(tuple(sorted((t, (0, 2, 18)))))], indent=2))
        return
    if args.pilot_controls:
        knots = BASE_SET | {(0, 1, 18)}
        predicted = one_fresh_refusals(knots)
        pairs = list(sorted(predicted))[:8] + list(sorted(set(combinations(range(OLD), 2)) - predicted))[:24]
        for pair in pairs:
            assert (first_failure(knots | {(*pair, OLD)}) is not None) == (pair in predicted)
        print(f"Crosschecked {len(pairs)} one-fresh knots at the selected control prefix.", flush=True)
        return
    rows = old_output_census(args.pilot)
    if args.pilot or args.output is None:
        print(json.dumps(rows, indent=2) if len(rows) < 5 else Counter(
            (row["output"] == OLD, row["required_word_missing_after_gadget"] is None,
             bool(row["first_gadget_proposals_under_W_pair"])) for row in rows), flush=True)
        return
    print(f"Read {len(rows)} possible gadgets at the nine bottom blocks.", flush=True)
    named_old = ((0, 1, 18), (0, 2, 18), (1, 2, 18))
    named_new = ((0, 9, 27), (0, 1, 27), (0, 2, 27), (1, 2, 27))
    result = {"start": {"height": 2, "law": "P6", "knots": BASE}, "outputs": rows,
              "route_audit": route_audit(rows)}
    print(f"Read the rates with {acceptance_counts.cache_info().currsize} exact proposal censuses.", flush=True)
    result["denominator_traces"] = {"W_pair_existing_output_18": denominator_trace(named_old, "pair"),
                                    "W_pair_fresh_output_27": denominator_trace(named_new, "pair"),
                                    "W_one_fresh_output_27": denominator_trace(named_new[1:], "one")}
    result["controls"] = controls()
    print("Crosschecked the one-fresh proposal counts and the signed control.", flush=True)
    result["sample_rows"] = sample_recount()
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()

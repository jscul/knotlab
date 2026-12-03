"""Recount saved samples and independently check selected growth and thinning paths."""

import argparse
import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
SEED = 20261203000
PRIMARY = (
    "a_h1_before.jsonl", "a_h1_batch.jsonl", "a_h1_during.jsonl",
    "a_h2_before_all.jsonl", "a_h2_during_all.jsonl", "a_h3_before_all.jsonl",
)
SPLITS = {
    "a_h2_before_all.jsonl": ("a_h2_before.jsonl", "a_h2_before_pair.jsonl"),
    "a_h2_during_all.jsonl": tuple(
        f"a_h2_during_{w}_{b}.jsonl" for w, b in product(("one", "pair"), (0.3, 0.6))
    ),
    "a_h3_before_all.jsonl": ("a_h3_before_one.jsonl", "a_h3_before_pair.jsonl"),
}
PILOT_OF = {
    "pilot_a_h1.jsonl": "a_h1_before.jsonl",
    "pilot_a_h1_during.jsonl": "a_h1_during.jsonl",
    "pilot_a_h2.jsonl": "a_h2_before_all.jsonl",
    "time_h3.json": "a_h3_before_all.jsonl",
}
CADENCES = ("each", "copy", "layer")
SIGNATURES = ((0, (0, 0, 0)), (1, (0, 0, 1)), (2, (0, 1, 0)), (3, (0, 1, 1)))


@lru_cache(None)
def tower(h):
    """The given law order is same-letter before successor-letter at each place."""
    digits = tuple((a, a, (a + d) % 3) for d, a in product(range(2), range(3)))
    return tuple(tuple(g * 3**h + sum(trip[g] * 3**place for place, trip in enumerate(reversed(word)))
                       for g in range(3)) for word in product(digits, repeat=h))


@lru_cache(None)
def tower_knots(h):
    return frozenset(tower(h))


def clauses(t, selector=None):
    guard = [] if selector is None else [-selector]
    return [guard + [x for x in t], guard + [-x for x in t]]


def models_for(solver, n):
    """Produce known satisfying states; SAT decides every word they leave unobserved."""
    rng = random.Random(5761)
    for _ in range(64):
        solver.set_phases([v if rng.getrandbits(1) else -v for v in range(1, n + 1)])
        if solver.solve():
            yield solver.get_model()


def gate(knots):
    return projection_gate(tuple(sorted(set(knots))))


@lru_cache(512)
def projection_gate(knots):
    """Exact registered gate and laying profile on the held distinctions.

    Global complementation interchanges 0 and 1, so test only words starting
    with 0. When all pairs are free there is at most one missing complement
    class per triple. The masks only record words with actual witnesses.
    """
    held = sorted({x for knot in knots for x in knot})
    local = {x: i for i, x in enumerate(held, 1)}
    displayed = {tuple(local[x] for x in knot) for knot in knots}
    n = len(held)
    with Solver(bootstrap_with=[c for t in displayed for c in clauses(t)]) as solver:
        if not solver.solve():
            return {"reason": "no allowed state", "laid": [], "other bonds": []}
        zeros, ones = [0] * (n + 1), [0] * (n + 1)
        marker = 1

        def record(model):
            nonlocal marker
            for v in range(1, n + 1):
                true, false = (ones, zeros) if model[v - 1] > 0 else (zeros, ones)
                true[v] |= marker
                false[v] |= marker << 1
            marker <<= 2

        for model in models_for(solver, n):
            record(model)

        for a, b in combinations(range(1, n + 1), 2):
            for pin in (-b, b):
                if zeros[a] & (ones[b] if pin > 0 else zeros[b]):
                    continue
                if not solver.solve(assumptions=[-a, pin]):
                    return {"reason": "tied pair", "pair": [held[a - 1], held[b - 1]],
                            "laid": [], "other bonds": []}
                record(solver.get_model())

        laid, other = [], []
        for a, b, c in combinations(range(1, n + 1), 3):
            if (a, b, c) in displayed:
                continue  # the written law forces its shape and all the pairs are free
            support = (zeros[a] & zeros[b], zeros[a] & ones[b])
            tests = (support[0] & zeros[c], support[0] & ones[c],
                     support[1] & zeros[c], support[1] & ones[c])
            if all(tests):
                continue
            for word, bits in SIGNATURES:
                if tests[word]:
                    continue
                pins = [-a, b if bits[1] else -b, c if bits[2] else -c]
                if solver.solve(assumptions=pins):
                    record(solver.get_model())
                    continue
                original = [held[x - 1] for x in (a, b, c)]
                if word == 0:
                    laid.append(original)
                else:
                    other.append([original, bits])
                break
        reason = "kept"
        if other:
            reason = "bond of another shape"
        if laid:
            reason = "implied not-all-equal relation unheld"
        return {"reason": reason, "laid": laid, "other bonds": other}


def kept(knots):
    return gate(knots)["reason"] == "kept"


class Readings:
    """Exact deletion checks and readings via SAT with separately enabled knots."""

    def __init__(self, h, knots):
        self.knots = tuple(tuple(x + 1 for x in t) for t in knots)
        self.levels = [tuple(range(1, 3 ** (h + 1) + 1))]
        next_var = max(len(self.levels[0]), *(max(t) for t in self.knots)) + 1
        rules = []
        for _ in range(h):
            next_level = []
            previous = self.levels[-1]
            for i in range(0, len(previous), 3):
                o = next_var
                next_var += 1
                next_level.append(o)
                for a, b in combinations(previous[i:i + 3], 2):
                    rules.extend(([a, b, -o], [-a, -b, o]))
            self.levels.append(tuple(next_level))
        self.selectors = tuple(range(next_var, next_var + len(knots)))
        for t, s in zip(self.knots, self.selectors):
            rules.extend(clauses(t, s))
        self.solver = Solver(bootstrap_with=rules)
        self.top_at_zero = [-v for v in self.levels[-1]]
        self.crossings = {level: tuple(tuple(self.levels[level][x] for x in t)
                                      for t in tower(h - level)) for level in range(1, h)}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.solver.delete()

    def can_match(self, idx, pins):
        return self.solver.solve(assumptions=[self.selectors[i] for i in idx] + pins)

    def bound(self, idx):
        return not self.can_match(idx, self.top_at_zero)

    def spare(self, idx):
        return [i for i in idx if self.bound([j for j in idx if j != i])]

    def implied(self, idx, i):
        return not self.can_match([j for j in idx if j != i], [-v for v in self.knots[i]])

    def crossings_lost(self, idx):
        return [[level, j] for level, triples in self.crossings.items()
                for j, t in enumerate(triples) if self.can_match(idx, [-v for v in t])]


@lru_cache(None)
def baseline_below():
    """Every allowed reading directly below the top, one per complement class."""
    return [bits for bits in product(range(2), repeat=9) if bits[0] == 0
            and all(len({bits[x] for x in t}) == 2 for t in tower(1))]


def check_readings(reader, idx):
    top = 2 * sum(reader.can_match(idx, pins(reader.levels[-1], bits))
                  for bits in ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1)))
    # Equal A and B majorities force agreement at some place, then force the
    # opposite C majority. Constant lifts realise every allowed reading.
    # Adding outside knots can only lose words.
    below = 2 * sum(reader.can_match(idx, pins(reader.levels[-2], bits)) for bits in baseline_below())
    return [top, below]


def pins(names, bits):
    return [x if b else -x for x, b in zip(names, bits)]


def knot_words(knots):
    return tuple(tuple(t) for t in knots)


def grow_inputs(d, when):
    h = d["h"]
    if when == "end":
        return tower(h + 1), knot_words(d["neighbours"]), h + 1
    n = 3**h
    inverse = {g * 3 * n + j: g * n + j for g, j in product(range(3), range(n))}
    outside = tuple(tuple(sorted(inverse.get(x, x) for x in t)) for t in d["neighbours"])
    return tower(h), outside, h


def thin(reader, idx, before, after):
    retained = list(idx)
    for group in (before, after):
        for i in group:
            rest = [j for j in retained if j != i]
            if reader.bound(rest):
                retained = rest
    return tuple(retained)


def load(name):
    with (OUT / name).open() as source:
        if name.endswith(".json"):
            return [json.load(source)]
        rows = [json.loads(line) for line in source if line.strip()]
    return rows


def sample_id(d):
    return {k: d[k] for k in ("h", "weighting", "b", "k", "seed")}


def key(d):
    return tuple(sample_id(d).values())


def bump(counter, metric, enabled=True):
    counter[metric] += int(bool(enabled))


def count(rows):
    c = Counter()
    for d in rows:
        bump(c, "samples")
        bump(c, "final gate passes", d["grown stage faithful"])
        c["outside knots kept"] += len(d["neighbours"])
        bump(c, "samples keeping requested number", len(d["neighbours"]) == d["k"])
        tower_overlaps = sum(tuple(t) in tower_knots(d["h"] + 1) for t in d["neighbours"])
        bump(c, "samples logging a tower law as an outside knot", tower_overlaps)
        bump(c, "passing samples logging a tower law as an outside knot", tower_overlaps and d["grown stage faithful"])
        c["tower-law triples logged as outside knots"] += tower_overlaps
        bump(c, "samples keeping requested number of genuine outside knots", len(d["neighbours"]) - tower_overlaps == d["k"])
        bump(c, "samples exhausting batch redraws", d["sampling"].get("batches refused by the gate") == 50)
        bump(c, "samples exhausting batch redraws and completing", d["sampling"].get("batches refused by the gate") == 50
             and d["grown stage faithful"])
        c["outside knots on three tower distinctions"] += d["chords (all three distinctions in the tower)"]
        for cadence in CADENCES:
            s = d["growth"].get(cadence, {})
            bump(c, cadence + " available", "complete" in s)
            bump(c, cadence + " complete", s.get("complete"))
            bump(c, cadence + " followed", "complete" in s and not (s.get("not followed") or s.get("by Lemma 1")))
            bump(c, cadence + " by Lemma 1", s.get("by Lemma 1"))
            bump(c, cadence + " explicitly not followed", s.get("not followed"))
            bump(c, cadence + " disagrees by sample ID with final gate",
                 "complete" in s and s["complete"] != d["grown stage faithful"])
        if not d["grown stage faithful"]:
            c["final refusal: " + d.get("grown stage refused because", "reason unrecorded")] += 1
        if "tower laws implied by the rest of the grown stage" in d:
            c["recorded implication checks for remaining births"] += 1
            c["recorded implied laws among remaining births"] += d["tower laws implied by the rest of the grown stage"]

        for part in ("start", "end"):
            r = d.get(part)
            if r is None:
                continue
            m = 6 ** (d["h"] + int(part == "end"))
            bump(c, part + " rows read")
            bump(c, part + " top reading count changed", r["top words"] != 6)
            bump(c, part + " reading count below top changed", r["words below the top"] != 126)
            bump(c, part + " crossing count reduced", any(n != expected for _, n, expected in r["crossings bound"]))
            bump(c, part + " some tower law spare at top", r["tower laws needed at the top"] != m)
            bump(c, part + " outside knot needed at top", r["neighbours needed at the top"] > 0)
            bump(c, part + " outside knots restrict tower states", r["neighbours restrict the tower"])
            bump(c, part + " tower restricts outside states", r["tower restricts the neighbours"])
            before = r.get("thinned, tower laws dropped first")
            after = r.get("thinned, neighbours dropped first")
            if before is None:
                continue
            top_minimal = before["every knot needed"] and before["neighbours"] > 0
            crossings = all(n == expected for _, n, expected in before["crossings bound"])
            bump(c, part + " tower-first top-minimal with outside knots", top_minimal)
            bump(c, part + " tower-first top-minimal with outside knots and gate", top_minimal and before["through the gate"])
            bump(c, part + " tower-first strict core with outside knots and gate",
                 top_minimal and crossings and before["through the gate"])
            if part == "end":
                genuine = any(tuple(knot) not in tower_knots(d["h"] + 1) for knot in before["neighbours kept"])
                bump(c, "end tower-first strict gated core keeping a genuine outside knot",
                     top_minimal and crossings and before["through the gate"] and genuine)
                bump(c, "end tower-first strict gated core in samples without outside-labeled tower laws",
                     top_minimal and crossings and before["through the gate"] and not tower_overlaps)
            bump(c, part + " outside-first returns the tower", after["tower laws"] == m and not after["neighbours"]
                 and after["through the gate"] and after["every knot needed"])
    return dict(c)


def summarize(rows):
    cells = defaultdict(list)
    for d in rows:
        cells[(d["weighting"], d["b"], d["k"])].append(d)
    totals = count(rows)
    cell_counts = []
    for (weight, b, k), cell_rows in sorted(cells.items()):
        seeds = sorted(d["seed"] for d in cell_rows)
        c = count(cell_rows)
        cell_counts.append({"weighting": weight, "b": b, "k": k,
                            "seed range": [seeds[0], seeds[-1]],
                            "seeds consecutive from base": seeds == list(range(SEED, SEED + len(seeds))),
                            **c})
    return {"total": totals, "by cell": cell_counts}


def compare_pilot(pilot, rows):
    official = {key(d): d for d in rows}
    differences = Counter()
    growth_flags = Counter()
    missing = []
    for d in pilot:
        full = official.get(key(d))
        if full is None:
            missing.append(sample_id(d))
            continue
        for field in (set(d) | set(full)) - {"seconds", "neighbour cadence"}:
            bump(differences, field, d.get(field) != full.get(field))
        for cadence in CADENCES:
            bump(growth_flags, cadence, d["growth"].get(cadence, {}).get("complete") !=
                 full["growth"].get(cadence, {}).get("complete"))
    return {"not in corresponding official file": missing, "different fields": dict(+differences),
            "different completion flags": dict(+growth_flags)}


def alternative_control(rows, name):
    saved = load(name)[0]
    fails = {key(d): d for d in rows if not d["grown stage faithful"]}
    samples = {key(d): d for d in saved["samples"]}
    reverse = Counter(c["refused when the tower comes first"] for c in samples.values())
    labels = Counter(c["laying rule"] for c in samples.values())
    reason_match = Counter((fails[k]["grown stage refused because"], c["laying rule"], c["knots laid"])
                           for k, c in samples.items() if k in fails)
    return {"filename": name, "saved input": saved["input"], "failing rows": len(fails),
            "control rows": len(saved["samples"]), "control rows match failing IDs": set(samples) == set(fails)
            and len(samples) == len(saved["samples"]), "reverse-order refusals": dict(reverse),
            "laying outcomes": dict(labels),
            "final refusal label, laying label, knots laid" : [list(a) + [n] for a, n in sorted(reason_match.items())],
            "tally matches saved": saved["tally"] == ({f"laying rule | {r}": n for r, n in labels.items()} |
                 {f"neighbours refused when the tower comes first | {r}": n for r, n in reverse.items()})}


def remaining_laws_check(rows, limit):
    """Test all tower laws individually, including the omitted start copy.

    A law whose deletion admits a monochromatic top already has a witness that
    the other knots do not imply it. For the other laws, pin its own triple.
    """
    tally = Counter()
    discrepancies = []
    passes = [d for d in rows if d["grown stage faithful"]]
    passes.sort(key=lambda d: not bool(d["end"].get("tower laws not needed")))
    for d in passes[:limit]:
        t, n, h = grow_inputs(d, "end")
        all_knots = t + n
        idx = tuple(range(len(all_knots)))
        tally["passing rows"] += 1
        with Readings(h, all_knots) as r:
            readings = check_readings(r, idx)
            tally["computed top and below readings agree"] += readings == [6, 126]
            saved_spare = set(knot_words(d["end"].get("tower laws not needed", [])))
            computed_spare = {t[i] for i in range(len(t)) if r.bound([j for j in idx if j != i])}
            if saved_spare != computed_spare:
                discrepancies.append({"id": sample_id(d), "recorded spare differs": True,
                                      "saved spare": sorted(saved_spare), "computed spare": sorted(computed_spare)})
            tally["tower laws checked by deletion at top"] += len(t)
            tally["start copy laws checked"] += len(t) // 6
            tally["spare tower laws needing own-triple check"] += len(computed_spare)
            tally["spare start copy laws needing own-triple check"] += sum(law in t[:len(t) // 6]
                                                                          for law in computed_spare)
            for i, law in enumerate(t):
                if law in computed_spare and r.implied(idx, i):
                    tally["implied tower laws"] += 1
                    tally["implied start copy laws"] += i < len(t) // 6
                    discrepancies.append({"id": sample_id(d), "implied law": law, "start copy": i < len(t) // 6})
    return {"checks": dict(tally), "discrepancies": discrepancies}


def subset_gate(reader, knots, core):
    """All new failures in a subset of a faithful whole are unwritten NAE."""
    active = set(core)
    distinctions = {x for i in core for x in knots[i]}
    return all(not reader.implied(core, i) for i, knot in enumerate(knots)
               if i not in active and all(x in distinctions for x in knot))


def search_core(reader, knots, towers, greedy, max_swaps, shuffles, max_visits):
    """Try one exchange first, then top thinning under other law orders."""
    full = tuple(range(len(knots)))
    omission = sorted(set(full) - set(greedy))
    attempts = Counter()

    def accept(c):
        return (any(i >= towers for i in c) and reader.bound(c) and not reader.crossings_lost(c)
                and not reader.spare(c) and subset_gate(reader, knots, c))

    def details(c, method):
        checked_gate = gate([knots[i] for i in c])
        assert checked_gate["reason"] == "kept"
        return {"method": method, "checks": dict(attempts), "gate": checked_gate,
                "outside knots retained": [knots[i] for i in c if i >= towers],
                "tower laws dropped": [knots[i] for i in range(towers) if i not in c]}

    for added, dropped in product(omission, greedy):
        if attempts["single exchanges"] >= max_swaps:
            break
        attempts["single exchanges"] += 1
        candidate = tuple(sorted((set(greedy) | {added}) - {dropped}))
        if accept(candidate):
            return details(candidate, "single exchange")

    rng = random.Random(SEED)
    for _ in range(shuffles):
        attempts["alternative thinning orders"] += 1
        a = rng.sample(range(towers), k=towers)
        b = rng.sample(range(towers, len(full)), k=len(full) - towers)
        candidate = thin(reader, full, a, b)
        if accept(candidate):
            return details(candidate, "alternative thinning order")

    # Every top-minimal core using an outside knot omits a tower law. If
    # removing any top-spare tower law already opens a crossing with every
    # other knot kept, no further deletion can bind that crossing again.
    first_removals = []
    for i in range(towers):
        rest = tuple(j for j in full if j != i)
        if reader.bound(rest):
            first_removals.append({"tower law": knots[i], "crossings lost": reader.crossings_lost(rest)})
    if first_removals and all(x["crossings lost"] for x in first_removals):
        return {"method": "impossible by monotonicity of deletion", "checks": dict(attempts),
                "initially top-spare tower laws tested": first_removals}

    allowed_tower_drops = [knots.index(x["tower law"]) for x in first_removals if not x["crossings lost"]]
    outer = tuple(range(towers, len(knots)))

    def examine(fixed, remaining):
        if attempts["outside subset branches"] >= max_visits:
            return None
        attempts["outside subset branches"] += 1
        if reader.bound(fixed):
            attempts["top-binding subset checks"] += 1
            return fixed if accept(fixed) else None
        # No superset in this branch can work unless the largest does.
        if remaining and reader.bound(fixed + remaining):
            return examine(fixed, remaining[1:]) or examine(fixed + remaining[:1], remaining[1:])
        return None

    for number in range(1, len(allowed_tower_drops) + 1):
        for omission in combinations(allowed_tower_drops, number):
            a = tuple(i for i in range(towers) if i not in omission)
            upper = a + outer
            attempts["candidate tower omissions"] += 1
            if not reader.bound(upper) or reader.crossings_lost(upper):
                continue
            attempts["tower omissions preserving top and crossings with all outside knots"] += 1
            c = examine(a, outer)
            if c is not None:
                return details(c, "outside subset search")
    method = ("unresolved at outside-subset search limit" if attempts["outside subset branches"] >= max_visits
              else "impossible in exhaustive outside-subset search")
    return {"method": method, "checks": dict(attempts), "initially top-spare tower laws tested": first_removals}


def implication_witness(rows, law):
    d = rows[key(law["id"])]
    t, n, h = grow_inputs(d, "end")
    knots = t + n
    last = t.index(tuple(law["implied law"]))
    full = tuple(range(len(knots)))
    prelast = [i for i in full if i != last]
    with Readings(h, knots) as r:
        assert r.implied(full, last)
        used = set(r.solver.get_core())
        support = [i for i in prelast if r.selectors[i] in used]
        for i in tuple(support):
            subset = [j for j in support if i != j]
            if r.implied(subset, last):
                support = subset
        unique_deletion = [i for i in prelast if knots[i] != knots[last]]
        still_implied = r.implied(unique_deletion, last)
    values = sorted({x for i in support + [last] for x in knots[i]})
    allowed = bad = 0
    for bits in product(range(2), repeat=len(values)):
        state = dict(zip(values, bits))
        if all(len({state[x] for x in knots[i]}) == 2 for i in support):
            allowed += 1
            bad += len({state[x] for x in knots[last]}) == 1
    assert allowed > 0 and bad == 0
    return law | {"sufficient knots": [knots[i] for i in support], "allowed states on their distinctions": allowed,
                  "monochromatic states on the implied law": bad,
                  "also logged as an outside knot": knots[last] in n,
                  "gate after removing only the tower occurrence": gate([knots[i] for i in prelast]),
                  "implied after removing every occurrence of this knot": still_implied,
                  "gate after removing every occurrence": gate([knots[i] for i in unique_deletion])}


def anomaly_details(name, rows, limit, max_swaps, shuffles, max_visits):
    anomalies = []
    for d in rows:
        core = d.get("end", {}).get("thinned, tower laws dropped first")
        if core and (not core["through the gate"] or any(n != m for _, n, m in core["crossings bound"])):
            anomalies.append(d)
    if limit:
        anomalies.sort(key=lambda d: -len(d["end"]["tower laws not needed"]))
    result = []
    for d in anomalies[:limit]:
        t, n, h = grow_inputs(d, "end")
        knots = t + n
        full = tuple(range(len(knots)))
        a, b = tuple(range(len(t))), tuple(range(len(t), len(knots)))
        raw = d["end"]["thinned, tower laws dropped first"]
        with Readings(h, knots) as r:
            c = thin(r, full, a, b)
            active = [knots[i] for i in c]
            outside = [knots[i] for i in c if i >= len(t)]
            p = gate(active)
            result.append({"file": name, "id": sample_id(d), "saved core matched":
                           outside == list(knot_words(raw["neighbours kept"])) and len(c) - len(outside) == raw["tower laws"],
                           "top remains bound": r.bound(c), "every retained knot needed at top": not r.spare(c),
                           "crossings lost, layer and law index": r.crossings_lost(c), "gate": p,
                           "alternative strict core": search_core(r, knots, len(t), c, max_swaps, shuffles, max_visits)})
    return result


def draw(knots, b, weighting, rng, fresh):
    held = sorted({x for t in knots for x in t})
    if weighting == "one":
        first = (rng.choice(held),)
    else:
        pairs = {p for t in knots for p in combinations(t, 2)}
        first = rng.choice(sorted(pairs))
    members = list(first)
    while len(members) < 3:
        if rng.random() < b:
            members.append(rng.choice(held))
        else:
            members.append(fresh)
            fresh += 1
    return (tuple(sorted(members)) if len(set(members)) == 3 else None), fresh


def outside_run(d, start, fresh, rng, k, batch=False):
    b, w = d["b"], d["weighting"]
    rejected = Counter()
    repeated = 0
    if not batch:
        active = list(start)
        outside = []
        for _ in range(60 * k):
            t, nxt = draw(active, b, w, rng, fresh)
            if t is None or t in active:
                repeated += 1
                continue
            reason = gate(active + [t])["reason"]
            if reason != "kept":
                rejected[reason] += 1
                continue
            active.append(t)
            outside.append(t)
            fresh = nxt
            if len(outside) == k:
                break
        return outside, fresh, {"proposals refused by the gate": sum(rejected.values()),
                                "repeats drawn again": repeated, "refusal reasons": dict(rejected),
                                "tries": len(outside) + sum(rejected.values()) + repeated}

    for refused in range(50):
        active = list(start)
        outside = []
        nxt = fresh
        for _ in range(60 * k):
            t, new = draw(active, b, w, rng, nxt)
            if t is not None and t not in active:
                active.append(t)
                outside.append(t)
                nxt = new
                if len(outside) == k:
                    break
        if kept(active):
            return outside, nxt, {"batches refused by the gate": refused}
    return [], fresh, {"batches refused by the gate": 50}


def ready_single(tower_laws, candidates, already):
    live = set(x for c in already for x in c)
    return [i for i in candidates if any(x in live for x in tower_laws[i])]


def grow_before(t, start_size, outside, mode):
    active = list(t[:start_size]) + outside
    targets = list(range(start_size, len(t)))
    refused = Counter()
    readings = 0
    if mode == "layer":
        passed = kept(list(t) + outside)
        return {"complete": passed, "gate readings": 1, "refused readings": int(not passed)}
    groups = [tuple(targets[i:i + start_size]) for i in range(0, len(targets), start_size)]
    if mode == "each":
        groups = [(j,) for j in targets]
    while groups:
        live = set(x for c in active for x in c)
        for g in groups:
            knots = [t[i] for i in g]
            if all(x not in live for knot in knots for x in knot):
                continue
            reason = gate(active + knots)["reason"]
            readings += 1
            if reason == "kept":
                active.extend(knots)
                groups.remove(g)
                break
            refused[reason] += 1
        else:
            break
    result = {"complete": not groups, "gate readings": readings, "refused readings": sum(refused.values())}
    if mode == "each":
        result.update({"laws left unborn": len(groups), "refusal reasons": dict(refused)})
    return result


def grow_during(d, t, start_size, fresh, rng):
    targets = list(range(start_size, len(t)))
    steps = range(len(targets) + 1)
    arrivals = Counter(rng.sample(steps, d["k"]) if d["k"] <= len(steps) else rng.choices(steps, k=d["k"]))
    schedule = list(t[:start_size])
    rejects = fails = repetitions = 0
    outside = []
    stalled = False

    def add_tower_law(is_tail):
        nonlocal fails
        tower_active = [t[i] for i in range(len(t)) if i not in targets]
        # Sorted ready indices in the first breadth group of the current tower.
        first = ready_single(t, targets, tower_active)
        remaining = [i for i in targets if i not in first]
        ready_order = list(first)
        seen = tower_active + [t[i] for i in first]
        while remaining:
            group = ready_single(t, remaining, seen)
            if not group:
                ready_order.extend(remaining)
                break
            ready_order.extend(group)
            seen.extend(t[i] for i in group)
            remaining = [i for i in remaining if i not in group]
        ready = set(ready_single(t, targets, schedule))
        for i in ready_order:
            if i in ready and kept(schedule + [t[i]]):
                schedule.append(t[i])
                targets.remove(i)
                return True
            if i in ready or is_tail:
                fails += 1
        return False

    for i in steps:
        for _ in range(arrivals[i]):
            new, fresh, c = outside_run(d, schedule, fresh, rng, 1)
            rejects += c["proposals refused by the gate"]
            repetitions += c["repeats drawn again"]
            outside.extend(new)
            schedule.extend(new)
        if i != steps[-1] and not stalled:
            stalled = not add_tower_law(False)
    while targets and add_tower_law(True):
        pass
    return outside, {"proposals refused by the gate": rejects, "repeats drawn again": repetitions}, {
        "each": {"complete": not targets, "refused readings": fails, "laws left unborn": len(targets)}}


def replay(name, labels):
    result = []
    for label, d in labels:
        t = tower(d["h"] + 1)
        m = len(t) // 6
        fresh = 3 ** (d["h"] + 2)
        rng = random.Random(d["seed"])
        observed = d["growth"]
        if d["when"] == "during":
            outside, info, path = grow_during(d, t, m, fresh, rng)
        else:
            outside, _, info = outside_run(d, t[:m], fresh, rng, d["k"], d.get("neighbour cadence") == "batch")
            path = None
            if d["h"] == 1:
                path = {mode: grow_before(t, m, outside, mode) for mode in CADENCES}
        full = list(t) + outside
        profile = gate(full)
        faithful = profile["reason"] == "kept"
        recounted = {"file": name, "case": label, "id": sample_id(d),
                     "outside knots match seed replay": outside == list(knot_words(d["neighbours"])),
                     "sampling counters match": info == d["sampling"],
                     "final gate matches": faithful == d["grown stage faithful"],
                     "path followed": path is not None,
                     "path matches": path == observed if path is not None else None}
        if path is not None and path != observed:
            recounted.update({"computed path": path, "saved path": observed})
        if info != d["sampling"]:
            recounted.update({"computed sampling": info, "saved sampling": d["sampling"]})
        if not faithful:
            recounted["final gate profile"] = profile
        if faithful:
            idx = tuple(range(len(full)))
            with Readings(d["h"] + 1, full) as reader:
                recounted["computed top and below reading counts"] = check_readings(reader, idx)
        result.append(recounted)
    return result


def select_replays(rows, name):
    passed = sorted((d for d in rows if d["grown stage faithful"]), key=lambda d: (d["k"], d["seed"]))
    failed = sorted((d for d in rows if not d["grown stage faithful"]), key=lambda d: (d["k"], d["seed"]))
    if "batch" in name:
        return [("batch accepted after redraw", next(d for d in passed
                 if 0 < d["sampling"]["batches refused by the gate"] < 50)),
                ("batch redraws exhausted", next(d for d in passed if d["sampling"]["batches refused by the gate"] == 50))]
    if "during" in name:
        return [("during pass", passed[0]), ("during failure", failed[0])]
    return [("before pass", next(d for d in passed if d["sampling"].get("proposals refused by the gate", 0))),
            ("before failure", failed[0])]


def replay_controls(rows, control_name, limit):
    saved = {key(d): d for d in load(control_name)[0]["samples"]}
    fails = [d for d in rows if key(d) in saved]
    # Exercise both outcomes and both rejection multiplicities at h=1 before
    # timing the whole control roster.
    fails.sort(key=lambda d: (saved[key(d)]["laying rule"] != "kept, implied knots laid", -d["k"]))
    result = Counter()
    deviations = []
    for d in fails[:limit]:
        t = tower(d["h"] + 1)
        outside = knot_words(d["neighbours"])
        active = list(t)
        rejects = 0
        for q in outside:
            if kept(active + [q]):
                active.append(q)
            else:
                rejects += 1
        p = gate(t + outside)
        laid = p["laid"]
        if p["other bonds"]:
            reason, laid = "bond of another shape", []
        elif p["reason"] == "no allowed state":
            reason = "no state"
        elif p["reason"] == "tied pair":
            reason = "frozen or tie"
        else:
            reason = "kept, implied knots laid" if laid else "kept"
        result["control rows replayed"] += 1
        result["refusals in reverse order = " + str(rejects)] += 1
        result["laying outcome = " + reason] += 1
        result["stages with both forced NAE and bonds of another shape"] += bool(p["laid"] and p["other bonds"])
        ref = saved[key(d)]
        if (rejects, reason, len(laid)) != (ref["refused when the tower comes first"], ref["laying rule"], ref["knots laid"]):
            deviations.append({"id": sample_id(d), "saved": ref, "computed rejected": rejects,
                               "computed laying reason": reason, "computed applications of laying": laid})
    return {"checks": dict(result), "discrepancies": deviations}


def during_blockers(rows):
    """Count direct obstructions to completion from retained knots on two C distinctions."""
    h = rows[0]["h"] + 1
    stride = 3**h
    held_by = defaultdict(set)
    for a, b, c in tower(h):
        held_by[c].add((a, b))
    total = Counter()
    for d in rows:
        blocked = False
        pair = False
        for t in d["neighbours"]:
            c_members = [x for x in t if 2 * stride <= x < 3 * stride]
            for q, qq in combinations(c_members, 2):
                z = next(x for x in t if x not in (q, qq))
                if any(z not in ab for ab in held_by[q] & held_by[qq]):
                    blocked = True
                    pair |= z >= 3 * stride
        label = "complete" if d["grown stage faithful"] else "failed"
        total[label] += 1
        total[label + " with direct obstruction on two C distinctions"] += blocked
        total[label + " with direct obstruction on two C and one outside distinction"] += pair
    return dict(total)


def normalize_logged_tower_laws(rows):
    """Re-read affected outcomes after giving each tower law only one occurrence."""
    cases = []
    for d in rows:
        t, n, h = grow_inputs(d, "end")
        duplicates = [k for k in n if k in tower_knots(h)]
        if not duplicates:
            continue
        dups = set(duplicates)
        case = {"id": sample_id(d), "tower laws counted among outside knots": duplicates,
                "passed final gate": d["grown stage faithful"]}
        if d["grown stage faithful"]:
            raw = d["end"].get("thinned, tower laws dropped first", {})
            n_unique = tuple(k for k in n if k not in dups)
            idx = tuple(range(len(t) + len(n_unique)))
            case["saved tower-first genuine outside knots"] = [k for k in knot_words(raw.get("neighbours kept", []))
                                                               if k not in dups]
            with Readings(h, t + n_unique) as r:
                spares = {i for i in r.spare(idx) if i < len(t)}
                core = thin(r, idx, range(len(t)), range(len(t), len(idx))) if spares else tuple(range(len(t)))
                case["top-spare tower laws after deduplication"] = [t[i] for i in sorted(spares)]
                case["genuine outside knots retained after deduplication"] = [n_unique[i - len(t)] for i in core if i >= len(t)]
                if spares:
                    case["deduplicated core passes all gates"] = not (r.spare(core) or r.crossings_lost(core)) and kept(
                        [(t + n_unique)[i] for i in core])
        cases.append(case)
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--only", choices=("recount", "anomalies", "controls", "laws", "seeds", "implications"))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    inputs = {name: load(name) for name in PRIMARY}
    limits = {"anomalies": 1, "controls": 2, "laws": 3} if args.smoke else dict.fromkeys(("anomalies", "controls", "laws"), None)
    dest = HERE / "growth_counts.json"
    result = {}
    if args.only in (None, "recount"):
        result["official sample recount"] = {name: summarize(rows[:30] if args.smoke else rows) for name, rows in inputs.items()}
        result["during arrival direct obstructions"] = {name: during_blockers(rows[:30] if args.smoke else rows)
                                                        for name, rows in inputs.items() if "during" in name}
        result["during arrival tower law duplicates"] = {name: normalize_logged_tower_laws(rows[:30] if args.smoke else rows)
                                                          for name, rows in inputs.items() if "during" in name}
        if not args.smoke:
            result["split file coverage"] = {}
            for aggregate, names in SPLITS.items():
                split = {name: load(name) for name in names}
                merged_rows = sum(split.values(), [])
                result["split file coverage"][aggregate] = {
                    "splits": {name: count(rows) for name, rows in split.items()},
                    "matches full aggregate by row ID and all saved fields":
                        {key(d): d for d in merged_rows} == {key(d): d for d in inputs[aggregate]}
                        and len({key(d) for d in merged_rows}) == len(merged_rows) == len(inputs[aggregate]),
                }
            result["pilot and timing files"] = {name: {"recount": summarize(load(name)),
                                                      "overlap": compare_pilot(load(name), inputs[official])}
                                                 for name, official in PILOT_OF.items()}
            result["log files by bytes"] = {p.name: p.stat().st_size for p in sorted(OUT.glob("*.log"))
                                            if p.name.startswith(("a_", "pilot_a_"))}

    controls = (("control_h1.json", PRIMARY[0]), ("control_h2.json", PRIMARY[3]))
    if args.only in (None, "controls"):
        result["order and laying controls"] = [alternative_control(inputs[name], control) |
            {"independent checks": replay_controls(inputs[name], control, limits["controls"])}
            for control, name in controls]
        print("Rechecked saved order and laying controls", flush=True)
    if args.only in (None, "anomalies"):
        result["independent thinning anomalies"] = sum(
            (anomaly_details(name, inputs[name], limits["anomalies"], 300 if args.smoke else 7500,
                             2 if args.smoke else 16, 128 if args.smoke else 10_000) for name in PRIMARY), [])
        print("Checked the thinning exceptions", flush=True)
    if args.only in (None, "laws"):
        result["independent readings and no-implied-law checks"] = {name: remaining_laws_check(rows, limits["laws"])
                                                                   for name, rows in inputs.items()}
        print("Checked readings and tower law deletion witnesses", flush=True)
    if args.only in (None, "implications"):
        counts = result if args.only is None else json.loads(dest.read_text())
        result["explicit implication witnesses"] = []
        for name, part in counts["independent readings and no-implied-law checks"].items():
            lookup = {key(d): d for d in inputs[name]}
            for law in part["discrepancies"]:
                if "implied law" in law:
                    result["explicit implication witnesses"].append({"file": name, **implication_witness(lookup, law)})
                    if args.smoke:
                        break
    if args.only in (None, "seeds"):
        result["independent seed replays"] = []
        for name, rows in inputs.items():
            labels = select_replays(rows, name)
            result["independent seed replays"].extend(replay(name, labels[:1] if args.smoke else labels))
        print("Replayed selected seeds", flush=True)
    result["elapsed seconds"] = round(perf_counter() - started, 2)
    if args.write:
        if args.only is not None:
            previous = json.loads(dest.read_text())
            previous.update({k: v for k, v in result.items() if k != "elapsed seconds"})
        else:
            previous = result
        dest.write_text(json.dumps(previous, indent=2) + "\n")
    for k, v in result.items():
        detailed = args.smoke or args.only in ("anomalies", "controls", "implications", "seeds")
        print(k, json.dumps(v) if detailed else len(v) if isinstance(v, (dict, list)) else v, flush=True)


if __name__ == "__main__":
    main()

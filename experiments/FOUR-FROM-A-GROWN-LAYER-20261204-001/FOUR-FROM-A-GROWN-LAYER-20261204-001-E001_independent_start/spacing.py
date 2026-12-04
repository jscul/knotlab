"""Certify intrinsic bond distances at a preselected freely grown binding."""

import argparse
from collections import Counter, defaultdict, deque
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, islice
import json
from math import comb
from pathlib import Path
from time import perf_counter

from cover import Cover


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUTPUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "spacing"
EARLIER = "READING-AND-SPACING-20261204-001B"
EARLIER_FAMILY = EARLIER + "-E001_intrinsic_spacing"
PRIOR_HERE = ROOT / "experiments" / EARLIER / EARLIER_FAMILY
PRIOR_DATA = ROOT / "artifacts" / EARLIER / EARLIER_FAMILY / "measurements.json"
spec = spec_from_file_location("prior_spacing", PRIOR_HERE / "spacing.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def project(words, retained):
    return {"".join(word[i] for i in retained) for word in words}


class Stage:
    """All SAT and positive-state queries use exactly the intact input stage."""

    def __init__(self, raw_knots):
        self.raw_knots = [tuple(sorted(k)) for k in raw_knots]
        if not self.raw_knots or any(len(t) != 3 or len(set(t)) != 3 or
                                     any(type(v) is not int or v < 0 for v in t) for t in self.raw_knots):
            raise ValueError("expected nonempty NAE triples on three distinct nonnegative integer names")
        self.names = sorted({v for t in self.raw_knots for v in t})
        self.index = {v: i for i, v in enumerate(self.names)}
        self.knots = [tuple(self.index[v] for v in t) for t in self.raw_knots]
        self.n = len(self.names)
        self.reader = prior.Projection(self.knots)
        if self.reader.witness((), "") is None:
            raise ValueError("an empty set of allowed full states has no open holder")
        self.written = set(self.knots)
        self.incident = defaultdict(list)
        for t in sorted(self.written):
            for v in t:
                self.incident[v].append(frozenset(t))
        self.components = self.component_labels()
        self.cover = Cover(range(self.n), constrained=sorted(self.written))
        self.covered_states = 0
        self.new_blockers = {}

    def component_labels(self):
        result = {}
        for start in range(self.n):
            if start in result:
                continue
            result[start] = start
            pending = deque([start])
            while pending:
                for t in self.incident[pending.popleft()]:
                    for other in t:
                        if other not in result:
                            result[other] = start
                            pending.append(other)
        return result

    def sync(self):
        states = self.reader.states
        if len(states) > self.covered_states:
            self.cover.add_models(states[self.covered_states:])
            self.covered_states = len(states)

    def raw_support(self, support):
        return [self.names[i] for i in support]

    def block(self, scope, allowed):
        if scope in self.written or scope in self.new_blockers:
            return
        missing = next(w for i in range(1 << len(scope)) if
                       (w := format(i, f"0{len(scope)}b")) not in allowed)
        self.new_blockers[scope] = missing
        if 2 <= len(scope) <= 4:
            self.cover.add_constraints([scope])

    def classify(self, scope):
        allowed = self.reader.words(scope)
        size = len(scope)
        if len(allowed) == 1 << size:
            return "full", None
        for erased in range(size):
            keep = tuple(i for i in range(size) if i != erased)
            shadow = project(allowed, keep)
            if len(shadow) < 1 << len(keep):
                self.block(tuple(scope[i] for i in keep), shadow)
                return "proper_subset_constrained", None
        if not allowed:
            raise AssertionError("the full stage has a verified state")
        self.block(scope, allowed)
        return "bond", allowed

    def bond_record(self, scope, allowed):
        k = len(scope)
        mask = sum(1 << int(word, 2) for word in allowed)
        erasure_masks = []
        for i in range(k):
            shadow = project(allowed, [j for j in range(k) if i != j])
            erasure_masks.append(hex(sum(1 << int(w, 2) for w in shadow)))
        canonical = prior.canonical_check(allowed, k) if k >= 3 else {
            "pair_is_constrained": True, "singletons_free": True,
            "note": "The knotlab CLI requires two loops and a contact; this is a two-place dependence."}
        return {"support": self.raw_support(scope), "allowed_mask": hex(mask),
                "allowed_words_to_state_index": allowed, "erasure_masks": erasure_masks,
                "canonical": canonical}

    def resolution_candidates(self, u, v, size):
        """Propose a boundary of two/three written knots; SAT still checks every erasure."""
        seen = set()
        for left in self.incident[u]:
            for right in self.incident[v]:
                if size == 4:
                    if len(left & right) == 1:
                        scope = tuple(sorted(left ^ right))
                        if u in scope and v in scope and scope not in seen:
                            seen.add(scope)
                            yield scope
                    continue
                if left & right:
                    continue
                for x in sorted(left - {u}):
                    for middle in self.incident[x]:
                        shared = middle & right
                        if middle & left != {x} or len(shared) != 1 or v in shared:
                            continue
                        scope = tuple(sorted((left | right | middle) - {x} - shared))
                        if scope not in seen:
                            seen.add(scope)
                            yield scope

    def two_knot_arms(self, root):
        for outer in self.incident[root]:
            for middle in sorted(outer - {root}):
                for inner in self.incident[middle]:
                    if outer & inner != {middle}:
                        continue
                    for last in sorted(inner - {middle}):
                        yield last, outer | inner, outer ^ inner

    def six_place_upper(self, pair):
        """Only a positive is informative in this selective search beyond five places."""
        right_arms = defaultdict(list)
        for last, used, boundary in islice(self.two_knot_arms(pair[1]), 4096):
            right_arms[last].append((used, boundary))
        tested = set()
        inspected = 0
        for last, used, boundary in islice(self.two_knot_arms(pair[0]), 4096):
            for right_used, right_boundary in right_arms[last]:
                inspected += 1
                if inspected > 65536:
                    return None, len(tested)
                if used & right_used != {last}:
                    continue
                scope = tuple(sorted(boundary ^ right_boundary))
                if scope in tested or any(t in self.written for t in combinations(scope, 3)):
                    continue
                tested.add(scope)
                kind, allowed = self.classify(scope)
                if kind == "bond":
                    return self.bond_record(scope, allowed), len(tested)
                if len(tested) >= 128:
                    return None, len(tested)
        return None, len(tested)

    def search_rank(self, pair, size, quintet_cap):
        total = comb(self.n - 2, size - 2)
        record = {"size": size, "rooted_supports": total}
        method = "direct SAT projection"
        if size <= 3:
            rest = [i for i in range(self.n) if i not in pair]
            counts = Counter()
            for extras in combinations(rest, size - 2):
                scope = tuple(sorted((*pair, *extras)))
                kind, allowed = self.classify(scope)
                counts[kind] += 1
                if kind == "bond":
                    record.update(method=method, counts=dict(counts), exhaustive_negative=False)
                    return record, self.bond_record(scope, allowed)
            record.update(method=method, counts=dict(counts), exhaustive_negative=True)
            return record, None

        structural_checks = 0
        for scope in self.resolution_candidates(*pair, size):
            if any(t in self.written for t in combinations(scope, 3)):
                continue
            structural_checks += 1
            kind, allowed = self.classify(scope)
            if kind == "bond":
                record.update(method="written knots sharing a name, then exact SAT projection",
                              structural_checks=structural_checks, exhaustive_negative=False)
                return record, self.bond_record(scope, allowed)
            if structural_checks >= 128:
                break

        # A whole support can be skipped only on full-state coverage of all words
        # or on a proper subset with a certified missing word. SAT resolves the rest.
        cursor = 0
        exact_counts = Counter()
        blocked = covered = returned = 0
        limit = min(total, quintet_cap) if size == 5 and quintet_cap is not None else total
        winner = None
        while cursor < limit and winner is None:
            self.sync()
            batch = self.cover.scan(*pair, size, cursor=cursor, limit=min(65536, limit - cursor), emit=96)
            assert batch.next_cursor > cursor and batch.total == total
            assert batch.next_cursor - cursor == batch.blocked + batch.covered + len(batch.uncovered)
            cursor = batch.next_cursor
            blocked += batch.blocked
            covered += batch.covered
            returned += len(batch.uncovered)
            for support in batch.uncovered:
                scope = tuple(sorted(support))
                kind, allowed = self.classify(scope)
                exact_counts[kind] += 1
                if kind == "bond":
                    winner = self.bond_record(scope, allowed)
                    break
        record.update(method="verified model cover and SAT", structural_checks=structural_checks,
                      scanned=cursor, blocked_by_proper_subset=blocked, full_by_checked_models=covered,
                      returned_for_exact_projection=returned, exact_projection_results=dict(exact_counts),
                      exhaustive_negative=winner is None and cursor == total)
        return record, winner

    def measure(self, holder, member, quintet_cap=None):
        begun = perf_counter()
        pair = (self.index[holder], self.index[member])
        if pair[0] == pair[1]:
            raise ValueError("a holder cannot be its own measured endpoint")
        result = {"holder": holder, "member": member, "ranks": []}
        if self.components[pair[0]] != self.components[pair[1]]:
            # The allowed states factor across disjoint constraint components. A
            # constrained set meeting both has a constrained proper projection.
            result.update(status="disconnected_product", infinite=True, lower_distance=None,
                          upper_distance=None, bond=None, seconds=round(perf_counter() - begun, 6))
            return result
        lower = 1
        for size in range(2, min(self.n, 5) + 1):
            entry, bond = self.search_rank(pair, size, quintet_cap)
            result["ranks"].append(entry)
            if bond is not None:
                result.update(status="exact", infinite=False, lower_distance=size - 1,
                              upper_distance=size - 1, bond=bond, seconds=round(perf_counter() - begun, 6))
                return result
            if not entry["exhaustive_negative"]:
                break
            lower = size
        upper = None
        bond = None
        if self.n >= 6:
            bond, checks = self.six_place_upper(pair)
            result["six_place_positive_probe"] = {"structural_projections": checks, "exhaustive": False}
            if bond is not None:
                upper = 5
        status = "no_bond_at_tested_sizes"
        if upper is not None:
            status = "exact" if upper == lower else "bounded"
        result.update(status=status, lower_distance=lower, upper_distance=upper,
                      infinite=lower == self.n, bond=bond, seconds=round(perf_counter() - begun, 6))
        return result


def all_four(rows):
    if all(r["lower_distance"] == r["upper_distance"] == 4 for r in rows):
        return "yes"
    for row in rows:
        lo, hi = row["lower_distance"], row["upper_distance"]
        if row["infinite"] or (lo is not None and lo > 4) or (hi is not None and hi < 4):
            return "no"
    return "unresolved"


def small_truth_table_distance(knots, u, v):
    """Complete comparison for the small calibrations, without SAT or the model scanner."""
    n = max(max(t) for t in knots) + 1
    states = [s for s in range(1 << n)
              if all(len({(s >> x) & 1 for x in t}) > 1 for t in knots)]
    extras = [i for i in range(n) if i not in (u, v)]
    for size in range(2, n + 1):
        for other in combinations(extras, size - 2):
            names = sorted((u, v, *other))
            words = {"".join(str((s >> x) & 1) for x in names) for s in states}
            if prior.is_bond(words, size):
                return {"distance": size - 1, "complete_states": len(states), "support": names}
    return {"distance": None, "complete_states": len(states), "support": None}


def case_record(selection, quintet_cap=None):
    started = perf_counter()
    if "pre_use_stage" in selection:
        prefix = selection["pre_use_stage"]
        if prefix != selection["base"] + selection["births"][:selection["use"] - 1]:
            raise ValueError("sealed pre-use stage differs from the archived history prefix")
    else:
        prefix = selection["prefix"]
    stage = Stage(prefix)
    try:
        holder = selection["holder"]
        lower_knots = selection["indispensable_starting_knots"]
        if not lower_knots:
            raise ValueError("the preselected binding must have at least one indispensable starting knot")
        ids = [k["index"] for k in lower_knots]
        if len(ids) != len(set(ids)):
            raise ValueError("repeated indispensable starting-knot index")
        for law in lower_knots:
            if tuple(sorted(law["members"])) != stage.raw_knots[law["index"]]:
                raise ValueError("source lower-law index does not identify the reported triple")
        members = sorted({m for law in lower_knots for m in law["members"]})
        pairs = {m: stage.measure(holder, m, quintet_cap) for m in members}
        classifications = [{**law, "all_three_exactly_four": all_four([pairs[m] for m in law["members"]])}
                           for law in lower_knots]
        return {"case": selection["case"], "prefix_sha256": prior.digest(prior.compact(stage.raw_knots)),
                "prefix_knots": len(stage.knots), "holder": holder, "raw_names_in_state_bit_order": stage.names,
                "pairs": list(pairs.values()), "starting_knots": classifications,
                "summary": {"distinct_holder_member_pairs": len(pairs), "incidences": 3 * len(lower_knots),
                            "exact_distances": sum(r["status"] == "exact" for r in pairs.values()),
                            "starting_knots": dict(Counter(k["all_three_exactly_four"] for k in classifications))},
                "proof": {"extra_constrained_subsets": [
                    {"support": stage.raw_support(k), "missing_word": w} for k, w in sorted(stage.new_blockers.items())],
                    "full_state_hex": [hex(s) for s in stage.reader.states], "sat_queries": stage.reader.sat_queries},
                "quintet_cap_per_pair": quintet_cap, "seconds": round(perf_counter() - started, 6)}
    finally:
        stage.reader.close()


def calibration():
    chain = [(0, 1, 2), (2, 3, 4), (4, 5, 6)]
    stage = Stage(chain)
    try:
        five = stage.measure(0, 6)
        smaller = stage.measure(0, 4)
        assert (five["lower_distance"], five["upper_distance"]) == (4, 4)
        assert (smaller["lower_distance"], smaller["upper_distance"]) == (3, 3)
        assert five["bond"]["support"] == [0, 1, 3, 5, 6]
        assert len(five["bond"]["allowed_words_to_state_index"]) == 30
        chain_states = [hex(s) for s in stage.reader.states]
    finally:
        stage.reader.close()
    longer = [*chain, (6, 7, 8)]
    stage = Stage(longer)
    try:
        bigger = stage.measure(0, 8)
        assert (bigger["lower_distance"], bigger["upper_distance"]) == (5, 5)
        assert len(bigger["bond"]["allowed_words_to_state_index"]) == 62
        truncated = stage.measure(0, 8, quintet_cap=0)
        assert (truncated["lower_distance"], truncated["upper_distance"]) == (4, 5)
        longer_states = [hex(s) for s in stage.reader.states]
    finally:
        stage.reader.close()
    extra = (0, 3, 5)
    stage = Stage([*chain, extra])
    try:
        scope = (0, 1, 3, 5, 6)
        allowed = stage.reader.words(scope)
        rejected = {"knots": [*chain, extra], "scope": scope, "allowed": sorted(allowed),
                    "erasure_sizes": prior.erased_sizes(allowed, len(scope)),
                    "canonical": prior.canonical_check(allowed, len(scope))}
        assert 0 < len(allowed) < 32 and not rejected["canonical"]["is_knot"]
    finally:
        stage.reader.close()
    parts = [(0, 1, 2), (3, 4, 5)]
    stage = Stage(parts)
    try:
        separate = stage.measure(0, 5)
        assert separate["infinite"]
    finally:
        stage.reader.close()

    brute = {"distance_four": small_truth_table_distance(chain, 0, 6),
             "smaller_pair": small_truth_table_distance(chain, 0, 4),
             "larger_minimum": small_truth_table_distance(longer, 0, 8),
             "disconnected": small_truth_table_distance(parts, 0, 5)}
    assert [row["distance"] for row in brute.values()] == [4, 3, 5, None]
    rec = json.loads(PRIOR_DATA.read_bytes())
    prior_cases = []
    for case in rec["cases"]:
        history = json.loads((ROOT / case["history_file"]).read_bytes())
        lower_knots = [{"index": k["index"], "members": k["members"]} for k in case["lower_knots"]]
        selection = {"case": case["case"], "holder": case["holder"],
                     "prefix": history["base"] + history["births"][:case["using_birth"] - 1],
                     "indispensable_starting_knots": lower_knots}
        current = case_record(selection)
        expected = {r["member"]: r["lower_distance"] for r in case["pairs"]}
        assert all(r["lower_distance"] == r["upper_distance"] == expected[r["member"]] for r in current["pairs"])
        assert current["prefix_sha256"] == case["prefix_sha256"]
        prior_cases.append({"case": case["case"], "prefix_sha256": current["prefix_sha256"],
                            "pairs_and_exact_distances": expected, "seconds": current["seconds"]})
    return {"exhaustive_truth_table_controls": brute,
            "five_place_chain": {"knots": chain, "distance_four": five, "smaller_pair": smaller,
                                 "full_state_hex": chain_states}, "screened_constraint": rejected,
            "larger_minimum": {"knots": longer, "distance_five": bigger, "without_quintet_scan": truncated,
                                "full_state_hex": longer_states},
            "disconnected_product": {"knots": parts, "pair": separate}, "previous_primary_cases": prior_cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    cal = modes.add_parser("calibrate")
    cal.add_argument("--output", type=Path, default=OUTPUT / "calibration.json")
    run = modes.add_parser("measure")
    run.add_argument("--input", required=True, type=Path)
    run.add_argument("--expected-sha256", help="check against the separately sealed selection before measurement")
    run.add_argument("--output", type=Path, default=OUTPUT / "selected.json")
    run.add_argument("--max-quintets-per-pair", type=int, help="explicit ceiling; unfinished searches keep bounds")
    args = parser.parse_args()
    if args.mode == "calibrate":
        value = calibration()
    else:
        if args.max_quintets_per_pair is not None and args.max_quintets_per_pair < 0:
            parser.error("quintet ceiling must be nonnegative")
        raw = args.input.read_bytes()
        if args.expected_sha256 is not None and prior.digest(raw) != args.expected_sha256:
            parser.error("selection file differs from the supplied sealed digest")
        value = case_record(json.loads(raw), args.max_quintets_per_pair)
        value["selection_sha256"] = prior.digest(raw)
    write_json(args.output, value)
    print(json.dumps(value.get("summary", {"calibration": "passed"}), sort_keys=True))


if __name__ == "__main__":
    main()

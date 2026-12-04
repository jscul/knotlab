"""Independently replay the three intrinsic-spacing measurements from raw laws."""

from hashlib import sha256
from itertools import combinations, count, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = (
    Path("artifacts/REUSE-GROWN-20261203-001")
    / "REUSE-GROWN-20261203-001-E001_free_births"
)
OUTPUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
# Reading inputs come from the two original matched panels and h1227_ascending.
CASES = {
    "grown228": ("witness_grown.json", 228, 37, (4, 8, 13, 14, 16), (3, 10, 22, 31, 32)),
    "plain86": ("witness_plain.json", 86, 27, (1, 15, 16, 17, 23, 24), (14, 17)),
    "plain268": ("witness_alternate_weight.json", 268, 33, (8, 10, 15, 18, 21, 23, 24, 26), (16,)),
}
SUPPLEMENTAL_KNOTS = {"grown228": (29,), "plain86": ()}
WORDS = tuple("".join(bits) for bits in product("01", repeat=3))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def json_digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def law_clauses(knots, offset=0):
    for knot in knots:
        literals = tuple(x + offset + 1 for x in knot)
        yield literals
        yield tuple(-literal for literal in literals)


def assignment(solver):
    return sum(1 << (literal - 1) for literal in solver.get_model() if literal > 0)


def word_of(state, names):
    return "".join("1" if state & (1 << x) else "0" for x in names)


def valid_state(state, knots):
    for knot in knots:
        mask = sum(1 << name for name in knot)
        if (state & mask) in (0, mask):
            return False
    return True


def load_case(claim):
    tag = claim["case"]
    filename, use, holder, inputs, indices = CASES[tag]
    path = ARCHIVE / filename
    require(claim["history_file"] == str(path), (tag, "unexpected archived history"))
    require((claim["using_birth"], claim["holder"], tuple(claim["reading_inputs"]),
             tuple(claim["indispensable_indices"])) == (use, holder, inputs, indices),
            (tag, "unexpected use or selected reading"))
    raw = (ROOT / path).read_bytes()
    require(sha256(raw).hexdigest() == claim["history_sha256"], (tag, "wrong source hash"))
    history = json.loads(raw)
    require(use in history["using_births_one_based"], (tag, "wrong use birth"))
    require(json_digest(history["births"]) == history["births_sha256"], (tag, "wrong birth roster hash"))

    start = tuple(tuple(sorted(knot)) for knot in history["base"])
    prefix_births = tuple(tuple(sorted(knot)) for knot in history["births"][:use - 1])
    join = tuple(sorted(history["births"][use - 1]))
    knots = start + prefix_births
    require(json_digest(knots) == claim["prefix_sha256"], (tag, "wrong pre-use prefix hash"))
    require(all(len(knot) == 3 and len(set(knot)) == 3 and min(knot) >= 0
                for knot in (*knots, join)), (tag, "misformed knot"))
    require(len({*knots, join}) == len(knots) + 1, (tag, "nonrepeat history required"))
    require(holder in join and any(holder in knot for knot in prefix_births), (tag, "invalid holder"))
    require(set(inputs) <= {x for knot in start for x in knot} and holder not in inputs,
            (tag, "reading inputs must be original distinctions"))
    return start, prefix_births, join


def reading_audit(start, prefix_births, join, holder, inputs):
    before = start + prefix_births
    width = 1 + max(x for knot in (*before, join) for x in knot)
    reference = list(law_clauses(before, offset=width))
    for name in inputs:
        current, intact = name + 1, width + name + 1
        reference.extend(((-current, intact), (current, -intact)))
    intact_holder = holder + 1 + width
    current_ports = tuple(intact_holder if x == holder else x + 1 for x in join)

    def projection(solver):
        return [word for word in WORDS if solver.solve(assumptions=[
            port if value == "1" else -port for port, value in zip(current_ports, word)
        ])]

    with Glucose3(bootstrap_with=reference + list(law_clauses(before))) as solver:
        require(not solver.solve(assumptions=[holder + 1, -intact_holder]),
                "opposite holders are possible on the same intact reading inputs")
        before_words = projection(solver)
        for clause in law_clauses((join,)):
            solver.add_clause(clause)
        after_words = projection(solver)
    require(before_words == list(WORDS) and after_words == list(WORDS[1:-1]),
            ("reading binding", before_words, after_words))

    witnesses = []
    other = tuple(x for x in join if x != holder)
    for deleted, law in enumerate(start):
        remaining = start[:deleted] + start[deleted + 1:] + prefix_births + (join,)
        with Glucose3(bootstrap_with=reference + list(law_clauses(remaining))) as solver:
            if not solver.solve(assumptions=[-port for port in current_ports]):
                continue
            state = assignment(solver)
        current, intact = state & ((1 << width) - 1), state >> width
        require(valid_state(current, remaining) and not valid_state(current, (law,)),
                (deleted, "current deletion witness"))
        require(valid_state(intact, before) and word_of(current, inputs) == word_of(intact, inputs),
                (deleted, "intact reference witness"))
        require((word_of(current, other), word_of(intact, (holder,)),
                 word_of(current, (holder,))) == ("00", "0", "1"), (deleted, "released word"))
        witnesses.append({"index": deleted, "law": law, "reading_word": word_of(current, inputs),
                          "current_hex": hex(current), "intact_hex": hex(intact)})
    return {"before": before_words, "after": after_words, "deletions_checked": len(start),
            "witnesses": witnesses}


class Projections:
    """Independent signed SAT queries backed by checked full assignments."""

    def __init__(self, knots):
        self.knots = knots
        self.roster = set(knots)
        self.names = sorted({name for knot in knots for name in knot})
        self.solver = Glucose3(bootstrap_with=list(law_clauses(knots)))
        self.models = []
        self.columns = {name: 0 for name in self.names}
        self.lanes = 0
        self.sat_calls = 0
        self.nonfree = {}

    def __enter__(self):
        require(self.model((), ()) is not None, "the intact pre-use stage has no allowed state")
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def model(self, scope, bits):
        covered = self.lanes
        for name, bit in zip(scope, bits):
            same = self.columns[name] if bit else ~self.columns[name]
            covered &= same
            if not covered:
                break
        if covered:
            return (covered & -covered).bit_length() - 1

        self.sat_calls += 1
        pins = [name + 1 if bit else -(name + 1) for name, bit in zip(scope, bits)]
        if not self.solver.solve(assumptions=pins):
            return None
        state = assignment(self.solver)
        require(valid_state(state, self.knots)
                and all(bool(state & (1 << x)) == bool(bit) for x, bit in zip(scope, bits)),
                ("bad full-state witness", scope, bits))
        index = len(self.models)
        lane = 1 << index
        self.models.append(state)
        self.lanes |= lane
        for name in self.names:
            if state & (1 << name):
                self.columns[name] |= lane
        return index

    def missing(self, scope):
        if scope in self.nonfree:
            return self.nonfree[scope]
        # In unsigned NAE, complementing a state complements every projection.
        for tail in product((0, 1), repeat=len(scope) - 1):
            bits = (0, *tail)
            if self.model(scope, bits) is None:
                self.nonfree[scope] = "".join(map(str, bits))
                return self.nonfree[scope]
        return None

    def nonfree_erasure(self, scope):
        for reduced in combinations(scope, len(scope) - 1):
            if self.missing(reduced) is not None:
                return reduced
        return None

    def exclude_size(self, endpoints, size):
        other = [name for name in self.names if name not in endpoints]
        full = nonminimal = 0
        for extra in combinations(other, size - 2):
            scope = tuple(sorted((*endpoints, *extra)))
            # A written triple is an exact, directly checkable nonfree subset.
            if size > 3 and any(triple in self.roster for triple in combinations(scope, 3)):
                nonminimal += 1
            elif self.missing(scope) is None:
                full += 1
            else:
                require(self.nonfree_erasure(scope) is not None,
                        ("lower bound misses an eligible bond", endpoints, scope))
                nonminimal += 1
        return {"size": size, "examined": full + nonminimal, "full": full,
                "nonminimal": nonminimal}

    def bond(self, scope):
        require(self.missing(scope) is not None, ("purported bond is free", scope))
        erasures = []
        for reduced in combinations(scope, len(scope) - 1):
            extensions = []
            for tail in product((0, 1), repeat=len(reduced) - 1):
                bits = (0, *tail)
                index = self.model(reduced, bits)
                require(index is not None, ("purported bond has a constrained erasure", scope, reduced, bits))
                extensions.append(index)
            erasures.append({"erased": next(x for x in scope if x not in reduced),
                             "extensions_in_binary_order": extensions})
        return {"support": scope, "missing_word": self.nonfree[scope], "erasures": erasures}


def pair_audit(query, holder, pair):
    member, lower, upper = pair["member"], pair["lower_distance"], pair["upper_distance"]
    endpoints = (holder, member)
    require(type(lower) is int and 2 <= lower <= len(query.names), ("bad lower bound", pair))
    require(upper is None or (type(upper) is int and lower <= upper < len(query.names)),
            ("bad upper bound", pair))
    direct = next((knot for knot in query.knots if set(endpoints) <= set(knot)), None)
    require(type(pair["direct"]) is bool and pair["direct"] == (direct is not None),
            ("wrong immediate-contact flag", pair))

    scans = [query.exclude_size(endpoints, size) for size in range(2, lower + 1)]
    if direct is not None:
        require((lower, upper) == (2, 2), ("a written knot gives distance two", pair))
    elif lower == 2:
        scans.append(query.exclude_size(endpoints, 3))
    bond = None
    if upper is not None:
        scope = tuple(pair["bond"])
        require(tuple(sorted(set(scope))) == scope
                and set(endpoints) <= set(scope) <= set(query.names)
                and len(scope) == upper + 1, ("bad reported bond support", pair))
        bond = query.bond(scope)
    else:
        require(pair["bond"] is None, ("unexpected bond on a lower-only claim", pair))
    if direct is not None:
        require(bond is not None and tuple(bond["support"]) in query.roster,
                ("reported immediate bond is not written", pair))

    return {"member": member, "lower_distance": lower, "upper_distance": upper,
            "direct": direct is not None, "exclusion_scan": scans, "bond": bond}


def control_checks():
    first, second, cross = (0, 1, 2), (2, 3, 4), (0, 1, 3)
    with Projections((first,)) as oracle:
        require(oracle.exclude_size((0, 1), 2)["full"] == 1, "a written knot's pair must be free")
        oracle.bond(first)
    exposed = (0, 1, 3, 4)
    with Projections((first, second)) as oracle:
        require(oracle.exclude_size((0, 4), 3)["full"] == 3, "two knots must leave these triples free")
        require(oracle.bond(exposed)["missing_word"] == "0011", "wrong two-knot projection")
    with Projections((first, second, cross)) as oracle:
        require(oracle.missing(exposed) is not None and oracle.nonfree_erasure(exposed) == cross,
                "a nonfree proper subset must exclude the apparent four-place bond")
    return {"written_knot": True, "four_place_bond": True, "constrained_erasure": True}


def lower_knot(index, law, by_member):
    distances = [by_member[member] for member in law]
    beyond = all(p["lower_distance"] > 2 and p["upper_distance"] is not None for p in distances)
    status = "all_members_beyond" if beyond else "unresolved"
    if any(p["direct"] for p in distances):
        status = "has_immediate_member"
    return {"index": index, "law": law, "status": status}


def archived_reading_necessities(start, births, join, holder, readings):
    """Recheck every archived input choice and deletion with a guarded copy."""
    before = start + births
    width = max(x for knot in (*before, join) for x in knot) + 1
    guards = count(2 * width + 1)
    guard_join = next(guards)
    start_guards = tuple(next(guards) for _ in start)
    input_guards = {x: next(guards) for x in sorted({x for knot in start for x in knot})}
    clauses = [*law_clauses(before, offset=width), *law_clauses(births)]
    clauses.extend((-guard_join, *clause) for clause in law_clauses((join,)))
    for guard, knot in zip(start_guards, start):
        clauses.extend((-guard, *clause) for clause in law_clauses((knot,)))
    for x, guard in input_guards.items():
        current, reference = x + 1, width + x + 1
        clauses.extend(((-guard, -current, reference), (-guard, current, -reference)))
    reference_holder = width + holder + 1
    opposite = (holder + 1, -reference_holder)
    equal = tuple(-reference_holder if x == holder else -(x + 1) for x in join)
    with Glucose3(bootstrap_with=clauses) as solver:
        for support, needed in readings:
            require(support and tuple(sorted(set(support))) == support and set(support) <= input_guards.keys(),
                    ("invalid archived reading support", support))
            selected = tuple(input_guards[x] for x in support)
            intact = (*start_guards, -guard_join)
            require(not solver.solve(assumptions=[*intact, *selected, *opposite]),
                    ("the archived inputs leave the holder undetermined", support))
            for k, guard in enumerate(selected):
                released = (*selected[:k], -guard, *selected[k + 1:])
                require(solver.solve(assumptions=[*intact, *released, *opposite]),
                        ("the archived input choice is not minimal", support, support[k]))
            # Inactive equality guards occur only negatively, so omitting a
            # guard allows the solver to disable that input agreement.
            recomputed = {
                i for i, guard in enumerate(start_guards)
                if solver.solve(assumptions=[*start_guards[:i], -guard, *start_guards[i + 1:],
                                             guard_join, *selected, *equal])
            }
            require(recomputed == needed, ("archived starting-law necessities differ", support, recomputed, needed))


def reading_sensitivity(claim, start, births, join, primary_pairs, primary_knots):
    tag, holder = claim["case"], claim["holder"]
    claimed = claim["post_registered_reading_sensitivity"]
    source = ARCHIVE / "off_catalogue" / f"{tag}_all_minimal.json"
    raw = (ROOT / source).read_bytes()
    require(claimed["source_file"] == str(source) and sha256(raw).hexdigest() == claimed["source_sha256"],
            (tag, "wrong reading-sensitivity archive"))
    archive = json.loads(raw)
    require(archive["exhaustive"] is True and (archive["birth"], archive["output"]) == (claim["using_birth"], holder),
            (tag, "wrong archived reading roster"))
    readings = [(tuple(row["support"]), set(row["needed_start"])) for row in archive["deletions"]]
    require(len(readings) == claimed["all_inclusion_minimal_readings"]
            and sorted(support for support, _ in readings) == sorted(map(tuple, archive["minimal_supports"]))
            and len(set(support for support, _ in readings)) == len(readings),
            (tag, "incomplete, duplicate or different input choices"))
    archived_reading_necessities(start, births, join, holder, readings)

    indices = SUPPLEMENTAL_KNOTS[tag]
    by_member = {pair["member"]: pair for pair in primary_pairs}
    missing_members = {x for i in indices for x in start[i]} - by_member.keys()
    extra_claims = claimed["additional_pairs"]
    require(sorted(pair["member"] for pair in extra_claims) == sorted(missing_members),
            (tag, "wrong supplemental pair roster"))
    extra_pairs, extra_models = [], []
    if extra_claims:
        with Projections(start + births) as query:
            extra_pairs = [pair_audit(query, holder, pair) for pair in extra_claims]
            extra_models = [hex(state) for state in query.models]
        by_member.update((pair["member"], pair) for pair in extra_pairs)
    extra_knots = [lower_knot(i, start[i], by_member) for i in indices]
    require(len(extra_knots) == len(claimed["additional_lower_knots"]), (tag, "wrong supplemental lower knots"))
    for lower, supplied in zip(extra_knots, claimed["additional_lower_knots"]):
        members = lower["law"]
        require((lower["index"], members, lower["status"] == "all_members_beyond",
                 [by_member[x]["lower_distance"] for x in members],
                 [by_member[x]["upper_distance"] for x in members])
                == (supplied["index"], tuple(supplied["members"]), supplied["all_three_finite_beyond_immediate"],
                    supplied["lower_distances"], supplied["upper_distances"]),
                (tag, "wrong supplemental lower-knot classification"))

    measured = {row["index"] for row in primary_knots}
    distant = {row["index"] for row in primary_knots if row["status"] == "all_members_beyond"}
    initially_unresolved = [(support, needed) for support, needed in readings
                            if not needed & distant and needed - measured]
    initial = sum(bool(needed & distant) for _, needed in readings)
    without_necessity = sum(not needed for _, needed in readings)
    require([initial, initial + len(initially_unresolved)] == claimed["possible_count_using_only_primary_distances"]
            and without_necessity == claimed["readings_needing_no_starting_knot"],
            (tag, "wrong primary sensitivity interval"))

    measured.update(indices)
    distant.update(row["index"] for row in extra_knots if row["status"] == "all_members_beyond")
    qualifies = sum(bool(needed & distant) for _, needed in readings)
    unresolved = sum(not needed & distant and bool(needed - measured) for _, needed in readings)
    final = [qualifies, qualifies + unresolved]
    require(final == claimed["final_possible_count"], (tag, "wrong final reading sensitivity", final))
    reclassified = [{"support": list(support), "needed_start": sorted(needed),
                     "confirmed_distant_ids": sorted(needed & distant)}
                    for support, needed in initially_unresolved]
    require(reclassified == claimed["readings_initially_unresolved"],
            (tag, "wrong cases reclassified by the additional check"))
    return {"source_file": str(source), "source_sha256": claimed["source_sha256"],
            "archived_readings_checked": len(readings), "starting_law_deletions_checked": len(readings) * len(start),
            "readings_needing_no_starting_knot": without_necessity, "final_possible_count": final,
            "readings_needing_each_distant_id": {i: sum(i in needed for _, needed in readings)
                                               for i in sorted(distant)},
            "readings_initially_unresolved": reclassified, "additional_pairs": extra_pairs,
            "additional_lower_knots": extra_knots, "additional_full_state_hex": extra_models}


def verify_case(claim):
    started = perf_counter()
    start, births, join = load_case(claim)
    inputs = tuple(claim["reading_inputs"])
    holder = claim["holder"]
    necessity = reading_audit(start, births, join, holder, inputs)
    indices = tuple(witness["index"] for witness in necessity["witnesses"])
    require(indices == tuple(claim["indispensable_indices"]), (claim["case"], "deletion indices", indices))
    members = {x for i in indices for x in start[i]}
    require(sorted(pair["member"] for pair in claim["pairs"]) == sorted(members),
            (claim["case"], "missing or duplicate target members"))

    with Projections(start + births) as query:
        results = [pair_audit(query, holder, pair) for pair in claim["pairs"]]
        models = [hex(state) for state in query.models]
        sat_calls = query.sat_calls
    by_member = {pair["member"]: pair for pair in results}
    lower_knots = [lower_knot(i, start[i], by_member) for i in indices]
    report = {"case": claim["case"], "history_file": claim["history_file"],
              "history_sha256": claim["history_sha256"], "prefix_sha256": claim["prefix_sha256"],
              "using_birth": claim["using_birth"], "join": join, "holder": holder,
              "reading_inputs": inputs, "necessity": necessity, "pairs": results, "lower_knots": lower_knots,
              "pre_use_sat_calls": sat_calls, "pre_use_models_hex": models,
              "seconds": round(perf_counter() - started, 6)}
    if claim["case"] in SUPPLEMENTAL_KNOTS:
        report["post_registered_reading_sensitivity"] = reading_sensitivity(
            claim, start, births, join, results, lower_knots
        )
    return report


def main():
    source = (OUTPUT / "measurements.json").read_bytes()
    measurements = json.loads(source)
    require(measurements["schema_version"] == 1, "unsupported measurements schema")
    require(sorted(claim["case"] for claim in measurements["cases"]) == sorted(CASES),
            "expected exactly the three archived readings")
    controls = control_checks()
    cases = [verify_case(claim) for claim in measurements["cases"]]
    occurrence_count = sum(3 * len(case["lower_knots"]) for case in cases)
    pair_count = sum(len(case["pairs"]) for case in cases)
    require((occurrence_count, pair_count) == (24, 18), ("wrong target roster", occurrence_count, pair_count))
    result = {
        "schema_version": 1,
        "measurements_sha256": sha256(source).hexdigest(),
        "solver": "Glucose3",
        "controls": controls,
        "pair_count": pair_count,
        "member_occurrence_count": occurrence_count,
        "cases": cases,
    }
    (OUTPUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"Verified {pair_count} holder-member pairs and {occurrence_count} member occurrences.")


if __name__ == "__main__":
    main()

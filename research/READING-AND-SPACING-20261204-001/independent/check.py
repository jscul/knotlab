"""Independently read the saved offer menu and projected bond evidence."""

import argparse
from base64 import b64decode
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import random
from time import perf_counter
from zlib import decompress

from pysat.solvers import MinisatGH


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REUSE = Path("REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births")
CONTINUATION = Path("SECOND-BINDING-20261203-001/SECOND-BINDING-20261203-001-E001_free_continuations")
ARCHIVE = ROOT / "artifacts" / REUSE
EPIC = "READING-AND-SPACING-20261204-001"
ARTIFACTS_A = ROOT / "artifacts" / f"{EPIC}A" / f"{EPIC}A-E001_next_offer"
ARTIFACTS_B = ROOT / "artifacts" / f"{EPIC}B" / f"{EPIC}B-E001_intrinsic_spacing"
ARCHIVE_LABELS = {
    "grown228": ("h0078", "witness_grown.json", 228, 37),
    "plain86": ("h0029", "witness_plain.json", 86, 27),
    "plain268": ("h1227", "witness_alternate_weight.json", 268, 33),
}
FIXED = tuple(range(92))
OUTPUT = 92


def fingerprint(data):
    return sha256(json.dumps(data, separators=(",", ":")).encode("ascii")).hexdigest()


def file_sha256(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def normalized(rows):
    laws = tuple(tuple(t) for t in rows)
    for knot in laws:
        if (len(knot) != 3 or any(type(x) is not int or x < 0 for x in knot)
                or tuple(sorted(set(knot))) != knot):
            raise ValueError(f"Invalid archived knot: {knot}")
    return laws


def names(laws):
    return {x for knot in laws for x in knot}


@cache
def load_witness(label):
    case_id, filename, birth, holder = ARCHIVE_LABELS[label]
    raw = json.loads((ARCHIVE / filename).read_text())
    case = json.loads((ARCHIVE / "candidates" / f"{case_id}.json").read_text())
    compressed = decompress(b64decode(case["births_zlib"], validate=True))
    births = normalized(raw["births"])
    lower = normalized(raw["base"])
    certificate = json.loads((ROOT / "experiments" / REUSE / "starts_check.json").read_text())["starts"][raw["start"]]
    source = (ROOT / certificate["source"]).read_bytes()
    archived_origin = json.loads(source)["rows"][certificate["source_row_index"]]
    digest = sha256(compressed).hexdigest()
    if (sha256(source).hexdigest() != certificate["source_sha256"] or lower != normalized(archived_origin["thinned list"])
            or fingerprint(sorted(lower)) != certificate["knots_sha256"] or raw["start"] != case["start"]
            or case["case"] != case_id or digest != raw["births_sha256"] or digest != case["births_sha256"]
            or births != normalized(json.loads(compressed)) or len(births) != 600):
        raise ValueError(f"Archived {label} does not match its source and digest")
    if holder not in names(births[:birth - 1]) or holder not in births[birth - 1]:
        raise ValueError(f"Archived {label} does not contain the recorded prior holder and join")
    return {"case": case_id, "source_file": filename, "birth": birth, "holder": holder,
            "lower": lower, "births": births, "before": lower + births[:birth - 1],
            "join": births[birth - 1], "births_sha256": digest}


def load_exceptional_stage():
    witness = load_witness("grown228")
    parent = witness["lower"] + witness["births"][:200]
    data = ROOT / "artifacts" / CONTINUATION
    raw = (data / "continuations/case-007.json").read_bytes()
    row = json.loads(raw)
    prior_audit = json.loads((data / "independent/case-007.json").read_text())
    suffix = normalized(row["suffix"])
    stage = parent + suffix
    if (row["case"] != "case-007" or fingerprint(parent) != row["parent_sha256"]
            or fingerprint(suffix) != row["suffix_sha256"] or prior_audit["source_sha256"] != sha256(raw).hexdigest()
            or prior_audit["parent_sha256"] != row["parent_sha256"]
            or prior_audit["suffix_sha256"] != row["suffix_sha256"]
            or not prior_audit["endpoint"]["passes"] or prior_audit["prefixes"]["failures"]
            or len(suffix) != 400 or len(set(stage)) != 633 or parent[-1] != (37, 53, OUTPUT)
            or names(parent[:-1]) != set(FIXED) or names(stage) != set(range(251))):
        raise ValueError("Case 007 and the archived 200-birth parent disagree")
    verify_disagreement(stage, FIXED, OUTPUT, row["determination"]["certificate"]["states_hex"])
    return stage, row, sha256(raw).hexdigest()


def nae(knots):
    for knot in knots:
        yield tuple(x + 1 for x in knot)
        yield tuple(-x - 1 for x in knot)


def bit(state, x):
    return (state >> x) & 1


def holds(state, knot):
    a, b, c = knot
    return bit(state, a) != bit(state, b) or bit(state, a) != bit(state, c)


def verify_disagreement(stage, fixed, output, certificate):
    a, b = (int(x, 16) if isinstance(x, str) else x for x in certificate)
    width = max(names(stage)) + 1
    if (min(a, b) < 0 or max(a, b).bit_length() > width or bit(a, output) == bit(b, output)
            or any(bit(a, x) != bit(b, x) for x in fixed)
            or any(not holds(s, knot) for s in (a, b) for knot in stage)):
        raise ValueError("Invalid raw disagreement certificate")
    return a, b


def offers(stage):
    """Enumerate distinct triples independently of any growth sampler."""
    occupied = sorted(names(stage))
    placed = set(stage)
    held = {pair for knot in stage for pair in combinations(knot, 2)}
    old = []
    for a, b, c in combinations(occupied, 3):
        if ((a, b) in held or (a, c) in held or (b, c) in held) and (a, b, c) not in placed:
            old.append((a, b, c))
    fresh = [(*pair, occupied[-1] + 1) for pair in sorted(held)]
    return old, fresh


class Disagreements:
    """Two copies joined only on the pre-200 names, with explicit witnesses."""

    def __init__(self, stage, fixed, output):
        self.stage = stage
        self.fixed = fixed
        self.output = output
        self.width = max(names(stage)) + 1
        shared = set(fixed)
        self.copy = tuple(x if x in shared else self.width + x for x in range(self.width))
        other = tuple(tuple(self.copy[x] for x in knot) for knot in stage)
        self.solver = MinisatGH(bootstrap_with=list(nae(stage + other)) + [(-output - 1,), (self.copy[output] + 1,)])
        self.first = [0] * self.width
        self.second = [0] * self.width
        self.count = 0
        self.guard = 2 * self.width + 1

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def remember(self, certificate):
        a, b = verify_disagreement(self.stage, self.fixed, self.output, certificate)
        lane = 1 << self.count
        for x in range(self.width):
            if bit(a, x):
                self.first[x] |= lane
            if bit(b, x):
                self.second[x] |= lane
        self.count += 1
        return a, b

    def current_model(self):
        yes = {lit - 1 for lit in self.solver.get_model() if lit > 0}
        return (sum(1 << x for x in range(self.width) if x in yes),
                sum(1 << x for x in range(self.width) if self.copy[x] in yes))

    def try_offer(self, knot):
        a, b, c = knot
        there = ((self.first[a] ^ self.first[b]) | (self.first[a] ^ self.first[c]))
        there &= ((self.second[a] ^ self.second[b]) | (self.second[a] ^ self.second[c]))
        if there:
            return True, False
        alternate = tuple(self.copy[x] for x in knot)
        guard = self.guard
        self.guard += 1
        for clause in nae((knot, alternate)):
            self.solver.add_clause((-guard, *clause))
        if not self.solver.solve(assumptions=(guard,)):
            self.solver.add_clause((-guard,))
            return False, True
        model = self.remember(self.current_model())
        self.solver.add_clause((-guard,))
        if not all(holds(s, knot) for s in model):
            raise ValueError("Independent SAT witness violates the offer")
        return True, True


@cache
def previous_gate():
    path = ROOT / "experiments" / CONTINUATION / "referee.py"
    spec = spec_from_file_location("reading_spacing_previous_independent_gate", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.endpoint_gate


def exhaustive_menu():
    started = perf_counter()
    stage, row, source_sha = load_exceptional_stage()
    old, fresh = offers(stage)
    reference = row["determination"]["certificate"]["states_hex"]
    exact_sat_calls = 0
    fixed_offers = []
    with Disagreements(stage, FIXED, OUTPUT) as query:
        a, b = query.remember(reference)
        # Phases only supply concrete certificates. An uncovered offered law
        # is always decided by the exact two-copy SAT check.
        rng = random.Random(91410)
        for _ in range(64):
            phase = [v if rng.getrandbits(1) else -v for v in range(1, 2 * query.width + 1)]
            query.solver.set_phases(phase)
            if not query.solver.solve():
                raise ValueError("Phase choice changed the terminal disagreement verdict")
            query.remember(query.current_model())
        for knot in old:
            variable, used_sat = query.try_offer(knot)
            exact_sat_calls += used_sat
            if not variable:
                fixed_offers.append({"offer": knot, "registered_gate": previous_gate()(stage + (knot,))})
        bank_size = query.count

    # An offered fresh third can be assigned separately in each completion.
    # The fresh name cannot change any of the 92 preserved assignments.
    for x, y, third in fresh:
        extensions = [s | ((1 - bit(s, x)) << third) for s in (a, b)]
        if not all(holds(s, (x, y, third)) for s in extensions):
            raise ValueError("Fresh-third extension failed")
    reported = read(ARTIFACTS_A / "census.json")
    held = {knot[:2] for knot in fresh}
    multiplicities = Counter(sum(pair in held for pair in combinations(knot, 2)) for knot in old)
    kept_old_mass = Fraction(sum(n * ways for ways, n in multiplicities.items()), len(held) * len(names(stage)))
    masses = {w: str(1 - Fraction(w) + Fraction(w) * kept_old_mass) for w in ("0.6", "0.9")}
    actual_fixed = [k["offer"] for k in fixed_offers]
    catalogue = reported["catalogue"]
    expected = (fingerprint(reported["stage"]) == fingerprint(stage) == reported["stage_sha256"]
                and catalogue["old"] == {"count": len(old), "sha256": fingerprint(old)}
                and catalogue["fresh"] == {"count": len(fresh), "sha256": fingerprint(fresh)}
                and catalogue["old_offer_counts_by_number_of_held_pairs"] == {str(k): v for k, v in multiplicities.items()}
                and catalogue["nonrepeat_support_mass_per_raw_draw"] == masses
                and actual_fixed == [tuple(k["offer"]) for k in reported["determinations"]]
                and len(old) - len(actual_fixed) == reported["certified_ambiguous_old_offers"]
                and len(fresh) == reported["certified_ambiguous_fresh_offers"]
                and not any(k["registered_gate"]["passes"] for k in fixed_offers)
                and reported["joint_winners"] == [])
    if not expected:
        raise ValueError("The independent menu differs from the reported census")
    pending = old
    recorded_coverages = []
    for certificate in reported["witness_pairs"]:
        left, right = verify_disagreement(stage, FIXED, OUTPUT, certificate)
        surviving = [k for k in pending if not (holds(left, k) and holds(right, k))]
        recorded_coverages.append(len(pending) - len(surviving))
        pending = surviving
    if recorded_coverages != reported["newly_covered_old_offers_per_pair"] or pending != actual_fixed:
        raise ValueError("The reported disagreement bank does not leave exactly the determining offers")
    return {"source_sha256": source_sha, "parent_sha256": row["parent_sha256"],
            "suffix_sha256": row["suffix_sha256"], "stage_knots": len(stage),
            "stage_names": len(names(stage)), "fixed_prior_names": len(FIXED),
            "old_offers": len(old), "fresh_offers": len(fresh), "all_unique_offers": len(old) + len(fresh),
            "old_offers_preserving_disagreement": len(old) - len(fixed_offers),
            "fresh_offers_preserving_disagreement": len(fresh),
            "old_menu_sha256": fingerprint(old), "fresh_menu_sha256": fingerprint(fresh),
            "raw_nonrepeat_masses": masses,
            "reported_witness_pairs_checked": len(recorded_coverages),
            "fixed_offers": fixed_offers, "witnesses_in_independent_bank": bank_size,
            "uncovered_old_offers_decided_by_exact_sat": exact_sat_calls,
            "seconds": round(perf_counter() - started, 6)}


class Projection:
    def __init__(self, stage, extra_clauses=()):
        self.scope = sorted(names(stage))
        self.solver = MinisatGH(bootstrap_with=list(nae(stage)) + list(extra_clauses))
        self.complement = not extra_clauses
        self.cache = {}
        if not self.solver.solve():
            raise ValueError("The whole stage must allow a state")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def words(self, exposed):
        exposed = tuple(exposed)
        if exposed not in self.cache:
            result = []
            first = "0" if self.complement else "01"
            for word in product(first, *["01"] * (len(exposed) - 1)) if exposed else ((),):
                pins = [x + 1 if v == "1" else -x - 1 for x, v in zip(exposed, word)]
                if self.solver.solve(assumptions=pins):
                    result.append("".join(word))
                    if self.complement and word:
                        result.append("".join("1" if x == "0" else "0" for x in word))
            self.cache[exposed] = tuple(sorted(result))
        return self.cache[exposed]

    def bond(self, exposed):
        exposed = tuple(exposed)
        words = self.words(exposed)
        if len(words) == 2 ** len(exposed):
            return {"kind": "free", "words": words}
        for subset in combinations(exposed, len(exposed) - 1):
            smaller = self.words(subset)
            if len(smaller) < 2 ** len(subset):
                return {"kind": "screened", "words": words, "proper_subset": subset,
                        "proper_subset_words": smaller}
        return {"kind": "bond" if len(exposed) >= 3 else "tie", "words": words}

    def through_pair(self, pair, upper_size):
        pair = tuple(sorted(pair))
        pair_words = self.words(pair)
        if len(pair_words) < 4:
            return {"kind": "screened pair", "pair": pair, "pair_words": pair_words, "counts": {}}
        rest = [x for x in self.scope if x not in pair]
        counts = {}
        for size in range(3, upper_size + 1):
            tally = Counter()
            for extra in combinations(rest, size - 2):
                support = tuple(sorted((*pair, *extra)))
                tested = self.bond(support)
                tally[tested["kind"]] += 1
                if tested["kind"] == "bond":
                    return {"kind": "bond", "pair": pair, "bond_distance": size - 1,
                            "witness": support, "words": tested["words"], "smaller_sizes": counts}
            if sum(tally.values()) != comb(len(rest), size - 2):
                raise ValueError("Independent lower-bound census missed a support")
            counts[size] = dict(tally)
        return {"kind": "through bound", "pair": pair, "largest_support_checked": upper_size, "counts": counts}


def pins(support, word):
    return tuple(x + 1 if value == "1" else -x - 1 for x, value in zip(support, word, strict=True))


def projected(state, support):
    return "".join(str(bit(state, x)) for x in support)


def raw_loss(offer, before, claim):
    support = tuple(claim["earlier_ports"])
    after = before + (offer,)
    with Projection(before) as original, Projection(after) as amended:
        prior = original.words(support)
        later = amended.words(support)
        lost = sorted(set(prior) - set(later))
        if (set(prior) != {w for w, s in claim["pre_allowed_states_hex"].items() if s is not None}
                or set(later) != {w for w, s in claim["post_allowed_states_hex"].items() if s is not None}
                or set(lost) != set(claim["lost_patterns_with_an_explicit_92_bit_input_hex"])
                or not lost or any(len(set(word)) != 2 for word in lost) or not set(support) <= set(FIXED)):
            raise ValueError(f"The claimed mixed-word loss differs for {offer}")
    per_input = {}
    with MinisatGH(bootstrap_with=list(nae(before))) as first, MinisatGH(bootstrap_with=list(nae(after))) as last:
        for lost_word in lost:
            input_hex = claim["lost_patterns_with_an_explicit_92_bit_input_hex"][lost_word]
            input_state = int(input_hex, 16)
            if input_state.bit_length() > len(FIXED) or projected(input_state, support) != lost_word:
                raise ValueError("The preserved earlier-input word has the wrong scope or value")
            input_literals = pins(FIXED, projected(input_state, FIXED))
            prior_bits = [v for v in (0, 1) if first.solve(assumptions=(*input_literals, (2 * v - 1) * (OUTPUT + 1)))]
            if (len(prior_bits) != 1 or last.solve(assumptions=input_literals)
                    or prior_bits != [int(v) for v, s in claim["prior_models_at_lost_full_inputs_by_output"][lost_word].items() if s]):
                raise ValueError("The full pre-200 input loss differs from the stored claim")
            per_input[lost_word] = {"prior_only_output": prior_bits[0], "earlier_input_hex": input_hex, "after": "UNSAT"}
    return {"offer": offer, "earlier_ports": support, "pre_words": prior, "post_words": later, "lost_mixed_words": lost,
            "explicit_full_input_losses": per_input,
            "excluded_from_every_later_legal_continuation": True,
            "basis": "With additions only and held identities preserved, any later allowed state restricts to a state satisfying the saved laws plus this offer. The mixed words missing on these older names cannot return, even if their triple is later laid because laid NAE triples also require all six mixed words."}


def verified_arm_partition(stage, fixed, word, output, output_bit, groups):
    """Verify equality within each reported class and separation between representatives."""
    letters = sorted(x for group in groups for x in group)
    if letters != sorted(names(stage)) or any(not group for group in groups):
        raise ValueError("A local signature did not partition the held names")
    units = [(lit,) for lit in pins(fixed, word)]
    units.append((output + 1 if output_bit else -output - 1,))
    representatives = [group[0] + 1 for group in groups]
    checks = 0
    with MinisatGH(bootstrap_with=list(nae(stage)) + units) as arm:
        if not arm.solve():
            raise ValueError("The named output arm was already impossible")
        for group, a in zip(groups, representatives, strict=True):
            for x in group[1:]:
                b = x + 1
                checks += 1
                if arm.solve(assumptions=(a, -b)) or arm.solve(assumptions=(-a, b)):
                    raise ValueError("A claimed equality class admits unequal values")
        for a, b in combinations(representatives, 2):
            checks += 1
            if not arm.solve(assumptions=(a, -b)) and not arm.solve(assumptions=(-a, b)):
                raise ValueError("Two reported equality classes cannot ever differ")
    return {x: i for i, group in enumerate(groups) for x in group}, checks


def local_arms(stage, fixed, word, output, offer):
    arms = {}
    for value in (0, 1):
        extra = tuple((lit,) for lit in pins(fixed + (output,), word + str(value)))
        with Projection(stage, extra) as p:
            words = p.words(offer)
        arms[str(value)] = {"offer_words": words, "survives": any(len(set(w)) == 2 for w in words)}
    return arms


def verifies_candidate(arms):
    return sum(row["survives"] for row in arms.values()) == 1


def verify_predictions():
    path = HERE.parent / "prediction.json"
    prediction = read(path)
    scored, branch, _ = load_exceptional_stage()
    witness = load_witness("grown228")
    calibration = witness["lower"] + witness["births"][:192]
    archive = ROOT / "artifacts" / CONTINUATION / "independent/nearest.json"
    nearest = read(archive)
    if nearest["suffix_sha256"] != branch["suffix_sha256"]:
        raise ValueError("The local signature word came from a different history")
    pair = verify_disagreement(scored, FIXED, OUTPUT, nearest["endpoint_minimum"]["states_hex"])
    closest_word = projected(pair[0], FIXED)
    expected = {"calibration": (calibration, (4, 8, 13, 14, 16), "00111", 37),
                "closest": (scored, FIXED, closest_word, OUTPUT)}
    evidence = {}
    for label, (stage, fixed, word, output) in expected.items():
        claim = prediction[label]
        if (tuple(claim["fixed"]), claim["input_word"], claim["output"]) != (fixed, word, output):
            raise ValueError("A local signature differs from the registered earlier-input word")
        partitions, checks = zip(*(verified_arm_partition(stage, fixed, word, output, value, groups)
                                   for value, groups in enumerate(claim["classes_by_output"])), strict=True)
        old, fresh = offers(stage)
        counts = Counter({"neither": len(fresh), "drop_0_only": 0, "drop_1_only": 0, "both": 0})
        predicted = []
        for a, b, c in old:
            drop0, drop1 = (p[a] == p[b] == p[c] for p in partitions)
            counts[("neither", "drop_0_only", "drop_1_only", "both")[drop0 + 2 * drop1]] += 1
            if drop0 != drop1:
                predicted.append((a, b, c))
        if (counts != claim["all_offers_by_local_effect"] or len(fresh) != claim["fresh_third_offers"]
                or len(predicted) != claim["predicted_completions"] or fingerprint(predicted) != claim["candidate_list_sha256"]):
            raise ValueError("Independent exact arm checks disagree with the predicted menu")
        evidence[label] = {"signature_counts": dict(counts), "predicted": len(predicted),
                           "candidate_list_sha256": fingerprint(predicted), "arm_variable_pair_checks": checks}
        if label == "calibration":
            known_path = ROOT / "artifacts" / CONTINUATION / "birth193/offers.json"
            known = sorted(tuple(r["offer"]) for r in read(known_path)["all_held_pairs"]["legal_determining"])
            real_offer = witness["births"][192]
            if known != list(normalized(claim["known_legal_winners"])):
                raise ValueError("Calibration winners differ from the archival census")
            if real_offer not in known or not set(known) <= set(predicted):
                raise ValueError("The calibration prediction misses a known winner")
            for offer in known:
                with Disagreements(stage + (offer,), fixed, output) as miter:
                    if miter.solver.solve() or not previous_gate()(stage + (offer,))["passes"]:
                        raise ValueError("A claimed archived calibration winner fails independent verification")
            arms = local_arms(stage, fixed, word, output, real_offer)
            complement = local_arms(stage, fixed, "".join(str(1 - int(b)) for b in word), output, real_offer)
            if not verifies_candidate(arms) or not verifies_candidate(complement):
                raise ValueError("The calibration offer failed the local criterion on one of the complementary inputs")
            evidence[label].update(legal_known_winners_checked=len(known), archived_offer=real_offer,
                                   archived_offer_local_arms=arms, complementary_word_arms=complement)
        else:
            details = claim["gate_comparison"]["first_legal_false_positive"]
            offer = tuple(details["offer"])
            arms = local_arms(stage, fixed, word, output, offer)
            other = verify_disagreement(stage + (offer,), fixed, output, details["post_opposite_states_hex"])
            other_word = projected(other[0], fixed)
            if (not verifies_candidate(arms) or other_word != details["other_input_word"] or other_word == word
                    or not previous_gate()(stage + (offer,))["passes"] or offer not in predicted):
                raise ValueError("The representative legal false positive did not reproduce")
            source = read(ARTIFACTS_A / "raw_support.json")
            if source["census_sha256"] != file_sha256(ARTIFACTS_A / "census.json"):
                raise ValueError("The raw-support panels refer to a different offer census")
            raw_details = {tuple(r["offer"]): r for r in source["rows"]}
            actual = [tuple(row["offer"]) for row in read(HERE / "offers.json")["fixed_offers"]]
            if set(actual) != set(normalized(claim["raw_determining_offers_in_signature"])) or set(actual) != set(raw_details):
                raise ValueError("The named determining offers do not match the independently enumerated offers")
            raw_checks = []
            for candidate in actual:
                raw_arms = local_arms(stage, fixed, word, output, candidate)
                if not verifies_candidate(raw_arms) or candidate not in predicted:
                    raise ValueError("A raw determining offer fails the claimed local signature")
                raw_checks.append({"arms": raw_arms, "mixed_word_obstruction": raw_loss(candidate, stage, raw_details[candidate])})
            evidence[label].update(first_legal_false_positive={"offer": offer, "arms": arms, "other_input_word": other_word},
                                   independently_checked_gate_winners_of_local_class=1, raw_determining_checks=raw_checks)
    return {"prediction_sha256": file_sha256(path), "stages": evidence}


def selected_targets(label):
    source = ARCHIVE / "off_catalogue"
    witness = load_witness(label)
    if label in ("grown228", "plain86"):
        comparator = "grown228_paid_pair.json" if label == "grown228" else "plain86_original_pair.json"
        support = json.loads((source / comparator).read_text())["support"]
        original = json.loads((source / "panels.json").read_text())["cases"][witness["case"]]
        stage = next(x for x in original["events"] if x["birth"] == witness["birth"])
        lower_indices = next(x["needed_start"] for x in stage["panels"] if x["support"] == support)
    else:
        source = ARCHIVE / "alternate_weight/summary.json"
        original = json.loads(source.read_text())["cases"][witness["case"]]["by_order"]["ascending"]
        support, lower_indices = original["support"], original["actual_necessary"]
    lower = {i: witness["lower"][i] for i in lower_indices}
    targets = sorted({x for knot in lower.values() for x in knot})
    pairs = [tuple(sorted((witness["holder"], x))) for x in targets]
    return {"support": support, "needed_lower": lower, "pairs": pairs, "incidences": 3 * len(lower_indices)}


def erased_sizes(words, width):
    return [len({w[:i] + w[i + 1:] for w in words}) for i in range(width)]


def verify_bond(reader, pair, claim, stage, stored_states):
    others = [x for x in reader.scope if x not in pair]
    pair_words = reader.words(pair)
    if len(pair_words) != 4 or set(pair_words) != set(claim["two_place_rows"]):
        raise ValueError(f"The measured pair is screened or has an incorrect two-name table: {pair}")
    thirds = []
    written = []
    raw = set(stage)
    for x in others:
        triple = tuple(sorted((*pair, x)))
        mask = sum(1 << int(word, 2) for word in reader.words(triple))
        if mask != (126 if triple in raw else 255):
            raise ValueError(f"The exact ternary table differs from the written status: {triple}")
        if triple in raw:
            written.append(triple)
        thirds.append((x, mask))
    witness = tuple(claim["bond"])
    verdict = reader.bond(witness)
    dist = 2 if written else 3
    if (list(normalized(claim["written_triples"])) != sorted(written) or claim["direct"] != bool(written)
            or claim["third_names_checked"] != len(thirds) or claim["full_triples"] != len(thirds) - len(written)
            or claim["third_name_to_mask_sha256"] != fingerprint(thirds) or not set(pair) <= set(witness)
            or claim["lower_distance"] != dist or claim["upper_distance"] != dist or len(witness) != dist + 1
            or verdict["kind"] != "bond" or set(verdict["words"]) != set(claim["allowed_words_to_full_state_index"])
            or erased_sizes(verdict["words"], len(witness)) != claim["erased_projection_sizes"]):
        raise ValueError(f"The minimum or its claimed witness did not reproduce: {pair}")
    for projection, row in ((pair, claim["two_place_rows"]), (witness, claim["allowed_words_to_full_state_index"])):
        if any(projected(stored_states[i], projection) != word for word, i in row.items()):
            raise ValueError(f"A stored state does not realize the named word: {projection}")
    return {"pair": pair, "distance": dist, "third_names_checked": len(thirds), "written_supports": len(written),
            "minimum_witness": witness, "allowed_words": len(verdict["words"])}


def verify_reading_sensitivity(label, witness, reader, measured, previously_distant):
    path = ARCHIVE / "off_catalogue" / f"{label}_all_minimal.json"
    archive = read(path)
    panels = archive["deletions"]
    if (not archive["exhaustive"] or archive["birth"] != witness["birth"] or archive["output"] != witness["holder"]
            or sorted(p["support"] for p in panels) != sorted(archive["minimal_supports"])):
        raise ValueError("The sensitivity panels do not match the selected stage and holder")
    necessities = [set(row["needed_start"]) for row in panels]
    previously_proven = sum(bool(indices & previously_distant) for indices in necessities)
    unresolved = [indices - measured for indices in necessities if not indices & previously_distant and indices - measured]
    popularity = Counter(i for choices in unresolved for i in choices)
    extra = {}
    resolved = 0
    still_unresolved = 0
    holder = witness["holder"]
    for indices in unresolved:
        uncertain = False
        for index in sorted(indices, key=lambda i: (-popularity[i], i)):
            if index not in extra:
                raw_knot = witness["lower"][index]
                results = [reader.through_pair((holder, x), 4) for x in raw_knot]
                distances = [r.get("bond_distance") for r in results]
                status = "within immediate" if 2 in distances else "unresolved" if None in distances else "beyond immediate"
                extra[index] = {"knot": raw_knot, "status": status, "member_checks": results}
            if extra[index]["status"] == "beyond immediate":
                resolved += 1
                break
            uncertain |= extra[index]["status"] == "unresolved"
        else:
            still_unresolved += uncertain
    low = previously_proven + resolved
    return {"source_sha256": file_sha256(path), "readings": len(panels), "previously_proven": previously_proven,
            "previously_unresolved": len(unresolved), "additional_starting_knots_checked": extra,
            "number_needing_wholly_distant_lower_knot": [low, low + still_unresolved],
            "with_no_indispensable_starting_knot": sum(not indices for indices in necessities)}


def verify_spacing():
    path = ARTIFACTS_B / "measurements.json"
    claim = read(path)
    controls = {}
    for control in claim["controls"]:
        support = tuple(control["support"])
        with Projection(normalized(control["knots"])) as reader:
            result = reader.bond(support)
        if (list(result["words"]) != control["allowed"]
                or erased_sizes(result["words"], len(support)) != control["erasure_counts"]
                or (result["kind"] == "bond") != control["canonical"]["is_knot"]):
            raise ValueError("A spacing control failed its direct whole-relation check")
        controls[control["name"]] = {"kind": result["kind"], "allowed": len(result["words"]),
                                     "erasures": control["erasure_counts"]}
    if {k: v["kind"] for k, v in controls.items()} != {"written": "bond", "one_shared_name": "bond",
                                                     "constrained_proper_subset": "screened"}:
        raise ValueError("A positive or negative frozen control was absent")
    if {row["case"] for row in claim["cases"]} != set(ARCHIVE_LABELS) or len(claim["cases"]) != 3:
        raise ValueError("A matched-stage spacing result was absent or repeated")
    totals = Counter()
    cases = {}
    for row in claim["cases"]:
        label = row["case"]
        witness = load_witness(label)
        holder, before = witness["holder"], witness["before"]
        target = selected_targets(label)
        lower = target["needed_lower"]
        expected_history = ARCHIVE / witness["source_file"]
        if (ROOT / row["history_file"] != expected_history or row["history_sha256"] != file_sha256(expected_history)
                or row["prefix_sha256"] != fingerprint(before) or row["panel_sha256"] != file_sha256(ROOT / row["panel_file"])
                or row["prefix_knots"] != len(before) or row["prefix_names"] != len(names(before))
                or row["using_birth"] != witness["birth"] or row["holder"] != holder
                or row["reading_inputs"] != target["support"] or row["indispensable_indices"] != list(lower)
                or [tuple(sorted((holder, p["member"]))) for p in row["pairs"]] != target["pairs"]
                or [(i["index"], tuple(i["members"])) for i in row["lower_knots"]] != list(lower.items())):
            raise ValueError(f"The measured source or pair denominator differs: {label}")
        stored = [int(state, 16) for state in row["full_state_hex"]]
        if any(state < 0 or state.bit_length() > max(names(before)) + 1
               or any(not holds(state, knot) for knot in before) for state in stored):
            raise ValueError("A recorded full-state spacing witness violates the archived stage")
        totals["incidences"] += target["incidences"]
        totals["indispensable_starting_knots"] += len(lower)
        distances = {}
        pair_receipts = []
        distant = []
        with Disagreements(before, tuple(target["support"]), holder) as reading:
            if reading.solver.solve():
                raise ValueError(f"The intact stage does not determine its holder from the selected readings: {label}")
        with Projection(before) as reader:
            if reader.words((holder,)) != ("0", "1"):
                raise ValueError(f"A claimed holder is constant before its use: {label}")
            for pair, p in zip(target["pairs"], row["pairs"], strict=True):
                receipt = verify_bond(reader, pair, p, before, stored)
                pair_receipts.append(receipt)
                distances[p["member"]] = receipt["distance"]
                totals["distinct_pairs"] += 1
                totals["direct_distinct_pairs"] += receipt["distance"] == 2
                totals["exact_distinct_pairs"] += 1
            for knot in row["lower_knots"]:
                ds = [distances[x] for x in knot["members"]]
                is_distant = all(d > 2 for d in ds)
                if (ds != knot["lower_distances"] or ds != knot["upper_distances"]
                        or is_distant != knot["all_three_finite_beyond_immediate"]):
                    raise ValueError("The reported whole lower-knot minimum differs")
                if is_distant:
                    distant.append(knot["index"])
            cases[label] = {"prefix_sha256": fingerprint(before), "whole_distant_lower_indices": distant,
                            "pairs": pair_receipts, "stored_states_verified": len(stored)}
            if label in ("grown228", "plain86"):
                cases[label]["reading_sensitivity"] = verify_reading_sensitivity(label, witness, reader, set(lower), set(distant))
        totals["whole_lower_knots_finite_beyond_immediate"] += len(distant)
    if totals != claim["totals"]:
        raise ValueError("The independently counted spacing totals differ")
    return {"measurements_sha256": file_sha256(path), "totals": dict(totals), "controls": controls, "cases": cases}


def self_test():
    fixture = ((0, 1, 2), (1, 2, 3))
    old, fresh = offers(fixture)
    assert old == [(0, 1, 3), (0, 2, 3)] and len(fresh) == 5
    with Disagreements(fixture, (0, 1, 2), 3) as check:
        assert check.solver.solve()
        check.remember(check.current_model())
        assert check.try_offer((0, 1, 3))[0]
    with Projection(fixture) as p:
        hit = p.through_pair((0, 1), 3)
        assert hit["bond_distance"] == 2 and len(hit["words"]) == 6
        assert p.through_pair((0, 3), 3)["kind"] == "through bound"
        assert p.bond((0, 1, 2, 3))["kind"] == "screened"
    with Projection(fixture, ((-1, 2), (1, -2))) as p:
        hit = p.through_pair((0, 1), 4)
        assert hit["kind"] == "screened pair" and hit["pair_words"] == ("00", "11")
    print("Small offer, disagreement, bond, lower-bound and screening fixtures pass.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument("--self-test", action="store_true")
    command.add_argument("--verify-menu", action="store_true")
    command.add_argument("--verify-all", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        receipt = exhaustive_menu()
        (HERE / "offers.json").write_text(json.dumps(receipt, indent=2) + "\n")
        if args.verify_all:
            started = perf_counter()
            cross_checks = {"offer_receipt_sha256": file_sha256(HERE / "offers.json"),
                            "predictions": verify_predictions(), "spacing": verify_spacing()}
            cross_checks["seconds_after_menu"] = round(perf_counter() - started, 6)
            (HERE / "cross_checks.json").write_text(json.dumps(cross_checks, indent=2) + "\n")
            print(json.dumps({"spacing": cross_checks["spacing"]["totals"],
                              "seconds_after_menu": cross_checks["seconds_after_menu"]}, indent=2))
        else:
            print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()

"""Independently replay an exhaustive held-pair next-offer certificate."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import runpy
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUTPUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
REUSE = Path("artifacts/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births")
SECOND = Path("artifacts/SECOND-BINDING-20261203-001/SECOND-BINDING-20261203-001-E001_free_continuations")
PARENT_ARCHIVE = REUSE / "witness_grown.json"
CASE_ARCHIVE = SECOND / "continuations/case-007.json"
CASE_RECEIPT = SECOND / "independent/case-007.json"
OLDER_NAMES = tuple(range(92))
TARGET = 92
WEIGHTINGS = (0.6, 0.9)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def triple(row):
    require(isinstance(row, (list, tuple)) and len(row) == 3
            and all(type(x) is int and x >= 0 for x in row) and row[0] < row[1] < row[2],
            f"Expected three increasing distinct names, got {row!r}")
    return tuple(row)


def archival_stage(sources):
    require(isinstance(sources, dict), "Expected a mapping of source paths to raw file digests")
    required = {path.as_posix() for path in (PARENT_ARCHIVE, CASE_ARCHIVE, CASE_RECEIPT)}
    require(required <= sources.keys(), "Missing the parent, case archive, or prior receipt binding")
    archives = {}
    for name, expected in sources.items():
        path = Path(name)
        resolved = (ROOT / path).resolve()
        require(not path.is_absolute() and resolved.is_relative_to(ROOT),
                f"Expected a repository-relative source path, got {name!r}")
        raw = resolved.read_bytes()
        require(sha256(raw).hexdigest() == expected, f"Source digest mismatch for {name}")
        if name in required:
            archives[path] = json.loads(raw)

    parent = archives[PARENT_ARCHIVE]
    base = tuple(map(triple, parent["base"]))
    births = tuple(map(triple, parent["births"]))
    require(parent["start"] == "grown" and parent["seed"] == 202612030078
            and len(base) == 33 and len(births) == 600
            and digest(births) == parent["births_sha256"],
            "Unexpected archived h0078 parent")
    prefix = base + births[:200]
    require(prefix[-1] == (37, 53, TARGET)
            and {x for law in prefix[:-1] for x in law} == set(OLDER_NAMES),
            "The 200th birth does not introduce the target over the registered older names")

    case = archives[CASE_ARCHIVE]
    receipt = archives[CASE_RECEIPT]
    suffix = tuple(map(triple, case["suffix"]))
    prefix_hash, suffix_hash = digest(prefix), digest(suffix)
    require(case["case"] == "case-007" and len(suffix) == 400
            and case["parent_sha256"] == prefix_hash and case["suffix_sha256"] == suffix_hash,
            "The archived continuation does not match the parent and 400-birth suffix")
    require(receipt["source_sha256"] == sources[CASE_ARCHIVE.as_posix()]
            and receipt["parent_sha256"] == prefix_hash and receipt["suffix_sha256"] == suffix_hash
            and receipt["endpoint"]["passes"] is True
            and receipt["prefixes"]["prefixes_certified"] == len(suffix)
            and not receipt["prefixes"]["failures"],
            "The earlier independent receipt does not certify the archived continuation")
    return prefix + suffix


def catalogue(stage, width):
    held = set(stage)
    pairs = {pair for law in held for pair in combinations(law, 2)}
    old = {tuple(sorted((a, b, c))) for a, b in pairs for c in range(width) if c != a and c != b}
    return sorted(old - held), sorted((a, b, width) for a, b in pairs)


def law_mask(law):
    return sum(1 << x for x in law)


def satisfies(word, mask):
    return (word & mask) not in (0, mask)


def checked_twins(rows, stage, width, older, target):
    require(isinstance(rows, list) and rows, "Expected at least one explicit pair of allowed states")
    constrained = tuple(map(law_mask, stage))
    fixed = law_mask(older)
    twins = []
    for index, row in enumerate(rows):
        require(isinstance(row, (list, tuple)) and len(row) == 2
                and all(isinstance(x, str) and re.fullmatch(r"(?:0[xX])?[0-9a-fA-F]+", x) for x in row),
                f"Invalid hexadecimal twin pair {index}")
        left, right = map(lambda value: int(value, 16), row)
        change = left ^ right
        require(max(left, right).bit_length() <= width and not (change & fixed)
                and bool(change & (1 << target))
                and all(satisfies(left, mask) and satisfies(right, mask) for mask in constrained),
                f"Twin pair {index} violates a stage law, the older agreement, or the target disagreement")
        twins.append((left, right))
    return twins


def uncovered_offers(old, twins):
    remaining = [(offer, law_mask(offer)) for offer in old]
    covered = []
    for left, right in twins:
        next_remaining = [(offer, mask) for offer, mask in remaining
                          if not (satisfies(left, mask) and satisfies(right, mask))]
        covered.append(len(remaining) - len(next_remaining))
        remaining = next_remaining
    return {offer for offer, _ in remaining}, covered


def validate_fresh_offers(fresh, twins, width):
    left, right = twins[0]
    for offer in fresh:
        first, _, name = offer
        mask = law_mask(offer)
        left_extension = left | ((1 - ((left >> first) & 1)) << name)
        right_extension = right | ((1 - ((right >> first) & 1)) << name)
        require(name == width and satisfies(left_extension, mask) and satisfies(right_extension, mask),
                f"Fresh offer {offer} does not admit the certified extension")


def clauses(laws, *, offset=0, selector=None):
    guard = [] if selector is None else [-selector]
    for law in laws:
        positive = [x + offset + 1 for x in law]
        yield guard + positive
        yield guard + [-x for x in positive]


def twin_replay(stage, width, older, target, determinations):
    cnf = [*clauses(stage), *clauses(stage, offset=width)]
    for x in older:
        left, right = x + 1, x + width + 1
        cnf.extend(([-left, right], [left, -right]))
    with Minisat22(bootstrap_with=cnf) as solver:
        for index, offer in enumerate(sorted(determinations), 2 * width + 1):
            for clause in (*clauses((offer,), selector=index), *clauses((offer,), offset=width, selector=index)):
                solver.add_clause(clause)
            # Swapping the copies accounts for the other orientation.
            require(not solver.solve(assumptions=[-target - 1, target + width + 1, index]),
                    f"Claimed determination still admits a twin on offer {offer}")


@cache
def issued_gate():
    referee = ROOT / "experiments" / SECOND.parent.name / SECOND.name / "referee.py"
    return runpy.run_path(str(referee))["endpoint_gate"]


def model_bits(solver):
    return sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)


def check_gate(stage, offer, claim):
    require(isinstance(claim, dict) and type(claim.get("passes")) is bool,
            f"Missing gate verdict for determination {offer}")
    laws = stage + (offer,)
    if claim["passes"]:
        exact = issued_gate()(laws)
        require(exact["passes"], f"Independent whole-stage gate refuses claimed positive {offer}")
        return {"passes": True, "verification": "independent_pass"}

    if "missing_triple" in claim or "missing_word" in claim:
        require("missing_triple" in claim and "missing_word" in claim,
                f"Incomplete unavailable-word certificate for {offer}")
        blocked = triple(claim["missing_triple"])
        word = claim["missing_word"]
        if isinstance(word, str) and len(word) == 3 and set(word) <= {"0", "1"}:
            word = tuple(map(int, word))
        require(isinstance(word, (list, tuple)) and len(word) == 3
                and all(type(bit) is int and bit in (0, 1) for bit in word),
                f"Invalid word in refusal certificate for {offer}")
        require(blocked[-1] <= max(x for law in laws for x in law)
                and (blocked not in laws or len(set(word)) == 2),
                f"Word on {blocked} is outside the required projection for {offer}")
        pins = [x + 1 if bit else -x - 1 for x, bit in zip(blocked, word)]
        with Minisat22(bootstrap_with=clauses(stage)) as solver:
            require(solver.solve(assumptions=pins),
                    f"The supposedly lost word on {blocked} is already absent before offer {offer}")
            before = model_bits(solver)
            require(tuple((before >> x) & 1 for x in blocked) == tuple(word)
                    and all(satisfies(before, law_mask(law)) for law in stage),
                    f"Invalid earlier-stage witness for the word on {blocked}")
            for clause in clauses((offer,)):
                solver.add_clause(clause)
            require(not solver.solve(assumptions=pins),
                    f"The supposedly unavailable word on {blocked} survives offer {offer}")
            require(not satisfies(before, law_mask(offer)), f"Earlier witness survived offer {offer}")
        return {
            "passes": False, "verification": "unavailable_word", "missing_triple": blocked,
            "missing_word": "".join(map(str, word)), "word_attainable_before": True,
            "word_attainable_after": False, "before_state_hex": hex(before),
        }

    if claim.get("allowed") is False:
        with Minisat22(bootstrap_with=clauses(laws)) as solver:
            require(not solver.solve(), f"Offer {offer} still has an allowed state")
        return {"passes": False, "verification": "no_allowed_state"}

    require(not issued_gate()(laws)["passes"], f"Independent whole-stage gate accepts {offer}")
    return {"passes": False, "verification": "independent_refusal"}


def target_states(laws, target):
    states = {}
    with Minisat22(bootstrap_with=clauses(laws)) as solver:
        for bit in (0, 1):
            if solver.solve(assumptions=[target + 1 if bit else -target - 1]):
                state = model_bits(solver)
                require((state >> target) & 1 == bit and all(satisfies(state, law_mask(law)) for law in laws),
                        "Model does not witness its reported target value")
                states[str(bit)] = hex(state)
    require(len(states) in (0, 2), "Target models disagree with global complementation")
    return states


def support_masses(old, fresh, width, winners):
    pairs = {(a, b) for a, b, _ in fresh}
    counts = Counter(sum(pair in pairs for pair in combinations(offer, 2)) for offer in old)
    total_ways = sum(ways * count for ways, count in counts.items())
    winning_ways = sum(pair in pairs for offer in winners for pair in combinations(offer, 2))
    old_draw_options = len(pairs) * width
    support, winning = {}, {}
    for b in WEIGHTINGS:
        probability = Fraction(str(b))
        support[str(b)] = str(1 - probability + probability * Fraction(total_ways, old_draw_options))
        winning[str(b)] = str(probability * Fraction(winning_ways, old_draw_options))
    return (
        {
            "held_pairs": len(pairs),
            "old_offer_counts_by_number_of_held_pairs": {str(k): v for k, v in sorted(counts.items())},
            "nonrepeat_support_mass_per_raw_draw": support,
        },
        winning,
    )


def replay(record, stage, older, target):
    require(tuple(map(triple, record["stage"])) == stage, "The census stage disagrees with its archive")
    names = {x for law in stage for x in law}
    width = max(names) + 1
    require(len(stage) == len(set(stage)) and names == set(range(width)),
            "Stage contains duplicate laws or noncontiguous names")
    require(tuple(record["older_names"]) == older and all(type(x) is int for x in record["older_names"])
            and type(record["target"]) is int and record["target"] == target
            and set(older) < names and target in names and target not in older,
            "The census uses a different older-name agreement or target")
    require(tuple(record["weightings"]) == WEIGHTINGS, "Unexpected old-third weightings")

    old, fresh = catalogue(stage, width)
    reconstructed = {key: {"count": len(offers), "sha256": digest(offers)}
                     for key, offers in (("old", old), ("fresh", fresh))}
    require(all(record["catalogue"].get(key) == value and type(record["catalogue"][key]["count"]) is int
                for key, value in reconstructed.items()),
            "The counts or hashes of the ordered offer lists disagree")
    twins = checked_twins(record["witness_pairs"], stage, width, older, target)
    uncovered, covered = uncovered_offers(old, twins)
    validate_fresh_offers(fresh, twins, width)

    determinations = {}
    for row in record["determinations"]:
        offer = triple(row["offer"])
        require(offer not in determinations, f"Duplicate determination for {offer}")
        determinations[offer] = row["gate"]
    if uncovered != determinations.keys():
        missing = uncovered - determinations.keys()
        extra = determinations.keys() - uncovered
        raise ValueError(f"Certificate does not partition the reconstructed old offers. "
                         f"Missing {len(missing)}, first {min(missing, default=None)}. "
                         f"Unexpected {len(extra)}, first {min(extra, default=None)}.")
    twin_replay(stage, width, older, target, determinations)

    dispositions = Counter()
    checks = []
    for offer, claim in sorted(determinations.items()):
        gate = check_gate(stage, offer, claim)
        states = target_states(stage + (offer,), target)
        require(not gate["passes"] or len(states) == 2, f"Claimed positive {offer} lacks a nonconstant target")
        dispositions[gate["verification"]] += 1
        checks.append({"offer": offer, "target_values_after": list(map(int, states)),
                       "target_states_after_hex": states, "gate": gate})
    winners = sorted(offer for offer, claim in determinations.items() if claim["passes"])
    support, winning_mass = support_masses(old, fresh, width, winners)
    for key, value in support.items():
        require(key not in record["catalogue"] or record["catalogue"][key] == value,
                f"Catalogue summary disagrees on {key}")
    independent_summaries = {
        "newly_covered_old_offers_per_pair": covered,
        "certified_ambiguous_old_offers": sum(covered),
        "certified_ambiguous_fresh_offers": len(fresh),
        "joint_winners": [list(offer) for offer in winners],
        "joint_winner_probability_per_raw_draw": winning_mass,
    }
    for key, value in independent_summaries.items():
        require(key not in record or record[key] == value, f"Census summary disagrees on {key}")
    return {
        "verified": True,
        "stage": {"laws": len(stage), "names": width, "sha256": digest(stage)},
        "older_names": list(older),
        "target": target,
        "weightings": list(WEIGHTINGS),
        "catalogue": {**reconstructed, **support},
        "witness_pairs_checked": len(twins),
        "newly_covered_old_offers_per_pair": covered,
        "old_offers_with_surviving_twins": sum(covered),
        "fresh_offers_with_surviving_twins": len(fresh),
        "target_values_before_offer": [0, 1],
        "determination_unsat_replays": len(determinations),
        "determination_checks": checks,
        "gate_checks": dict(dispositions),
        "joint_winners": winners,
        "joint_winner_probability_per_raw_draw": winning_mass,
    }


def calibrate():
    # On three older names, the third target law completes negative majority.
    stage = ((0, 1, 3), (0, 2, 3))
    offer = (1, 2, 3)
    record = {
        "stage": stage,
        "older_names": [0, 1, 2],
        "target": 3,
        "weightings": list(WEIGHTINGS),
        "catalogue": {
            "old": {"count": 2, "sha256": digest([(0, 1, 2), offer])},
            "fresh": {"count": 5, "sha256": digest([(0, 1, 4), (0, 2, 4), (0, 3, 4), (1, 3, 4), (2, 3, 4)])},
        },
        "witness_pairs": [["6", "e"]],
        "determinations": [{"offer": offer, "gate": {"passes": True}}],
    }
    result = replay(record, stage, (0, 1, 2), 3)
    require(result["joint_winners"] == [offer] and result["old_offers_with_surviving_twins"] == 1,
            "Synthetic determination calibration failed")

    separate = ((0, 1, 2), (0, 1, 3), (0, 2, 3), (4, 5, 6))
    refusal = check_gate(separate, (2, 3, 4), {
        "passes": False, "missing_triple": [0, 1, 4], "missing_word": "001",
    })
    require(refusal["verification"] == "unavailable_word", "Synthetic gate refusal calibration failed")
    return {**result, "synthetic_gate_refusal": refusal["verification"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--calibrate", action="store_true", help="Check synthetic examples without loading the case")
    mode.add_argument("--write", action="store_true", help="Write the verification receipt, refusing overwrite")
    args = parser.parse_args()
    started = perf_counter()
    if args.calibrate:
        result = calibrate()
    else:
        raw = (OUTPUT / "census.json").read_bytes()
        census = json.loads(raw)
        stage = archival_stage(census["sources"])
        width = max(x for law in stage for x in law) + 1
        require(census["case"] == "case-007" and census["terminal_birth"] == 600
                and width == census["names"] == census["next_fresh_name"]
                and census["stage_sha256"] == digest(stage),
                "The census identity or terminal metadata disagrees with the archived roster")
        result = {
            "case": "case-007", "terminal_birth": 600,
            "census_sha256": sha256(raw).hexdigest(),
            "verifier_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
            "sources_verified": census["sources"],
            **replay(census, stage, OLDER_NAMES, TARGET),
        }
    result["seconds"] = round(perf_counter() - started, 6)
    report = json.dumps(result, indent=2) + "\n"
    if args.write:
        with (OUTPUT / "verification.json").open("x") as destination:
            destination.write(report)
    print(report, end="")


if __name__ == "__main__":
    main()

"""Read the sealed birth with the whole original layer retained or removed."""

from itertools import product
import gzip
import hashlib
import json
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4


ROOT = Path(__file__).resolve().parents[3]
TICKET = Path(__file__).resolve().parent.parent.name
FAMILY = Path(__file__).resolve().parent.name
PREVIOUS = "FREE-FIX-JOINT-126-20261204-001"
SOURCE = (ROOT / "artifacts" / PREVIOUS / (PREVIOUS + "-E001_first_resolution")
          / "stream" / "history.json")
HISTORY_DIGEST = "516dfaaefa8629046db10d809c5076f44525cab2aa6c56de35f644288ffd7da4"
SUPPORTS = {"ascending": [1, 17, 25, 26], "descending": [0, 1, 2, 17]}
ORIGINALS = (0x000affd, 0x7ff5002)
HOLDER = 126
PORTS = [126, 39, 79, 362, 473, 777]
PREPARING = 1993
RESOLVING = 2035


def clauses(laws):
    for law in laws:
        yield [n + 1 for n in law]
        yield [-n - 1 for n in law]


def literal(name, value):
    return name + 1 if value else -name - 1


def input_pins(support, original):
    return [literal(n, (original >> n) & 1) for n in support]


def allowed_state(solver, pins, names):
    if not solver.solve(assumptions=pins):
        return None
    return sum(1 << (lit - 1) for lit in solver.get_model() if 0 < lit <= names)


def violated(law, state):
    return len({(state >> name) & 1 for name in law}) == 1


def minimum_violations(grown, lower, signed_pins, names):
    """Minimize violated original knots among admitted grown-state completions."""
    slacks = list(range(names + 1, names + len(lower) + 1))
    formula = list(clauses(grown))
    for law, slack in zip(lower, slacks):
        formula.extend(clause + [slack] for clause in clauses([law]))
    rejected = []
    for bound in range(len(lower) + 1):
        count = CardEnc.atmost(slacks, bound=bound, top_id=slacks[-1], encoding=EncType.seqcounter)
        with Glucose4(bootstrap_with=formula + count.clauses) as solver:
            state = allowed_state(solver, signed_pins, names)
        if state is not None:
            missing = [j for j, law in enumerate(lower) if violated(law, state)]
            assert len(missing) == bound and not any(violated(law, state) for law in grown)
            return {"minimum": bound, "infeasible_bounds": rejected, "model": hex(state),
                    "original_word": f"0x{state & ((1 << 27)-1):07x}",
                    "violated_lower_indices_zero_based": missing, "violated_knots": [lower[j] for j in missing]}
        rejected.append(bound)
    raise AssertionError("Endpoint state existed without the original layer")


def enumerate_minimum_pairs(grown, lower, pins, losing, names):
    """Block each pair of actually violated original knots after finding a completion."""
    slacks = list(range(names + 1, names + len(lower) + 1))
    formula = list(clauses(grown))
    for law, slack in zip(lower, slacks):
        formula.extend(clause + [slack] for clause in clauses([law]))
    formula.extend(CardEnc.atmost(slacks, bound=2, top_id=slacks[-1], encoding=EncType.seqcounter).clauses)
    pairs = []
    with Glucose4(bootstrap_with=formula) as solver:
        while (state := allowed_state(solver, pins + [literal(HOLDER, losing)], names)) is not None:
            omissions = [j for j, law in enumerate(lower) if violated(law, state)]
            assert len(omissions) == 2 and not any(violated(law, state) for law in grown)
            pairs.append({"indices": omissions, "knots": [lower[j] for j in omissions], "state": hex(state),
                          "original_word": f"0x{state & ((1 << 27) - 1):07x}"})
            solver.add_clause([-slacks[j] for j in omissions])
    pairs.sort(key=lambda r: r["indices"])
    if pairs:
        kept_lower = [law for j, law in enumerate(lower) if j not in pairs[0]["indices"]]
        allowed = []
        with Glucose4(bootstrap_with=list(clauses(kept_lower + grown))) as solver:
            for tail in product((0, 1), repeat=len(PORTS) - 1):
                bits = (losing,) + tail
                if solver.solve(assumptions=pins + [literal(n, v) for n, v in zip(PORTS, bits)]):
                    allowed.append("".join(map(str, bits)))
        pairs[0]["all_six_name_words_with_this_pair_removed"] = allowed
    return pairs


def audit(originals, births, names):
    rows = []
    for which, support in SUPPORTS.items():
        for original, losing in zip(ORIGINALS, (1, 0)):
            pins = input_pins(support, original)
            variants = []
            for keep_original in (True, False):
                for omitted in ((PREPARING, RESOLVING), (RESOLVING,), (PREPARING,), ()):
                    active = [law for j, law in enumerate(births, 1) if j not in omitted]
                    roster = (originals if keep_original else []) + active
                    with Glucose4(bootstrap_with=list(clauses(roster))) as solver:
                        signs = {}
                        for sign in (0, 1):
                            witness = allowed_state(solver, pins + [literal(HOLDER, sign)], names)
                            if witness is not None:
                                signs[str(sign)] = hex(witness)
                        possible = {}
                        if str(losing) in signs:
                            for tail in product((0, 1), repeat=len(PORTS) - 1):
                                bits = (losing,) + tail
                                signed = [literal(n, v) for n, v in zip(PORTS, bits)]
                                witness = allowed_state(solver, pins + signed, names)
                                if witness is not None:
                                    assert not any(violated(law, witness) for law in roster)
                                    possible["".join(map(str, bits))] = hex(witness)
                    variants.append({"original_layer_kept": keep_original, "omitted_grown_births": list(omitted),
                                     "possible_holder_signs": signs, "losing_sign_six_names": possible})
            minimum = None
            if str(losing) in variants[-1]["possible_holder_signs"]:
                minimum = minimum_violations(births, originals, pins + [literal(HOLDER, losing)], names)
            rows.append({"order": which, "retained_originals": support, "target": f"0x{original:07x}",
                         "losing_sign": losing, "variants": variants, "minimum_violated_original_knots": minimum,
                         "all_minimum_pairs": enumerate_minimum_pairs(births, originals, pins, losing, names)
                         if minimum and minimum["minimum"] == 2 else []})
    return rows


def main():
    raw = SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == HISTORY_DIGEST
    h = json.loads(raw)
    assert len(h["base"]) == 32 and len(h["births"]) == RESOLVING
    assert h["births"][PREPARING-1] == [362, 473, 777] and h["births"][-1] == [39, 79, 777]
    ledger = SOURCE.parent.parent / "reading" / "word_masks.json.gz"
    digest = hashlib.sha256(ledger.read_bytes()).hexdigest()
    assert digest == "e5b560b46954f19a5a22a8c3f471d3593de1b9b25bd22fa6700eddfac60cc869"
    archived_words = json.loads(gzip.decompress(ledger.read_bytes()))
    cases = audit(h["base"], h["births"], h["terminal_names"])
    for case in cases:
        mask = sum(1 << name for name in case["retained_originals"])
        target = int(case["target"], 16)
        matching = [row for row in archived_words if row[0] & mask == target & mask]
        case["intact_original_word_counts"] = {
            str(age): {"feasible": sum(row[column] != 0 for row in matching),
                       "both_holder_signs": sum(row[column] == 3 for row in matching)}
            for age, column in ((2034, 2), (2035, 3))}
    result = {"source_sha256": HISTORY_DIGEST, "intact_original_ledger_sha256": digest,
              "six_names": PORTS, "cases": cases}
    output = ROOT / "artifacts" / TICKET / FAMILY / "all_lower_diagnostic.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    for row in result["cases"]:
        print(row["order"], row["target"], [(r["original_layer_kept"], list(r["possible_holder_signs"]))
              for r in row["variants"] if not r["omitted_grown_births"]], row["minimum_violated_original_knots"])


if __name__ == "__main__":
    main()

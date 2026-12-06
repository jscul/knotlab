"""Classify existing offer support on exactly five sealed pre-repeat stages."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Glucose4, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent.name
FAMILY = Path("artifacts") / STUDY / f"{STUDY}-E001_free"
SEALED = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
REGISTERED_GROUPS = (0, 1, 2)
MIXED = ("001", "010", "011")  # One member of each mixed complementary pair.
FLIP = str.maketrans("01", "10")
CUTS = ("omit_M", "omit_D", "omit_J")


def need(value, message):
    if not value:
        raise ValueError(message)


def compact(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def digest(value):
    return sha256(compact(value)).hexdigest()


@cache
def blob(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return raw, {"path": str(path), "seal": seal, "sha256": sha256(raw).hexdigest()}


def prefix_array(raw, key, count):
    marker = f'"{key}":['.encode()
    tail = raw.partition(marker)
    need(tail[1], f"Missing sealed array {key}")
    text = tail[2].decode("ascii")
    decoder, position = json.JSONDecoder(), 0
    out = []
    for index in range(count):
        if index:
            need(text[position] == ",", f"The sealed {key} stops before the nominated repeat")
            position += 1
        item, position = decoder.raw_decode(text, position)
        out.append(item)
    return out


def registered_case(group):
    filename = f"group-{group}.json"
    donor, donor_ref = blob(SEALED, FAMILY / "donors" / filename)
    formation, formation_ref = blob(SEALED, FAMILY / "formation" / filename)
    repeated, repeat_ref = blob(SEALED, FAMILY / "repeat" / filename)
    m = json.loads(formation)["decision"]
    k_record = json.loads(repeated)
    k = k_record["decision"]
    need(k_record["terminal_birth"] == k["birth"] and k_record["phase"] == "repeat",
         "The registered repeat receipt does not end at the selected K")
    return read_case(f"registered group {group}", m, k, donor, repeated, (donor_ref, formation_ref, repeat_ref))


def archived_cases():
    raw, marks_ref = blob(SEALED, Path("research") / STUDY / "source/calibration.json")
    for item in json.loads(raw)["calibrations"]:
        marks = {mark["phase"]: mark for mark in item["marks"]}
        label = "archived B374 group 1" if marks["K"]["birth"] == 30 else "archived B373 group 6"
        donor, history = (blob(ref["seal"], ref["path"]) for ref in item["references"])
        need(donor[1] == item["references"][0] and history[1] == item["references"][1],
             "The archived comparison disagrees with its frozen references")
        yield read_case(label, marks["M"], marks["K"], donor[0], history[0], (donor[1], history[1], marks_ref))


def read_case(label, m, k, donor, history, references):
    base = tuple(map(tuple, json.loads(donor)["base"]))
    age = k["birth"]
    births = tuple(map(tuple, prefix_array(history, "births", age)))
    offers = prefix_array(history, "accepted_events", age)
    before, actual = base + births[:-1], births[-1]
    event = offers[-1]
    payer = tuple(event["held_pair"])
    need(0 < m["J"] < m["birth"] < age and 0 <= m["D_index"] < len(base)
         and births[m["birth"] - 1] == tuple(m["knot"]) and event["birth"] == age
         and actual == tuple(event["knot"]) == tuple(k["knot"]) and payer == tuple(k["payer"])
         and event["payer_roster_indices"] == [i for i, law in enumerate(before) if set(payer) < set(law)]
         and event["stage_sha256"] == digest(before + (actual,)), "The sealed source, payer or repeat differs")
    indices = {"omit_M": len(base) + m["birth"] - 1, "omit_D": m["D_index"], "omit_J": len(base) + m["J"] - 1}
    cuts = {cut: before[:i] + before[i + 1:] for cut, i in indices.items()}
    roles = {"M": m["birth"], "K": age, "J": m["J"], "D_index": m["D_index"], "D": base[m["D_index"]],
             "Q": tuple(m["Q"]), "Q_words": tuple(m["Q_words"]), "K_knot": actual, "K_drawn_payer": payer}
    return label, roles, before, cuts, references


def clauses(roster):
    return [[sign * (v + 1) for v in law] for law in roster for sign in (1, -1)]


def pins(names, word):
    return [(v + 1) if bit == "1" else -(v + 1) for v, bit in zip(names, word, strict=True)]


def assignment(solver):
    return sum(1 << (literal - 1) for literal in solver.get_model() if literal > 0)


def read_word(state, names):
    return "".join(str((state >> v) & 1) for v in names)


def allowed(state, roster):
    return all(len({(state >> v) & 1 for v in law}) == 2 for law in roster)


class FixedWord:
    """Use forced equality of pairs to decide whether a knot leaves a signed word possible."""

    def __init__(self, stack, roster, names, hold):
        self.sat = stack.enter_context(Minisat22(bootstrap_with=clauses(roster) + [[max(names) + 1, -max(names) - 1]]))
        self.hold = hold
        self.model = assignment(self.sat) if self.sat.solve(assumptions=hold) else None
        self.pairs = {}

    def mixed(self, law):
        if self.model is None:
            return False
        if len({(self.model >> v) & 1 for v in law}) == 2:
            return True
        a, b, c = law
        return self.differs(a, b) or self.differs(a, c)

    def differs(self, left, right):
        key = (left, right)
        if key not in self.pairs:
            a, b = left + 1, right + 1
            self.pairs[key] = (self.sat.solve(assumptions=self.hold + [a, -b])
                               or self.sat.solve(assumptions=self.hold + [-a, b]))
        return self.pairs[key]


def syntactic_offers(roster, names):
    written = set(roster)
    donors = defaultdict(list)
    for i, law in enumerate(roster):
        for pair in combinations(law, 2):
            donors[pair].append(i)
    old = defaultdict(list)
    for pair in sorted(donors):
        for third in names:
            if third in pair:
                continue
            law = tuple(sorted((*pair, third)))
            if law not in written:
                old[law].append(pair)
    expected = {law: [pair for pair in combinations(law, 2) if pair in donors]
                for law in combinations(names, 3) if law not in written and any(pair in donors for pair in combinations(law, 2))}
    need(dict(old) == expected, "The payer-first and triple-first enumerations disagree")
    return old, donors


def native_gate(roster, names):
    """Deterministically check all required 6/8 words up to global complementation."""
    written = set(roster)
    columns = [0] * len(names)
    models = []
    queries = 0
    with Minisat22(bootstrap_with=clauses(roster)) as solver:
        def retain():
            state = assignment(solver)
            need(allowed(state, roster), "A native-gate coverage witness violates a retained knot")
            bit = 1 << len(models)
            for v in names:
                if (state >> v) & 1:
                    columns[v] |= bit
            models.append(state)

        for law in combinations(names, 3):
            a, b, c = law
            required = MIXED if law in written else ("000", *MIXED)
            for word in required:
                all_models = (1 << len(models)) - 1
                ab, ac = columns[a] ^ columns[b], columns[a] ^ columns[c]
                witness = (ab if word[1] == "1" else all_models ^ ab) & (ac if word[2] == "1" else all_models ^ ac)
                if witness:
                    continue
                queries += 1
                if not solver.solve(assumptions=pins(law, word)):
                    return {"passes": False, "missing_triple": law, "missing_word": word,
                            "exact_queries": queries, "witnesses_seen": len(models)}, None
                retain()
                need(read_word(models[-1], law) == word, "The gate solver returned the wrong signed witness")
    return {"passes": True, "triple_projections_checked": comb(len(names), 3), "exact_queries": queries,
            "witnesses_seen": len(models)}, models


def cover_check(roster, names, models):
    """Replay the supplied coverage without a SAT solver, checking all required words."""
    need(models and all(allowed(model, roster) for model in models), "A positive gate receipt has an invalid full state")
    columns = {v: sum(1 << i for i, state in enumerate(models) if (state >> v) & 1) for v in names}
    whole = (1 << len(models)) - 1
    held = set(roster)
    for a, b, c in combinations(names, 3):
        x, y = columns[a] ^ columns[b], columns[a] ^ columns[c]
        need((x & y) and (x & ~y) and (y & ~x), "The saved cover lacks a mixed word")
        if (a, b, c) not in held:
            need(whole ^ (x | y), "The saved cover lacks an unwritten equal word")


def signed_witness(formula, axes, value, mask):
    with Minisat22(bootstrap_with=formula) as solver:
        return assignment(solver) & mask if solver.solve(assumptions=pins(axes, value)) else None


def unsat_certificate(formula, units):
    literal_formula = formula + [[unit] for unit in units]
    with Glucose4(bootstrap_with=literal_formula, with_proof=True) as solver:
        need(not solver.solve(), "A nominated impossible word is possible")
        proof = solver.get_proof() or []
    if not proof or not any(line.strip() == "0" for line in proof):
        proof.append("0")
    with Minisat22(bootstrap_with=literal_formula) as verifier:
        for line in proof:
            if line.startswith("d "):
                continue
            *literals, end = map(int, line.split())
            need(end == 0 and not verifier.propagate(assumptions=[-unit for unit in literals])[0],
                 "A signed no-extension proof failed independent reverse-unit replay")
            verifier.add_clause(literals)
    return proof


def certificate(law, payers, donors, cuts, before, axes, signs, names, gate):
    mask = (1 << len(names)) - 1
    signed = {}
    for label, roster in cuts.items():
        before_cnf, after = clauses(roster), roster + (law,)
        after_cnf = clauses(after)
        signed[label] = {}
        for sign in signs:
            previously = signed_witness(before_cnf, axes, sign, mask)
            survives = signed_witness(after_cnf, axes, sign, mask)
            side = {"before": None if previously is None else hex(previously),
                    "after": None if survives is None else hex(survives),
                    "before_offer_word": None if previously is None else read_word(previously, law),
                    "after_offer_word": None if survives is None else read_word(survives, law)}
            for state, held in ((previously, roster), (survives, after)):
                need(state is None or (read_word(state, axes) == sign and allowed(state, held)),
                     "The signed proof includes a witness for the wrong word or roster")
            if survives is None:
                side["after_unsat_checked_drup"] = unsat_certificate(after_cnf, pins(axes, sign))
            signed[label][sign] = side

    passed, models = native_gate(before + (law,), names)
    need(passed == gate, "The independently reconstructed certificate changes the native gate verdict")
    if models is not None:
        cover_check(before + (law,), names, models)
        passed["full_cover_hex"] = list(map(hex, models))
    else:
        required = passed["missing_triple"]
        word = passed["missing_word"]
        witness = signed_witness(clauses(before), required, word, mask)
        need(witness is not None and read_word(witness, required) == word and allowed(witness, before),
             "The diagnostic missing word was already unavailable on the intact pre-repeat stage")
        passed["physical_before_witness_hex"] = hex(witness)
        passed["after_unsat_checked_drup"] = unsat_certificate(clauses(before + (law,)), pins(required, word))
    return {"knot": law, "paying_pairs": payers, "physical_donor_indices": [donors[pair] for pair in payers],
            "signed": signed, "physical_gate": passed}


def payer_summary(roles, offered):
    """Count alternatives after fixing the actual K payer as an additional condition."""
    payer = set(roles["K_drawn_payer"])
    actual = tuple(roles["K_knot"])
    same_pair = [row for row in offered if any(set(pair) == payer for pair in row[1])]
    viable = [row for row in offered if row[2] is not None and all(row[2]) and row[3]["passes"]]
    viable_same_pair = [row[0] for row in viable if any(set(pair) == payer for pair in row[1])]
    alternatives = [law for law in viable_same_pair if tuple(law) != actual]
    return {"held_pair": roles["K_drawn_payer"], "old_offer_triples": len(same_pair),
            "repeat_M_excluded": sum(row[2] is not None for row in same_pair),
            "repeat_and_both_survive": sum(row[2] is not None and all(row[2]) for row in same_pair),
            "physical_legal_repeats": sum(row[3] is not None and row[3]["passes"] for row in same_pair),
            "physical_legal_and_both_survive": len(viable_same_pair),
            "actual_K_is_fully_qualifying": any(tuple(row[0]) == actual for row in viable),
            "fully_qualifying_alternatives_any_pair": sum(tuple(row[0]) != actual for row in viable),
            "fully_qualifying_alternatives_observed_pair": len(alternatives),
            "fully_qualifying_alternate_thirds": [next(v for v in law if v not in payer) for law in alternatives]}


def classify(case):
    label, roles, pre, cuts, references = case
    a = perf_counter()
    names = sorted(set().union(*pre))
    need(names == list(range(len(names))), "The physical proposer does not have contiguous existing distinctions")
    axes, signs = roles["Q"], roles["Q_words"]
    need(len(signs) == 2 and signs[1] == signs[0].translate(FLIP), "The fixed Q words are not complementary")
    old, donors = syntactic_offers(pre, names)
    actual = roles["K_knot"]
    need(actual in old and roles["K_drawn_payer"] in old[actual], "The sealed repeat does not have an eligible old payer")
    properties, stage_counts, gate_counts = {}, Counter(), Counter()
    tally_started = perf_counter()
    with ExitStack() as stack:
        solvers = {key: FixedWord(stack, cut, names, pins(axes, signs[0])) for key, cut in cuts.items()}
        before_live = {key: solver.model is not None for key, solver in solvers.items()}
        need(before_live["omit_M"], "The fixed signs are already absent before the nominated repeat")
        for law in sorted(old):
            if not solvers["omit_M"].mixed(law):
                d_fit, j_fit = (solvers[label].mixed(law) for label in ("omit_D", "omit_J"))
                properties[law] = (d_fit, j_fit)
                stage_counts["repeat"] += 1
                stage_counts["D"] += int(d_fit)
                stage_counts["J"] += int(j_fit)
                stage_counts["both"] += int(d_fit and j_fit)
    semantic_seconds = perf_counter() - tally_started
    need(actual in properties, "The actual fixed K fails the M-omitted repeat check")

    gates = {}
    gate_started = perf_counter()
    for law, (d_fit, j_fit) in properties.items():
        gate, _ = native_gate(pre + (law,), names)
        gates[law] = gate
        if gate["passes"]:
            gate_counts["repeat"] += 1
            gate_counts["D"] += int(d_fit)
            gate_counts["J"] += int(j_fit)
            gate_counts["both"] += int(d_fit and j_fit)
    gate_seconds = perf_counter() - gate_started
    need(gates[actual]["passes"], "The actual accepted repeat failed the deterministic physical gate")
    fully_qualifying = [law for law, fit in properties.items() if all(fit) and gates[law]["passes"]]
    first_both = next((law for law, fit in properties.items() if all(fit)), None)
    picked = fully_qualifying[0] if fully_qualifying else first_both
    certified = certificate(picked, old[picked], donors, cuts, pre, axes, signs, names, gates[picked]) if picked else None
    observed = certificate(actual, old[actual], donors, cuts, pre, axes, signs, names, gates[actual])
    aliases = Counter(len(rows) for rows in old.values())
    offered = [[law, old[law], properties.get(law), gates.get(law)] for law in sorted(old)]
    counts = {"existing_names": len(names), "pre_repeat_laws": len(pre), "held_pairs": len(donors),
              "old_offer_triples": len(old), "old_payer_labels": sum(map(len, old.values())),
              "old_triples_by_payer_multiplicity": dict(sorted(aliases.items())),
              "fresh_offer_triples": len(donors), "fresh_payer_labels": len(donors), "fresh_repeat_triples": 0,
              "repeat_M_excluded": stage_counts["repeat"], "repeat_and_D_survives": stage_counts["D"],
              "repeat_and_J_survives": stage_counts["J"], "repeat_and_both_survive": stage_counts["both"],
              "physical_gates_tested": len(gates), "physical_legal_repeats": gate_counts["repeat"],
              "physical_legal_and_D_survives": gate_counts["D"], "physical_legal_and_J_survives": gate_counts["J"],
              "physical_legal_and_both_survive": gate_counts["both"]}
    summary = {"case": label, "references": references, "roles": roles, "pre_repeat_stage_sha256": digest(pre),
               "cut_sha256": {label: digest(cut) for label, cut in cuts.items()}, "both_Q_signs_possible_before": before_live,
               "counts": counts, "actual_K_survival": dict(zip(("D", "J"), properties[actual], strict=True)),
               "actual_K_gate_passes": gates[actual]["passes"], "first_fully_qualifying_triple": fully_qualifying[0] if fully_qualifying else None,
               "first_semantic_both_triple": first_both, "old_offers_sha256": digest(offered),
               "observed_payer_submenu": payer_summary(roles, offered)}
    ledger = {"case": label, "offers": offered, "held_payers_with_full_roster_indices": list(donors.items()),
              "fresh_third": len(names), "certificate": certified, "observed_K_certificate": observed}
    return summary, ledger, {"case": label, "semantic_seconds": semantic_seconds, "gate_seconds": gate_seconds,
                             "elapsed_seconds": perf_counter() - a}


def run():
    started = perf_counter()
    cases = [registered_case(group) for group in REGISTERED_GROUPS] + list(archived_cases())
    need(len(cases) == 5 and len({item[0] for item in cases}) == 5, "The diagnostic must have exactly the five fixed prefixes")
    summaries, ledgers, times = [], [], []
    for case in cases:
        summary, ledger, runtime = classify(case)
        summaries.append(summary)
        ledgers.append(ledger)
        times.append(runtime)
        print(json.dumps({"case": summary["case"], "counts": summary["counts"], "runtime": runtime}), flush=True)
    payload = {"seal": SEALED, "row_columns": ["old_knot", "held_pairs", "D_and_J_survival_if_repeat", "physical_gate_if_repeat"],
               "cases": ledgers}
    summary = {"seal": SEALED, "physical_random_draws": 0, "new_histories": 0,
               "fresh_extension": "For a held pair (a,b), each old state extends to the fresh third z by setting z opposite a. Both NAE clauses then hold for either b. The signed source projection is unchanged.",
               "physical_gate_scope": "Every M-omitted repeater, including the observed K, was evaluated on the intact 6/8 gate. No other offers needed a gate verdict for this diagnostic.",
               "cases": summaries, "detailed_ledger_sha256": digest(payload)}
    return summary, payload, {"cases": times, "elapsed_seconds": perf_counter() - started}


def main():
    summary, detail, runtime = run()
    output, ledger = HERE / "result.json", HERE / "offers.json.gz"
    if output.exists() or ledger.exists():
        previous = json.loads(output.read_bytes())
        need(previous["evidence"] == json.loads(compact(summary))
             and gzip.decompress(ledger.read_bytes()) == compact(detail) + b"\n", "The saved diagnostic does not reproduce")
    else:
        ledger.write_bytes(gzip.compress(compact(detail) + b"\n", mtime=0))
        output.write_bytes(compact({"evidence": summary, "runtime": runtime}) + b"\n")


if __name__ == "__main__":
    main()

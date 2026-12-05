"""Match the two fixed 198 readings at the use at 348 before scoring lower removals."""
import argparse
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Glucose4, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "intervention"
OLD = ROOT / "experiments/LOWER-AND-REPEAT-20261204-001/LOWER-AND-REPEAT-20261204-001-E001_two_tests/lower"
sys.path.insert(0, str(OLD))
import comparator as inherited
sys.path.pop(0)

SOURCE = next((ROOT / "artifacts/FOLLOW-HOLDER-30-20261204-001").glob("*/stream/terminal.json"))
HIST_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
SUPPORT = (10, 11, 12, 18)
TARGETS = (0x003a53f, 0x7fc5ac0)
HOLDER, A, B = 30, 44, 74
WORDS = tuple("".join(w) for w in product("01", repeat=3))
MIXED = WORDS[1:-1]
ORDERS = ("descending", "ascending", "full")
CONTEXTS = ("full raw pre-use", "raw non-holder births")
REFEREE = inherited.archived("SECOND-BINDING-20261203-001", "referee.py")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    value = json.loads(json.dumps(value))
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(read(path) == value, f"replay disagrees with {path}")
    else:
        with path.open("x") as out:
            json.dump(value, out, indent=2)
            out.write("\n")


def phase_bits(sign):
    return [inherited.bits(x, (TARGETS[sign] >> x) & 1) for x in SUPPORT]


def physical_tables(laws, q):
    ports = (q, A, B)
    with Glucose4(bootstrap_with=inherited.clauses(laws)) as solver:
        return [[w for w in WORDS if solver.solve(assumptions=[
            *phase_bits(j), *(inherited.bits(x, bit == "1") for x, bit in zip(ports, w))])]
                for j in (0, 1)]


BEFORE = [[w for w in WORDS if w[0] == str(j)] for j in (0, 1)]
AFTER = [[w for w in MIXED if w[0] == str(j)] for j in (0, 1)]


def funded_options(context, new, q, previous):
    """Use the previous sponsor order, with only the real holder replaced by q."""
    stage = context + new
    upper = tuple(sorted((q, A, B)))
    if inherited.held_pairs(stage, upper):
        yield "existing held pair", [], None
        return
    old_join = {HOLDER, A, B}
    archived = [(i, t) for i, t in enumerate(previous, 1) if len(set(t) & old_join) == 2]
    require(archived, "the actual join had no earlier sponsor")
    first_index, initial = archived[0]
    replace = lambda names: tuple(sorted(q if x == HOLDER else x for x in names))
    pair = replace(set(initial) & old_join)
    fresh = max(inherited.members(stage + [upper])) + 1
    yield "earliest real sponsor with holder replaced", [replace(initial)], {"birth": first_index, "law": initial}
    yield "one fresh third on the same pair", [tuple(sorted((*pair, fresh)))], {"sponsoring_pair": pair}
    a, b = pair
    companions = sorted({x for knot in stage if a in knot for x in knot} - {a, b})
    trials = []
    for companion in companions:
        one = tuple(sorted((a, companion, fresh)))
        two = tuple(sorted((*pair, fresh)))
        tested = []
        for added in ([one], [one, two], [one, two, upper]):
            verdict = inherited.whole_gate(stage + added)
            tested.append(verdict)
            if not verdict["passes"]:
                break
        trials.append({"companion": companion, "gates_in_order": tested})
        if len(tested) == 3 and all(g["passes"] for g in tested):
            yield "first legal paid two-birth anchor", [one, two], {"sponsoring_pair": pair, "trials": trials}
            break
    else:
        yield "no legal paid two-birth anchor", None, {"sponsoring_pair": pair, "trials": trials}
    for index, knot in archived[1:]:
        yield "later relabelled real sponsor", [replace(knot)], {"birth": index, "law": knot}


def guards_for(guards, cut):
    return [(-g if i in cut else g) for i, g in enumerate(guards)]


def guarded_base(base, top):
    guards = tuple(top + 1 + i for i in range(len(base)))
    cnf = [(-g, *clause) for g, knot in zip(guards, base) for clause in inherited.clauses([knot])]
    return guards, cnf


def match_states(base, extra, upper, q, actual, old_width, reference, raw_pre):
    """Both scopes are checked. All 156 raw values, even physical 30, are pinned in the whole test."""
    width = max(inherited.members(base + extra + [upper])) + 1
    guards, lower = guarded_base(base, width)
    cnf = lower + list(inherited.clauses(extra))
    saved = []
    with Minisat22(bootstrap_with=cnf) as before, Minisat22(bootstrap_with=cnf + list(inherited.clauses([upper]))) as after:
        for witness in actual["release_witnesses"]:
            cut = tuple(witness["deleted_start_indices"])
            sign = witness["bin_index"]
            state = int(witness["actual_state_hex"], 16)
            ref = int(witness["reference_state_hex"], 16)
            require(inherited.contains(ref, reference) and all((state >> x & 1) == (ref >> x & 1) ==
                    (TARGETS[sign] >> x & 1) for x in SUPPORT) and ref >> HOLDER & 1 == sign
                    and state >> HOLDER & 1 == 1 - sign and state >> A & 1 == state >> B & 1 == sign,
                    "incorrect actual/reference release alignment")
            orig = [k for i, k in enumerate(base) if i not in cut]
            require(inherited.contains(state, orig + raw_pre + [(HOLDER, A, B)]), "real release fails raw law replay")
            requests = {"whole": [inherited.bits(x, state >> x & 1) for x in range(old_width)],
                        "support_and_other_ports": phase_bits(sign) + [inherited.bits(A, sign), inherited.bits(B, sign)]}
            row = {"deleted_start_indices": cut, "bin_index": sign, "equal_word": str(sign) * 3,
                   "actual_state_hex": witness["actual_state_hex"], "reference_state_hex": witness["reference_state_hex"]}
            switches = guards_for(guards, cut)
            for coverage, pins in requests.items():
                fixed = switches + pins + [inherited.bits(q, sign)]
                present = before.solve(assumptions=fixed)
                forbidden = not after.solve(assumptions=fixed)
                item = {"before_extends": present, "after_excludes": forbidden}
                if present:
                    extension = inherited.decode_state(before.get_model(), width)
                    require(inherited.contains(extension, orig + extra) and (extension >> q & 1) == sign,
                            "bad private pre-use extension")
                    if coverage == "whole":
                        require((extension & ((1 << old_width) - 1)) == state,
                                "private extension changed a real coordinate")
                    item["extension_hex"] = hex(extension)
                row[coverage] = item
            saved.append(row)
    return saved


def measured_lower_panel(base, extra, upper, q, reference):
    """Run this only after accepting the comparator from non-score matching conditions."""
    current_width = max(inherited.members(base + extra + [upper])) + 1
    r_width = max(inherited.members(reference)) + 1
    shared = set(SUPPORT)
    right = [x if x in shared else current_width + x for x in range(r_width)]
    reference_copy = [tuple(right[x] for x in knot) for knot in reference]
    top = max(current_width, max(right) + 1)
    guards, lower = guarded_base(base, top)
    cnf = lower + list(inherited.clauses(extra + [upper] + reference_copy))
    singles = [set(), set()]
    minimal_pairs = [[], []]
    rows = []
    with Minisat22(bootstrap_with=cnf) as solver:
        for size in (1, 2):
            for cut in combinations(range(len(base)), size):
                outcome = []
                switches = guards_for(guards, cut)
                for sign in (0, 1):
                    pinned = phase_bits(sign) + [inherited.bits(x, sign) for x in (right[HOLDER], A, B)]
                    ok = solver.solve(assumptions=switches + pinned)
                    containing = sorted(set(cut) & singles[sign]) if size == 2 else []
                    require(ok or not containing, "a superset lost a singleton release")
                    observation = {"equal_word": str(sign) * 3, "released": ok,
                                   "included_releasing_singletons": containing}
                    if ok:
                        model = solver.get_model()
                        state = inherited.decode_state(model, current_width)
                        true = {v - 1 for v in model if v > 0}
                        ref = sum(1 << i for i, v in enumerate(right) if v in true)
                        violations = [i for i, law in enumerate(base) if not inherited.contains(state, [law])]
                        require(set(violations) <= set(cut) and inherited.contains(state, extra + [upper])
                                and inherited.contains(ref, reference) and state >> q & 1 == 1 - sign,
                                "private deleted-state certificate fails")
                        if size == 1:
                            singles[sign].add(cut[0])
                        elif not containing:
                            require(violations == list(cut), "minimal releasing pair fails to violate both laws")
                            minimal_pairs[sign].append(cut)
                        observation.update(state_hex=hex(state), reference_state_hex=hex(ref),
                                           violated_start_indices=violations)
                    outcome.append(observation)
                require(outcome[0]["released"] == outcome[1]["released"], "global complementation mismatch")
                rows.append({"deleted_start_indices": cut, "signed_checks": outcome})
    require(len(rows) == 561 and len(base) == 33, "wrong lower-panel denominator")
    return {"singletons_by_sign": [sorted(items) for items in singles],
            "inclusion_minimal_pairs_by_sign": minimal_pairs,
            "releasing_unordered_pairs_by_sign": [sum(r["signed_checks"][i]["released"] for r in rows
                                                      if len(r["deleted_start_indices"]) == 2) for i in (0, 1)],
            "single_law_count": len(base), "pair_count": len(rows) - len(base), "rows": rows}


def unpack():
    source = SOURCE.read_bytes()
    require(sha256(source).hexdigest() == HIST_SHA, "wrong sealed history")
    record = json.loads(source)
    base = [tuple(k) for k in record["base"]]
    prev = [tuple(k) for k in record["births"][:347]]
    require(len(base) == 33 and tuple(record["births"][347]) == (HOLDER, A, B), "wrong use")
    old_width = max(inherited.members(base + prev)) + 1
    require(inherited.members(base + prev) == set(range(old_width)) and old_width == 156, "wrong raw names")
    return base, prev, old_width


def inspect_control(base, context, ages, core, funding, actual):
    """Accept on written gates and boundary/extension equality, before looking at any private deletion score."""
    previous, reference, old_width = ages
    structures = [tuple(k) for k in core["private_laws"]]
    q = core["q"]
    added = context[len(base):] + structures + funding
    pre = base + added
    upper = tuple(sorted((q, A, B)))
    post = pre + [upper]
    require(q >= old_width and sorted(inherited.members(structures) & set(range(old_width))) ==
            sorted(inherited.members(structures) & set(SUPPORT)), "unexpected raw identity shared by the private reading")
    identity = {
        "pre_use_sha256": inherited.digest(pre), "post_use_sha256": inherited.digest(post), "q": q,
        "private_upper_knot": upper, "physical_output": HOLDER, "raw_other_operands": [A, B],
        "active_old_names": sorted(x for x in inherited.members(pre) if x < old_width),
        "inactive_old_names": sorted(set(range(old_width)) - inherited.members(pre)),
    }
    if len(post) != len(set(post)):
        return {**identity, "matched": False, "reason": "a comparator law is duplicated"}
    if not {A, B} <= inherited.members(pre) or not inherited.held_pairs(pre, upper):
        return {**identity, "matched": False, "reason": "an old raw operand or final held pair is unavailable"}
    identity["held_upper_pairs"] = inherited.held_pairs(pre, upper)
    gates = {key: inherited.whole_gate(knots) for key, knots in (("before", pre), ("after", post))}
    identity["whole_gates"] = gates
    if not all(g["passes"] for g in gates.values()):
        return {**identity, "matched": False, "reason": "a whole-stage gate fails"}
    end = REFEREE.endpoint_gate(tuple(post))
    require(end["passes"], "two independent whole-stage checkers disagree")
    prefixes = REFEREE.certified_prefixes(tuple(base), tuple(added + [upper]), end)
    identity.update(independent_terminal_gate=end, written_prefixes=prefixes)
    if prefixes["prefixes_certified"] != len(added) + 1:
        return {**identity, "matched": False, "reason": "a written prefix fails"}
    conditional = {"before": physical_tables(pre, q), "after": physical_tables(post, q)}
    ordinary_before = inherited.project(pre, (q, A, B))
    ordinary_after = inherited.project(post, (q, A, B))
    identity.update(conditional_tables=conditional, unrestricted_tables={"before": ordinary_before, "after": ordinary_after})
    if not (conditional["before"] == BEFORE and conditional["after"] == AFTER and
            ordinary_before == WORDS and ordinary_after == MIXED):
        return {**identity, "matched": False, "reason": "conditioned or unrestricted three-place tables differ"}
    # On each bin the independent reference is constant. Directly reconstruct
    # the substituted projection as well as recording the literal q projection.
    right = [x if x in SUPPORT else max(inherited.members(post)) + 1 + x
             for x in range(max(inherited.members(reference)) + 1)]
    copied = [tuple(right[x] for x in law) for law in reference]
    identity["substituted_tables"] = {"before": physical_tables(pre + copied, right[HOLDER]),
                                      "after": physical_tables(post + copied, right[HOLDER])}
    if identity["substituted_tables"] != conditional:
        return {**identity, "matched": False, "reason": "substituted and literal private readouts disagree"}
    identity["canonical_projected_knot"] = REFEREE._canonical_check(ordinary_after)
    cases = match_states(base, added, upper, q, actual, old_width, reference, previous)
    identity["whole_and_reduced_release_witnesses"] = cases
    missing = [r for r in cases if not all(r[k]["before_extends"] and r[k]["after_excludes"]
                                            for k in ("whole", "support_and_other_ports"))]
    if missing:
        return {**identity, "matched": False, "reason": "private prefix or join changes a real release",
                "failed_release_count": len(missing)}
    return {**identity, "matched": True, "reason": "complete registered non-score matching conditions passed"}


def run_phase(source_age, actual, base, previous, old_width):
    prior = base + previous
    reference = base + previous[:198]
    seen = set()
    trials = []
    cores_root = OUT / "cores"
    for label in CONTEXTS:
        context = prior if label == CONTEXTS[0] else base + [k for k in previous if HOLDER not in k]
        for order in ORDERS:
            corefile = cores_root / f"core-{source_age}-{order}.json"
            core = read(corefile)
            require(core["source_age"] == source_age and core["order"] == order and core["standalone_holder_masks"] == [1, 2],
                    "wrong core source or scoped function")
            summary = {"source_age": source_age, "core_order": order, "raw_context": label,
                       "core_file": str(corefile.relative_to(OUT)), "core_sha256": sha256(corefile.read_bytes()).hexdigest()}
            if core["duplicate_of"] is not None or not core["structural_eligible"]:
                trials.append({**summary, "matched": False, "reason": "duplicate core or failed literal/repeated-pair gate",
                               "literal_lower_hits": core["literal_lower_hits"], "duplicate_of": core["duplicate_of"],
                               "repeated_fresh_pairs": len(core["repeated_fresh_pairs"])})
                continue
            q = core["q"]
            copies = list(map(tuple, core["private_laws"]))
            for mode, funding, details in funded_options(context, copies, q, previous):
                trial = {**summary, "funding": mode, "funding_laws": funding, "funding_source": details}
                if funding is None:
                    trials.append({**trial, "matched": False, "reason": "no warranted two-step anchor"})
                    continue
                signature = tuple(context + copies + funding + [tuple(sorted((q, A, B)))])
                if signature in seen:
                    trials.append({**trial, "matched": False, "reason": "identical previously tested roster"})
                    continue
                seen.add(signature)
                checked = inspect_control(base, context, (previous, reference, old_width), core, funding, actual)
                trial.update(checked)
                number = len(trials) + 1
                file = OUT / "arms" / f"{source_age}-{number:03d}.json"
                save(file, trial)
                trials.append({"source_age": source_age, "core_order": order, "raw_context": label, "funding": mode,
                               "matched": trial["matched"], "reason": trial["reason"], "file": str(file.relative_to(OUT))})
                print(source_age, number, label, order, mode, trial["reason"], flush=True)
                if trial["matched"]:
                    # The matched receipt is written before the registered lower panel is read.
                    chosen = {"source_age": source_age, "ordinal": number, "core_file": summary["core_file"],
                              "arm_file": str(file.relative_to(OUT)), "context": label, "sponsor": mode,
                              "arm_sha256": sha256(file.read_bytes()).hexdigest()}
                    save(OUT / "selected_private.json", chosen)
                    upper = tuple(sorted((q, A, B)))
                    added = context[len(base):] + copies + funding
                    panel = measured_lower_panel(base, added, upper, q, reference)
                    save(OUT / "private_deletions.json", panel)
                    return {"source_age": source_age, "matched": True, "selected": chosen, "trials": trials,
                            "singletons_by_sign": panel["singletons_by_sign"],
                            "inclusion_minimal_pairs_by_sign": panel["inclusion_minimal_pairs_by_sign"],
                            "releasing_unordered_pairs_by_sign": panel["releasing_unordered_pairs_by_sign"],
                            "signed_actual_releases_wholly_preserved": len(trial["whole_and_reduced_release_witnesses"])}
    return {"source_age": source_age, "matched": False, "trials": trials}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-age", type=int, choices=(198, 347), required=True)
    args = parser.parse_args()
    if args.source_age == 347:
        require(not read(OUT / "private-198.json")["matched"], "347 fallback requires complete failure of the 198 source")
    base, previous, width = unpack()
    actual = read(OUT / "actual.json")
    require(actual["support"] == list(SUPPORT) and len(actual["cut_rows"]) == 561
            and isinstance(actual["release_witnesses"], list), "incorrect source support or missing lower rows")
    start = perf_counter()
    result = run_phase(args.source_age, actual, base, previous, width)
    phase = OUT / f"private-{args.source_age}.json"
    save(phase, result)
    if result["matched"] or args.source_age == 347:
        examined = [read(OUT / "private-198.json")]
        if args.source_age == 347:
            examined.append(result)
        save(OUT / "private.json", {"history_sha256": HIST_SHA, "support": SUPPORT, "targets": list(map(hex, TARGETS)),
             "real_198_reference": True, "matched_before_scoring_private_releases": result["matched"],
             "matched": result["matched"], "last_source_age_scored": args.source_age, "source_phases": examined,
             "private_scores": "all 33 singles and 528 pairs" if result["matched"] else None})
    clock = OUT / f"private-{args.source_age}-timing.json"
    if not clock.exists():
        save(clock, {"seconds": round(perf_counter() - start, 6)})
    print("phase", args.source_age, "matched", result["matched"], flush=True)


if __name__ == "__main__":
    main()

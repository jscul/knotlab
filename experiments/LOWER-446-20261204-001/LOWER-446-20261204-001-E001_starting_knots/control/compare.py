"""Match the private source and sponsor before scoring any of its 33 lower omissions."""
from hashlib import sha256
from itertools import combinations, product
import argparse
import json
from pathlib import Path
import sys

from pysat.solvers import Glucose4, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FAMILY = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name
OUT = FAMILY / "control"
OLD = next((ROOT / "experiments/LOWER-AND-REPEAT-20261204-001").glob("*/lower"))
sys.path.insert(0, str(OLD))
import comparator as native
sys.path.pop(0)
REFEREE = native.archived("SECOND-BINDING-20261203-001", "referee.py")
HISTORY = next((ROOT / "artifacts/FOLLOW-HOLDER-30-20261204-001").glob("*/stream/terminal.json"))
HISTORY_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
SELECTION_SHA = "ba9b978a76eb521039b6ae985148e05c0b13e1a2f6e22ff9924fed5923df057b"
TARGETS = ((0x003e73f, 1), (0x7fc18c0, 0))
RAW_JOIN = (75, 156, 157)
WORDS = tuple("".join(x) for x in product("01", repeat=3))
MIXED = WORDS[1:-1]


def load(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected sealed input: {path}")
    return json.loads(raw)


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, indent=2) + "\n"
    if path.exists():
        if json.loads(path.read_bytes()) != json.loads(payload):
            raise ValueError(f"Replay differs from {path}")
    else:
        with path.open("x") as out:
            out.write(payload)


def pins_on(names, model):
    return [native.bits(v, (model >> v) & 1) for v in names]


def reference_copy(reference, support, first):
    new = {v: v if v in support else first + v for v in native.members(reference)}
    return [tuple(new[v] for v in law) for law in reference], new[157]


def signed_tables(laws, holder, support):
    ports = (holder, 75, 156)
    with Glucose4(bootstrap_with=native.clauses(laws)) as sat:
        return [[w for w in WORDS if sat.solve(assumptions=pins_on(support, target)
                 + [native.bits(v, b == "1") for v, b in zip(ports, w)])] for target, _ in TARGETS]


def switched_solver(base, rest, upper=()):
    stage = base + rest + list(upper)
    top = max(native.members(stage)) + 1
    flags = [top + 1 + k for k in range(len(base))]
    lower = [(-flag, *c) for flag, law in zip(flags, base) for c in native.clauses([law])]
    return Minisat22(bootstrap_with=lower + list(native.clauses(rest + list(upper)))), flags


def cut_at(flags, index):
    return [-v if j == index else v for j, v in enumerate(flags)]


def sponsor_offers(stage, raw_before, q, upper):
    pair = tuple(sorted((75, q)))
    if native.held_pairs(stage, upper):
        yield "pre-existing", [], None
    if (75, 104) in native.held_pairs(stage, (75, 104, q)):
        yield "translated 351", [(75, 104, q)], 104
    fresh = max(native.members(stage + [upper])) + 1
    real_companions = sorted({v for law in raw_before if 75 in law for v in law if v != 75})
    for c in real_companions:
        yield "paid two-step", [tuple(sorted((75, c, fresh))), tuple(sorted((*pair, fresh)))], c
    yield "single fresh third", [tuple(sorted((*pair, fresh)))], None


def source_funding(raw, copied, source_indices):
    known = native.members(raw)
    pairs = {pair for law in raw for pair in combinations(law, 2)}
    original_pairs = pairs.copy()
    rows = []
    for i, law in zip(source_indices, copied, strict=True):
        partners = tuple(combinations(law, 2))
        held = [p for p in partners if p in pairs]
        fresh = sorted(set(law) - known)
        rows.append({"source_index": i, "law": law, "held_pairs_before": held, "fresh_names": fresh,
                     "funded_with_next_fresh_rule": bool(held) and (not fresh or fresh == [max(known) + 1])})
        known.update(law)
        pairs.update(partners)
    # This test is even more permissive than the published order: allow any
    # reordering and waive fresh-name numbering, retaining the same fixed laws.
    pairs = original_pairs
    todo = list(zip(source_indices, copied, strict=True))
    while True:
        can_add = [(i, law) for i, law in todo if any(p in pairs for p in combinations(law, 2))]
        if not can_add:
            break
        pairs.update(p for _, law in can_add for p in combinations(law, 2))
        todo = [row for row in todo if row not in can_add]
    return {"rows": rows, "total": len(rows), "already_held_pair_in_recorded_order": sum(bool(r["held_pairs_before"]) for r in rows),
            "funded_and_fresh_name_order_in_recorded_order": sum(r["funded_with_next_fresh_rule"] for r in rows),
            "cannot_be_paid_even_reordering_these_source_laws": [i for i, _ in todo]}


def universal_sponsor(kind, actual_base, actual_births, support):
    """The private source is fully disjoint on a bin except its fixed S.

    With real 75=156=t, the private source permits q=t. A fresh sponsor h=1-t
    works for every real c. The translated sponsor works iff raw 104=1-t.
    """
    if kind != "translated 351":
        return {"passes": True, "argument": (
            "No new sponsor law." if kind == "pre-existing" else
            "Set the fresh sponsor third to 1-t. The sponsored pair has 75=q=t. "
            "If a first paid law (75,c,h) was used, it is mixed for either value of the actual c.")}
    checks = 0
    sat, flags = switched_solver(actual_base, actual_births)
    with sat:
        for i in range(len(actual_base)):
            for target, t in TARGETS:
                pins = [*cut_at(flags, i), *pins_on(support, target),
                        *(native.bits(v, t) for v in (75, 104, 156)), native.bits(157, 1 - t)]
                checks += 1
                if sat.solve(assumptions=pins):
                    width = max(native.members(actual_base + actual_births)) + 1
                    raw = native.decode_state(sat.get_model(), width)
                    keep = [law for j, law in enumerate(actual_base) if j != i]
                    assert native.contains(raw, keep + actual_births) and not native.contains(raw, [actual_base[i]])
                    return {"passes": False, "cut_index": i, "t": t, "raw_state_hex": hex(raw),
                            "tested_bins": checks, "reason": "An actual release has 75=104=q=t at the translated sponsor."}
    return {"passes": True, "tested_bins": checks, "argument": "No actual released state has raw 104=t; "
            "with 75=q=t the translated sponsor therefore always extends."}


def match_models(base, extra, upper, q, support, reference, previous, width, witnesses):
    before, flags = switched_solver(base, extra)
    after, after_flags = switched_solver(base, extra, [upper])
    outcomes = []
    with before, after:
        for index, bin_index, raw, ref in witnesses:
            target, t = TARGETS[bin_index]
            fixed = pins_on(range(width), raw)
            actual_lower = [law for i, law in enumerate(base) if i != index]
            assert native.contains(raw, actual_lower + previous + [RAW_JOIN]) and not native.contains(raw, [base[index]])
            assert native.contains(ref, reference) and ((ref >> 157) & 1) == t
            assert all(((raw ^ ref) >> x & 1) == ((ref ^ target) >> x & 1) == 0 for x in support)
            assert all(((raw >> x) & 1) == t for x in (75, 156)) and ((raw >> 157) & 1) == 1 - t
            present = before.solve(assumptions=cut_at(flags, index) + fixed + [native.bits(q, t)])
            item = {"cut_index": index, "bin_index": bin_index, "t": t,
                    "raw_hex": hex(raw), "reference_hex": hex(ref), "pre_at_q_t": present}
            if present:
                n = max(native.members(base + extra)) + 1
                extended = native.decode_state(before.get_model(), n)
                assert extended & ((1 << width) - 1) == raw and native.contains(extended, actual_lower + extra)
                item["extended_hex"] = hex(extended)
            item["post_with_q_free"] = after.solve(assumptions=cut_at(after_flags, index) + fixed)
            outcomes.append(item)
    return outcomes


def inspect_arm(base, context, additions, kind, funding, companion, core, support, births, width, witnesses):
    q = core["q"]
    upper = tuple(sorted((75, 156, q)))
    stage = base + context + additions
    ledger = []
    for knot in funding + [upper]:
        held = native.held_pairs(stage, knot)
        ledger.append({"law": knot, "held_pairs_before": held})
        if knot in stage:
            return {"matched": False, "reason": "duplicate law", "ledger": ledger}
        stage = stage + [knot]
    assert ledger[-1]["held_pairs_before"] and all(v in native.members(stage[:-1]) for v in (75, 156))
    if kind != "single fresh third":
        assert all(x["held_pairs_before"] for x in ledger)
    reference = base + births[:397]
    extra = context + additions + funding
    details = {"sponsor_kind": kind, "actual_companion": companion, "sponsor_laws": funding, "ledger": ledger,
               "all_sponsor_offers_funded": all(x["held_pairs_before"] for x in ledger),
               "q": q, "upper": upper, "pre_sha256": native.digest(stage[:-1]), "post_sha256": native.digest(stage)}
    # A missing extension is a decisive defect irrespective of any whole-stage gate.
    universal = universal_sponsor(kind, base, births, support)
    details["all_actual_release_states"] = universal
    if not universal["passes"]:
        return {**details, "matched": False, "reason": "universal release-state matching fails"}
    raw_tables = {"before": native.project(stage[:-1], (q, 75, 156)), "after": native.project(stage, (q, 75, 156))}
    lit_tables = {"before": signed_tables(stage[:-1], q, support), "after": signed_tables(stage, q, support)}
    mirror, r = reference_copy(reference, support, max(native.members(stage)) + 1)
    sub_tables = {"before": signed_tables(stage[:-1] + mirror, r, support),
                  "after": signed_tables(stage + mirror, r, support)}
    expected = {k: [[w for w in words if int(w[0]) == t] for _, t in TARGETS]
                for k, words in (("before", WORDS), ("after", MIXED))}
    details.update(unrestricted=raw_tables, literal_signed=lit_tables, substituted_signed=sub_tables)
    if raw_tables != {"before": WORDS, "after": MIXED} or lit_tables != expected or sub_tables != expected:
        return {**details, "matched": False, "reason": "unrestricted or same-bin tables differ from the real binding"}
    models = match_models(base, extra, upper, q, support, reference, births[:-1], width, witnesses)
    details["same_cut_complete_states"] = models
    if any(not x["pre_at_q_t"] or x["post_with_q_free"] for x in models):
        return {**details, "matched": False, "reason": "complete same-cut real assignments fail the private comparison"}
    for key, laws in (("before", stage[:-1]), ("after", stage)):
        verdict = native.whole_gate(laws)
        details[f"whole_{key}"] = verdict
        if not verdict["passes"]:
            return {**details, "matched": False, "reason": f"whole-stage gate fails {key} the final join"}
    endpoint = REFEREE.endpoint_gate(tuple(stage))
    assert endpoint["passes"]
    prefixes = REFEREE.certified_prefixes(tuple(base), tuple(extra + [upper]), endpoint)
    details.update(independent_whole_after=endpoint, all_written_prefixes=prefixes)
    if prefixes["prefixes_certified"] != len(extra) + 1:
        return {**details, "matched": False, "reason": "an earlier written prefix is unfaithful"}
    details["constructed_source_funding"] = source_funding(base + context, additions, core["source_indices"])
    details["canonical_after"] = REFEREE._canonical_check(MIXED)
    return {**details, "matched": True, "reason": "all construction criteria passed before private scoring"}


def deletion_panel(base, extra, upper, q, support, reference):
    pre = base + extra
    width = max(native.members(pre + [upper])) + 1
    mirror, r = reference_copy(reference, support, width)
    sat, flags = switched_solver(base, extra + [upper] + mirror)
    results = []
    with sat:
        for i, law in enumerate(base):
            signs = []
            for target, t in TARGETS:
                fixed = cut_at(flags, i) + pins_on(support, target)
                feasible = []
                positive = None
                for w in WORDS:
                    measured = [native.bits(v, b == "1") for v, b in zip((r, 75, 156), w)]
                    if sat.solve(assumptions=fixed + measured):
                        feasible.append(w)
                        if w == str(t) * 3:
                            # The private q and the physical 157 were both left free.
                            values = sat.get_model()
                            state = native.decode_state(values, width)
                            positives = {v - 1 for v in values if v > 0}
                            ref = sum(1 << x for x in native.members(reference)
                                      if (x if x in support else width + x) in positives)
                            cut = [k for j, k in enumerate(base) if j != i]
                            assert native.contains(state, cut + extra + [upper]) and native.contains(ref, reference)
                            assert not native.contains(state, [law]) and ((state >> q) & 1) == 1 - t
                            positive = {"state_hex": hex(state), "reference_hex": hex(ref)}
                normal = {w for w in MIXED if int(w[0]) == t}
                assert normal <= set(feasible) <= normal | {str(t) * 3}
                signs.append({"t": t, "equal_returned": positive is not None, "substituted_triples": feasible,
                              "returned_state": positive})
            assert signs[0]["equal_returned"] == signs[1]["equal_returned"]
            results.append({"deleted_start_index": i, "knot": law, "bins": signs})
    assert len(results) == 33
    return {"readout": ["independent reference 157", 75, 156], "q_and_physical_157_pinned": False,
            "omitted_only_actual_starting_knots": 33,
            "number_of_releasing_knots": sum(row["bins"][0]["equal_returned"] for row in results),
            "rows": results}


def qualify(base, births, support, core_index, witnesses):
    width = max(native.members(base + births)) + 1
    assert len(base) == 33 and len(births) == 446 and births[-1] == RAW_JOIN
    assert births[207] == (75, 80, 104) and births[350] == (75, 104, 157)
    contexts = (("full raw 445", births[:-1]),
                ("raw 445 without laws containing physical 157", [k for k in births[:-1] if 157 not in k]))
    candidate_order = []
    attempts = 0
    for context_name, context in contexts:
        for descriptor in core_index["orders"]:
            historical = OUT / "cores" / descriptor["file"]
            core = load(historical, descriptor["sha256"])
            assert core["support"] == list(support) and core["first_fresh"] == width
            assert core["source_digest"] == native.digest(base + births[:397])
            info = {"context": context_name, "order": core["order"], "core_file": descriptor["file"],
                    "core_sha256": descriptor["sha256"]}
            if core["duplicate_of"] is not None or not core["structural_eligible"]:
                candidate_order.append({**info, "reason": "duplicate core or failed structural prerequisites",
                                        "duplicate_of": core["duplicate_of"]})
                continue
            q = core["q"]
            private = list(map(tuple, core["private_laws"]))
            assert q >= width and core["q_component_repeated_pairs"]
            assert native.members(private) & set(range(width)) <= set(support)
            prefix = base + context + private
            if len(prefix) != len(set(prefix)):
                candidate_order.append({**info, "reason": "a copied law duplicates another law in the raw context"})
                continue
            # This same written stage is required before every sponsor in the
            # group. Its failure excludes all those alternatives simultaneously.
            common = native.whole_gate(prefix)
            if not common["passes"]:
                candidate_order.append({**info, "reason": "shared written pre-sponsor stage is unfaithful",
                                        "common_gate": common})
                continue
            upper = tuple(sorted((75, 156, q)))
            for kind, funding, c in sponsor_offers(prefix, base + context, q, upper):
                attempts += 1
                checked = inspect_arm(base, context, private, kind, funding, c, core, support, births, width, witnesses)
                path = OUT / "arms" / f"{attempts:03d}.json"
                save(path, {**info, **checked})
                row = {**info, "sponsor_kind": kind, "companion": c, "matched": checked["matched"],
                       "arm_file": str(path.relative_to(OUT)), "arm_sha256": sha256(path.read_bytes()).hexdigest(),
                       "reason": checked["reason"]}
                candidate_order.append(row)
                if checked["matched"]:
                    return {"matched": True, "selected": row, "candidate_order": candidate_order}
    return {"matched": False, "selected": None, "candidate_order": candidate_order}


def source_inputs():
    selection = load(FAMILY / "actual/selection.json", SELECTION_SHA)
    support = tuple(selection["support"])
    assert selection["qualified"] and selection["rank"] == 1
    assert selection["anchors"] == [w for w, _ in TARGETS]
    assert selection["licensed_signs"] == [t for _, t in TARGETS]
    assert support == (10, 11, 23, 24, 25, 26)
    expected = {key: [[w for w in roster if int(w[0]) == t] for _, t in TARGETS]
                for key, roster in (("before", WORDS), ("after", MIXED))}
    baseline = selection["selected_baseline"]
    assert all([r["words"] for r in baseline[key]] == value for key, value in expected.items())
    history = load(HISTORY, HISTORY_SHA)
    base = list(map(tuple, history["base"]))
    births = list(map(tuple, history["births"][:446]))
    assert native.digest(base + births[:397]) == selection["source_stage_sha256"]
    assert native.digest(base + births[:-1]) == selection["before_sha256"]
    return base, births, support


def run_scoring(base, births, support):
    receipt = json.loads((OUT / "selection.json").read_bytes())
    if not receipt["matched"]:
        raise ValueError("Private scores are untested because no comparator qualified.")
    chosen = receipt["selected"]
    arm = load(OUT / chosen["arm_file"], chosen["arm_sha256"])
    core = load(OUT / "cores" / chosen["core_file"], chosen["core_sha256"])
    assert arm["matched"] and arm["q"] == core["q"]
    raw = births[:-1] if chosen["context"] == "full raw 445" else [k for k in births[:-1] if 157 not in k]
    additions = raw + list(map(tuple, core["private_laws"])) + list(map(tuple, arm["sponsor_laws"]))
    upper = tuple(arm["upper"])
    assert native.digest(base + additions + [upper]) == arm["post_sha256"]
    scored = deletion_panel(base, additions, upper, core["q"], support, base + births[:397])
    save(OUT / "deletions.json", {"baseline_sha256": SELECTION_SHA, "arm_sha256": chosen["arm_sha256"],
                                 "actual_panel_sha256": receipt["actual_panel_sha256"], **scored})
    print("Matched control", len(scored["rows"]), "knots tested,", scored["number_of_releasing_knots"], "releases")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("match", "score"))
    args = parser.parse_args()
    base, births, support = source_inputs()
    if args.phase == "score":
        run_scoring(base, births, support)
        return
    actual_sha = "3888dabf5e9a3dea28c28163c3837006326f75ca404ab8c14bb6cbe92cb3df14"
    actual = load(FAMILY / "actual/deletions.json", actual_sha)
    assert actual["support"] == list(support) and actual["base"] == [list(k) for k in base]
    assert [r["deleted_start_indices"] for r in actual["cut_rows"]] == [[i] for i in range(len(base))]
    witnesses = [(r["deleted_start_indices"][0], r["bin_index"], int(r["actual_state_hex"], 16),
                  int(r["reference_state_hex"], 16)) for r in actual["release_witnesses"]]
    assert sum(sum(r["equal_word_allowed"]) for r in actual["cut_rows"]) == len(witnesses)
    roster_sha = "ab5d411975a62c02b7c71ae5906dd789fc98b1abc6cd29509b4d30e3cbf86f11"
    roster = load(OUT / "cores/roster-397.json", roster_sha)
    result = qualify(base, births, support, roster, witnesses)
    issued = {"source_cores_sha256": roster_sha, "baseline_sha256": SELECTION_SHA, "actual_panel_sha256": actual_sha,
              "actual_release_states_to_match": len(witnesses), "full_state_matching_empty": not witnesses,
              "actual_release_scope": "One actual input for each returning bin/cut; none returned in the issued panel.",
              **result}
    save(OUT / "selection.json", issued)
    print("Private selection", result["matched"], result["selected"])


if __name__ == "__main__":
    main()

"""Independent paid-history replay for a fixed M and the first repeated Q exclusion."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = ROOT / "research/DIRECT-DEEP-REUSE-20261205-001/independent_payments"
PRIOR_SEAL = "1892d54410f291b4dda81eb3b2bc5326ce3a0267"


@cache
def archived_checkers():
    for name in ("audit373", "issued373", "paired373"):
        path = PRIOR / f"{name}.py"
        committed = subprocess.check_output(["git", "show", f"{PRIOR_SEAL}:{path.relative_to(ROOT)}"], cwd=ROOT)
        if path.read_bytes() != committed:
            raise ValueError(f"The independent archive code changed: {path}")
    sys.path.insert(0, str(PRIOR))
    try:
        from issued373 import SourcePayments
        spec = spec_from_file_location("_paired_archived_referee", PRIOR / "paired373.py")
        archive = module_from_spec(spec)
        spec.loader.exec_module(archive)
    finally:
        sys.path.pop(0)
    return archive, SourcePayments


archive, SourcePayments = archived_checkers()
audit, exact, need, previous = archive.audit, archive.exact, archive.need, archive.previous


def source_states(stage, q, signs):
    with exact.Projection(stage) as view:
        samples = {word: view.witness(q, word) for word in signs}
    return {word: hex(value) if value is not None else None for word, value in samples.items()}


def fixed_k(base, births, m, q, signs):
    """Choose K using just the literal M omission on the accepted-birth clock."""
    bare = base + births[:m-1]
    states = source_states(bare, q, signs)
    need(all(s is not None for s in states.values()), "Omitting M at formation does not restore both source signs")
    rows = [{"birth": m, "source_states": states}]
    for age, law in enumerate(births[m:m+64], m+1):
        bare += (law,)
        states = source_states(bare, q, signs)
        rows.append({"birth": age, "source_states": states})
        observed = {s is not None for s in states.values()}
        need(len(observed) == 1, "Complementary source signs do not follow one another")
        if observed == {False}:
            return age, rows
    return None, rows


def double_liveness(base, births, m, k, q, signs):
    """Record each raw paired omission and the first subsequent Q re-exclusion."""
    both_removed = base + births[:m-1] + births[m:k-1]
    rows, first = [], None
    for age in range(k, len(births)+1):
        if age > k:
            both_removed += (births[age-1],)
        states = source_states(both_removed, q, signs)
        possible = {value is not None for value in states.values()}
        need(len(possible) == 1 and (age != k or possible == {True}), "The paired cut at K fails the two signs")
        live = next(iter(possible))
        if not live and first is None:
            first = {"birth": age, "previous": rows[-1]["states"], "after": states}
        need(first is None or not live, "A lost Q word unexpectedly reappears during monotonic growth")
        rows.append({"birth": age, "live": live, "states": states, "cut_digest": previous.stamp(both_removed)})
    return {"first_reexclusion": first, "prefixes": rows}


def original_payers(arm, laws, drawn):
    """Derive the old payer choices even when a prior gate disqualifies that arm."""
    schedule = []
    for law, real_pair in zip(laws, drawn, strict=True):
        width = 1 + max(exact.names(arm.bare))
        payment = audit.payment(arm.paid, arm.names(law), width + arm.offset, arm.names(real_pair))
        schedule.append(payment["chosen"])
        arm = arm.append(law)
    return schedule


def check_gate_failure(before, check):
    if check["reason"] != "gate":
        return None
    gate = check["gate"]
    q, word = gate["missing_triple"], gate["missing_word"]
    words = (word, word.translate(previous.FLIP))
    seen = source_states(before, q, words)
    impossible = source_states(before + (check["offer"],), q, words)
    need(all(value is not None for value in seen.values()) and all(value is None for value in impossible.values()),
         "The rejected whole-stage gate has no newly missing required pair of words")
    return {"triple": q, "before": seen, "after": impossible}


def replay_branch(arm, laws, drawn, payers, m, omit=None):
    proof, snapshots = [], {}
    for age, (law, public_pair, payer) in enumerate(zip(laws, drawn, payers, strict=True), m+1):
        if age == omit:
            need(max(law) < 1 + max(exact.names(arm.bare)), "K cannot be a birth of a fresh name")
            proof.append({"birth": age, "omitted_K": law, "actual_drawn_pair": public_pair, "fixed_payer": payer})
            snapshots[age] = arm
            continue
        width = 1 + max(exact.names(arm.bare))
        offer, actual = arm.names(law), arm.names(public_pair)
        if payer is None:
            funding = audit.payment(arm.paid, offer, width + arm.offset, actual)
            checked = {"offer": offer, "payer": payer, "funding": funding, "passes": False, "reason": "unpaid"}
        else:
            checked = audit.step(arm.paid, offer, width + arm.offset, payer)
        possible = checked["funding"]["all"]
        inverse = dict(zip(arm.names(range(width)), range(width), strict=True))
        aliases = [tuple(inverse[v] for v in pair) for pair in possible if all(v in inverse for v in pair)]
        row = {"birth": age, "physical_knot": law, "actual_drawn_pair": public_pair, "mapped_actual_drawn_pair": actual,
               "actual_pair_held": actual in possible, "actual_pair_used": checked["passes"] and payer == actual,
               "fixed_payer": payer, "physical_aliases": aliases, "paid_stage_before_sha256": previous.stamp(arm.paid),
               "check": checked}
        proof.append(row)
        if not checked["passes"]:
            return {"steps": proof, "first_failure": row | {"lost_required_words": check_gate_failure(arm.paid, checked)}}, snapshots
        arm = arm.append(law)
        snapshots[age] = arm
    return {"steps": proof, "first_failure": None}, snapshots


def comparison_histories(base, births, drawn, m, k, controls, j):
    suffix, actual = births[m:], drawn[m:]
    names = {"keep_M_K": "actual", "omit_M": "omit_M", "omit_D": "omit_starting"}
    if k is not None:
        names.update(omit_K="actual", omit_M_K="omit_M")
    frozen = {name: original_payers(start, suffix, actual) for name, start in controls.items()}
    private, snapshots = {}, {}
    for comparison, origin in names.items():
        skip = k if comparison in ("omit_K", "omit_M_K") else None
        private[comparison], snapshots[comparison] = replay_branch(controls[origin], suffix, actual, frozen[origin], m, skip)
    physical = base + births[:m]
    _, _, j_trace = archive.replay_actual_payers(physical, j, suffix, actual, m)
    j_path = {}
    for row, law in zip(j_trace["steps"], suffix):
        if not row["introducing_comparison"]["passes"]:
            break
        j = j.append(law)
        j_path[row["birth"]] = j
    for i in range(len(j_trace["steps"]), len(suffix)):
        stage = physical + suffix[:i]
        need(audit.step(stage, suffix[i], 1 + max(exact.names(stage)), actual[i])["passes"],
             "The physical history after comparison refusal fails its payer or whole-stage gate")
    private["omit_J"], snapshots["omit_J"] = j_trace, j_path
    return private, snapshots


def final_payers(histories, m, birth):
    rows = {}
    for name, history in histories.items():
        step = birth - m - 1
        row = history["steps"][step] if step < len(history["steps"]) else None
        if row is None:
            rows[name] = {"lawful": False, "held": None, "used": None}
        elif name == "omit_J":
            checked = row["introducing_comparison"]
            rows[name] = {"lawful": checked["passes"], "held": checked["payer"] in checked["funding"]["all"], "used": checked["passes"]}
        else:
            rows[name] = {"lawful": row["check"]["passes"], "held": row["actual_pair_held"], "used": row["actual_pair_used"]}
    return rows


def table_pair(raw, arm, axes, q, excluded, before):
    clauses = [[-bit for bit in exact.literals(q, word)] for word in excluded]
    allowed = audit.word_table(raw, axes)
    reimposed = audit.word_table(raw, axes, clauses)
    response = {"raw": allowed, "Q_reimposed": reimposed}
    if arm is not None:
        paid = arm.paid[:-1] if before else arm.paid
        private_q = [[-bit for bit in exact.literals(arm.names(q), word)] for word in excluded]
        private_axes = arm.names(axes)
        padded = audit.word_table(paid, private_axes)
        padded_reimposed = audit.word_table(paid, private_axes, private_q)
        need(tuple(allowed) == tuple(padded) and tuple(reimposed) == tuple(padded_reimposed),
             "Paid extensions change the target or Q-reimposed table")
        lifts = {bits: hex(arm.lift(int(state, 16))) for bits, state in allowed.items()}
        need(all(exact.read(int(lift, 16), private_axes) == bits and all(exact.mixed(int(lift, 16), law) for law in paid)
                 for bits, lift in lifts.items()), "A complete state changed during its paid lift")
        response.update(paid=padded, paid_Q_reimposed=padded_reimposed, lifted=lifts)
    return response


def read_endpoint(base, births, m, k, j, d, source, reading, histories, snapshots):
    """Verify six fixed cuts, complete signed states and the intact input identities."""
    age, axes = reading["birth"], tuple(reading["axes"])
    slot, signs = reading["slot"], tuple(reading["signs"])
    q, old = source["q"], source["forbidden"]
    need(0 < j < m < k < age <= len(births) and 0 <= d < len(base)
         and axes[:slot] + axes[slot+1:] == q[:slot] + q[slot+1:] and signs[0].translate(previous.FLIP) == signs[1],
         "The later reading does not use the fixed paired source and one scoped holder")
    written = births[:age]
    physical = base + written
    width = 1 + max(exact.names(physical))
    m_law, k_law, j_law, d_law = written[m-1], written[k-1], written[j-1], base[d]
    cuts = {"keep_M_K": (), "omit_M": (m_law,), "omit_K": (k_law,), "omit_M_K": (m_law, k_law),
            "omit_D": (d_law,), "omit_J": (j_law,)}
    comparisons = {}
    for name, erased in cuts.items():
        arm = snapshots[name].get(age)
        bare = tuple(law for law in physical if law not in erased)
        need(arm is None or arm.bare == bare, "A paid comparison changes a retained logical law")
        panel = {phase: {kind: table_pair(roster, arm, names, q, old, phase == "before")
                         for kind, names in (("target", axes), ("Q", q))}
                 for phase, roster in (("before", bare[:-1]), ("after", bare))}
        returned = {}
        target = panel["after"]["target"]
        for bits in signs:
            if bits not in target["raw"]:
                continue
            state = int(target["raw"][bits], 16)
            need(0 <= state < 1 << width and exact.read(state, axes) == bits
                 and all(exact.mixed(state, law) for law in bare), "A signed restoration is not a complete raw state")
            violates = [law for law in erased if not exact.mixed(state, law)]
            witness = {"raw": hex(state), "old_Q": exact.read(state, q), "bypass": bits in target["Q_reimposed"],
                       "violates_omissions": violates}
            if arm:
                mapped = arm.names(range(width))
                pins = exact.read(state, range(width))
                need(exact.read(arm.lift(state), mapped) == pins, "A signed lift changed a fixed real value")
                for roster in (arm.paid[:-1], arm.paid):
                    need(source_states(roster, mapped, (pins,))[pins] is not None, "A signed state lacks its paid extension")
                    for law in violates:
                        put_back = roster + (arm.names(law),)
                        need(source_states(put_back, mapped, (pins,))[pins] is None, "Reinstating an omitted law admits the same restored state")
                witness["paid"] = hex(arm.lift(state))
            returned[bits] = witness
        comparisons[name] = {**panel, "restored": returned}
    control = comparisons["keep_M_K"]
    before, after = (control[phase]["target"]["raw"] for phase in ("before", "after"))
    need(all(w in before and w not in after for w in signs), "The supplied signed loss is absent in the real history")
    expected = (tuple(before) == exact.ALL4 and tuple(w for w in exact.ALL4 if w not in after) == signs and exact.check_knot(after))
    if expected:
        exact.canonical_cli(tuple(after), slot)
    direct = axes[slot] in written[-1]
    counts = audit.exact_input_counts(physical[:-1], physical, 27, axes, signs, slot)
    survives = all(r["support"] == r["survives"] > 0 for r in counts.values())
    intact = snapshots["keep_M_K"].get(age)
    introduced = snapshots["omit_J"].get(age)
    if intact:
        need(counts == audit.exact_input_counts(intact.paid[:-1], intact.paid, 27, intact.names(axes), signs, slot),
             "The intact paid original-input set differs")
    if introduced:
        reinstate = (introduced.names(j_law),)
        need(counts == audit.exact_input_counts(introduced.paid[:-1] + reinstate, introduced.paid + reinstate,
                                                27, introduced.names(axes), signs, slot), "Reinstating J changes the exact original-input set")
    singles_exclude = all(not comparisons[name]["restored"] for name in ("omit_M", "omit_K"))
    strict = [name for name in ("omit_M_K", "omit_D", "omit_J") if set(comparisons[name]["restored"]) == set(signs)
              and all(not witness["bypass"] for witness in comparisons[name]["restored"].values())]
    if singles_exclude and "omit_M_K" in strict:
        need(all(set(witness["violates_omissions"]) == {m_law, k_law}
                 for witness in comparisons["omit_M_K"]["restored"].values()), "Each joint restoration must violate both source laws")
    final = final_payers(histories, m, age)
    paid = all(r["lawful"] and r["held"] and r["used"] for r in final.values())
    return {"birth": age, "axes": axes, "signs": signs, "holder": axes[slot], "direct": direct, "same_input_every": survives,
            "exact_16_to_14": expected, "single_cuts_exclude": singles_exclude, "strict_restorations": strict,
            "original_support": counts, "actual_payers_at_N": final, "comparisons": comparisons,
            "primary": direct and expected and survives and singles_exclude and len(strict) == 3 and paid}


def pilot():
    """Verify the refactored payment logic against the independently checked historical case."""
    began = perf_counter()
    base, births, drawn, controls, j, _, source, _ = archive.bind_inputs()
    m, expected_k, n = archive.M_AGE, archive.K_AGE, archive.N_AGE
    k, checks = fixed_k(base, births[:expected_k], m, source["q"], source["forbidden"])
    need(k == expected_k, "The independent first K does not match the archived choice")
    private, snapshots = comparison_histories(base, births, drawn, m, k, controls, j)
    final = final_payers(private, m, n)
    need(all(all(v.values()) for v in final.values()), "An archived payment or whole-stage gate failed before the known result")
    introduction = next(i for i, law in enumerate(births, 1) if law == source["j"])
    reading = {"birth": n, "axes": archive.AXES, "slot": archive.SLOT, "signs": archive.SIGNS}
    outcome = read_endpoint(base, births, m, k, introduction, base.index(source["d"]), source, reading, private, snapshots)
    need(outcome["primary"] and double_liveness(base, births, m, k, source["q"], source["forbidden"])["first_reexclusion"] is None,
         "The known paired-source replay fails exact restoration or loses liveness by its endpoint")
    bypass_reading = {"birth": 35, "axes": (28, 1, 6, 10), "slot": 0, "signs": ("0101", "1010")}
    bypass = read_endpoint(base, births, m, k, introduction, base.index(source["d"]), source, bypass_reading, private, snapshots)
    j_returns = bypass["comparisons"]["omit_J"]["restored"]
    need(bypass["direct"] and not bypass["primary"] and len(j_returns) == 2 and all(w["bypass"] for w in j_returns.values()),
         "The known direct J bypass is misclassified")
    return {"M": m, "K": k, "N": n, "inspected_K_prefixes": len(checks), "payment_at_N": final,
            "complete_restorations": outcome["comparisons"]["omit_M_K"]["restored"],
            "direct_bypass": {"birth": bypass["birth"], "originals": bypass["original_support"], "restored_via_J": j_returns},
            "seconds": perf_counter() - began}


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"]:
        raise SystemExit("Use audit374.py pilot to replay archived birth 99.")
    print(json.dumps(pilot(), indent=2))

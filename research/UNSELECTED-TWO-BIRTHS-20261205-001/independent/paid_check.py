"""Independently audit the chronological paid arms and fixed full states."""

from itertools import combinations

from replay import LOWER, Projection, literals, mixed, names, new_gate, read, require


SHARED = (3, 6, 22)
RAW_LIMIT = 33
MATCH = {"intact_on": "A", "cut13_on": "A", "intact_on_omit24": "C", "cut13_off": "L"}


def build_arms(base, births, first):
    source = base + births[:21]
    physical = base + births
    require(births[-1] == (5, 24, 30) and base[13] == LOWER, "Paid control changes the inherited source")
    private_map = {v: v for v in SHARED}
    for new, old in enumerate((v for v in names(source) if v not in SHARED), RAW_LIMIT):
        private_map[old] = new
    private = tuple(tuple(sorted(private_map[v] for v in k)) for k in source)
    holder = private_map[14]
    helper = max(private_map.values()) + 1
    ref_map = {v: v for v in SHARED}
    for new, old in enumerate((v for v in names(source) if v not in SHARED), helper + 1):
        ref_map[old] = new
    reference = tuple(tuple(sorted(ref_map[v] for v in k)) for k in source)
    roles = ((5, 24, helper), (5, holder, helper), (5, 24, holder))
    actual_names = set(names(physical + (first,)))
    require(set(names(private)).intersection(actual_names) == set(SHARED)
            and set(names(reference)).intersection(set(names(private)) | actual_names | {helper}) == set(SHARED)
            and max(actual_names) < RAW_LIMIT, "A real or reference distinction collides with a private distinction")
    real = {"A": physical + (first,), "C": physical,
            "L": base[:13] + base[14:] + births + (first,)}
    upper22 = births[:22]
    actual = {"intact": base + upper22, "cut13": base[:13] + base[14:] + upper22}
    stages = {}
    sponsors = {}
    for label, roster in actual.items():
        rosters = roster + private
        for offer, pair in zip(roles, ((5, 24), (5, helper), (5, 24)), strict=True):
            require(any(set(pair) <= set(k) for k in rosters), "An inherited sponsor has no chronological donor")
            sponsors[f"{label}:{offer}"] = new_gate(rosters, offer)
            require("missing_word" not in sponsors[f"{label}:{offer}"], "An inherited sponsor is no longer legal")
            rosters += (offer,)
        stages[f"{label}_off"] = rosters[:-1]
        stages[f"{label}_on"] = rosters
    return real, stages, reference, sponsors, holder, helper


def available(roster, offer):
    return {pair: [k for k in roster if set(pair) <= set(k)] for pair in combinations(offer, 2)
            if any(set(pair) <= set(k) for k in roster)}


def certify_extensions(real, controls, reference, second, reading, signs, index):
    """Two raw states with the same common values have the same extension status."""
    kept = reading[:index] + reading[index + 1 :]
    rows = []

    def check_case(raw_roster, labels, fixed_names, bits, add, expected):
        context = {label: controls[label] + add for label in labels}
        raw_laws = {label: tuple(k for k in roster if max(k) < RAW_LIMIT) for label, roster in context.items()}
        outside = {k for rules in raw_laws.values() for k in rules if k not in raw_roster}
        # An added real law can inspect names outside the private shared values.
        # Its variables join the signature so a representative decides its whole class.
        signature_names = tuple(sorted(set(SHARED) | {5, 24} | {v for k in outside for v in k}))
        with Projection(raw_roster) as original:
            signatures = original.table(signature_names, other=literals(fixed_names, bits))
        for label, roster in context.items():
            private_laws = tuple(k for k in roster if max(k) >= RAW_LIMIT)
            with Projection(private_laws + reference) as added:
                seen = {}
                for word, raw_state in signatures.items():
                    keep = read(raw_state, signature_names)
                    require(keep == word, "The fixed-state representative has a different signature")
                    shared = tuple(v for v in signature_names if v in names(private_laws + reference))
                    added_model = added.witness(shared, read(raw_state, shared))
                    raw_ok = all(mixed(raw_state, k) for k in raw_laws[label])
                    extends = raw_ok and added_model is not None
                    row = {"physical": hex(raw_state), "extends": extends}
                    if extends:
                        complete = raw_state | (added_model >> RAW_LIMIT << RAW_LIMIT)
                        require(all(mixed(complete, k) for k in roster + reference),
                                "The fixed raw model and independent reference do not withstand reassembly")
                        row["complete"] = hex(complete)
                    seen[word] = row
                rows.append({"control": label, "fixed_names": fixed_names, "word": bits, "added_births": add,
                             "signature_names": signature_names, "signatures": seen,
                             "passes": bool(seen) and all(row["extends"] == expected[label] for row in seen.values())})

    for sign in signs:
        for raw, off, on in (("C", "intact_on_omit24", "intact_on"), ("L", "cut13_off", "cut13_on")):
            check_case(real[raw] + (second,), (off, on), reading, sign, (second,), {off: True, on: False})
        relevant = sign[:index] + sign[index + 1 :]
        for added in ((), (second,)):
            labels = ("intact_on", "cut13_on")
            check_case(real["A"] + added, labels, kept, relevant, added, dict.fromkeys(labels, True))
    return rows


def qualify(base, births, first, second, first_pair, second_pair, reading, signs, slot):
    real, pre_first, reference, inherited, holder, helper = build_arms(base, births, first)
    first_payments = {label: available(roster, first) for label, roster in ({"A": real["C"]} | pre_first).items()}
    first_common = sorted(set.intersection(*(set(p) for p in first_payments.values())))
    first_gate = {label: new_gate(roster, first) for label, roster in pre_first.items()} if first_common else {}
    first_passes = bool(first_common) and all("missing_word" not in result for result in first_gate.values())
    result = {"private_holder": holder, "helper": helper, "inherited_sponsors": inherited,
              "first_paying_pairs": {label: list(found) for label, found in first_payments.items()},
              "first_gates": first_gate, "first_passes": first_passes, "first_actual_pair": first_pair,
              "first_selected_alias": first_common[0] if first_passes else None,
              "first_actual_pair_passes": first_passes and first_pair in first_common, "passes": False}
    if not first_passes:
        return result
    controls = {label: roster + (first,) for label, roster in pre_first.items()}
    controls["intact_on_omit24"] = pre_first["intact_on"]
    all_arms = {"A": real["A"], **controls}
    donors = {label: available(roster, second) for label, roster in all_arms.items()}
    payers = set.intersection(*(set(p) for p in donors.values()))
    common = sorted(payers)
    legal = {label: new_gate(roster, second) for label, roster in all_arms.items()} if common else {}
    passed = common and all("missing_word" not in gate for gate in legal.values())
    result.update(actual_pair=second_pair, selected_alias=common[0] if passed else None,
                  actual_pair_passes=bool(passed and second_pair in common), common_pairs=common,
                  second_gates=legal, real_cut_payers={label: list(available(real[label], second)) for label in ("C", "L")})
    if not passed:
        return result
    tables = {}
    for added in ((), (second,)):
        phase = "after" if added else "before"
        tables[phase] = {}
        for label, roster in (real | controls).items():
            with Projection(roster + added) as arms:
                tables[phase][label] = list(arms.table(reading))
    matches = all(arms[private] == arms[raw] for arms in tables.values() for private, raw in MATCH.items())
    contexts = certify_extensions(real, controls, reference, second, reading, signs, slot)
    result.update(tables=tables, tables_match=matches, complete_states=contexts,
                  passes=matches and all(r["passes"] for r in contexts))
    return result

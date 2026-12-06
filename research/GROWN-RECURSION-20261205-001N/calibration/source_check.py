"""Independently replay the selected R49 source using only sealed records."""

import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
J_SEAL = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
L_SEAL = "be77c53e887ec501e3e1d933c138d3fc07120c51"
DONOR_SEAL = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J = Path("artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected")
L = Path("artifacts/GROWN-RECURSION-20261205-001L/GROWN-RECURSION-20261205-001L-E001_free_marks")
ROLES = ("physical", "intact", "omit_M", "omit_D", "omit_J", "bare_R", "fresh_true", "fresh_null")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compact(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def digest(value):
    return sha256(compact(value)).hexdigest()


def sealed(seal, path, inputs):
    raw = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    inputs[str(path)] = {"seal": seal, "path": str(path), "sha256": sha256(raw).hexdigest()}
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def spelling(knot, payer, third):
    return tuple(knot), tuple(payer), third


def append_incidence(held, knot, index):
    for pair in combinations(knot, 2):
        held[pair].append(index)


def physical_prefix(origin, raw):
    """Rebuild the actual accepted sequence and every raw offer's available payer."""
    base = origin["base"]
    stage = list(map(tuple, base))
    names = {name for knot in stage for name in knot}
    require(names == set(range(27)), "Original names are not the sealed donor names")
    held = defaultdict(list)
    for index, knot in enumerate(stage):
        append_incidence(held, knot, index)
    prefixes, accepted = [tuple(stage)], []
    for index, row in enumerate(raw, 1):
        draw, age, paid, third, names_offered, verdict, reason = row
        knot, pair = tuple(names_offered), tuple(paid)
        require(draw == index and age == 1 + len(accepted) and pair in held
                and 0 <= third <= len(names) and tuple(sorted((*pair, third))) == knot,
                f"Raw offer {index} has no written payer or valid age/name spelling")
        repeated = len(set(knot)) != 3 or knot in stage
        require(verdict in ("accepted", "rejected", "repeat") and repeated == (verdict == "repeat"),
                f"Raw offer {index} has an inconsistent repeat disposition")
        if verdict != "accepted":
            continue
        event = origin["events"][age - 1]
        require((event["raw_draw"], event["birth"], event["held_pair"], event["third"],
                 event["knot"], event["verdict"], event["gate_reason"]) == tuple(row)
                and event["payer_roster_indices"] == held[pair],
                f"Accepted event {age} or its donor indices diverge from the real tape")
        names.update(knot)
        append_incidence(held, knot, len(stage))
        stage.append(knot)
        require(event["stage_sha256"] == digest(stage), f"Real prefix hash differs at {age}")
        accepted.append(row)
        prefixes.append(tuple(stage))
    require(stage == list(map(tuple, origin["stage"])) and len(accepted) == len(origin["events"])
            and [row[4] for row in accepted] == origin["births"], "Real accepted history differs")
    return prefixes, accepted


def check_selection(archive, inputs):
    """Bind the source to the first drawn qualified R in the sealed pre-offer menus."""
    origin, evidence, raw = (archive[key] for key in ("origin", "source_receipts", "raw_through_R"))
    group = archive["group"]
    stream = J / "streams" / f"group-{group}"
    predecessors = [
        ("donor", DONOR_SEAL, J / "donors" / f"group-{group}.json"),
        ("first_M", J_SEAL, stream / "M.json"),
        ("through_R", J_SEAL, stream / "R.json"),
        ("receiving_source", J_SEAL, stream / "receiving-source.json.gz"),
    ]
    records = []
    for key, seal, path in predecessors:
        records.append(sealed(seal, path, inputs))
        require(archive["reference"][key] == inputs[str(path)], f"Archived {key} has a different seal")
    donor, m_file, r_file, j_origin = records
    menu = sealed(J_SEAL, stream / "R-menus.json.gz", inputs)
    m, r = m_file["decision"], r_file["decision"]
    m_age, r_age = m["birth"], r["birth"]
    require(donor["base"] == origin["base"] and donor["base_sha256"] == digest(donor["base"])
            and donor["outcome"] == "selected" and donor["group"] == group
            and r_file["donor_sha256"] == m_file["donor_sha256"] == digest(donor)
            and r_file["parent_sha256"] == digest(m_file) and r_file["phase_start_birth"] == m_age
            and m_age == m_file["terminal_birth"] and r_age == r_file["terminal_birth"] == archive["birth"]
            and (m_file["phase"], r_file["phase"]) == ("M", "R"), "The phase lineage differs")
    require(j_origin == origin and m == evidence["M"] and r == evidence["R"] == origin["marker"]
            and archive["reference"]["stage_sha256"] == origin["source_stage_sha256"] == digest(origin["stage"])
            and r_file["raw"] == raw and r_file["raw_sha256"] == menu["raw_sha256"] == digest(raw)
            and m_file["raw"] == raw[:len(m_file["raw"])] and m_file["raw_sha256"] == digest(m_file["raw"])
            and origin["events"] == r_file["accepted_events"]
            and m_file["accepted_events"] == origin["events"][:m_age], "The exact M/R stop does not seal the source")
    prefixes, accepted = physical_prefix(origin, raw)
    require(m["stage_sha256"] == digest(prefixes[m_age]) and r["stage_sha256"] == digest(prefixes[r_age]),
            "Recorded marks have the wrong physical prefix")
    m_choices = [row for row in evidence["ancestral"]["M_attempts"] if row["status"] == "enrolled_M"]
    require(len(m_choices) == 1 and all(m_choices[0][k] == m[k] for k in ("birth", "Q", "Q_words", "D_index")),
            "The lower mark differs from the archived enrollment")
    r_marks = [(row["birth"], row["mark"]) for row in evidence["actual"] if row["mark"] is not None]
    require(r_marks == [(r_age, r)], "The archived actual-only reader marked elsewhere")
    entries = menu["menus"]
    require(menu["phase"] == "R" and not menu["disagreements"]
            and [row["next_birth"] for row in entries] == list(range(m_age + 1, r_age + 1)),
            "The pre-offer ledger omits a source stage")
    memberships, options = [], {}
    for serial, row in enumerate(entries, 1):
        age, listing = row["next_birth"], row["menu"]
        stage = prefixes[age - 1]
        held = {pair for knot in stage for pair in combinations(knot, 2)}
        present = {v for knot in stage for v in knot}
        choices = {spelling(opt["knot"], opt["payer"], opt["third"]): opt for opt in listing["qualified"]}
        require(serial == row["serial"] and row["pre_stage_sha256"] == listing["pre_stage_sha256"] == digest(stage)
                and row["menu_sha256"] == digest(listing) and row["distinct_held_pairs"] == len(held)
                and row["present_names"] == len(present)
                and len(choices) == listing["qualified_spellings"] == len(listing["qualified"]),
                f"Pre-offer menu {age} is from a different stage")
        require(all(p in held and t in present and len(set(k)) == 3 and k not in stage
                    and k == tuple(sorted((*p, t))) for k, p, t in choices),
                f"The pre-offer menu for {age} contains an unavailable spelling")
        links = row["accepted"]
        draw, _, payer, third, knot, _, _ = accepted[age - 1]
        choice = spelling(knot, payer, third)
        selected = choice in choices
        require(links["raw_draw"] == draw and spelling(links["knot"], links["payer"], links["third"]) == choice
                and links["qualified_choice"] == selected == (age == r_age)
                and links["actual_reader_mark"] == (r if age == r_age else None),
                f"The archived acceptance and pre-offer menu diverge at {age}")
        if selected:
            require(all(choices[choice][key] == r[key] for key in ("holder", "holder_birth", "slot", "axes", "words")),
                    "The first actual choice selected a different signed reading")
        options[age] = (serial, choices)
    for draw, age, pair, third, knot, _, _ in raw:
        if age > m_age:
            serial, choices = options[age]
            memberships.append({"raw_draw": draw, "next_birth": age, "menu_serial": serial,
                                "qualified_choice": spelling(knot, pair, third) in choices})
    require(memberships == menu["raw_to_menu"] and [row["raw_draw"] for row in memberships
            if row["qualified_choice"]] == [accepted[r_age - 1][0]], "The first qualified draw differs")
    h = r["holder"]
    require(m_age < r["holder_birth"] < r_age
            and h in {x for knot in prefixes[r["holder_birth"]] for x in knot}
            and h not in {x for knot in prefixes[r["holder_birth"] - 1] for x in knot},
            "The selected holder was not first written on its declared birth")
    observed_words = {}
    for mark, axes, excluded in ((m, m["Q"], m["Q_words"]), (r, r["axes"], r["words"])):
        age = mark["birth"]
        before = projected_words(prefixes[age - 1], axes)
        after = projected_words(prefixes[age], axes)
        require(len(before) == 16 and after == before - set(excluded),
                f"The selected {mark['phase']} does not produce its declared signed loss")
        observed_words[mark["phase"]] = {"before": len(before), "after": len(after), "lost": sorted(before - after)}
    return {"M": m, "R": r, "raw_draws_through_R": len(raw), "post_M_raw_draws": len(memberships),
            "post_M_offered_stages": len(entries), "first_qualified_draw": accepted[r_age - 1][0],
            "selected_physical_projections": observed_words}


def arm_maps(origin, role):
    layout = origin["paid"][role]
    shifts = tuple(map(tuple, layout["shifts"]))
    real_width = 1 + max(map(max, origin["stage"]))
    names = tuple(x + sum(delta for threshold, delta in shifts if x >= threshold) for x in range(real_width))
    private = {name: (real, xor) for name, real, xor in layout["private_bits"]}
    roster = tuple(map(tuple, layout["roster"]))
    require(len(names) == len(set(names)) and names[:27] == tuple(range(27))
            and len(private) == len(layout["private_bits"]) and not set(private).intersection(names)
            and all(real in range(real_width) and xor in (0, 1) for real, xor in private.values())
            and {x for row in roster for x in row} == set(names) | set(private),
            f"{role}: invalid real/private name map")
    return roster, names, private


def audit_paid(origin, role, *, stop_at=None):
    """Advance through written laws, checking old incidence before each append."""
    roster, names, private = arm_maps(origin, role)
    inverse = {paid: real for real, paid in enumerate(names)}
    indices = {tuple(knot): i for i, knot in enumerate(origin["stage"])}
    base_count = len(origin["base"])
    retained = [i for i in range(len(indices)) if i not in origin["cuts"][role]]
    observed, paid_rows, missing, setup = [], [], [], []
    held = defaultdict(list)
    last_birth = initial_rows = 0
    for position, law in enumerate(roster):
        require(tuple(sorted(set(law))) == law and len(law) == 3, f"{role}: malformed paid knot")
        if all(name in inverse for name in law):
            raw_index = indices[tuple(inverse[name] for name in law)]
            observed.append(raw_index)
            age = raw_index - base_count + 1
            if age > 0:
                event = origin["events"][age - 1]
                mapped = tuple(names[x] for x in event["held_pair"])
                require(last_birth < age and set(mapped) < set(law),
                        f"{role}: retained actual write order or payer identity differs at {age}")
                last_birth = age
                donors = list(held.get(mapped, ()))
                row = {"birth": age, "paid_index": position, "mapped_pair": mapped, "donor_indices": donors,
                       "before_sha256": digest(roster[:position]), "after_sha256": digest(roster[:position + 1])}
                paid_rows.append(row)
                if not donors:
                    missing.append({"birth": age, "knot": event["knot"], "actual_payer": event["held_pair"],
                                    "mapped_payer": mapped, "held_paid_aliases": [p for p in combinations(law, 2) if p in held]})
                if age == stop_at:
                    return missing
                append_incidence(held, law, position)
                continue
            if not setup and not last_birth:
                initial_rows += 1
                append_incidence(held, law, position)
                continue
            require(raw_index == origin["source"]["D_index"] and role in ("intact", "omit_M")
                    and last_birth == origin["source"]["M"] - 1,
                    f"{role}: a starting knot was written at an undeclared time")
            kind = "reinstated_D"
        else:
            kind = "private"
            source_bits = [private[v] if v in private else (inverse[v], 0) for v in law]
            free = sorted({v for v, _ in source_bits})
            for values in product((0, 1), repeat=len(free)):
                trial = dict(zip(free, values, strict=True))
                require(len({trial[v] ^ xor for v, xor in source_bits}) == 2,
                        f"{role}: declared lift can violate private law {law}")
        aliases = [pair for pair in combinations(law, 2) if pair in held]
        require(aliases, f"{role}: setup write at index {position} has no earlier held pair")
        setup.append({"kind": kind, "paid_index": position, "after_real_birth": last_birth, "knot": law,
                      "payer": aliases[0], "first_donor_index": held[aliases[0]][0]})
        append_incidence(held, law, position)
    require(len(roster) == len(set(roster)) and sorted(observed) == retained,
            f"{role}: paid roster changes the retained real knot list")
    return {"retained_actual_writes": len(paid_rows), "all_exact": not missing, "missing": missing,
            "initial_laws": initial_rows, "starting_width": len({v for k in roster[:initial_rows] for v in k}),
            "paid_laws": len(roster), "paid_stage_sha256": digest(roster), "retained_write_trace_sha256": digest(paid_rows),
            "real_name_map_sha256": digest(names), "private_assignment_rules": origin["paid"][role]["private_bits"],
            "last_retained_write": paid_rows[-1], "setup_writes": setup}


def allowed(state, roster):
    return all(0 < sum(state >> name & 1 for name in knot) < 3 for knot in roster)


def word(state, names):
    return "".join(str(state >> name & 1) for name in names)


def mask(solver):
    return sum(1 << (value - 1) for value in solver.get_model() if value > 0)


def add_law(solver, law):
    literals = [name + 1 for name in law]
    solver.add_clause(literals)
    solver.add_clause([-value for value in literals])


def projected_words(roster, axes):
    attainable = set()
    with Minisat22() as solver:
        for law in roster:
            add_law(solver, law)
        for values in product((0, 1), repeat=len(axes)):
            pins = [name + 1 if value else -(name + 1) for name, value in zip(axes, values, strict=True)]
            if solver.solve(assumptions=pins):
                attainable.add("".join(map(str, values)))
    return attainable


def gate_prefixes(roster, initial_rows):
    """Cover terminal words, then witness equal words before each all-old write."""
    witnesses, models, names = [], [], set()
    columns = [0] * (1 + max(map(max, roster)))
    written = set(roster)
    with Minisat22() as solver:
        for index, law in enumerate(roster):
            if index >= initial_rows and set(law) <= names:
                require(solver.solve(assumptions=[-(x + 1) for x in law]), f"Missing equal word before {index}: {law}")
                state = mask(solver)
                require(word(state, law) == "000" and allowed(state, roster[:index]), "Invalid predecessor witness")
                witnesses.append((index, hex(state)))
            add_law(solver, law)
            names.update(law)
        for a, b, c in combinations(sorted(names), 3):
            for bits in range(1 if (a, b, c) in written else 0, 4):
                # A model and its global complement represent the same two differences.
                ab = columns[a] ^ columns[b]
                ac = columns[a] ^ columns[c]
                present = ((1 << len(models)) - 1) ^ (ab | ac), ac & ~ab, ab & ~ac, ab & ac
                if present[bits]:
                    continue
                pins = [-(a + 1), (b + 1) if bits & 2 else -(b + 1), (c + 1) if bits & 1 else -(c + 1)]
                require(solver.solve(assumptions=pins), f"Terminal triple {(a, b, c)} lacks required word {bits:03b}")
                state = mask(solver)
                require(allowed(state, roster) and word(state, (a, b, c)) == f"{bits:03b}", "Invalid terminal witness")
                for name in names:
                    if state >> name & 1:
                        columns[name] |= 1 << len(models)
                models.append(hex(state))
    return {"prefixes_certified": 1 + len(roster) - initial_rows, "terminal_cover_models": len(models),
            "terminal_cover_sha256": digest(models), "prewrite_equal_models": len(witnesses),
            "prewrite_equal_sha256": digest(witnesses)}


def check_matched_states(archive):
    origin = archive["origin"]
    mark = archive["source_receipts"]["actual"][-1]
    rows = mark["matched_complete_states"]
    require(set(rows) == set(origin["source"]["R_words"]), "The stored lifts omit a source sign")
    for signed, group in rows.items():
        require(set(group) == {"omit_D", "omit_J", "bare_R", "fresh_true", "fresh_null"},
                "The archived endpoint lifts omit a comparison")
        for role, rec in group.items():
            roster, names, private = arm_maps(origin, role)
            real, paid = int(rec["real"], 16), int(rec["paid"], 16)
            lifted = sum((real >> name & 1) << mapped for name, mapped in enumerate(names))
            lifted |= sum(((real >> name & 1) ^ xor) << mapped for mapped, (name, xor) in private.items())
            stripped = [law for i, law in enumerate(origin["stage"]) if i not in origin["cuts"][role]]
            expected = mark["signed"][signed]["cohort"]["sibling_word"] if role == "fresh_true" else signed
            require(real.bit_length() <= len(names) and paid == lifted and allowed(paid, roster)
                    and allowed(real, stripped) and word(real, origin["source"]["R"]) == rec["R_word"] == expected,
                    f"Archived complete matched state differs under its literal lift: {signed}, {role}")
            if role in ("omit_D", "omit_J"):
                require(word(real, origin["source"]["Q"]) == origin["source"]["alignment"][signed]["Q"],
                        f"{role}: source-cut witness has the wrong inherited sign")
    return {"states_checked": sum(map(len, rows.values())), "state_rows_sha256": digest(rows)}


def audit():
    inputs = {}
    archive = sealed(L_SEAL, L / "sources/group-5.json.gz", inputs)
    selection = check_selection(archive, inputs)
    origin = archive["origin"]
    base_count = len(origin["base"])
    cuts = {"physical": [], "intact": [], "omit_D": [origin["source"]["D_index"]],
            "omit_M": [base_count + origin["source"]["M"] - 1],
            "omit_J": [base_count + origin["source"]["J"] - 1], "bare_R": [len(origin["stage"]) - 1],
            "fresh_true": [], "fresh_null": [len(origin["stage"]) - 1]}
    require(origin["primary_paid"] == list(ROLES) and set(origin["paid"]) == set(ROLES)
            and origin["paid"] == origin["paid_layouts"] and origin["cuts"] == cuts,
            "The archived controls differ from the frozen cut definitions")
    results = {}
    mark = archive["source_receipts"]["actual"][-1]
    for role in ROLES:
        result = audit_paid(origin, role)
        require(result["all_exact"], f"{role}: a genuine actual payer is missing")
        paid_roster = arm_maps(origin, role)[0]
        if role in mark["paid_endpoint"]:
            expected = mark["paid_endpoint"][role]
            last = result["last_retained_write"]
            require(list(last["mapped_pair"]) == expected["mapped_pair"] and last["donor_indices"] == expected["donor_indices"]
                    and last["after_sha256"] == expected["after_sha256"], f"{role}: archived R funding differs")
        result["whole_gate"] = gate_prefixes(paid_roster, result["initial_laws"])
        results[role] = result
    earlier_aliases = archive["source_receipts"]["ancestral"]["ancestral_chronology"]["reference_alternates"]
    require(archive["historical_reference_alternates"] == earlier_aliases == [],
            "The inherited R49 record used an alternate actual payer")
    matched = check_matched_states(archive)
    r68 = sealed(L_SEAL, L / "sources/group-4.json.gz", inputs)
    failure = audit_paid(r68["origin"], "omit_M", stop_at=12)
    require(r68["birth"] == 68 and len(failure) == 1 and failure[0]["birth"] == 12
            and failure[0]["actual_payer"] == [22, 28] and failure[0]["held_paid_aliases"] == [(3, 28)],
            "The negative control no longer reproduces the known R68 omission")
    return {"schema": 1, "evidence_scope": "immutable source through R49; R68 only the known omit_M b12 check",
            "inputs": inputs, "selection": selection, "all_exact": True, "historical_reference_alternates": [],
            "roles": results, "matched_complete_states": matched, "R68_omit_M_negative_control": failure[0]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the deterministic calibration receipt")
    args = parser.parse_args()
    receipt = json.dumps(audit(), indent=2) + "\n"
    path = HERE / "strict-source.json"
    if args.write:
        path.write_text(receipt, encoding="utf-8")
    else:
        require(path.read_text(encoding="utf-8") == receipt, "The archived receipt differs on replay")
    print(f"Verified the eight R49 payer chronologies and the R68 b12 control: {sha256(receipt.encode()).hexdigest()}")


if __name__ == "__main__":
    main()

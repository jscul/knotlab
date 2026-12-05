"""Independent source-only funding, exact chronology, and full-state switches."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B370 = ROOT / "research/PROSPECTIVE-LOWER-REUSE-20261205-001"
OLD_SEAL = "e74e2a22fc4edc07a001b27b77cc15e890b86904"
PREVIOUS = B370 / "payment_sensitivity_independent/replay.py"
spec = spec_from_file_location("_b371_prior_payment_referee", PREVIOUS)
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
exact = previous.exact
need = previous.need
knot = previous.knot
held = previous.held
payment = previous.payment
gate = previous.gate_result
word_table = previous.word_table
exact_input_counts = previous.exact_input_counts
STANDARD = ("actual", "omit_M", "omit_starting")


def check_reference_sources():
    for path in (PREVIOUS, *(B370 / "independent" / f"{name}.py" for name in ("paid370", "relations370", "chronology370"))):
        need(path.read_bytes() == previous.git_bytes(OLD_SEAL, str(path.relative_to(ROOT))), "A prior independent checker changed")


def baseline_reader(base, births, payers):
    """Reuse one independent reader across the readings of this accepted birth."""
    check_reference_sources()
    sys.path.insert(0, str(B370 / "independent"))
    try:
        from paid370 import PaidSourceAudit
    finally:
        sys.path.pop(0)
    return PaidSourceAudit(base, births, payers)


def read_baseline(base, births, payers, q, lower_index):
    return baseline_reader(base, births, payers).first_paid(q, lower_index)


def rename(values, pivot, offset):
    return tuple(v if v < pivot else v + offset for v in values)


def rename_state(value, pivot, offset):
    low = (1 << pivot) - 1
    return (value & low) | ((value >> pivot) << (pivot + offset))


class Arm:
    """One paid roster and its corresponding named real cut."""

    def __init__(self, bare, paid, pivot, offset, private_bits):
        self.bare = bare
        self.paid = paid
        self.pivot = pivot
        self.offset = offset
        self.private_bits = private_bits

    def names(self, values):
        return rename(values, self.pivot, self.offset)

    def lift(self, state):
        mapped = rename_state(state, self.pivot, self.offset)
        for private, real, flip in self.private_bits:
            mapped |= (((state >> real) & 1) ^ flip) << private
        return mapped

    def append(self, law):
        return Arm(self.bare + (law,), self.paid + (self.names(law),), self.pivot, self.offset, self.private_bits)


def step(roster, offer, width, payer):
    funded = payment(roster, offer, width, payer)
    if funded["chosen"] != payer:
        return {"offer": offer, "payer": payer, "funding": funded, "passes": False, "reason": "unpaid"}
    legal = gate(roster, offer)
    return {"offer": offer, "payer": payer, "funding": funded, "gate": legal, "passes": legal["passes"],
            "reason": None if legal["passes"] else "gate"}


def neutral_at_J(pre_J, J, drawn):
    """Rank companions at J alone, and keep the first lawful four-offer comparison."""
    a, b = drawn
    g, = set(J) - set(drawn)
    need(a < b < g and J == (a, b, g) and max(exact.names(pre_J)) + 1 == g,
         "J must introduce the next real distinction from its actual paying pair")
    earlier = payment(pre_J, J, g, drawn)
    need(earlier["chosen"] == drawn and gate(pre_J, J)["passes"], "J is not a valid paid fresh real offer")
    companions = sorted({v for donor in pre_J if {a, b} <= set(donor) for v in donor if v not in (a, b)})
    r, p, mapped_g = g, g + 1, g + 2
    attempts = []
    for c in companions:
        sequence = ((knot((a, c, r)), knot((a, c))), (knot((b, c, p)), knot((b, c))),
                    (knot((a, r, mapped_g)), (a, r)), (knot((b, p, mapped_g)), (b, p)))
        roster = pre_J
        chronology = []
        for index, (law, pair) in enumerate(sequence):
            checked = step(roster, law, g + min(index, 3), pair)
            chronology.append(checked)
            if not checked["passes"]:
                break
            roster += (law,)
        passed = len(chronology) == 4 and chronology[-1]["passes"]
        receipt = {"companion": c, "positional_order": len(attempts), "passes": passed, "steps": chronology}
        attempts.append(receipt)
        if not passed:
            continue
        arm = Arm(pre_J, roster, g, 2, ((r, a, 1), (p, b, 1)))
        local = []
        for signs in product((0, 1), repeat=4):
            state = sum(bit << v for v, bit in zip((a, b, c, g), signs, strict=True))
            lifted = arm.lift(state)
            need(exact.read(lifted, arm.names((a, b, c, g))) == "".join(map(str, signs))
                 and all(exact.mixed(lifted, law) for law, _ in sequence), "The neutral arm changes an earlier real state or g")
            local.append({"a_b_c_g": signs, "r_p": (1 - signs[0], 1 - signs[1])})
        real_map = {v: original for original, v in zip(range(g + 1), arm.names(range(g + 1)), strict=True)}
        actual_pairs = held(pre_J + (J,))
        funded_real = {tuple(real_map[v] for v in pair) for pair in held(roster) if set(pair) <= set(real_map)}
        need(actual_pairs == funded_real, "The neutral substitute changes a paid pair on real names")
        return arm, {"j": J, "drawn_pair": drawn, "selected": receipt, "attempts": attempts,
                     "first_private": r, "second_private": p, "mapped_g": mapped_g,
                     "stage_at_J_sha256": previous.stamp(pre_J + (J,)), "local_lifts": local,
                     "identical_real_held_pairs": True}
    return None, {"j": J, "drawn_pair": drawn, "attempts": attempts, "selected": None}


def baseline_arms(selected, extra=()):
    """Restore B370's three arms, optionally with already fixed payment additions."""
    notation = selected["selected"]
    pivot, p, q = notation["private_names"]
    c, h = notation["c"], notation["h"]
    stock_bits = ((pivot, c, 1), (p, h, 0), (q, h, 1))
    extra_laws = tuple(offer for record in extra for offer in record["laws"])
    extra_bits = tuple((row["z"], row["x"], 1) for row in extra)
    return {name: Arm(selected["bare_rosters"][name], roster + extra_laws, pivot, 3 + len(extra), stock_bits + extra_bits)
            for name, roster in selected["paid_rosters"].items()}


def repair_pair(arms, pair, excluded_originals, width=27):
    """Try one missing pair in frozen endpoint, companion order using source arms only."""
    need(tuple(sorted(set(pair))) == pair and len(pair) == 2 and max(pair) < width,
         "The nominated repair does not hold a pair of original distinctions")
    all_trials = []
    z_set = {arm.pivot + arm.offset for arm in arms.values()}
    need(len(z_set) == 1, "The source arms reserve different private names")
    z, = z_set
    for x in pair:
        y, = set(pair) - {x}
        for c in sorted(set(range(width)) - set(excluded_originals) - set(pair)):
            first_payer = knot((x, c))
            unpaid = [name for name, arm in arms.items() if first_payer not in held(arm.paid)]
            if unpaid:
                all_trials.append({"pair": pair, "x": x, "y": y, "c": c, "z": z, "passes": False,
                                   "pair_unheld_in": unpaid})
                continue
            first, second = knot((x, c, z)), knot((x, y, z))
            details = {}
            for name, arm in arms.items():
                one = step(arm.paid, first, z, first_payer)
                two = step(arm.paid + (first,), second, z + 1, (x, z)) if one["passes"] else None
                details[name] = {"first": one, "second": two, "passes": bool(two and two["passes"])}
            candidate = {"pair": pair, "x": x, "y": y, "c": c, "z": z, "laws": (first, second), "arms": details,
                         "passes": all(row["passes"] for row in details.values())}
            all_trials.append(candidate)
            if candidate["passes"]:
                for u, v, w in product((0, 1), repeat=3):
                    local = (u << x) | (v << y) | (w << c) | ((1 - u) << z)
                    need(all(exact.mixed(local, law) for law in (first, second)), "The additional payment changes the source states")
                return candidate, all_trials
    return None, all_trials


def missing_original_pairs(selected, removed, original_width=27):
    actual, cut = (selected["bare_rosters"][name] for name in ("actual", "omit_starting"))
    return sorted(pair for pair in (held(actual) - held(cut)) & set(combinations(removed, 2)) if max(pair) < original_width)


def replay_suffix(physical, arms, suffix, payers, after, *, real_width=None):
    """Independently check every append and stop at the first failed required arm."""
    actual_width = real_width if real_width is not None else max(exact.names(physical)) + 1
    rows = []
    for age, (offer, drawn) in enumerate(zip(suffix, payers, strict=True), after + 1):
        public = step(physical, offer, actual_width, drawn)
        need(public["passes"], "A saved physical offer fails the independently checked gate or actual payer")
        arm_steps = {}
        for name, arm in arms.items():
            law, preferred = arm.names(offer), arm.names(drawn)
            options = payment(arm.paid, law, actual_width + arm.offset, preferred)
            pair = options["chosen"]
            verdict = step(arm.paid, law, actual_width + arm.offset, pair) if pair is not None else {
                "offer": law, "funding": options, "gate": None, "passes": False, "reason": "unpaid"
            }
            arm_steps[name] = verdict
        common = [pair for pair in public["funding"]["all"]
                  if all(arms[name].names(pair) in row["funding"]["all"] for name, row in arm_steps.items())]
        rows.append({"birth": age, "real": public, "arms": arm_steps, "common_real_payers": common})
        if any(not r["passes"] for r in arm_steps.values()):
            return physical, arms, {"steps": rows, "first_failure": age, "world_width": actual_width}
        physical += (offer,)
        arms = {name: arm.append(offer) for name, arm in arms.items()}
        actual_width += int(max(offer) == actual_width)
    return physical, arms, {"steps": rows, "first_failure": None, "world_width": actual_width}


def check_source_tables(arms, q, forbidden):
    """Check only the enrolled source relation and its independent cut projections."""
    answers = {}
    for name, arm in arms.items():
        raw_table = word_table(arm.bare, q)
        paid_table = word_table(arm.paid, arm.names(q))
        expected = tuple(w for w in exact.ALL4 if name != "actual" or w not in forbidden)
        need(tuple(raw_table) == tuple(paid_table) == expected, "The enrolled source or its paid cut relation differs")
        if name == "actual":
            need(exact.check_knot(raw_table), "The intact enrolled source fails the canonical test")
            exact.canonical_cli(tuple(raw_table))
        for bits, raw in raw_table.items():
            lifted = arm.lift(int(raw, 16))
            need(exact.read(lifted, arm.names(q)) == bits and all(exact.mixed(lifted, k) for k in arm.paid),
                 "An enrolled source state fails the complete paid lift")
        answers[name] = {"raw": raw_table, "paid": paid_table}
    return answers


def archived_payers(growth):
    births = tuple(map(tuple, growth["births"]))
    events = growth["accepted_events"]
    payers = []
    accepted_rows = tuple(row for row in growth["raw"] if row[5] == "accepted")
    for birth, (actual, event, row) in enumerate(zip(births, events, accepted_rows, strict=True), 1):
        pair = tuple(event["held_pair"])
        need(actual == tuple(event["knot"]) == tuple(row[4]) and birth == event["birth"] == row[1]
             and pair == tuple(row[2]) and event["raw_draw"] == row[0] and event["third"] == row[3]
             and len(pair) == 2 and knot((*pair, event["third"])) == actual,
             "A paid source or suffix does not use the accepted physical history")
        payers.append(pair)
    need(len(payers) == growth["terminal_birth"], "The accepted chronology omits a paid receipt")
    return births, tuple(payers)


def rebuild_enrollment(base, growth, arm_name):
    """Rebuild the selected source using only its sealed enrollment history."""
    need(arm_name in ("paid", "deep") and growth["stop"] == "observer" and growth["decision"],
         "A paid comparison cannot come from an unenrolled or different arm")
    source = growth["decision"]["source"]
    births, payers = archived_payers(growth)
    m = tuple(source["source_knot"])
    q, forbidden = tuple(source["quartet"]), tuple(source["old_excluded"])
    index = source["starting_index"]
    removed = base[index]
    need(0 < len(births) == source["source_birth"] <= 64 and births[-1] == m
         and tuple(source["starting_knot"]) == removed and len(q) == len(set(q)) == 4
         and tuple(sorted(q)) == q and max(q) < 27 and len(forbidden) == 2
         and forbidden[0].translate(previous.FLIP) == forbidden[1]
         and tuple(word_table(base + births[:-1], q)) == exact.ALL4,
         "The paid source does not have the registered chronology or four-name transition")
    baseline = read_baseline(base, births, payers, q, index)
    need(baseline["passes"], "The independent checker cannot recover the fixed original M/D source")
    initial = baseline_arms(baseline)
    panels = {"baseline": initial}
    evidence = {"birth": len(births), "q": q, "forbidden": forbidden, "m": m, "d": removed, "baseline": baseline}
    if arm_name == "paid":
        pairs = missing_original_pairs(baseline, removed)
        need(len(pairs) == 1, "The revised arm enrolls exactly one missing physical pair")
        choice, trials = repair_pair(initial, pairs[0], set(q) | set(removed) | set(m))
        need(choice is not None, "The independent checker finds no source-only revised payment")
        panels["revised"] = baseline_arms(baseline, (choice,))
        evidence["revised"] = {"selected": choice, "trials": trials, "missing_pairs": pairs}
    else:
        founder = growth["decision"]["founder"]
        where = founder["founder_birth"]
        g = founder["grown_name"]
        need(0 < where < len(births) and 27 <= g and g in m and max(births[where - 1]) == g
             and all(g not in law for law in base + births[:where - 1]), "M does not contain the already introduced g")
        j = births[where - 1]
        raw_before_j = base + births[:where - 1]
        choice, trial = neutral_at_J(raw_before_j, j, payers[where - 1])
        need(choice is not None, "The frozen first J comparison does not exist")
        physical, copied, steps = replay_suffix(raw_before_j + (j,), {"omit_J": choice}, births[where:], payers[where:], where)
        need(steps["first_failure"] is None and physical == base + births,
             "The source-only fixed neutral companion fails its later chronology through M")
        panels["deep"] = {**initial, **copied}
        evidence["deep"] = {"j": j, "g": g, "founder_birth": where, "selection_at_J": trial, "retained_to_M": steps}
    evidence["source_projections"] = {which: check_source_tables(branches, q, forbidden) for which, branches in panels.items()}
    return panels, evidence


def check_tables_at_use(arms, exact_paid, axes, q, forbidden, signs, saved, erased, width, *, census=False, replaced=None):
    """Check the full real/copy tables, fixed restored states, and complete original inputs."""
    intact = arms["actual"]
    need(set(saved) == set(erased) == set(arms) - {"actual"} and all(set(states) == set(signs) for states in saved.values()),
         "The endpoint does not supply two complete states for every registered omission")
    need(exact_paid["first_failure"] is None and exact_paid["steps"][-1]["common_real_payers"],
         "An unpaid or gate-refused comparison cannot qualify at its endpoint")
    tables, restored = {}, {}
    for name, arm in arms.items():
        real_restriction = [[-li for li in exact.literals(q, word)] for word in forbidden]
        paid_restriction = [[-li for li in exact.literals(arm.names(q), word)] for word in forbidden]
        mapped_axes = arm.names(axes)
        phases = {}
        for label, bare, paid in (("before", arm.bare[:-1], arm.paid[:-1]), ("after", arm.bare, arm.paid)):
            raw_table = word_table(bare, axes)
            paid_table = word_table(paid, mapped_axes)
            raw_reimposed = word_table(bare, axes, real_restriction)
            paid_reimposed = word_table(paid, mapped_axes, paid_restriction)
            raw_source = word_table(bare, q)
            paid_source = word_table(paid, arm.names(q))
            need(tuple(raw_table) == tuple(paid_table) and tuple(raw_reimposed) == tuple(paid_reimposed),
                 "A full matched relation or its Q-reimposed table differs")
            need(tuple(raw_source) == tuple(paid_source), "The paid history changes the unrestricted source table")
            examples = {}
            for word, state_text in raw_table.items():
                state = int(state_text, 16)
                lift = arm.lift(state)
                need(exact.read(lift, mapped_axes) == word and all(exact.mixed(lift, k) for k in paid),
                     "The complete positive state does not survive its private lift")
                examples[word] = hex(lift)
            phases[label] = {"raw": raw_table, "paid": paid_table, "Q": raw_reimposed, "paid_Q": paid_reimposed,
                             "source_Q": raw_source, "paid_source_Q": paid_source, "all_complete_lifts": examples}
        tables[name] = phases
        if name == "actual":
            need(all(w in phases["before"]["raw"] and w not in phases["after"]["raw"] for w in signs),
                 "The endpoint does not remove both previously allowed signed words")
            continue
        cases = {}
        with exact.Projection(arm.paid) as open_arm, exact.Projection(intact.paid) as closed_arm:
            for word in signs:
                raw_value = int(saved[name][word], 16)
                need(0 <= raw_value < (1 << width) and all(exact.mixed(raw_value, k) for k in arm.bare)
                     and not exact.mixed(raw_value, erased[name]) and exact.read(raw_value, axes) == word
                     and exact.read(raw_value, q) in forbidden and word not in phases["after"]["Q"],
                     "A supplied complete restoration fails its real cut or survives Q reimposition")
                values = exact.read(raw_value, range(width))
                lift = arm.lift(raw_value)
                need(exact.read(lift, arm.names(range(width))) == values and all(exact.mixed(lift, k) for k in arm.paid)
                     and open_arm.witness(arm.names(range(width)), values) is not None
                     and closed_arm.witness(intact.names(range(width)), values) is None,
                     "A fixed restored real state does not switch with all private distinctions free")
                with exact.Projection(arm.paid[:-1]) as prior_open, exact.Projection(intact.paid[:-1]) as prior_closed:
                    need(prior_open.witness(arm.names(range(width)), values) is not None
                         and prior_closed.witness(intact.names(range(width)), values) is None,
                         "A fixed restoration changes the causal switch just before the use")
                cases[word] = {"raw": hex(raw_value), "paid": hex(lift), "old_Q_word": exact.read(raw_value, q)}
        restored[name] = cases
    support = None
    if census:
        support = exact_input_counts(intact.bare[:-1], intact.bare, 27, axes, signs, replaced)
        paid_support = exact_input_counts(intact.paid[:-1], intact.paid, 27, intact.names(axes), signs, replaced)
        need(support == paid_support, "The exact sets of original inputs differ between intact paid and real histories")
    last = exact_paid["steps"][-1]
    common = last["common_real_payers"]
    drawn = last["real"]["payer"]
    selected = drawn if drawn in common else common[0]
    return {"tables": tables, "restored": restored, "original_support": support,
            "common_real_payers": common, "common_selected": selected,
            "mapped_common": {name: arm.names(selected) for name, arm in arms.items()}}


def pilot():
    """Exercise both independent paths on synthetic and sealed historical cases."""
    start = perf_counter()
    check_reference_sources()
    pre = ((0, 1, 2),)
    form = (0, 1, 3)
    neutral, j_source = neutral_at_J(pre, form, (0, 1))
    need(neutral is not None and j_source["selected"]["companion"] == 2
         and tuple(word_table(neutral.paid, (0, 1, 2, 5))) == tuple(word_table(pre, (0, 1, 2, 3))),
         "The minimal neutral fixture does not preserve the freely named cut")
    blocked_base = ((0, 1, 2), (0, 1, 3), (1, 2, 3))
    blocked, exhausted = neutral_at_J(blocked_base, (0, 1, 4), (0, 1))
    refusals = [(row["companion"], row["steps"][0]["gate"]["missing_triple"],
                 row["steps"][0]["gate"]["missing_word"]) for row in exhausted["attempts"]]
    need(blocked is None and refusals == [(2, (1, 3, 4), "001"), (3, (1, 2, 4), "001")],
         "The faithful true J no longer has the expected blocked neutral companions")
    short = ((0, 1, 3), (0, 3, 4), (1, 3, 4))
    negative = gate(pre + short)
    need(gate(short)["passes"] and not negative["passes"] and negative["missing_triple"] == (2, 3, 4)
         and negative["missing_word"] == "011", "The registered real donor does not refute the three-write shortcut")
    with exact.Projection(pre + short) as solver:
        need(solver.witness((2, 3, 4), "100") is None, "The other forbidden sign unexpectedly survives the shortcut")
    fallback_base = ((0, 1, 2), (0, 1, 3))
    fixture_j = (0, 1, 4)
    first, selected_first = neutral_at_J(fallback_base, fixture_j, (0, 1))
    alternate = fallback_base
    alternate_writes = ((0, 3, 4), (1, 3, 5), (0, 4, 6), (1, 5, 6))
    alternate_payers = ((0, 3), (1, 3), (0, 4), (1, 5))
    for index, (law, payer) in enumerate(zip(alternate_writes, alternate_payers, strict=True)):
        need(step(alternate, law, 4 + min(index, 3), payer)["passes"], "The later source companion was not lawful at J")
        alternate += (law,)
    alternative_arm = Arm(fallback_base, alternate, 4, 2, ((4, 0, 1), (5, 1, 1)))
    fixture_suffix = ((0, 1, 5), (0, 2, 5))
    fixture_pairs = ((0, 1), (0, 2))
    raw = fallback_base + (fixture_j,)
    _, _, first_path = replay_suffix(raw, {"omit_J": first}, fixture_suffix, fixture_pairs, 1)
    _, _, second_path = replay_suffix(raw, {"omit_J": alternative_arm}, fixture_suffix, fixture_pairs, 1)
    missing = first_path["steps"][-1]["arms"]["omit_J"]["gate"]
    need(selected_first["selected"]["companion"] == 2 and first_path["first_failure"] == 3 and second_path["first_failure"] is None
         and (missing["missing_triple"], missing["missing_word"]) == ((0, 5, 7), "010"),
         "Choosing a companion by future legality would no longer change the known chronology")

    archive = previous.source_inputs()
    base, q = archive["base"], archive["q"]
    prior, _ = previous.git_record(previous.SOURCE_SEAL, f"{previous.FAMILY}/enrollment/group-6.json")
    drawn = tuple(prior["accepted_events"][0]["held_pair"])
    index = base.index(archive["removed"])
    selected = read_baseline(base, (archive["form"],), (drawn,), q, index)
    bare_arms = baseline_arms(selected)
    lost_pair, = missing_original_pairs(selected, archive["removed"])
    choice, attempts = repair_pair(bare_arms, lost_pair, set(q) | set(archive["removed"]) | set(archive["form"]))
    need(choice is not None and tuple(choice[k] for k in ("x", "y", "c", "z")) == (11, 22, 1, 30)
         and len(attempts) == 1, "The archived prospective-payment calibration chose a different repair")
    check_source_tables(baseline_arms(selected, (choice,)), q, archive["missing"])

    growth, _ = previous.git_record(previous.RESULT_SEAL, f"{previous.FAMILY}/later/group-6.json")
    suffix = tuple(map(tuple, growth["births"][1:62]))
    pairs = tuple(tuple(event["held_pair"]) for event in growth["accepted_events"][1:62])
    _, _, unfunded = replay_suffix(base + (archive["form"],), bare_arms, suffix, pairs, 1)
    _, paid_end, repaired = replay_suffix(base + (archive["form"],), baseline_arms(selected, (choice,)), suffix, pairs, 1)
    need(unfunded["first_failure"] == 24 and repaired["first_failure"] is None and len(repaired["steps"]) == 61,
         "The archived payment difference did not isolate birth 24 and preserve all recovered prefixes through 62")
    later, _ = previous.git_record(previous.RESULT_SEAL, f"{previous.FAMILY}/later-readings/group-6.json.gz")
    [panel] = [row for row in later["readings"] if row["birth"] == 62]
    [use] = [case for case in panel["exact_matches"] if case["axes"] == [0, 8, 9, 35]]
    restored = {arm: {row["reading_word"]: row["actual_state_hex"] for row in use["actual_witnesses"] if row["cut"] == arm}
                for arm in ("omit_M", "omit_starting")}
    verdict = check_tables_at_use(paid_end, repaired, tuple(use["axes"]), q, archive["missing"], tuple(use["lost_by_bin"]),
                                  restored, {"omit_M": archive["form"], "omit_starting": archive["removed"]},
                                  repaired["world_width"], census=True, replaced=use["replaced_slot"])
    need(verdict["common_selected"] == (5, 35) and all(r["support"] == r["survives"] == 68 for r in verdict["original_support"].values()),
         "The archived paid endpoint loses its common payer or same-input supports")
    return {"synthetic_neutral_companion": 2, "neutral_local_lifts": len(j_source["local_lifts"]),
            "lawful_J_without_neutral_offer": refusals,
            "three_write_shortcut_missing": [negative["missing_triple"], "011", "100"],
            "future_companion_fallback_changes_outcome": {"fixed_c": 2, "other_c": 3, "first_failure": 3,
                                                          "missing_triple": missing["missing_triple"], "missing_word": missing["missing_word"]},
            "archived_repair_choice": [choice[k] for k in ("x", "y", "c", "z")], "archived_original_unpaid_at": 24,
            "archived_padded_legal_through": 62, "archived_paid_original_inputs_per_sign": 68,
            "seconds": perf_counter() - start}


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"]:
        raise SystemExit("Use payment_audit.py pilot for synthetic and historical calibration.")
    print(json.dumps(pilot(), indent=2))

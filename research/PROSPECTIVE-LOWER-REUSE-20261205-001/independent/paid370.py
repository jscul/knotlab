"""Independent chronological funding and whole-stage gates for the fixed three paid histories."""

from functools import lru_cache
from itertools import combinations, product

from chronology370 import names, native_pairs, whole_gate
from relations370 import Project, alphabet, blocked, digest, mask, obeys, require, word


ARMS = ("actual", "omit_M", "omit_starting")


@lru_cache(maxsize=2048)
def gate_on_sorted(roster):
    return whole_gate(roster)


def gate(roster):
    return gate_on_sorted(tuple(sorted(roster)))


def aliases(roster, proposal, width):
    require(tuple(sorted(set(proposal))) == proposal and len(proposal) == 3 and max(proposal) <= width and proposal not in roster,
            "A native paid offer repeats, skips a fresh identity, or has a different arity")
    return {p: [i for i, k in enumerate(roster) if set(p) <= set(k)] for p in combinations(proposal, 2)
            if max(p) < width and any(set(p) <= set(k) for k in roster)}


def choose(offers, prefer=None):
    return prefer if prefer in offers else next(iter(offers), None)


def checked_step(roster, proposal, width, selected):
    all_pairs = aliases(roster, proposal, width)
    before = digest(roster)
    if selected not in all_pairs:
        return {"law": proposal, "selected_payer": selected, "native_aliases": list(all_pairs), "before_sha256": before,
                "passes": False, "reason": "specified_pair_unavailable"}
    stage = roster + (proposal,)
    measure = gate(stage)
    return {"law": proposal, "selected_payer": selected, "native_aliases": list(all_pairs), "donor_positions": all_pairs[selected],
            "before_sha256": before, "after_sha256": digest(stage), "gate": measure, "passes": measure["passes"]}


def matched_layout(t, c, h, width):
    r, p, q = width, width + 1, width + 2
    sponsors = ((tuple(sorted((t, c, r))), tuple(sorted((t, c)))), ((c, r, p), (c, r)),
                ((r, p, q), (r, p)), ((h, p, q), (p, q)))
    return sponsors, tuple(sorted((t, h, q))), (h, q)


def add_private_bits(raw, c, h, width):
    low = (1 << width) - 1
    canonical = (raw & low) | ((raw >> width) << (width + 3))
    h_bit = (raw >> h) & 1
    return canonical | (((raw >> c & 1) ^ 1) << width) | (h_bit << (width + 1)) | ((1 - h_bit) << (width + 2))


def strip_private_bits(raw, width):
    return (raw & ((1 << width) - 1)) | ((raw >> (width + 3)) << width)


def renamed(law, width):
    return tuple(v if v < width else v + 3 for v in law)


def verify_lift_locally(t, c, h, width):
    sponsors, alternate, _ = matched_layout(t, c, h, width)
    masks = tuple(mask(k) for k, _ in sponsors) + (mask(alternate),)
    count = 0
    for signs in product(range(2), repeat=3):
        raw = sum(b << v for v, b in zip((t, c, h), signs, strict=True))
        private = add_private_bits(raw, c, h, width)
        require(obeys(private, masks) and strip_private_bits(private, width) == raw, "The paid source cannot extend an arbitrary assignment of its three held identities")
        count += 1
    return count


class PaidSourceAudit:
    def __init__(self, base, births, payers):
        self.base = base
        self.births = births
        self.payers = payers
        self.before, self.m = base + births[:-1], births[-1]
        self.width = max(names(self.before)) + 1
        require(len(births) == len(payers) and max(self.m) < self.width, "A source is outside its accepted clock or uses a fresh real name")

    @lru_cache(maxsize=256)
    def lower_history(self, idx):
        d = self.base[idx]
        stage = self.base[:idx] + self.base[idx + 1:]
        pairs = []
        width = 27
        for age, (law, drawn) in enumerate(zip(self.births[:-1], self.payers[:-1], strict=True), 1):
            options = aliases(stage, law, width)
            observed = choose(options, drawn)
            pairs.append({"birth": age, "law": law, "drawn": drawn, "actual_cut_payer": observed, "available_pairs": list(options)})
            stage += (law,)
            width += int(max(law) == width)
        absent = next((row for row in pairs if row["actual_cut_payer"] is None), None)
        out = {"starting_index": idx, "lower_law": d, "old_draws": pairs,
               "retained_stage_sha256": digest(stage), "first_unfunded_prior_birth": absent}
        if absent:
            return stage, out | {"status": "unpayable_retained_birth_before_source"}
        d_payer = choose(aliases(stage, d, width))
        m_payer = choose(aliases(stage, self.m, width), self.payers[-1])
        if d_payer is None:
            return stage, out | {"status": "D_has_no_paying_pair_before_M"}
        if m_payer is None:
            return stage, out | {"status": "M_has_no_paying_pair_with_D_omitted"}
        with Project(stage + (self.m,)) as query:
            equal = query.obtain(d, "000")
        if equal is None:
            return stage, out | {"status": "omitted_D_still_implied"}
        require(obeys(equal, tuple(map(mask, stage + (self.m,)))), "The lower prefix certificate fails a preserved real law")
        # The actual prefixes already pass. D's terminal equal witness persists in every earlier cut prefix.
        # A declared original with no written incidence is free, and its triples reduce to open pairs.
        repayment = checked_step(stage, d, width, d_payer)
        require(repayment["passes"], "The complete law set after repaying D equals the checked actual pre-source stage")
        return stage, out | {"status": "funded_pre_M", "D_payer": d_payer, "M_payer_in_both_genuine_comparisons": m_payer,
                             "equal_D_on_reduced_formation_stage": hex(equal), "D_repayment": repayment}

    @lru_cache(maxsize=512)
    def form_template(self, idx, h, t, c):
        reduced, chronology = self.lower_history(idx)
        sponsors, substitute, private_pair = matched_layout(t, c, h, self.width)
        d, stages, checks = self.base[idx], {}, {}
        for compensate in (True, False):
            phase = "D_repaid" if compensate else "D_omitted"
            stage = reduced + ((d,) if compensate else ())
            timeline = []
            checks[phase] = timeline
            for i, (law, pair) in enumerate(sponsors):
                verdict = checked_step(stage, law, self.width + min(i, 3), pair)
                timeline.append(verdict)
                if not verdict["passes"]:
                    break
                stage += (law,)
            if len(timeline) < 4 or not timeline[-1]["passes"]:
                continue
            q_pair = (self.width + 1, self.width + 2)
            require([k for k in stage if set(q_pair) <= set(k)] == [law for law, _ in sponsors[-2:]], "The wholly private pair did not actually recur")
            final = [("actual" if compensate else "omit_starting", self.m, chronology["M_payer_in_both_genuine_comparisons"])]
            if compensate:
                final.append(("omit_M", substitute, private_pair))
            for label, law, pair in final:
                verdict = checked_step(stage, law, self.width + 3, pair)
                timeline.append(verdict | {"final_arm": label})
                if verdict["passes"]:
                    stages[label] = stage + (law,)
        return stages, {"t": t, "h": h, "c": c, "sponsors": [r[0] for r in sponsors], "substitute": substitute,
                        "private_names": (self.width, self.width + 1, self.width + 2), "steps": checks,
                        "passes": set(stages) == set(ARMS)}

    def first_paid(self, quartet, lower_index):
        reduced, chronology = self.lower_history(lower_index)
        trials = []
        if chronology["status"] != "funded_pre_M":
            return {"passes": False, "lower_chronology": chronology, "trials": trials, "status": chronology["status"]}
        available = native_pairs(self.before)
        for h in sorted(self.m, key=lambda v: (v < 27, v)):
            for t in (v for v in self.m if v != h):
                for c in range(27):
                    if c in self.m or c in quartet or tuple(sorted((t, c))) not in available:
                        continue
                    arms, outcome = self.form_template(lower_index, h, t, c)
                    trials.append(outcome)
                    if outcome["passes"]:
                        ordinary = {"actual": self.before + (self.m,), "omit_M": self.before, "omit_starting": reduced + (self.m,)}
                        require(all({k for k in arms[name] if max(k) < self.width} == set(ordinary[name]) for name in ARMS),
                                "The fixed paid source modifies an existing physical knot outside its single specified omission")
                        return {"passes": True, "status": "funded_source", "trials": trials, "lower_chronology": chronology,
                                "selected": outcome, "paid_rosters": arms, "bare_rosters": ordinary,
                                "universal_local_lift_rows": verify_lift_locally(t, c, h, self.width)}
        return {"passes": False, "status": "all_eligible_private_sources_exhausted", "trials": trials, "lower_chronology": chronology}


def grow_comparison(source, suffix, payers, source_age):
    """The held identities and law order persist even when a cut cannot pay or pass a step."""
    require(source["passes"] and len(suffix) == len(payers), "A paid continuation has no lawful enrollment or payer sequence")
    states = dict(source["paid_rosters"])
    bare = dict(source["bare_rosters"])
    width = source["selected"]["private_names"][0]
    next_real, results = width, []
    initial_paid = dict(states)
    lift_witnesses = 0
    choice = source["selected"]
    for age, (law, drawn) in enumerate(zip(suffix, payers, strict=True), source_age + 1):
        mapped, mapped_drawn = renamed(law, width), renamed(drawn, width)
        native = {name: aliases(stage, law, next_real) for name, stage in bare.items()}
        available = {name: aliases(stage, mapped, next_real + 3) for name, stage in states.items()}
        require(drawn in native["actual"], "A supposed accepted draw has no actual payer before its endpoint")
        common = [p for p in native["actual"] if all(renamed(p, width) in a for a in available.values())]
        is_final = age == source_age + len(suffix)
        rows = {}
        for name in ARMS:
            chosen = renamed(drawn if drawn in common else min(common), width) if is_final and common else choose(available[name], mapped_drawn)
            rows[name] = {"chosen": chosen, "available": list(available[name]), "before": digest(states[name])}
        if max(law) < next_real:
            with Project(bare["actual"]) as solver:
                witness = solver.obtain(law, "000")
            require(witness is not None, "A future written old law already lacks its equal predecessor assignment")
            lifted = add_private_bits(witness, choice["c"], choice["h"], width)
            require(word(lifted, mapped) == "000" and all(obeys(lifted, tuple(map(mask, v))) for v in states.values()),
                    "A future real equal word cannot be transported to all three earlier paid histories")
            lift_witnesses += 1
        report = {"birth": age, "real_law": law, "paid_law": mapped, "drawn_pair": drawn, "native_bare_pairs": {k: list(v) for k, v in native.items()},
                  "common_public_pairs": common, "paid_steps": rows}
        results.append(report)
        states = {name: stage + (mapped,) for name, stage in states.items()}
        bare = {name: stage + (law,) for name, stage in bare.items()}
        next_real += int(max(law) == next_real)
    chronology = {}
    for arm in ARMS:
        end_gate = gate(states[arm])
        first_unpaid = next((r["birth"] for r in results if r["paid_steps"][arm]["chosen"] is None), None)
        first_bad_gate = None
        if not end_gate["passes"]:
            # All later old written triples have their omitted equal words in the earlier
            # paid history by the exact applied lifts above. Thus a failure cannot heal.
            lo, hi = 0, len(suffix)
            mapped_suffix = tuple(renamed(k, width) for k in suffix)
            while lo + 1 < hi:
                mid = (lo + hi) // 2
                if gate(initial_paid[arm] + mapped_suffix[:mid])["passes"]:
                    lo = mid
                else:
                    hi = mid
            first_bad_gate = source_age + hi
            require(gate(initial_paid[arm] + mapped_suffix[:hi - 1])["passes"]
                    and not gate(initial_paid[arm] + mapped_suffix[:hi])["passes"], "Paid gate boundary did not isolate the first unavailable prefix")
        chronology[arm] = {"first_unpaid_birth": first_unpaid, "first_gate_failure": first_bad_gate, "terminal_gate": end_gate}
    failures = [age for summary in chronology.values() for age in (summary["first_unpaid_birth"], summary["first_gate_failure"]) if age is not None]
    strict = bool(results and results[-1]["common_public_pairs"]) and not failures
    return {"passes": strict, "earliest_failed_paid_prefix": min(failures, default=None), "steps": results,
            "separate_chronologies": chronology, "all_held_real_predecessors_lifted_into_each_paid_arm": lift_witnesses,
            "terminal_paid_rosters": states, "terminal_raw_rosters": bare}


def matched_endpoint(plan, completed, reading_axes, source_axes, source_missing, lost, full_cut_models):
    require(completed["passes"], "A raw candidate did not have all payable chronological prefix comparisons")
    choice = plan["selected"]
    w = choice["private_names"][0]
    table_before_after, switches = {}, {}
    for arm in ARMS:
        real, paid = completed["terminal_raw_rosters"][arm], completed["terminal_paid_rosters"][arm]
        renamed_axes = renamed(reading_axes, w)
        phases = {}
        for phase, physical, private in (("pre", real[:-1], paid[:-1]), ("post", real, paid)):
            with Project(physical) as raw_solver, Project(private) as extension:
                real_table = raw_solver.table(reading_axes, alphabet(4))
                paid_table = extension.table(renamed_axes, alphabet(4))
            require(list(real_table) == list(paid_table), "The complete paid target relation differs from its corresponding exact real stage")
            for u in real_table.values():
                extension_state = add_private_bits(u, choice["c"], choice["h"], w)
                require(strip_private_bits(extension_state, w) == u and obeys(extension_state, tuple(map(mask, private))),
                        "The matched construction changes the complete real example")
            phases[phase] = list(real_table)
        table_before_after[arm] = phases
        if arm == "actual":
            continue
        arms = {}
        for value in lost:
            s = int(full_cut_models[arm][value], 16)
            full = add_private_bits(s, choice["c"], choice["h"], w)
            require(word(s, reading_axes) == value and word(s, source_axes) in source_missing
                    and obeys(full, tuple(map(mask, paid))) and not obeys(full, tuple(map(mask, completed["terminal_paid_rosters"]["actual"]))),
                    "The exact signed restored raw state does not switch under the paid comparison")
            arms[value] = {"raw": hex(s), "paid": hex(full)}
        with Project(paid, blocked(renamed(source_axes, w), source_missing)) as new_q:
            require(all(new_q.obtain(renamed_axes, v) is None for v in lost), "An allowed-Q bypass remains in the paid cut")
        switches[arm] = arms
    return {"all_matched_tables": table_before_after, "complete_signed_switches": switches}

"""Replay the 47 saved births retaining the grown member 29 of R."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product

from fixed383 import GROUP as PARENT_GROUP, MARK, PARENT_SEAL, ancestral_path, git_bytes, locator, read_at, require, save
from actual_comparison import taken_step
from chronology370 import names, native_pairs
from near58 import GROUP, K, SEAL
from original_domain import originals
from paired_reader import cut_rosters
from payment381 import audit_layout, exact_paid_read, old
from relations370 import FLIP, Glucose4, Project, blocked, clauses, digest, held, literal_state, mask, obeys, word
from repeat_as_intermediate import R, SIGNS
from replay379 import native
from source_parent import array_prefix
from transfer381 import ORIGINALS, ORIGINAL_MASK, complete_input_classes


END = 93
BIT_PAIRS = ("00", "01", "10", "11")
SLOTS = (0, 1, 3)


@lru_cache(maxsize=2048)
def gate_exact(stage):
    """Whole-stage 6/8 verifier using only deterministic exact solver queries."""
    scene = sorted(names(stage))
    written, law_masks = set(stage), tuple(map(mask, stage))
    lane = 0
    columns = {v: 0 for v in scene}
    queries = 0
    with Glucose4(bootstrap_with=clauses(stage)) as solver:
        for law in combinations(scene, 3):
            a, b, c = law
            for w in ("001", "010", "011") if law in written else ("000", "001", "010", "011"):
                x, y = columns[a] ^ columns[b], columns[a] ^ columns[c]
                if (x if w[1] == "1" else lane ^ x) & (y if w[2] == "1" else lane ^ y):
                    continue
                queries += 1
                if not solver.solve(assumptions=held(law, w)):
                    return {"passes": False, "missing_triple": law, "missing_word": w, "exact_queries": queries}
                witness = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
                require(word(witness, law) == w and obeys(witness, law_masks), "A deterministic cover witness is invalid")
                bit = (lane + 1)
                lane |= bit
                for v in scene:
                    if (witness >> v) & 1:
                        columns[v] |= bit
    return {"passes": True, "exact_queries": queries, "retained_witnesses": lane.bit_count(),
            "all_triple_projections": len(scene) * (len(scene) - 1) * (len(scene) - 2) // 6}


def gate(stage):
    return gate_exact(tuple(sorted(stage)))


@dataclass
class Comparison:
    arm: object
    first_failure: dict | None = None

    def clone(self):
        return Comparison(self.arm, self.first_failure)

    def write(self, birth, law, payer, *, exact=True):
        if self.first_failure:
            return {"passes": False, "stopped_at": self.first_failure["birth"]}
        offered, fixed = self.arm.names(law), self.arm.names(payer)
        choices = sorted(set(combinations(offered, 2)) & native_pairs(self.arm.paid))
        chosen = fixed if exact or fixed in choices or not choices else choices[0]
        checked = taken_step(self.arm.paid, offered, chosen, gate_check=gate)
        checked.update(birth=birth, uses_recorded_payer=chosen == fixed and checked["passes"])
        if checked["passes"]:
            self.arm = self.arm.append(law)
        else:
            self.first_failure = checked
        return checked


def direct_tape():
    old_donor = read_at(PARENT_SEAL, ancestral_path("donors", PARENT_GROUP))
    old_source = read_at(PARENT_SEAL, ancestral_path("formation", PARENT_GROUP))
    base = tuple(map(tuple, old_donor["base"]))
    past = tuple(map(tuple, old_source["births"]))
    physical = git_bytes(SEAL, locator("N", GROUP)).decode("ascii")
    suffix = tuple(map(tuple, array_prefix(physical, "births", END - MARK)))
    tape = past + suffix
    offers = tuple(old_source["accepted_events"]) + tuple(array_prefix(physical, "accepted_events", END - MARK))
    constant = read_at(SEAL, locator("source", GROUP, compressed=True))
    s, j = constant["source"], constant["founder"]
    source = {"birth": s["source_birth"], "law": tuple(s["source_knot"]), "axes": tuple(s["quartet"]),
              "forbidden": tuple(s["old_excluded"]), "lower_index": s["starting_index"], "lower_law": tuple(s["starting_knot"]),
              "prior_introduction": {"birth": j["founder_birth"], "holder": j["g"], "erased": tuple(j["founder_knot"])}}
    require(source["birth"] == 24 and source["prior_introduction"]["birth"] == 20 and source["lower_index"] == 13
            and len(tape) == END and tape[K - 1] == (4, 13, 29), "The fixed source, repeat or finite suffix changed")
    actual = []
    for age, (event, law) in enumerate(zip(offers, tape, strict=True), 1):
        prior = base + tape[:age - 1]
        payer = tuple(event["held_pair"])
        supporters = [i for i, k in enumerate(prior) if set(payer) < set(k)]
        require(supporters and event["payer_roster_indices"] == supporters and event["birth"] == age
                and tuple(event["knot"]) == law and event["stage_sha256"] == digest(prior + (law,)),
                "An actual held pair or stage differs in the bounded tape")
        actual.append(payer)
    return base, tape, tuple(actual), source, constant


def local_arms(before, new, draw):
    p = max(names(before)) + 1
    require(p == 39 and draw == (13, 29), "The recorded local comparison changes fresh names or the physical payer")
    q = p + 1
    sponsor = ((0, 10, p), (0, p, q))
    paid = before
    refused_first = taken_step(before, (0, 2, p), (0, 2), gate_check=gate)
    require(not refused_first["passes"], "An earlier private anchor succeeds under exact replay")
    for law, pair in zip(sponsor, ((0, 10), (0, p)), strict=True):
        require(taken_step(paid, law, pair, gate_check=gate)["passes"], "A fixed local sponsor is not whole-stage legal")
        paid += (law,)
    third, = set(new) - set(draw)
    null = (third, p, q)
    branches = {"physical": old.Arm(before + (new,), before + (new,), p, 0, ()), "bare_K": old.Arm(before, before, p, 0, ()),
                "framed_true": old.Arm(before + (new,), paid + (new,), p, 2, ((p, 0, 1), (q, third, 1))),
                "framed_neutral": old.Arm(before, paid + (null,), p, 2, ((p, 0, 1), (q, third, 1)))}
    require(gate(before)["passes"] and taken_step(paid, new, draw, gate_check=gate)["passes"]
            and taken_step(paid, null, (p, q), gate_check=gate)["passes"], "The fixed local comparison gates fail")
    layout = {label: audit_layout(arm) for label, arm in branches.items()}
    return {label: Comparison(arm) for label, arm in branches.items()}, {"first_refusal": refused_first, "selected_anchor": (0, 10),
                                                                        "private_names": (p, q), "layouts": layout}


def ancestor_arms(base, births, payers, source, saved):
    """Restore known source-only templates and the first accepted D request."""
    fixed = saved["ancestral_chronology"]
    stage = base + births[:MARK]
    require(tuple(map(tuple, fixed["initial_raw"])) == stage, "The predecessor paid templates use a different origin")
    initial = {k: tuple(map(tuple, v)) for k, v in fixed["initial_paid"].items()}
    context = saved["prepared_pairs"]["context"]
    piv, priv = context["width"], tuple(map(tuple, context["private_bits"]))
    d = source["lower_index"]
    d_real = base[:d] + base[d + 1:] + births[:MARK]
    j = source["prior_introduction"]["birth"]
    j_real = base + births[:j - 1] + births[j:MARK]
    requested, = [x for x in saved["prepared_pairs"]["dispositions"] if x["pair"] == [13, 21]]
    prep = requested["selection"]
    extras = tuple(map(tuple, prep["laws"]))
    donors = tuple(map(tuple, prep["required_pairs"]))
    require(requested["passes"] and saved["first_D_request"]["birth"] == 26 and (13, 21) not in native_pairs(d_real),
            "The inherited lower shadow differs")
    for native, alternative in (("keep_M_K", "actual"), ("omit_D", "omit_starting")):
        appended = initial[native]
        for law, pair in zip(extras, donors, strict=True):
            require(taken_step(appended, law, pair, gate_check=gate)["passes"], "A lower shadow sponsor differs")
            appended += (law,)
        require(appended == tuple(map(tuple, requested["rosters"][alternative])), "A later paid comparison changes its source-only shadow")
    prepared = {
        "intact_ancestor": old.Arm(stage, initial["keep_M_K"], piv, 3, priv),
        "omit_M": old.Arm(stage[:-1], initial["omit_M"], piv, 3, priv),
        "omit_J": old.Arm(j_real, initial["omit_J"], 28, 1, ((28, 14, 1),)),
        "omit_D": old.Arm(d_real, initial["omit_D"] + extras, piv, 4, priv + ((prep["z"], prep["x"], 1),)),
        "requested_intact": old.Arm(stage, initial["keep_M_K"] + extras, piv, 4, priv + ((prep["z"], prep["x"], 1),)),
    }
    starts = {k: audit_layout(arm) for k, arm in prepared.items()}
    live = {k: Comparison(arm) for k, arm in prepared.items()}
    for age, (law, draw) in enumerate(zip(births[MARK:K], payers[MARK:K], strict=True), MARK + 1):
        if age == 25:
            require(draw in native_pairs(d_real), "An earlier D request was actually available")
        if age == 26:
            require(draw == (13, 21) and draw not in native_pairs(d_real), "The frozen D shadow was not selected by the first actual request")
        d_real += (law,)
        if age == K:
            skip = {"older_omit_K": live["intact_ancestor"].clone(), "omit_M_K": live["omit_M"].clone()}
        for label, arm in live.items():
            arm.write(age, law, draw, exact=label == "omit_J" or (age == 26 and label in ("omit_D", "requested_intact")))
        if age == K:
            live.update(skip)
    return live, starts


def sign_panels(raw, withdrawn, target, signs, filters):
    answer = {}
    for k, spec in filters.items():
        with Project(raw, blocked(*spec) if spec else ()) as view:
            result = {}
            for w in signs:
                value = view.obtain(target, w)
                if value is None:
                    result[w] = None
                    continue
                violation = [law for law in withdrawn if not obeys(value, (mask(law),))]
                require(violation and (spec is None or word(value, spec[0]) not in spec[1]),
                        "A reported cut word has an invalid omission or source reimposition")
                result[w] = {"full_state": literal_state(value, raw, target, w), "violated_omissions": violation,
                             "R_word": word(value, R), "original_input": hex(value & ORIGINAL_MASK)}
            require(len({r is None for r in result.values()}) == 1, "The exact target cut loses complementary symmetry")
        answer[k] = result
    return answer


def old_and_new_pairs(raw, intact, axes, holder_slot, signs):
    h = axes[holder_slot]
    anchors = tuple(v for i, v in enumerate(axes) if i != holder_slot and v in ORIGINALS)
    summary = {}
    for s in signs:
        with Project(raw) as erased, Project(intact) as kept:
            restored = originals(erased, axes, s)
            paired, distribution, witnesses = {}, Counter(), {}
            for u, state in sorted(restored.items()):
                hold = held(ORIGINALS, word(u, ORIGINALS))
                allowed = {w: t for w in BIT_PAIRS if (t := kept.obtain((29, h), w, hold)) is not None}
                require(all(v & ORIGINAL_MASK == u and word(v, anchors) == word(state, anchors) for v in allowed.values()),
                        "A same-original witness changes an original anchor")
                state_words = word(state, (29, h))
                options = tuple(allowed)
                distribution[options] += 1
                paired[hex(u)] = {"cut_29_h": state_words, "intact_29_h_options": options,
                                  "earlier_29_must_reverse": bool(allowed) and all(w[0] != state_words[0] for w in options),
                                  "current_h_can_keep_value": any(w[1] == state_words[1] for w in allowed)}
                if options not in witnesses:
                    witnesses[options] = {"full_original": hex(u), "retained_original_values": word(state, anchors),
                                          "cut": hex(state), "any_intact_by_grown_pair": {w: hex(v) for w, v in allowed.items()}}
        summary[s] = {"returning_originals": len(paired), "any_intact_same_original": sum(bool(r["intact_29_h_options"]) for r in paired.values()),
                      "forced_reverse_29": sum(r["earlier_29_must_reverse"] for r in paired.values()),
                      "some_intact_keeps_h": sum(r["current_h_can_keep_value"] for r in paired.values()),
                      "exact_allowed_intact_grown_pairs": [{"words": k, "full_originals": n} for k, n in sorted(distribution.items())],
                      "per_original_29_h": paired, "full_state_examples": list(witnesses.values())}
    return {"retained_originals": anchors, "signed": summary}


def candidate(base, births, age, law, draw, axes, slot, signs, allowed, source, repeated, live):
    intact = base + births[:age]
    cuts = cut_rosters(base, births, age, source, repeated)
    filters = {"open": None, "Q_only": (source["axes"], source["forbidden"]), "R_only": (R, SIGNS)}
    raw = {label: sign_panels(roster, gone, axes, signs, filters) for label, (roster, gone) in cuts.items()}
    classification = {label: {k: all(r.values()) for k, r in modes.items()} for label, modes in raw.items()}
    input_checks = complete_input_classes(intact[:-1], intact, axes, signs, slot, 29)
    table = {}
    along = {"physical": None, "bare_K": "omit_K", "framed_true": None, "framed_neutral": "omit_K",
             "intact_ancestor": None, "requested_intact": None, "omit_M": "omit_M", "older_omit_K": "omit_K",
             "omit_M_K": "omit_M_K", "omit_D": "omit_D", "omit_J": "omit_J"}
    reached = {name: state.arm for name, state in live.items() if state.first_failure is None}
    for name, arm in reached.items():
        require(arm.bare == (intact if along[name] is None else cuts[along[name]][0]),
                "A funded comparison changes other physical laws beyond its designated omissions")
    for name, item in exact_paid_read(reached, axes, signs, filters).items():
        checked = {mode: set(out["possible"]) == set(signs) for mode, out in item["results"].items()}
        expected = classification[along[name]] if along[name] else {k: False for k in filters}
        require(checked == expected, "A paid whole-state target projection differs from its literal signed omissions")
        table[name] = {"signed_booleans": checked, "exact_real_projection": item}
    matches = old_and_new_pairs(cuts["omit_K"][0], intact, axes, slot, signs) if classification["omit_K"]["open"] else None
    ancestral_same_input = {label: old_and_new_pairs(cuts[label][0], intact, axes, slot, signs)
                            for label in ("omit_D", "omit_J") if classification[label]["open"]}
    return {"birth": age, "knot": law, "actual_payer": draw, "holder": axes[slot], "slot": slot, "target": axes, "words": signs,
            "native_K1_K3": native(axes, allowed, slot), "same_intact_original_siblings": input_checks, "literal_reimposition": classification,
            "signed_literal_states": raw, "funded_whole_state_results": table,
            "immediate_same_originals_and_grown_values": matches, "ancestral_returned_originals": ancestral_same_input}


def run():
    base, births, payers, source, archived = direct_tape()
    repeated = {"birth": K, "knot": births[K - 1]}
    local, lm = local_arms(base + births[:K - 1], repeated["knot"], payers[K - 1])
    older, older_init = ancestor_arms(base, births, payers, source, archived)
    arms = local | older
    tally, rows, daily = Counter(), [], []
    for age in range(K + 1, END + 1):
        law, draw = births[age - 1], payers[age - 1]
        prefix = base + births[:age - 1]
        current = {k: a.write(age, law, draw) for k, a in arms.items()}
        require(current["physical"]["uses_recorded_payer"], "The recorded actual old or fresh proposal fails its native gate")
        local_funded = all(current[k].get("uses_recorded_payer", False) for k in local)
        older_funded = all(current[k].get("uses_recorded_payer", False) for k in older)
        tally.update(physical_births=1, local_fully_funded=local_funded, older_fully_funded=older_funded)
        holders = sorted(h for h in law if h >= 27 and h != 29 and h in names(prefix))
        tally.update(births_with_eligible_use=bool(holders), registered_panels=len(holders) * len(SLOTS))
        daily.append({"birth": age, "physical_knot": law, "drawn_payer": draw, "eligible_holders": holders,
                      "paid": {k: {p: rv[p] for p in ("passes", "uses_recorded_payer", "donors", "before_sha256", "stopped_at") if p in rv}
                               for k, rv in current.items()}})
        with Project(prefix) as a, Project(prefix + (law,)) as b:
            for h, slot in product(holders, SLOTS):
                axes = R[:slot] + (h,) + R[slot + 1:]
                before, after = a.table(axes), b.table(axes)
                require(after.keys() <= before.keys(), "A retained old reading gains a word at an append")
                changed = sorted(before.keys() - after.keys())
                tally.update(changed_panels=bool(changed))
                if (len(before), len(after)) == (16, 14):
                    require(changed[0].translate(FLIP) == changed[1], "An exact old-slot loss has no complementary mate")
                    rows.append(candidate(base, births, age, law, draw, axes, slot, tuple(changed), list(after), source, repeated, arms))
                    tally.update(exact_complementary_losses=1)
    require((tally["physical_births"], tally["registered_panels"], tally["exact_complementary_losses"]) == (47, 150, 5),
            "The complete exact old-slot denominator differs")
    local_candidates = [row for row in rows if row["immediate_same_originals_and_grown_values"]]
    require([r["birth"] for r in local_candidates] == [74, 77], "The registered later cuts restore at different births")
    for row, live, n in zip(local_candidates, (12, 13), (15, 16), strict=True):
        require(row["literal_reimposition"]["omit_K"] == {"open": True, "Q_only": True, "R_only": False}
                and row["literal_reimposition"]["omit_M_K"] == {"open": True, "Q_only": True, "R_only": False}
                and not any(row["literal_reimposition"][k]["open"] for k in ("omit_M", "omit_D", "omit_J"))
                and all(s["returning_originals"] == n and s["any_intact_same_original"] == live and s["forced_reverse_29"] == live
                        and s["some_intact_keeps_h"] == live for s in row["immediate_same_originals_and_grown_values"]["signed"].values()),
                "One same-original retained-29 reading lacks its reported R-only restoration")
    lower, = [r for r in rows if r["literal_reimposition"]["omit_D"]["open"]]
    require((lower["birth"], lower["target"]) == (77, (44, 4, 29, 25))
            and lower["literal_reimposition"]["omit_D"] == lower["literal_reimposition"]["omit_J"]
            == {"open": True, "Q_only": False, "R_only": True}
            and not lower["literal_reimposition"]["omit_K"]["open"], "The lower-exclusive reading is not the separate birth-77 read")
    return {"seal": SEAL, "stream": GROUP, "first_checked_birth": K + 1, "last_checked_birth": END,
            "R_axes": R, "source_Q_axes": source["axes"], "fixed_ancestral_projection": older_init,
            "fixed_matched_fresh_source": lm, "counts": tally, "per_age_native_payments": daily,
            "exact_candidate_results": rows, "first_comparison_failures": {k: v.first_failure for k, v in arms.items() if v.first_failure},
            "no_physical_draws_or_seeded_proposer_replays": True}


if __name__ == "__main__":
    result = run()
    print(save("retained_originals_referee.json.gz", result, compressed=True))
    print(dict(result["counts"]))
    print({k: v["birth"] for k, v in result["first_comparison_failures"].items()})

"""Read the fixed five-name projection on stream 6 at the saved birth 77."""

from itertools import product

from fixed383 import GROUP as PARENT_GROUP, MARK, PARENT_SEAL, ancestral_path, git_bytes, locator, read_at, require, save
from near58 import GROUP, K, SEAL
from original_domain import originals
from paired_reader import cut_rosters
from payment381 import audit_layout
from relations370 import Project, blocked, digest, held, word
from retained_originals import ancestor_arms, local_arms
from repeat_as_intermediate import R, SIGNS
from source_parent import array_prefix
from transfer381 import ORIGINALS


AGE = 77
FIVE = (3, 4, 29, 25, 44)
LABELS = {"physical": "intact", "bare_K": "omit_K", "framed_true": "intact", "framed_neutral": "omit_K",
          "intact_ancestor": "intact", "requested_intact": "intact", "omit_M": "omit_M", "older_omit_K": "omit_K",
          "omit_M_K": "omit_M_K", "omit_D": "omit_D", "omit_J": "omit_J"}


def frozen_prefix():
    lower = read_at(PARENT_SEAL, ancestral_path("donors", PARENT_GROUP))
    origin = read_at(PARENT_SEAL, ancestral_path("formation", PARENT_GROUP))
    prefix = tuple(map(tuple, origin["births"]))
    upper = git_bytes(SEAL, locator("N", GROUP)).decode("ascii")
    births = prefix + tuple(map(tuple, array_prefix(upper, "births", AGE - MARK)))
    events = origin["accepted_events"] + array_prefix(upper, "accepted_events", AGE - MARK)
    base = tuple(map(tuple, lower["base"]))
    s = read_at(SEAL, locator("source", GROUP, compressed=True))
    m, j = s["source"], s["founder"]
    source = {"birth": m["source_birth"], "law": tuple(m["source_knot"]), "axes": tuple(m["quartet"]),
              "forbidden": tuple(m["old_excluded"]), "lower_index": m["starting_index"], "lower_law": tuple(m["starting_knot"]),
              "prior_introduction": {"birth": j["founder_birth"], "holder": j["g"], "erased": tuple(j["founder_knot"])}}
    draws = []
    for age, (law, e) in enumerate(zip(births, events, strict=True), 1):
        pre = base + births[:age - 1]
        payer = tuple(e["held_pair"])
        donors = [i for i, settled in enumerate(pre) if set(payer) < set(settled)]
        require(donors and donors == e["payer_roster_indices"] and e["birth"] == age and tuple(e["knot"]) == law
                and e["stage_sha256"] == digest(pre + (law,)), "A sealed actual accepted birth or held payer differs")
        draws.append(payer)
    require(len(births) == AGE and births[AGE - 1] == (3, 13, 44) and draws[AGE - 1] == (3, 13),
            "The fixed requested actual write differs")
    return base, births, tuple(draws), source, s


def tables(roster, axes, filters):
    vocabulary = tuple("".join(x) for x in product("01", repeat=len(axes)))
    result = {}
    for label, spec in filters.items():
        with Project(roster, blocked(*spec) if spec else ()) as p:
            result[label] = sorted(p.table(axes, vocabulary))
    return result


def side(base, births, age, source, repeated, arms, filters):
    raw = {"intact": base + births[:age]} | {k: stage for k, (stage, _) in cut_rosters(base, births, age, source, repeated).items()}
    out = {"raw_tables": {name: tables(r, FIVE, filters) for name, r in raw.items()}, "paid": {}}
    for name, tracked in arms.items():
        require(tracked.first_failure is None, "A named paid control stops before a requested stage")
        a, exact = tracked.arm, out["raw_tables"][LABELS[name]]
        require(a.bare == raw[LABELS[name]], "A funded arm changes additional physical laws")
        paid = tables(a.paid, a.names(FIVE), {k: (a.names(s[0]), s[1]) if s else None for k, s in filters.items()})
        require(exact == paid, "A funded full quintet projection disagrees with its exact physical roster")
        out["paid"][name] = {"literal_reference": LABELS[name], "exact_same_tables": True, "constructive_projection": audit_layout(a)}
    return raw, out


def projection_info(previous, current, dropped=None):
    def forget(words):
        return set(words) if dropped is None else {w[:dropped] + w[dropped + 1:] for w in words}
    origin, after = [forget(panel["intact"]["open"]) for panel in (previous, current)]
    lost = origin - after
    added, restored = {}, {}
    for name, modes in current.items():
        if name != "intact":
            granted = {rule: forget(words) for rule, words in modes.items()}
            added[name] = {rule: sorted(words - after) for rule, words in granted.items()}
            restored[name] = {rule: sorted(words & lost) for rule, words in granted.items()}
    intersections = {}
    for label, collection in (("newly_lost", restored), ("all_newly_available_in_cut", added)):
        k, mk, d, j = (set(collection[tag]["open"]) for tag in ("omit_K", "omit_M_K", "omit_D", "omit_J"))
        intersections[label] = {"K_and_D": sorted(k & d), "K_and_J": sorted(k & j), "K_and_both": sorted(k & d & j),
                                "joint_MK_and_D": sorted(mk & d), "joint_MK_and_J": sorted(mk & j),
                                "joint_MK_and_both": sorted(mk & d & j)}
    return {"axes": FIVE if dropped is None else FIVE[:dropped] + FIVE[dropped + 1:],
            "intact_before": sorted(origin), "intact_after": sorted(after), "newly_lost": sorted(lost),
            "restored_newly_lost": restored, "all_additional_cut_words": added, "common_words": intersections}


def same_originals(raw, arms, view):
    axes = view["axes"]
    kwords = view["all_additional_cut_words"]["omit_K"]["open"]
    dwords = view["all_additional_cut_words"]["omit_D"]["open"]
    jwords = view["all_additional_cut_words"]["omit_J"]["open"]
    outcome = {}
    for cut, signs in (("omit_K", kwords), ("omit_D", dwords), ("omit_J", jwords)):
        info = {}
        for w in signs:
            with Project(raw[cut]) as a, Project(raw["intact"]) as b:
                supports = originals(a, axes, w)
                complete = {}
                for u, state in sorted(supports.items()):
                    same = b.obtain((), "", held(ORIGINALS, word(u, ORIGINALS)))
                    if same is not None:
                        complete[u] = (state, same)
            sample = next(({"original": hex(u), "cut_state": hex(x), "intact_state": hex(y),
                            "cut_five": word(x, FIVE), "intact_five": word(y, FIVE)}
                           for u, (x, y) in complete.items()), None)
            info[w] = {"cut_originals": len(supports), "also_intact": len(complete), "sample_pair": sample,
                       "full_originals_sha256": digest(sorted(supports)), "also_intact_originals_sha256": digest(sorted(complete))}
            if cut == "omit_K":
                mirror = arms["framed_neutral"].arm
                with Project(mirror.paid) as solver:
                    paid = originals(solver, mirror.names(axes), w)
                require(set(paid) == set(supports), "The neutral comparison changes the complete original domain")
                info[w]["matched_neutral_same_originals"] = True
        outcome[cut] = info
    return outcome


def earlier_missing_projection(raw, after, view):
    """Resolve the two old-only overlaps on the four names that omit 29."""
    slot = FIVE.index(29)
    common = view["common_words"]["all_newly_available_in_cut"]["joint_MK_and_both"]
    result = {}
    for w in common:
        require(w not in view["intact_before"] and w not in view["intact_after"],
                "The older common restoration appears to be a new birth-77 loss")
        possible_sources = {}
        for tag in ("omit_M_K", "omit_D", "omit_J"):
            with Project(raw[tag]) as p, Project(raw["intact"]) as q:
                states = originals(p, view["axes"], w)
                still_exists = {u for u in states if q.obtain((), "", held(ORIGINALS, word(u, ORIGINALS))) is not None}
            full_words = [a for a in after[tag]["open"] if a[:slot] + a[slot + 1:] == w]
            possible_sources[tag] = {"complete_five_word_extensions": full_words, "complete_original_inputs": list(map(hex, sorted(states))),
                                     "same_complete_original_has_intact_completion": list(map(hex, sorted(still_exists)))}
        shared_5 = set(possible_sources["omit_M_K"]["complete_five_word_extensions"])
        require(all(not shared_5.intersection(possible_sources[tag]["complete_five_word_extensions"]) for tag in ("omit_D", "omit_J")),
                "The apparent projection-only overlap shares a five-name extension")
        pair_originals = set(possible_sources["omit_M_K"]["complete_original_inputs"])
        result[w] = {"literal_cuts": possible_sources, "joint_and_D_common_originals": sorted(
            pair_originals.intersection(possible_sources["omit_D"]["complete_original_inputs"])),
            "joint_and_J_common_originals": sorted(pair_originals.intersection(possible_sources["omit_J"]["complete_original_inputs"]))}
    require(set(result) == {"0101", "1010"}, "The older overlap on forgetting 29 changes")
    return result


def run():
    base, births, draws, source, saved = frozen_prefix()
    repeated = {"birth": K, "knot": births[K - 1]}
    old, _ = ancestor_arms(base, births, draws, source, saved)
    local, _ = local_arms(base + births[:K - 1], births[K - 1], draws[K - 1])
    live = local | old
    filters = {"open": None, "Q_only": (source["axes"], source["forbidden"]), "R_only": (R, SIGNS)}
    timeline = []
    for age in range(K + 1, AGE + 1):
        if age == AGE:
            _, prev = side(base, births, age - 1, source, repeated, live, filters)
        moves = {name: a.write(age, births[age - 1], draws[age - 1]) for name, a in live.items()}
        require(all(x.get("uses_recorded_payer", False) for x in moves.values()),
                "A requested chronological paid comparison refuses the actual pair or gate")
        timeline.append({"birth": age, "law": births[age - 1], "actual_pair": draws[age - 1],
                         "all_paid_gate_legal": True, "payer_donor_indices": {k: v["donors"] for k, v in moves.items()}})
    raw, after = side(base, births, AGE, source, repeated, live, filters)
    a, b = prev["raw_tables"], after["raw_tables"]
    joint = projection_info(a, b)
    erasures = {}
    for slot, v in enumerate(FIVE):
        row = projection_info(a, b, slot)
        measured = row["axes"]
        for label, laws in raw.items():
            direct = tables(laws, measured, {"open": None})["open"]
            via_five = sorted({w[:slot] + w[slot + 1:] for w in b[label]["open"]})
            require(direct == via_five, "Existentially forgetting a fifth identity disagrees with exact direct projection")
        erasures[v] = row
    require((len(joint["intact_before"]), len(joint["intact_after"])) == (26, 22)
            and joint["newly_lost"] == ["00110", "01110", "10001", "11001"]
            and not any(z["open"] for z in joint["restored_newly_lost"].values()), "A physical five-name loss unexpectedly returns")
    require(all(not any(v["newly_lost"].values()) for v in [r["common_words"] for r in erasures.values()]),
            "Forgetting one name yields a newly lost word returned by common omissions")
    return {"seal": SEAL, "read_only_through_birth": AGE, "stream": GROUP, "actual_birth_77": births[AGE - 1],
            "actual_payer": draws[AGE - 1], "ordered_five_names": FIVE,
            "exact_before": prev, "exact_after": after, "joint_five": joint, "each_four_name_projection": erasures,
            "complete_original_overlap_for_five_cut_extras": same_originals(raw, live, joint),
            "complete_original_overlap_on_four_name_example_dropping_25": same_originals(raw, live, erasures[25]),
            "common_pair_only_after_dropping_29_and_already_absent_before_77": earlier_missing_projection(raw, b, erasures[29]),
            "chronological_payments": timeline, "new_draws": 0}


if __name__ == "__main__":
    x = run()
    print(save("shared_five_referee.json.gz", x, compressed=True))
    print(x["joint_five"]["newly_lost"])
    print({v: (r["newly_lost"], r["common_words"]) for v, r in x["each_four_name_projection"].items()})

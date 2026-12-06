"""Independently score strictly later uses and all five signed deletion conditions."""

from collections import Counter

from origin391 import CAP, GROWN, MARK, SLOT, T_WORDS, native, require
from original_domain import originals
from payment381 import exact_paid_read
from read389 import TEN
from relations370 import FLIP, Project, blocked, held, literal_state, word
from score385 import born_clock
from source391 import ALIGNED, MODES, READINGS, ROLE, ROUTES, omit
from transfer381 import ORIGINALS, ORIGINAL_MASK, reverse_at


REVERSALS = {
    99: ("remove_99", 58, "framed_Y_neutral", "framed_Y_true"),
    65: ("remove_65", 46, "framed_X_neutral", "framed_X_true"),
    58: ("remove_58", 44, "framed_neutral", "framed_true"),
}
RESTORED = {
    "omit_99": "remove_99", "fresh_null_99": "remove_99",
    "omit_65": "remove_65", "fresh_null_65": "remove_65",
    "bare_K": "remove_58", "fresh_null": "remove_58", "omit_D": "omit_D", "omit_J": "omit_J",
}
THIRTEEN = (*TEN, "bare_Y", "framed_Y_true", "framed_Y_neutral")
CORE = ("aligned_sign", "all_intact_siblings", "newest_only_T", "fixed_99_mate", "inherited_65_only_S",
        "older_58_only_R", "lower_only_Q", "introducing_only_Q")
GATE_NAMES = (*CORE, "fixed_65_mate", "fixed_58_mate", "raw_core", "raw_primary", "raw_strongest",
              "all_seventeen_paid", "core", "primary", "strongest")


def mask_of(values):
    return sum(1 << int(w, 2) for w in values)


def aligned(lost):
    index = lossy_retained(lost)
    return index[0] * len(lost) if len(set(index)) == 1 else None


def lossy_retained(word):
    return word[:SLOT] + word[SLOT + 1:]


def input_units(original):
    return held(ORIGINALS, word(original, ORIGINALS))


def intact_siblings(pre, post, axes, value):
    sibling = reverse_at(value, SLOT)
    outcomes, counts = [], Counter()
    with Project(pre) as before, Project(post) as after:
        cohort = originals(before, axes, value)
        for u, v in sorted(cohort.items()):
            units = input_units(u)
            paired = after.obtain(axes, sibling, units)
            surviving = paired if paired is not None else after.obtain((), "", units)
            kind = "sibling" if paired is not None else "erased" if surviving is None else "requires_retained_grown_change"
            require(surviving is None or surviving & ORIGINAL_MASK == u, "A returned original assignment switched some original value")
            counts[kind] += 1
            outcomes.append({"original_input": hex(u), "before": hex(v), "after_sibling": None if paired is None else hex(paired),
                             "any_intact": None if surviving is None else hex(surviving), "class": kind})
    require(cohort, "A newly excluded word has no full prior extension")
    return {"word": value, "sibling": sibling, "signed_counts": dict(counts), "rows": outcomes,
            "cohort": len(cohort), "all_survive": counts["sibling"] == len(cohort)}


def restore(cut, key, axes, value, source_sign):
    stage, removed = cut
    label = ROUTES[key]
    source, forbidden = READINGS[label]
    expected = None if source_sign is None else ALIGNED[source_sign][label]
    with Project(stage) as q, Project(stage, blocked(source, forbidden)) as redrawn:
        paths = {w: q.obtain(axes, value, held(source, w)) for w in forbidden}
        states = originals(q, axes, value)
        bypass = redrawn.obtain(axes, value)
    alternative = None
    if states and expected is not None:
        with Project(stage, blocked(source, (expected,))) as q:
            alternative = q.obtain(axes, value)
        require((alternative is None) == (bypass is None and paths[expected.translate(FLIP)] is None),
                "The single required source word is insufficient to explain all returned states")
    require(bool(states) == (bypass is not None or any(w is not None for w in paths.values())),
            "The independent literal join and partition disagree")
    only = bool(states) and expected is not None and alternative is None
    models = {hex(u): {"raw": literal_state(v, stage, axes, value, removed[0]), "source_word": word(v, source)}
              for u, v in sorted(states.items())}
    return states, {"source_mark": label, "expected_source_word": expected, "count": len(models), "originals": models,
                    "only_aligned": only, "aligned_bypass": alternative, "reimposing_source_blocks_all": bool(models) and bypass is None,
                    "sole_source_paths": {w: None if v is None else hex(v) for w, v in paths.items()}}


def original_mates(stage, returning, axes, target, mover):
    ordered = tuple(port for port in GROWN if port != mover)
    compared = tuple(axes.index(v) for v in ordered)
    held_word = "".join(target[k] for k in compared)
    index = axes.index(mover)
    opposite = reverse_at(target, index)
    rows, counts = [], Counter()
    with Project(stage) as q:
        for u, v in sorted(returning.items()):
            fixed_u = input_units(u)
            pins = fixed_u + held(ordered, held_word)
            require(q.obtain(axes, target, fixed_u) is None, "A returned target was still possible in the intact roster")
            fixed = q.obtain(axes, opposite, fixed_u)
            released = fixed if fixed is not None else q.obtain((mover,), opposite[index], pins)
            unchanged = q.obtain((mover,), target[index], pins)
            counts.update(fixed_h_admits_reversal=fixed is not None, released_h_admits_reversal=released is not None,
                          released_h_requires_reversal=released is not None and unchanged is None)
            rows.append({"original_input": hex(u), "restoration": hex(v),
                         "intact_fixed_h_and_reversed": None if fixed is None else hex(fixed),
                         "intact_released_h_and_reversed": None if released is None else hex(released),
                         "intact_released_h_without_reversal": None if unchanged is None else hex(unchanged)})
    return {"moving": mover, "held": ordered, "h": axes[SLOT], "counts": dict(counts), "rows": rows}


def live_signs(case, births):
    _, cuts = omit(case, births)
    broad, controlled = {}, {}
    for role, key in RESTORED.items():
        label = ROUTES[key]
        read, excluded = READINGS[label]
        with Project(cuts[key][0]) as q:
            broad[role] = [p for p in sorted(excluded) if q.obtain(read, p) is not None]
            controlled[role] = [s for s in T_WORDS if q.obtain(GROWN, s[0] * 3, held(read, ALIGNED[s][label])) is not None]
        require(len(broad[role]) in (0, 2) and len(controlled[role]) in (0, 2), "A source projection changes under global complementation")
    return broad, controlled


def exact_candidate(case, births, panel, live, all_paid):
    stage, cuts = omit(case, births)
    axes, losses = panel["axes"], panel["words_lost"]
    require(set(axes).isdisjoint(ORIGINALS) and len(losses) == 2 and losses[0].translate(FLIP) == losses[1],
            "A candidate differs from its all-grown directly reused signed shape")
    with Project(stage) as q:
        post = q.table(axes)
    canonical = native(axes, post, SLOT)
    require(all(a.bare == (stage if ROLE[k] == "intact" else cuts[ROLE[k]][0]) for k, a in live.items()),
            "A surviving paid branch has a changed literal law list")
    paid = exact_paid_read(live, axes, losses, MODES)
    signs = {}
    for value in losses:
        source_sign = aligned(value)
        returns = {key: restore(cuts[key], key, axes, value, source_sign) for key in ROUTES}
        siblings = intact_siblings(stage[:-1], stage, axes, value)
        comparisons = {age: original_mates(stage, returns[cut][0], axes, value, moving)
                       for age, (cut, moving, _, _) in REVERSALS.items()}
        gates = {"aligned_sign": source_sign is not None, "all_intact_siblings": siblings["all_survive"],
                 "newest_only_T": returns["remove_99"][1]["only_aligned"], "inherited_65_only_S": returns["remove_65"][1]["only_aligned"],
                 "older_58_only_R": returns["remove_58"][1]["only_aligned"], "lower_only_Q": returns["omit_D"][1]["only_aligned"],
                 "introducing_only_Q": returns["omit_J"][1]["only_aligned"]}
        gates.update({f"fixed_{age}_mate": v["counts"].get("fixed_h_admits_reversal", 0) > 0 for age, v in comparisons.items()})
        raw_core = all(gates[name] for name in CORE)
        raw_primary = raw_core and gates["fixed_65_mate"]
        raw_strongest = raw_primary and gates["fixed_58_mate"]
        gates.update(raw_core=raw_core, raw_primary=raw_primary, raw_strongest=raw_strongest, all_seventeen_paid=all_paid,
                     core=raw_core and all_paid, primary=raw_primary and all_paid, strongest=raw_strongest and all_paid)
        signs[value] = {"source_sign": source_sign, "gates": gates, "siblings": siblings,
                        "restorations": {k: v[1] for k, v in returns.items()}, "mates": comparisons}
    pair = {key: all(v["gates"][key] for v in signs.values()) for key in GATE_NAMES}
    return {"panel": panel, "words": losses, "signed": signs, "paid": paid, "gates": pair, "native": canonical}


def scan(case, suffix, payers):
    require(0 < len(suffix) == len(payers) <= CAP and set(case["roots"]) == set(ROLE) and len(THIRTEEN) == 13,
            "A released window changes the law, comparison inventory or fixed end")
    all_births = case["births"] + suffix
    born = born_clock(case["base"], all_births)
    arms = {label: a.clone() for label, a in case["roots"].items()}
    events, decisive, closures, held_closures = [], [], {}, {}
    totals = Counter(dict.fromkeys(("physical_births", "watched_holder_births", "panels", "changed", "exact", "paid_births",
                                     "all_seventeen_paid_births", "governing_thirteen_paid_births", "viable_source_sign_births",
                                     "all_source_signs_with_grown_births", "paid_and_source_sign_births", *GATE_NAMES), 0))
    signed = Counter(dict.fromkeys(GATE_NAMES, 0))
    selection = None
    open0, held0 = live_signs(case, case["births"])
    for age, (law, payer) in enumerate(zip(suffix, payers, strict=True), MARK + 1):
        moves = {role: arm.write(age, law, payer, exact=True) for role, arm in arms.items()}
        require(moves["physical"]["uses_recorded_payer"], "An accepted actual offer fails an exact paying-pair or whole-stage test")
        wide = all(v["passes"] for v in moves.values())
        narrower = all(moves[k]["passes"] for k in THIRTEEN)
        observed = all_births[:age]
        roster = case["base"] + observed
        here, older_here = live_signs(case, observed)
        for previous, current, registry in ((open0, here, closures), (held0, older_here, held_closures)):
            for role, words in current.items():
                require(set(words) <= set(previous[role]), "A fixed older signed input reopens under append")
                if not words:
                    registry.setdefault(role, age)
        eligible = sorted(v for v in law if MARK < born.get(v, 0) < age)
        totals.update(physical_births=1, watched_holder_births=bool(eligible), paid_births=wide,
                      all_seventeen_paid_births=wide, governing_thirteen_paid_births=narrower,
                      viable_source_sign_births=all(here.values()), all_source_signs_with_grown_births=all(older_here.values()),
                      paid_and_source_sign_births=wide and all(older_here.values()))
        panels = []
        if eligible:
            with Project(roster[:-1]) as before, Project(roster) as after:
                for h in eligible:
                    axis = (GROWN[0], h, *GROWN[1:])
                    was, is_now = before.table(axis), after.table(axis)
                    require(is_now.keys() <= was.keys(), "An appended law reopens an old-name target word")
                    lost = tuple(sorted(was.keys() - is_now.keys()))
                    exact = len(was) == 16 and len(is_now) == 14
                    item = {"holder": h, "holder_birth": born[h], "slot": SLOT, "axes": axis, "before_mask": mask_of(was),
                            "after_mask": mask_of(is_now), "words_lost": lost, "exact_16_to_14": exact}
                    panels.append(item)
                    totals.update(panels=1, changed=bool(lost), exact=exact)
                    if exact:
                        active = {k: v.arm for k, v in arms.items() if moves[k]["passes"]}
                        score = exact_candidate(case, observed, item, active, wide) | {"birth": age, "knot": law, "payer": payer}
                        decisive.append(score)
                        totals.update(score["gates"])
                        for s in score["signed"].values():
                            signed.update(s["gates"])
                        if score["gates"]["primary"] and selection is None:
                            selection = {**{k: score[k] for k in ("birth", "knot", "payer", "words")},
                                         **{k: item[k] for k in ("axes", "holder", "holder_birth", "slot")},
                                         "all_seventeen_paid": True, "core": True, "primary": True, "strongest": score["gates"]["strongest"]}
        events.append({"birth": age, "knot": law, "payer": payer, "eligible_holders": eligible, "panels": panels,
                       "all_primary_paid": wide, "all_seventeen_paid": wide, "governing_thirteen_paid": narrower,
                       "source_signs_open_before": open0, "source_signs_open": here, "source_signs_with_grown_before": held0,
                       "source_signs_with_grown": older_here})
        open0, held0 = here, older_here
        events[-1]["paid_moves"] = moves
        if selection is not None:
            require(age == len(all_births), "The issued tape runs beyond its earliest independently verified positive")
    return {"decision": selection, "tally": totals, "signed_tally": signed, "prefixes": events, "losses": decisive,
            "source_word_first_closed": closures, "source_word_with_grown_first_closed": held_closures,
            "first_failures": {k: v.first_failure for k, v in arms.items()}}

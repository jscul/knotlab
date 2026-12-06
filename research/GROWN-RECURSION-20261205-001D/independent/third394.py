"""Independent signed auditor for a reached shortest six-birth continuation."""

from collections import Counter, defaultdict
from itertools import combinations
from fractions import Fraction

from sweep394 import check_match, native_static_introduction, offered, panel, sequence_id
from pilot394 import exact_fraction, raw_mass
from chronology370 import names, native_pairs
from count import enumerate_menu, first_layout, independent_arms, remap, second_layout, two_histories
from origin387 import Q, R, WORDS, MARK, origin
from original_domain import originals
from relations370 import FLIP, Project, blocked, held, require, word
from replay385 import equal
from replay379 import native
from retained_originals import gate
from transfer381 import ORIGINALS, reverse_at


ROUTES = {"omit_use_two": "T", "omit_mark": "S", "bare_K": "R", "omit_D": "Q", "omit_J": "Q"}
MARKERS = {"omit_use_two": "omit_second", "fresh_true_use_two": "fresh_true_second", "fresh_null_use_two": "fresh_null_second"}
CORE = ("aligned_sign", "all_siblings", "omit_second_only_aligned", "omit_mark_only_aligned", "bare_K_only_aligned",
        "omit_D_only_aligned", "omit_J_only_aligned", "omit_second_fixed_mate")


def common_signed(source, prior, words, seen):
    claim = dict(zip(source, seen, strict=True))
    matches = [w for w in words if all(claim.get(v, w[i]) == w[i] for i, v in enumerate(prior))]
    require(len(matches) <= 1, "A signed retained word has inconsistent complement orientation")
    return next(iter(matches), None)


def config(first_mark, second_mark):
    s, sw = tuple(first_mark["axes"]), tuple(first_mark["words"])
    t, tw = tuple(second_mark["axes"]), tuple(second_mark["words"])
    h1, h2 = first_mark["holder"], second_mark["holder"]
    growing = {44, h1, h2}
    slots = [i for i, x in enumerate(t) if x in ORIGINALS]
    require(len(growing) == 3 and len(slots) == 1 and set(t) - {t[slots[0]]} == growing
            and first_mark["birth"] == MARK + 2 and second_mark["birth"] == MARK + 4
            and first_mark["holder_birth"] == MARK + 1 and second_mark["holder_birth"] == MARK + 3,
            "The prospective source must preserve strict age, both old holders and the one remaining original slot")
    align = {}
    for word0 in tw:
        s_word = common_signed(t, s, sw, word0)
        require(s_word is not None, "A verified second mark lacks its aligned first sign")
        r_word = common_signed(s, R, WORDS, s_word)
        q_word = common_signed(s, Q, WORDS, s_word)
        require(r_word is not None and q_word == r_word, "A verified first mark lacks its independent older signs")
        align[word0] = {"T": word0, "S": s_word, "R": r_word, "Q": q_word}
    return {"axes": {"T": t, "S": s, "R": R, "Q": Q}, "words": tw, "alignment": align, "slot": slots[0],
            "h1": h1, "h2": h2, "retained": tuple(x for x in t if x in growing)}


def add_selected(case, stage, arms, reading, rows, path):
    payer, spend = path
    age = reading["mark"] + 1
    row, = [q for q in rows if q["introduction"]["offer"]["held_pair"] == list(payer)]
    law, intro, status, after, _ = native_static_introduction(stage, arms, age, payer, row["introduction"], crosscheck_all=True)
    require(all(status.values()), "A promoted shortest source begins on a genuinely unpaid introduction")
    before_mark = stage + (law,)
    menu = enumerate_menu(before_mark, {law[-1]: age}, after, reading)
    chosen, = [r for r in menu["qualified"] if offered(r) == spend]
    claimed, = [q for q in row["mark_preparations"] if offered(dict(zip(("knot", "payer", "third"), q["choice"]))) == spend]
    h, b, slot, axes, words = min(map(panel, chosen["panels"]))
    next_law, next_payer, third = spend
    verified = {"birth": age + 1, "knot": next_law, "payer": next_payer, "holder": h, "holder_birth": b,
                "slot": slot, "axes": axes, "words": words}
    equal({k: claimed["mark"][k] for k in verified}, verified, "independent exact selected first or second source")
    require(all(p.write(age + 1, next_law, next_payer, exact=True)["passes"] for p in after.values()),
            "The shortest receiving source has no true complete recorded-payer replay")
    onward = check_match(case, after, before_mark, next_law, next_payer, verified, claimed["preparation"])
    require(onward is not None, "The shortest source lacks lawful neutral and true companions")
    prob = Fraction(*intro["raw_mass"]) * Fraction(*raw_mass(before_mark, next_payer, third)["raw_mass"])
    equal(exact_fraction(prob), claimed["consecutive_raw_sequence_mass"], "the shortest predecessor path factor")
    return before_mark + (next_law,), onward, verified, prob


def reconstruct_62(case, previous, first_key, second_key):
    root = case["stage"]
    stage60, arms60, first, p0 = add_selected(case, root, independent_arms(case, 1), first_layout(), previous["first"]["rows"], first_key)
    window, = [q for q in previous["second"] if sequence_id(q["after_first_path"]) == first_key]
    phase2 = second_layout(first["axes"], first["words"], first["holder"], first["birth"])
    stage62, arms62, second, p1 = add_selected(case, stage60, arms60, phase2, window["sweep"]["rows"], second_key)
    settings = config(first, second)
    require(len(arms62) == 17 and all(gate(a.arm.paid)["passes"] for a in arms62.values()), "A third source lacks one of its full lawful stage gates")
    return stage62, arms62, settings, (first, second), p0 * p1


def source_options(before, cuts, settings, h):
    t_axis = settings["axes"]["T"]
    slot, h2 = settings["slot"], settings["h2"]
    axes = t_axis[:slot] + (h,) + t_axis[slot + 1:]
    first = settings["words"][0]
    table = {}
    counts = Counter()
    possible = defaultdict(set)
    held_pairs = native_pairs(before)
    with Project(before) as board:
        table = board.table(axes)
        if len(table) != 16:
            return axes, possible, Counter(restricted_before=1)
        for status in "01":
            w = first[:slot] + status + first[slot + 1:]
            adequate = {}
            for label, branch in cuts.items():
                read = ROUTES[label]
                expected = settings["alignment"][first][read]
                with Project(branch) as q:
                    adequate[label] = q.obtain(axes, w, held(settings["axes"][read], expected)) is not None
            if not all(adequate.values()):
                counts["missing_aligned_source_before"] += 1
                continue
            tilt = reverse_at(w, axes.index(h2))
            delta = len(names(before)) + 1
            with two_histories(cuts["omit_use_two"], before, delta) as linked:
                pins = held(axes, w) + held(t_axis, first) + held(remap(axes, delta), tilt)
                has_mate = linked.solve(assumptions=pins)
            if not has_mate:
                counts["missing_newest_same_original_mate_before"] += 1
                continue
            names_with_value = [v for v in sorted(names(before)) if v != h
                                and board.obtain(axes, w, held((v,), status.translate(FLIP))) is None]
            for a, b in combinations(names_with_value, 2):
                k = tuple(sorted((a, b, h)))
                require(k not in before, "A singleton exclusion is already a written knot on a full word")
                if set(combinations(k, 2)) & held_pairs:
                    possible[k].add(w)
    return axes, possible, counts


def original_cohort(stage, axes, w):
    with Project(stage) as q:
        return originals(q, axes, w)


def signed_calculation(before, after, cuts, axes, words, settings):
    slot = settings["slot"]
    reversions = {"omit_use_two": settings["h2"], "omit_mark": settings["h1"], "bare_K": 44}
    results = {}
    for w in words:
        source_sign = common_signed(axes, settings["axes"]["T"], settings["words"], w)
        predecessor = settings["alignment"].get(source_sign, {})
        olds = original_cohort(before, axes, w)
        change = reverse_at(w, slot)
        mates = original_cohort(after, axes, change)
        paired = set(olds) & set(mates)
        gates = {"aligned_sign": source_sign is not None, "all_siblings": bool(olds) and set(olds) == paired}
        reports, fixed = {}, {}
        for label, roster in cuts.items():
            basis = ROUTES[label]
            criterion = predecessor.get(basis)
            old_axis = settings["axes"][basis]
            returning = original_cohort(roster, axes, w)
            with Project(roster, blocked(old_axis, (criterion,)) if criterion else ()) as frozen:
                bypass = frozen.obtain(axes, w) if criterion else None
            value = bool(returning) and criterion is not None and bypass is None
            public = MARKERS.get(label, label)
            gates[f"{public}_only_aligned"] = value
            reports[public] = {"expected_source_word": criterion, "count": len(returning), "only_aligned": value,
                               "originals": {hex(u): {"state": hex(v), "source_word": word(v, old_axis)} for u, v in sorted(returning.items())},
                               "bypass": None if bypass is None else {"state": hex(bypass), "source_word": word(bypass, old_axis)}}
            if label in reversions:
                moved = reversions[label]
                undo = reverse_at(w, axes.index(moved))
                present = original_cohort(after, axes, undo)
                support = set(returning) & set(present)
                gates[f"{public}_fixed_mate"] = bool(support)
                fixed[public] = {"count": len(support), "other_measured_names_fixed": tuple(x for x in axes if x != moved),
                                 "complete_states": {hex(u): {"restored": hex(returning[u]), "intact": hex(present[u])} for u in sorted(support)}}
        results[w] = {"source_sign": source_sign, "gates": gates, "restorations": reports, "fixed": fixed,
                      "intact_siblings": {"cohort": len(olds), "same_original_all_other_names_fixed": len(paired),
                                          "original_ids": sorted(map(hex, olds)), "all_survive": gates["all_siblings"]}}
    gate = {k: all(s["gates"][k] for s in results.values()) for k in next(iter(results.values()))["gates"]}
    core = all(gate[k] for k in CORE)
    primary = core and gate["omit_mark_fixed_mate"]
    strongest = primary and gate["bare_K_fixed_mate"]
    return {"axes": axes, "words": words, "gates": gate, "signed": results, "raw_core": core,
            "raw_primary": primary, "raw_strongest": strongest}


def examine_menu(before, arms, spec, fresh_name, *, tip_birth=64):
    """Only use authorized genuinely reached stages, with every physical payer."""
    cuts = {k: arms[k].arm.bare for k in ROUTES}
    axes, possibilities, rejected = source_options(before, cuts, spec, fresh_name)
    accepted, raw_rows, refused = {}, {}, []
    for law, signs in sorted(possibilities.items()):
        after = before + (law,)
        after_deletions = {k: r + (law,) for k, r in cuts.items()}
        exact = []
        with Project(after) as q:
            words = q.table(axes)
        for value in sorted(signs):
            missing = (value, value.translate(FLIP))
            if len(words) != 14 or set(words).intersection(missing):
                rejected["nonexact_target_loss"] += 1
                continue
            read = signed_calculation(before, after, after_deletions, axes, missing, spec)
            exact.append(read)
        if not any(a["raw_core"] for a in exact):
            continue
        raw_rows[law] = exact
        nominees = [a for a in exact if a["raw_primary"]]
        for payer in sorted(set(combinations(law, 2)) & native_pairs(before)):
            votes = {k: a.clone().write(tip_birth, law, payer, exact=True)["passes"] for k, a in arms.items()}
            third = next(x for x in law if x not in payer)
            shape = law, payer, third
            if nominees and all(votes.values()):
                one, = nominees
                native(axes, words, spec["slot"])
                accepted[shape] = {"signed_candidate": one, "payments": votes, "raw_mass": raw_mass(before, payer, third)["raw_mass"]}
            else:
                refused.append({"offer": shape, "payments": votes})
    mass = sum((Fraction(*v["raw_mass"]) for v in accepted.values()), Fraction())
    return {"necessary_offers": sorted(possibilities), "pure_signed": raw_rows, "paid": accepted, "refused": refused,
            "rejections": dict(rejected), "raw_mass": exact_fraction(mass)}

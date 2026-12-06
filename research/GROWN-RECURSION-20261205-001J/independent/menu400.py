"""Exact signed and paid menus on already reached source and receiving prefixes."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
from itertools import combinations

from pysat.solvers import Glucose3

from inputs400 import digest, require
from original_domain import originals
from payment381 import Paid, audit_layout, old
from relations370 import FLIP, Project, blocked, clauses, held, word
from retained_originals import gate
from transfer381 import ORIGINALS, reverse_at


WORDS = tuple(f"{i:04b}" for i in range(16))


def payers_of(stage):
    result = defaultdict(list)
    for index, law in enumerate(stage):
        for pair in combinations(law, 2):
            result[pair].append(index)
    return dict(result)


def width(stage):
    return 1 + max(map(max, stage))


def spelling(row):
    law, payer = tuple(row["knot"]), tuple(row["payer"])
    third, = set(law) - set(payer)
    require(third == row.get("third", third), "A spelling changes its exact third")
    return law, payer, third


def pane(row):
    return row["holder"], row["slot"], tuple(row["axes"]), tuple(sorted(row["words"]))


def replace(axes, slot, holder):
    return axes[:slot] + (holder,) + axes[slot + 1:]


def alignment(settings, axes, word):
    observed = dict(zip(axes, word, strict=True))
    matched = [w for w in settings["words"] if all(observed.get(v, w[i]) == w[i] for i, v in enumerate(settings["axes"]))]
    require(len(matched) <= 1, "A replacement aliases both older signed words")
    return matched[0] if matched else None


def stage_minus(stage, index):
    return tuple(law for i, law in enumerate(stage) if i not in index)


def cohort(stage, axes, sign):
    with Project(stage) as isolated:
        return originals(isolated, axes, sign)


def exact_form(before, law, born, spec, omitted, *, shortlisted=None):
    """Evaluate all selected h/slot tables and independently retain both signs."""
    after = before + (law,)
    axes_choices = [(h, slot, replace(spec["axes"], slot, h)) for h in sorted(set(law) & born.keys()) for slot in spec["slots"]]
    if shortlisted is not None:
        axes_choices = [p for p in axes_choices if any(h == p[0] and slot == p[1] for h, slot, _ in shortlisted)]
    cut_after = {role: roster + (law,) for role, roster in omitted.items()}
    reports = []
    with Project(before) as prior, Project(after) as intact:
        for h, slot, axes in axes_choices:
            found = prior.table(axes)
            have = intact.table(axes)
            require(have.keys() <= found.keys(), "A written old-name knot creates a word on the existing target")
            if len(found) != 16 or len(have) != 14:
                continue
            losses = tuple(sorted(found.keys() - have.keys()))
            require(losses[0].translate(FLIP) == losses[1], "An exact loss broke global complement symmetry")
            if shortlisted is not None and (h, slot, losses[0]) not in shortlisted:
                continue
            signs = {}
            for sign in losses:
                ancestral = alignment(spec, axes, sign)
                targets = spec["alignment"].get(ancestral, {})
                relevant = (k for k in before if h in k)
                opposite = sign[slot].translate(FLIP)
                solo = not any(prior.obtain(axes, sign, held(tuple(v for v in k if v != h), opposite * 2)) is not None for k in relevant)
                if solo:
                    complete = None
                    all_siblings = True  # Only h moves and it now satisfies the monochrome closing law.
                else:
                    complete = cohort(before, axes, sign)
                    flipped = reverse_at(sign, slot)
                    all_siblings = bool(complete) and all(intact.obtain(axes, flipped, held(ORIGINALS, word(u, ORIGINALS))) is not None for u in complete)
                cuts, mates = {}, {}
                for label, cut in cut_after.items():
                    old_axes = spec["relations"][label]
                    old_word = targets.get(label)
                    with Project(cut) as open_cut, Project(cut, blocked(old_axes, (old_word,)) if old_word else ()) as restricted:
                        returning = open_cut.obtain(axes, sign)
                        bypass = restricted.obtain(axes, sign)
                    exact = old_word is not None and returning is not None and bypass is None
                    cuts[label] = {"source_sign": old_word, "exclusive": exact, "witness": None if returning is None else hex(returning),
                                   "wrong_return": None if bypass is None else hex(bypass)}
                    if "moving" in spec and label == "bare_R" and exact:
                        cut_originals = cohort(cut, axes, sign)
                        changed = reverse_at(sign, axes.index(spec["moving"]))
                        mates = {hex(u): {"returned": hex(v), "intact": hex(x)} for u, v in sorted(cut_originals.items())
                                 if (x := intact.obtain(axes, changed, held(ORIGINALS, word(u, ORIGINALS)))) is not None}
                ready = ancestral is not None and all(v["exclusive"] for v in cuts.values())
                row = {"oriented_old_word": ancestral, "all_original_siblings": all_siblings, "aligned_returns": ready,
                       "solo_holder_flip": solo, "supporting_originals": None if complete is None else tuple(hex(u) for u in sorted(complete)), "cuts": cuts}
                if "moving" in spec:
                    row["same_original_old_holder_mates"] = mates if ready else {}
                signs[sign] = row
            pure = all(x["all_original_siblings"] and x["aligned_returns"] and ("moving" not in spec or x["same_original_old_holder_mates"])
                       for x in signs.values())
            reports.append({"holder": h, "slot": slot, "axes": axes, "words": losses, "holder_birth": born[h], "signed": signs, "qualifies_literally": pure})
    return len(axes_choices), reports


def pair_conditions(stage, before, pins, axes, slot, possible):
    """Remove a word only if both other old names equal h in all its realizations."""
    conditions = held(axes, pins)
    require(before.solve(assumptions=conditions), "The nominated prebirth word is not present")
    opposite = pins[slot].translate(FLIP)
    return {v for v in possible if v != axes[slot] and not before.solve(assumptions=conditions + held((v,), opposite))}


def linked(first, second, width):
    def move(literal):
        return (abs(literal) + width) * (1 if literal > 0 else -1) if abs(literal) > len(ORIGINALS) else literal
    return Glucose3(bootstrap_with=clauses(first) + [[move(x) for x in c] for c in clauses(second)]), move


def candidate_options(stage, born, spec, omitted, payer_index):
    """Use necessary signed preconditions, then enumerate every remaining held law."""
    found, counts = defaultdict(set), Counter()
    n = width(stage)
    with ExitStack() as stack:
        intact = stack.enter_context(Glucose3(bootstrap_with=clauses(stage)))
        cuts = {k: stack.enter_context(Glucose3(bootstrap_with=clauses(v))) for k, v in omitted.items()}
        if "moving" in spec:
            cut_link, shift = linked(omitted["bare_R"], stage, n)
            twin = stack.enter_context(cut_link)
            restricted = {}
        else:
            twin = None
            blocked_q = blocked(spec["axes"], spec["words"])
            restricted = {k: stack.enter_context(Glucose3(bootstrap_with=clauses(v) + list(blocked_q))) for k, v in omitted.items()}
        for h in sorted(born):
            for slot in spec["slots"]:
                axes = replace(spec["axes"], slot, h)
                counts["holder_slot_panels"] += 1
                if not all(intact.solve(assumptions=held(axes, w)) for w in WORDS):
                    continue
                for b in "01":
                    candidate = spec["words"][0][:slot] + b + spec["words"][0][slot + 1:]
                    reciprocal = candidate.translate(FLIP)
                    both = []
                    for wanted, old_sign in ((candidate, spec["words"][0]), (reciprocal, spec["words"][1])):
                        pins = held(axes, wanted)
                        preferred = spec["alignment"][old_sign]
                        if not all(model.solve(assumptions=pins + held(spec["relations"][k], preferred[k])) for k, model in cuts.items()):
                            both.append(set())
                            continue
                        if twin is not None:
                            mate_pins = held(axes, reverse_at(wanted, axes.index(spec["moving"])))
                            if not twin.solve(assumptions=pins + held(spec["relations"]["bare_R"], preferred["bare_R"]) + list(map(shift, mate_pins))):
                                both.append(set())
                                continue
                        possible = pair_conditions(stage, intact, wanted, axes, slot, range(n))
                        for model in restricted.values():
                            if len(possible) >= 2 and model.solve(assumptions=pins):
                                possible = pair_conditions(stage, model, wanted, axes, slot, possible)
                        both.append(possible)
                    # A preliminary skip after fewer than two partners may leave unequal singleton sets.
                    require(len(both[0]) < 2 and len(both[1]) < 2 or both[0] == both[1],
                            "Two complementary words have different complete forced partners")
                    for x, y in combinations(sorted(both[0]), 2):
                        k = tuple(sorted((h, x, y)))
                        if not any(p in payer_index for p in combinations(k, 2)):
                            continue
                        require(k not in stage, "An allowed target violates an existing law")
                        counts["preconditioned_supported_spellings"] += 1
                        # At least one opposite value must survive each literal deletion, before paying a new knot.
                        opposite = b.translate(FLIP)
                        if all(any(model.solve(assumptions=held(axes, candidate) + held((v,), opposite)) for v in (x, y))
                               for model in cuts.values()):
                            found[k].add((h, slot, min(candidate, reciprocal)))
    return dict(found), counts


def matched_local(stage, law, payer, panel, protected):
    """Select the first complete paid original anchor pair independently on this one spelling."""
    n = width(stage)
    third, = set(law) - set(payer)
    excluded = set(protected) | set(law) | set(panel["axes"])
    ranks = sorted(p for p in payers_of(stage) if p[1] < 27 and set(p).isdisjoint(excluded))
    failures = []
    for rank, (a,b) in enumerate(ranks, 1):
        common = stage
        first, second, null = (a,b,n), (a,n,n+1), (third,n,n+1)
        for tag, write, draw in (("first", first, (a,b)), ("second", second, (a,n)), ("true", law, payer), ("neutral", null, (n,n+1))):
            require(draw in payers_of(common), "The named comparison preparation lacks its recorded payer")
            verdict = gate(common + (write,))
            if not verdict["passes"]:
                failures.append({"rank": rank, "anchors": (a,b), "first_failure": tag})
                break
            if tag in ("first", "second"):
                common += (write,)
        else:
            private = ((n,a,1), (n+1,third,1))
            arms = {"bare_R": Paid(old.Arm(stage, stage, n, 0, ())),
                    "fresh_true": Paid(old.Arm(stage + (law,), common + (law,), n, 2, private)),
                    "fresh_null": Paid(old.Arm(stage, common + (null,), n, 2, private))}
            layouts = {k: audit_layout(v.arm) for k,v in arms.items()}
            return {"eligible_count": len(ranks), "rank": rank, "anchors": (a,b), "private_names": (n,n+1), "drawn_third": third,
                    "true_knot": law, "null_knot": null, "earlier_refusals": failures, "layouts": layouts}, arms
    return None, None


def compatible_source_support(omissions, spec):
    """Holder-independent literal losses are permanent under additional writes."""
    failures = []
    for k, stage in omissions.items():
        if k not in spec["relations"]:
            continue
        with Project(stage) as board:
            for w in spec["words"]:
                target = spec["alignment"][w][k]
                if board.obtain(spec["relations"][k], target) is None:
                    failures.append((k, target))
    return tuple(failures)


def reconstructed_menu(stage, born, spec, omitted, policy, *, closed=None):
    pairs = payers_of(stage)
    choices, raw, refused = [], [], []
    option_count = 0
    full = Counter()
    if closed is None:
        options, full = candidate_options(stage, born, spec, omitted, pairs)
        option_count = len(options)
        for law, targets in sorted(options.items()):
            _, read = exact_form(stage, law, born, spec, omitted, shortlisted=targets)
            candidates = [r for r in read if r["qualifies_literally"]]
            if not candidates:
                continue
            raw.append({"knot": law, "panels": candidates})
            for payer in combinations(law, 2):
                if payer not in pairs:
                    continue
                matches, reason = policy(law, payer, candidates)
                third, = set(law) - set(payer)
                item = {"knot": law, "payer": payer, "third": third, "panels": matches}
                if matches:
                    choices.append(item)
                else:
                    refused.append(item | {"independent_failure": reason})
    mass = Fraction(9 * len(choices), 10 * len(pairs) * width(stage))
    return {"stage_sha256": digest(stage), "width": width(stage), "held": len(pairs), "born": dict(born), "certified_empty": closed,
            "structural_knots": option_count, "structural_counts": dict(full), "qualified": choices, "raw": raw, "refused": refused,
            "raw_mass": (mass.numerator, mass.denominator)}

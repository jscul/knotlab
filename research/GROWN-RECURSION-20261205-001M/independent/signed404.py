"""Exact literal signed comparisons through consecutive genuinely observed readings."""

from contextlib import ExitStack
from itertools import combinations

from root404 import ORIGINALS, Project, blocked, change, erase, held, old_sign, require, word
from relations370 import FLIP


WORDS = tuple(f"{i:04b}" for i in range(16))


def replace(axes, slot, h):
    return axes[:slot] + (h,) + axes[slot + 1:]


def alignment(ancestry, axes, value):
    """Orient by the most recent predecessor and compose sealed earlier maps."""
    newest = ancestry[-1]
    require(len(set(axes) & set(newest["axes"])) == 3, "A successive tested reading must replace exactly one distinction")
    target = old_sign(axes, value, newest["axes"], newest["words"])
    if target is None:
        return None
    options = {}
    for ref in reversed(ancestry):
        require(target in ref["words"], "A previous marked reading lacks its named sign")
        for role in ref["required_return"]:
            options[role] = (ref["axes"], target, ref["birth"])
        if "mapping" in ref:
            target = ref["mapping"][target]
    return options


def check_ancestry(ancestry):
    for i, source in enumerate(ancestry):
        a, values = source["axes"], source["words"]
        require(len(a) == len(set(a)) == 4 and len(values) == 2 and values[0].translate(FLIP) == values[1],
                "A marked source has changed either its reading or its complementary signs")
        if not i:
            continue
        prior = ancestry[i - 1]
        require(prior["birth"] < source["birth"] and set(source["mapping"]) == set(values)
                and set(source["mapping"].values()) == set(prior["words"]), "An earlier sign map is not a chronological bijection")
        for v in values:
            require(source["mapping"][v] == old_sign(a, v, prior["axes"], prior["words"]),
                    "A registered sign map disagrees with the actual common coordinates")


def all_originals_flip(prior, stage, axes, value, slot):
    h = axes[slot]
    reverse = value[slot].translate(FLIP)
    partners = [tuple(v for v in k if v != h) for k in stage if h in k]
    return all(prior.obtain(axes, value, held(p, reverse * 2)) is None for p in partners)


def cohort(stage, axes, target, inputs):
    found = {}
    with Project(stage) as reader:
        while (state := reader.obtain(axes, target)) is not None:
            original = word(state, inputs)
            require(original not in found, "The exact original enumeration revisits one assignment")
            found[original] = state
            reader.sat.add_clause([-v for v in held(inputs, original)])
    return found


def matching(originals, reader, axes, target, inputs, extra=()):
    return {u: state for u in originals
            if (state := reader.obtain(axes, target, held(inputs, u) + list(extra))) is not None}


def check_routes(stage, axes, value, cuts, expected):
    """Start with the bare target only; every returning model must entail the earlier sign."""
    results = {}
    for role, indices in cuts.items():
        reference, wanted, born = expected[role]
        branch = erase(stage, indices)
        with Project(branch) as exact, Project(branch, blocked(reference, (wanted,))) as checked:
            present, other = exact.obtain(axes, value), checked.obtain(axes, value)
        results[role] = {"older_axes": reference, "older_sign": wanted, "older_birth": born,
                         "signed": present is not None and other is None,
                         "representative": None if present is None else hex(present),
                         "bypass": None if other is None else {"state": hex(other), "actual_older_word": word(other, reference)}}
    return results


def mate(post, prior, erased, axes, value, h_slot, source, sign, inputs):
    """Compare complete original inputs across the one named literal omission."""
    holder = source["holder"]
    originals = cohort(erased, axes, value, inputs)
    if holder in axes:
        kept = matching(originals, post, axes, change(value, axes.index(holder)), inputs)
        return {"kind": "keep_new_holder_and_reverse_measured_old_holder", "passes": bool(kept),
                "originals": len(originals), "intact_mates": len(kept),
                "proof": {u: {"restored": hex(originals[u]), "intact": hex(x)} for u, x in kept.items()}}

    require(holder not in inputs and axes[h_slot] not in inputs,
            "A fixed-original dual reversal must involve two grown distinctions")
    reverse_old = sign[source["axes"].index(holder)].translate(FLIP)
    extra = held((holder,), reverse_old)
    dual = matching(originals, post, axes, change(value, h_slot), inputs, extra)
    pre = matching(originals, prior, axes, value, inputs, extra)
    impossible = matching(originals, post, axes, value, inputs, extra)
    require(not impossible, "A lost intact word was admitted by flipping a distinction no longer read")
    return {"kind": "reverse_replaced_grown_holder_and_new_holder", "passes": bool(dual),
            "originals": len(originals), "intact_mates": len(dual), "pre_same_new_holder_mates": len(pre),
            "post_same_new_holder_mates": len(impossible),
            "proof": {u: {"restored": hex(originals[u]), "intact_both_reversed": hex(x),
                         "before_same_new_holder": None if u not in pre else hex(pre[u])} for u, x in dual.items()}}


def score(before, closing, axes, slot, ancestry, cuts, required_mates, sensitivity, *, complete=True, inputs=ORIGINALS):
    """Verify the exact reading, original siblings, and each literal omission on one law."""
    after = before + (closing,)
    with Project(before) as prior, Project(after) as post:
        ready, actual = prior.table(axes), post.table(axes)
        require(set(actual) <= set(ready), "An old-name birth gave an existing reading a new word")
        if len(ready) != 16 or len(actual) != 14:
            return None
        lost = tuple(sorted(ready.keys() - actual.keys()))
        require(lost[0].translate(FLIP) == lost[1]
                and all(len({w[:i] + w[i + 1:] for w in actual}) == 8 for i in range(4)),
                "The complementary loss does not satisfy the canonical finite knot check")
        out = {}
        for sign in lost:
            lined = alignment(ancestry, axes, sign)
            row = {"aligned": lined, "literal_ok": False}
            out[sign] = row
            if lined is None:
                continue
            all_cuts = {label: cuts[label] for label in lined}
            routes = check_routes(after, axes, sign, all_cuts, lined)
            row["cuts"] = routes
            exact_routes = all(x["signed"] for x in routes.values())
            if exact_routes or complete:
                mates = {}
                for ref in ancestry:
                    if ref["birth"] not in required_mates and ref["birth"] not in sensitivity:
                        continue
                    literal = ref["required_return"][0]
                    if routes[literal]["signed"]:
                        mates[ref["birth"]] = mate(post, prior, erase(after, cuts[literal]), axes, sign, slot, ref, lined[literal][1], inputs)
                    else:
                        mates[ref["birth"]] = {"passes": False, "reason": "no_exclusive_literal_return"}
                row["fixed_original_mates"] = mates
                shortcut = all_originals_flip(prior, before, axes, sign, slot)
                siblings_report = None
                if complete or not shortcut:
                    original = cohort(before, axes, sign, inputs)
                    witnesses = matching(original, post, axes, change(sign, slot), inputs)
                    siblings = bool(original) and witnesses.keys() == original.keys()
                    if shortcut:
                        require(siblings, "The sufficient isolated holder flip and complete originals disagree")
                    siblings_report = {"originals": len(original), "intact_sibling_originals": len(witnesses),
                                       "missing_originals": tuple(u for u in original if u not in witnesses)}
                else:
                    siblings = True
                row.update(isolated_holder_flip=shortcut, sibling_cohort=siblings_report,
                           literal_ok=exact_routes and siblings and all(mates[b]["passes"] for b in required_mates))
                if complete:
                    row["distinct_original_returns"] = {k: len(cohort(erase(after, all_cuts[k]), axes, sign, inputs)) for k in all_cuts}
        return {"axes": axes, "words": lost, "slot": slot, "holder": axes[slot], "signs": out,
                "literal_ok": all(x["literal_ok"] for x in out.values())}


def fresh_cannot_remove_old(before, law):
    """An NAE law with a fresh third extends every existing complete state."""
    new = set(law) - {v for k in before for v in k}
    require(len(new) <= 1, "A registered proposal names more than one fresh distinction")
    return bool(new)


def slot_support(stage, ancestry, cuts, slots):
    """Check retained old-coordinate feasibility separately for each replacement slot."""
    present = ancestry[-1]
    n = max(map(max, stage)) + 1
    results = {}
    with ExitStack() as stack:
        boards = {role: stack.enter_context(Project(erase(stage, cuts[role])))
                  for ref in ancestry for role in ref["required_return"]}
        for i in slots:
            retained = present["axes"][:i] + present["axes"][i + 1:]
            prepared = {}
            for w in present["words"]:
                orientations = alignment(ancestry, replace(present["axes"], i, n), w)
                require(orientations is not None, "A stage did not retain its own source orientation")
                u = w[:i] + w[i + 1:]
                for role, (axes, wanted, born) in orientations.items():
                    value = boards[role].obtain(retained, u, held(axes, wanted))
                    prepared.setdefault(role, {})[w] = {"older_birth": born, "older_word": wanted, "retained_word": u,
                                                       "exists": value is not None, "witness": None if value is None else hex(value)}
            results[i] = {"roles": prepared, "retained": retained,
                          "remains_possible": all(v["exists"] for r in prepared.values() for v in r.values())}
    return results


def candidate_laws(stage, born, ancestry, cuts, slots, holds):
    """Compile a necessary finite set without calling the future proposer."""
    source = ancestry[-1]
    width = max(map(max, stage)) + 1
    options = {}
    with ExitStack() as stack:
        before = stack.enter_context(Project(stage))
        boards = {role: stack.enter_context(Project(erase(stage, cuts[role])))
                  for ref in ancestry for role in ref["required_return"]}
        for h in sorted(born):
            for slot in slots:
                axes = replace(source["axes"], slot, h)
                if len(before.table(axes)) != 16:
                    continue
                for b in "01":
                    target = source["words"][0][:slot] + b + source["words"][0][slot + 1:]
                    expected = alignment(ancestry, axes, target)
                    require(expected is not None, "An enumerated source-compatible word lost its immediate orientation")
                    if any(board.obtain(axes, target, held(*expected[role][:2])) is None for role, board in boards.items()):
                        continue
                    opposite = b.translate(FLIP)
                    forced = [v for v in range(width) if v != h and before.obtain(axes, target, held((v,), opposite)) is None]
                    for a, c in combinations(forced, 2):
                        if a in axes and c in axes:
                            continue
                        law = tuple(sorted((h, a, c)))
                        if any(pair in holds for pair in combinations(law, 2)):
                            require(law not in stage, "An apparently free word contradicts an earlier written knot")
                            options.setdefault(law, set()).add((h, slot, min(target, target.translate(FLIP))))
    return options

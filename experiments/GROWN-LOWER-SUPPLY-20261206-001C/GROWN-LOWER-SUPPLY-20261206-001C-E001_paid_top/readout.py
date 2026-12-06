"""Signed allowed states and distinct-original versus shared-original cuts."""

from itertools import product

from pysat.solvers import Cadical195

from role_menu import FLIP, laws, signed_word, without


def cnf(stage):
    return [[sign * (n + 1) for n in k] for k in stage for sign in (1, -1)]


def lit(name, sign):
    return name + 1 if sign else -name - 1


def units(axes, word):
    return tuple(lit(v, int(b)) for v, b in zip(axes, word, strict=True))


def complete(model):
    return sum(1 << (value - 1) for value in model if value > 0)


class Exact:
    def __init__(self, roster, extra=()):
        self.solver = Cadical195(bootstrap_with=cnf(roster) + list(extra))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def model(self, fixed=()):
        return hex(complete(self.solver.get_model())) if self.solver.solve(assumptions=list(fixed)) else None

    def missing(self, axes):
        # Both orientations are native equivalents only for an unpinned NAE roster.
        half = tuple(f"{i:0{len(axes)}b}" for i in range(1 << (len(axes) - 1)))
        absent = tuple(w for w in half if self.model(units(axes, w)) is None)
        return absent + tuple(w.translate(FLIP) for w in reversed(absent))


def fixed_original(n, original):
    return tuple(lit(v, original >> v & 1) for v in range(n))


def same_original(n, stages):
    """All SAT copies share every original and independently choose all grown names."""
    combined, offset = [], 0
    for stage, fixed in stages:
        entries = cnf(stage) + [(atom,) for atom in fixed]
        def remap(atom):
            v = abs(atom)
            mapped = v + offset if v > n else v
            return mapped if atom > 0 else -mapped
        combined.extend([remap(a) for a in clause] for clause in entries)
        offset += max(n, max(v for k in stage for v in k) + 1, max(map(abs, fixed), default=0)) - n
    with Cadical195(bootstrap_with=combined) as solver:
        if solver.solve():
            return complete(solver.get_model()) & ((1 << n) - 1)
    return None


def reimpose(axes, missing):
    return tuple(tuple(-a for a in units(axes, w)) for w in missing)


def wholegaps(missing, width):
    blocked = set(missing)
    by_slot = []
    for i in range(width):
        by_slot.append(tuple(w[:i] + w[i + 1:] for w in missing if w[i] == "0" and w[:i] + "1" + w[i + 1:] in blocked))
    return tuple(by_slot)


def exact_table(before, after, axes, losses):
    if len(axes) != len(set(axes)):
        raise ValueError("A measured name occurs twice")
    with Exact(before) as old, Exact(after) as new:
        signed = tuple({"word": w, "before": old.model(units(axes, w)), "after": new.model(units(axes, w))} for w in losses)
        if not all(row["before"] and row["after"] is None for row in signed):
            return {"passes": False, "stage": "designated_signed_word", "signed": signed}
        missing_prior, missing_later = old.missing(axes), new.missing(axes)
    dropped = wholegaps(missing_later, len(axes))
    count = 1 << len(axes)
    newly_lost = tuple(sorted(set(missing_later) - set(missing_prior)))
    passed = len(missing_later) < count and not any(dropped)
    return {"passes": passed, "stage": None if passed else "proper_projection", "signed": signed,
            "before_count": count - len(missing_prior), "after_count": count - len(missing_later),
            "before_missing": missing_prior, "after_missing": missing_later, "newly_excluded": newly_lost,
            "newly_excluded_exactly_signed_pair": set(newly_lost) == set(losses), "before_full": not missing_prior,
            "maximal_proper_missing_words": dropped, "width": len(axes), "canonical_K1_K2_K3": passed}


def original_projection_obstruction(base, axes):
    """A top measuring h and the original panel needs the panel fully free after h is forgotten."""
    names = set(axes)
    written = next((k for k in base if set(k) <= names), None)
    if written is not None:
        return {"method": "contained_original_knot", "omitting_measured_h_still_leaves_pinned_names": written,
                "missing": "000", "complement": "111", "original_axes": axes}
    with Exact(base) as solver:
        half = 1 << (len(axes) - 1)
        for i in range(half):
            word = f"{i:0{len(axes)}b}"
            if solver.model(units(axes, word)) is None:
                return {"method": "whole_original_projection_sat", "original_axes": axes, "missing": word,
                        "complement": word.translate(FLIP), "tried_complement_representatives": i + 1}
    return None


def literal_stage(base, tape, lower=None, birth=None):
    original = base if lower is None else without(base, lower)
    physical = tape if birth is None else without(tape, birth - 1)
    return original + laws(physical)


def transfer_fixed_original(n, before, after, axes, word, moved):
    old = units(axes, word)
    at = axes.index(moved)
    sibling = word[:at] + word[at].translate(FLIP) + word[at + 1:]
    new = units(axes, sibling)
    same = same_original(n, ((before, old), (after, new)))
    if same is None:
        return {"passes": False, "sibling_word": sibling}
    fixed = fixed_original(n, same)
    with Exact(before) as x, Exact(after) as y:
        return {"passes": True, "original": hex(same), "before": x.model(old + fixed), "after": y.model(new + fixed), "sibling_word": sibling}


def parent_raw(n, base, branch):
    moves, axes, losses = branch.moves, branch.axes, branch.losses
    before, after = literal_stage(base, moves[:-1]), literal_stage(base, moves)
    with Exact(before) as pre, Exact(after) as post:
        if any(pre.model(units(axes, w)) is None or post.model(units(axes, w)) is not None for w in losses):
            return {"passes": False, "stage": "parent_output_sign", "axes": axes, "words": losses}
    table = exact_table(before, after, axes, losses)
    if not table["passes"]:
        return {"passes": False, "stage": "parent_projection", "table": table}
    leaves = []
    for start, stop, own_axes, expected, own_cuts in branch.leaf_checks:
        pre, post = literal_stage(base, moves[start:stop - 1]), literal_stage(base, moves[start:stop])
        leaf = exact_table(pre, post, own_axes, expected)
        if not leaf["passes"]:
            return {"passes": False, "stage": "standalone_first_join", "table": leaf, "axes": own_axes}
        repaired = {}
        for index in own_cuts:
            with Exact(literal_stage(base, moves[start:stop], lower=index)) as erased:
                repaired[index] = tuple(erased.model(units(own_axes, word)) for word in expected)
        if any(not all(signs) for signs in repaired.values()):
            return {"passes": False, "stage": "standalone_first_join_lower_cut", "axes": own_axes, "cuts": repaired}
        leaves.append({"stage": stop, "axes": own_axes, "table": leaf, "returns": repaired})
    if branch.earlier_top:
        stop, scope, words, old_third = branch.earlier_top
        older_before, older_after = literal_stage(base, moves[:stop - 1]), literal_stage(base, moves[:stop])
        prior = exact_table(older_before, older_after, scope, words)
        if not prior["passes"]:
            return {"passes": False, "stage": "old_before_A_suffix", "table": prior}
        for index in branch.cuts:
            with Exact(literal_stage(base, moves[:stop], lower=index)) as erased:
                for index_in_pair, word in enumerate(words):
                    sign = int(losses[0][-1]) ^ index_in_pair
                    fixed = units(scope, word) + (lit(old_third, sign),)
                    if erased.model(fixed) is None:
                        return {"passes": False, "stage": "old_before_A_suffix_lower_cut", "lower_index": index, "word": word}
    cuts = {f"lower_{i}": (i, None) for i in branch.cuts}
    cuts.update((f"birth_{i}", (None, i)) for i in branch.ancestors)
    result = []
    for word in losses:
        row = {"word": word, "cuts": {}}
        sibling = transfer_fixed_original(n, before, after, axes, word, branch.output)
        if not sibling["passes"]:
            return {"passes": False, "stage": "parent_fixed_original", "word": word}
        row.update(before=sibling["before"], after_sibling=sibling["after"], sibling_word=sibling["sibling_word"], original=sibling["original"])
        desired = units(axes, word)
        for label, (lower, birth) in cuts.items():
            erased = literal_stage(base, moves, lower, birth)
            original = same_original(n, ((before, desired), (erased, desired))) if birth is not None else None
            with Exact(erased) as arm:
                restored = arm.model(desired + (fixed_original(n, original) if original is not None else ()))
            if restored is None or (birth is not None and original is None):
                return {"passes": False, "stage": "parent_literal_signed_cut", "failed_cut": label, "word": word}
            row["cuts"][label] = {"crossed": restored, "same_original": None if original is None else hex(original)}
        result.append(row)
    return {"passes": True, "table": table, "signs": result, "interventions": cuts, "first_joins": leaves}


def four_to_three(n, before, after, outputs, third, sign, public):
    fixed = tuple(lit(v, b) for v, b in sorted(public.items()) if v != third) + (lit(third, sign),)
    words = tuple("".join(map(str, pair)) for pair in product((0, 1), repeat=2))
    same = same_original(n, ((before, fixed + units(outputs, w)) for w in words))
    if same is None:
        return {"passes": False}
    pins = fixed + fixed_original(n, same)
    with Exact(before) as old, Exact(after) as new:
        pre = {w: old.model(pins + units(outputs, w)) for w in words}
        post = {w: new.model(pins + units(outputs, w)) for w in words}
    return {"passes": all(pre.values()) and {w for w, s in post.items() if s} == set(words) - {str(sign) * 2},
            "complete_original": hex(same), "before": pre, "after": post}


def top_interventions(proposal):
    cuts = {}
    for side, info in enumerate(proposal["parents"]):
        cuts.update((f"lower_{i}", (i, None, side)) for i in info["cuts"])
        cuts[f"birth_{info['mark']}"] = (None, info["mark"], side)
    return cuts


def top_raw(n, base, proposal, shared):
    tape, axes, losses = proposal["tape"], proposal["axes"], proposal["losses"]
    outputs, third = proposal["outputs"], proposal["third"]
    before, after = literal_stage(base, tape[:-1]), literal_stage(base, tape)
    with Exact(before) as pre, Exact(after) as algebra:
        if any(pre.model(units(axes, w)) is None or algebra.model(units(axes, w)) is not None for w in losses):
            return {"passes": False, "stage": "top_signed_pair_absence_or_premature_loss"}
    cuts, signed, any_crossed_failure = top_interventions(proposal), [], False
    measures_grown = third >= n and third in axes
    separate = literal_stage(base, tape[:max(p["mark"] for p in proposal["parents"])])
    for index, word in enumerate(losses):
        sign = proposal["sign"] ^ index
        measured = units(axes, word)
        anchored = measured + (lit(third, sign),)
        both_outputs = tuple(lit(v, sign) for v in outputs)
        only_original = tuple(lit(v, int(b)) for v, b in zip(axes, word, strict=True) if v < n)
        if third < n and third not in axes:
            only_original += (lit(third, sign),)
        with Exact(separate) as two:
            if not two.model(only_original + both_outputs) or any(two.model(only_original + (lit(v, 1 - sign),)) for v in outputs):
                return {"passes": False, "stage": "parent_outputs_not_jointly_held", "word": word}
        with Exact(before) as old:
            earlier = old.model(anchored + both_outputs)
        if earlier is None:
            return {"passes": False, "stage": "no_anchored_preclosing_state", "word": word}
        row = {"word": word, "before": earlier, "cuts": {}}
        if measures_grown:
            sibling = transfer_fixed_original(n, before, after, axes, word, third)
            if not sibling["passes"]:
                return {"passes": False, "stage": "top_measured_grown_fixed_original", "word": word}
            row.update(before=sibling["before"], after_sibling=sibling["after"], sibling_word=sibling["sibling_word"], original=sibling["original"])
        for label, (i, age, side) in cuts.items():
            restored = literal_stage(base, tape, i, age)
            own = proposal["parents"][side]
            crossing = (lit(outputs[side], 1 - sign), lit(outputs[1 - side], sign))
            strict = anchored + crossing
            relaxed = measured + crossing
            original = None if age is None else same_original(n, ((before, anchored + both_outputs), (restored, strict)))
            with Exact(restored) as erased:
                crossed = erased.model(strict + (fixed_original(n, original) if original is not None else ()))
            if age is not None and original is None:
                crossed = None
            loose_original = None if age is None or crossed else same_original(n, ((before, anchored + both_outputs), (restored, relaxed)))
            with Exact(restored) as erased:
                loose = crossed if crossed else erased.model(relaxed + (fixed_original(n, loose_original) if loose_original is not None else ()))
            if age is not None and not (crossed or loose_original is not None):
                loose = None
            with Exact(restored, reimpose(own["axes"], own["losses"])) as with_parent:
                bypass = with_parent.model(measured)
                still_anchored = with_parent.model(anchored)
            gone = base[i] if i is not None else laws((tape[age - 1],))[0]
            with Exact(restored + (gone,)) as reinstalled:
                reinstalled_bypass = reinstalled.model(measured)
            row["cuts"][label] = {"crossed": crossed, "flexible_third": loose, "same_original": None if original is None else hex(original),
                                  "flexible_same_original": None if loose_original is None else hex(loose_original),
                                  "nominal_parent": side, "parent_only_reimposition_bypass": bypass, "anchored_parent_bypass": still_anchored,
                                  "actual_reinstalled_bypass": reinstalled_bypass, "removed": gone}
            if not loose or bypass or reinstalled_bypass:
                return {"passes": False, "stage": "top_ancestry_or_source_only_reimposition", "failed_cut": label, "partial": signed + [row]}
            any_crossed_failure |= crossed is None
        signed.append(row)
    if any_crossed_failure:
        return {"passes": False, "stage": "top_only_moving_third", "signs": signed}
    table = exact_table(before, after, axes, losses)
    if not table["passes"]:
        return {"passes": False, "stage": "top_proper_projection", "table": table, "signs": signed}
    for index, row in enumerate(signed):
        row["distinct_fixed_original_four_to_three"] = four_to_three(n, before, after, outputs, third, proposal["sign"] ^ index,
                                                                    {shared[0]: shared[1] ^ index})
    return {"passes": True, "relative_parent_signs_aligned": True, "measured_grown_same_original": measures_grown,
            "width_above_both_parent_readings": len(axes) > max(len(p["axes"]) for p in proposal["parents"]), "table": table,
            "signs": signed, "interventions": {key: (i, age) for key, (i, age, _) in cuts.items()}}

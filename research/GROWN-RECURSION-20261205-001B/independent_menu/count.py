"""Independent exact pre-offer census and payer-labelled qualification."""

from contextlib import ExitStack
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/FREE-READING-AFTER-65-20261205-001/independent"))
from origin389 import origin as origin65
from origin387 import origin as origin58
from retained_originals import gate, Comparison
from payment381 import audit_layout, matched_N


R, Q = (3, 4, 44, 25), (3, 4, 18, 25)
ORIGINALS, MASK = tuple(range(27)), (1 << 27) - 1
WORDS, OLD_MISSING = tuple(f"{i:04b}" for i in range(16)), ("0110", "1001")
FLIP = str.maketrans("01", "10")
ROLES = ("physical", "bare_K", "fresh_true", "fresh_null", "requested_intact", "omit_D", "omit_J", "intact", "omit_M", "omit_K", "omit_M_K")
NATIVE = {"fresh_true": "framed_true", "fresh_null": "framed_neutral", "intact": "intact_ancestor", "omit_K": "older_omit_K"}
SECOND_ROLES = ("omit_mark", "fresh_true_mark", "fresh_null_mark")


def signs(names, word):
    return [v + 1 if bit == "1" else -v - 1 for v, bit in zip(names, word, strict=True)]


def bits(state, names):
    return "".join(str((state >> v) & 1) for v in names)


def clauses(roster):
    return [signs(law, state) for law in roster for state in ("111", "000")]


def model(board, units):
    if not board.solve(assumptions=units):
        return None
    return sum(1 << (literal - 1) for literal in board.get_model() if literal > 0)


def remap(names, delta):
    return tuple(name if name < len(ORIGINALS) else name + delta for name in names)


def flip_at(word, slot):
    return word[:slot] + word[slot].translate(FLIP) + word[slot + 1:]


def original_units(state):
    return signs(ORIGINALS, bits(state, ORIGINALS))


def distinct_originals(roster, units):
    data = {}
    with Glucose4(bootstrap_with=clauses(roster)) as solver:
        while (solution := model(solver, units)) is not None:
            u = solution & MASK
            assert u not in data
            data[u] = solution
            solver.add_clause([-lit for lit in original_units(u)])
    return data


def first_layout():
    return {"phase": 1, "mark": 58, "axes": R, "words": OLD_MISSING, "holder": 44, "slots": (0, 1, 3),
            "cuts": {"bare_K": R, "omit_D": Q, "omit_J": Q}, "source_words": {w: w for w in OLD_MISSING}, "immediate": "bare_K"}


def second_layout(axes, lost, holder, birth):
    axes, lost = tuple(axes), tuple(sorted(lost))
    slot = axes.index(holder)
    assert axes[:slot] + axes[slot + 1:] == R[:slot] + R[slot + 1:] and slot in (0, 1, 3)
    assert len(lost) == 2 and lost[0].translate(FLIP) == lost[1]
    source = {}
    for w in lost:
        signed, = [old for old in OLD_MISSING if all(old[i] == w[i] for i in range(4) if i != slot)]
        source[w] = signed
    return {"phase": 2, "mark": birth, "axes": axes, "words": lost, "holder": holder,
            "slots": tuple(i for i in (0, 1, 3) if i != slot), "cuts": {"omit_mark": axes, "bare_K": R, "omit_D": Q, "omit_J": Q},
            "source_words": source, "immediate": "omit_mark"}


def expected(spec, arm, source_sign):
    return source_sign if arm == spec["immediate"] else spec["source_words"][source_sign]


def independent_arms(origin, phase):
    previous = {label: origin["roots"][NATIVE.get(label, label)].clone() for label in ROLES}
    if phase == 2:
        additions = {"omit_mark": "bare_X", "fresh_true_mark": "framed_X_true", "fresh_null_mark": "framed_X_neutral"}
        previous.update({label: origin["roots"][name].clone() for label, name in additions.items()})
    return previous


def pair_occurrences(stage):
    held = {}
    for i, knot in enumerate(stage):
        for payer in combinations(knot, 2):
            held.setdefault(payer, []).append(i)
    return held


def closing_partners(board, fixed, h, bit, n, guard):
    """Use one disjunctive counterexample to remove several possible partners."""
    sample = model(board, fixed)
    assert sample is not None
    possible = {v for v in range(n) if v != h and bits(sample, (v,)) == bit}
    while possible:
        marker = next(guard)
        board.add_clause([-marker, *(signs((v,), bit.translate(FLIP))[0] for v in sorted(possible))])
        contrary = model(board, fixed + [marker])
        board.add_clause([-marker])
        if contrary is None:
            break
        remaining = {v for v in possible if bits(contrary, (v,)) == bit}
        assert remaining < possible
        possible = remaining
    return sorted(possible)


def exact_words(board, coords):
    return tuple(w for w in WORDS if board.solve(assumptions=signs(coords, w)))


def two_histories(cut, intact, offset):
    return Glucose4(bootstrap_with=clauses(cut) + clauses(tuple(remap(law, offset) for law in intact)))


def strict_cut(after_boards, spec, axes, word, source_sign):
    witnesses = {}
    for role, board in after_boards.items():
        units = signs(axes, word)
        aligns = signs(spec["cuts"][role], expected(spec, role, source_sign))
        raw = model(board, units + aligns)
        if raw is None or any(board.solve(assumptions=units + [-v]) for v in aligns):
            return None
        witnesses[role] = hex(raw)
    return witnesses


def exact_sign(before, actual, cuts, after_boards, twins, axes, slot, word, sig, spec, offset, supports):
    witnesses = strict_cut(after_boards, spec, axes, word, sig)
    if witnesses is None:
        return None
    moved = axes.index(spec["holder"])
    units = signs(axes, word)
    wanted = signs(remap(axes, offset), flip_at(word, moved))
    paired = model(twins[spec["immediate"]], units + wanted)
    if paired is None:
        return None
    cache_key = (axes, word)
    if cache_key not in supports:
        supports[cache_key] = distinct_originals(before, units)
    same_h = signs(axes, flip_at(word, slot))
    if any(not actual.solve(assumptions=original_units(u) + same_h) for u in supports[cache_key]):
        return None
    stronger = spec["phase"] == 2 and twins["bare_K"].solve(assumptions=units + signs(remap(axes, offset), flip_at(word, axes.index(44))))
    return {"same_original_fixed_h": hex(paired & MASK), "sibling_support_inputs": len(supports[cache_key]),
            "older_58_mate": stronger, "returned_full_states": witnesses}


def paid_spelling(arms, law, payer, gate_cache):
    checks = {}
    for name, comparison in arms.items():
        arm = comparison.arm
        mapped_law, mapped_pair = arm.names(law), arm.names(payer)
        donors = pair_occurrences(arm.paid).get(mapped_pair)
        if not donors:
            return None, {"role": name, "why": "missing_same_payer", "mapped_payer": mapped_pair}
        if name not in gate_cache:
            gate_cache[name] = gate(arm.paid + (mapped_law,))
        if not gate_cache[name]["passes"]:
            return None, {"role": name, "why": "whole_stage_gate", "gate": gate_cache[name]}
        checks[name] = donors
    return checks, None


def enumerate_menu(stage, born, comparison, spec):
    """Complete old-name menu. A fresh third has an extension for every current assignment."""
    n = max(map(max, stage)) + 1
    held_pairs = pair_occurrences(stage)
    roles = {name: arm.arm.bare for name, arm in comparison.items() if name in spec["cuts"]}
    result = {"width": n, "pairs": len(held_pairs), "holders": sorted(born), "permanent_zero": None, "structural": [], "raw": [],
              "qualified": [], "refused": [], "mass": [0, 1]}
    dead = [k for k, arm in comparison.items() if arm.first_failure is not None]
    if dead:
        result["permanent_zero"] = {"already_unpaid": dead}
        return result
    source_word = spec["words"][0]
    with ExitStack() as stack:
        before = stack.enter_context(Glucose4(bootstrap_with=clauses(stage)))
        cut_boards = {name: stack.enter_context(Glucose4(bootstrap_with=clauses(roster))) for name, roster in roles.items()}
        if any(not board.solve(assumptions=signs(spec["cuts"][role], expected(spec, role, source_word))) for role, board in cut_boards.items()):
            result["permanent_zero"] = {"one_or_more_ancestral_source_signs_closed": True}
            return result
        if not born:
            return result
        delta = n + 1
        twin = stack.enter_context(two_histories(roles[spec["immediate"]], stage, delta))
        initial_id = n + 1
        candidates = {}

        def identifiers():
            value = initial_id
            while True:
                value += 1
                yield value

        guard = identifiers()
        present = set(stage)
        for h in sorted(born):
            for slot in spec["slots"]:
                axes = spec["axes"][:slot] + (h,) + spec["axes"][slot + 1:]
                if exact_words(before, axes) != WORDS:
                    continue
                for value in "01":
                    word = source_word[:slot] + value + source_word[slot + 1:]
                    target = signs(axes, word)
                    if any(not board.solve(assumptions=target + signs(spec["cuts"][role], expected(spec, role, source_word)))
                           for role, board in cut_boards.items()):
                        continue
                    older = axes.index(spec["holder"])
                    if not twin.solve(assumptions=target + signs(spec["cuts"][spec["immediate"]], source_word)
                                      + signs(remap(axes, delta), flip_at(word, older))):
                        continue
                    for x, y in combinations(closing_partners(before, target, h, value, n, guard), 2):
                        if x in axes and y in axes:
                            continue
                        law = tuple(sorted((x, y, h)))
                        if law not in present and any(p in held_pairs for p in combinations(law, 2)):
                            candidates.setdefault(law, []).append((axes, slot, h, word))
        result["structural"] = sorted(candidates)
    supports = {}
    for law, contenders in sorted(candidates.items()):
        after = stage + (law,)
        raw_cuts = {tag: before + (law,) for tag, before in roles.items()}
        good = []
        with ExitStack() as stack:
            physical = stack.enter_context(Glucose4(bootstrap_with=clauses(after)))
            cut_solvers = {tag: stack.enter_context(Glucose4(bootstrap_with=clauses(roster))) for tag, roster in raw_cuts.items()}
            want = {spec["immediate"]} | ({"bare_K"} if spec["phase"] == 2 else set())
            twins = {tag: stack.enter_context(two_histories(raw_cuts[tag], after, delta)) for tag in want}
            for axes, slot, h, word in contenders:
                lost = sorted((word, word.translate(FLIP)))
                allowed = exact_words(physical, axes)
                if set(WORDS) - set(allowed) != set(lost):
                    continue
                assert all(len({w[:i] + w[i + 1:] for w in allowed}) == 8 for i in range(4))
                exact = {}
                for w, sig in zip((word, word.translate(FLIP)), spec["words"], strict=True):
                    evidence = exact_sign(stage, physical, raw_cuts, cut_solvers, twins, axes, slot, w, sig, spec, delta, supports)
                    if evidence is None:
                        break
                    exact[w] = evidence
                if len(exact) == 2:
                    good.append({"holder": h, "holder_birth": born[h], "slot": slot, "axes": axes, "lost": lost, "signed": exact})
        if not good:
            continue
        for epoch in comparison.values():
            audit_layout(epoch.arm)
        result["raw"].append({"knot": law, "panels": good})
        gate_cache = {}
        for payer in combinations(law, 2):
            if payer not in held_pairs:
                continue
            paid, failed = paid_spelling(comparison, law, payer, gate_cache)
            third, = set(law) - set(payer)
            if paid is None:
                result["refused"].append({"knot": law, "payer": payer, "third": third, "failure": failed})
            else:
                result["qualified"].append({"knot": law, "payer": payer, "third": third, "panels": good, "paid_donor_indices": paid})
    mass = Fraction(9 * len(result["qualified"]), 10 * len(held_pairs) * n)
    result["mass"] = [mass.numerator, mass.denominator]
    return result

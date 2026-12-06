"""Measure which actual four-name exclusions block returns at the free birth 58."""

from itertools import product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent.name
PRIOR = "FROM-UNSELECTED-LAYERS-20261205-001"
SCIENCE = "c35ee4534c1badeaa9ecb8d5e8bd1fcae1f826d7"
OLD_SEAL = "ee2fc34449ec51180e75f15ff77536f7277bbc32"
Q = (3, 4, 18, 25)
R = (3, 4, 29, 25)
T = (3, 4, 44, 25)
SIGNS = ("0110", "1001")
WORDS = tuple("".join(bits) for bits in product("01", repeat=4))


def artifact(study, name, seal):
    path = f"artifacts/{study}/{study}-E001_free/{name}"
    return json.loads(subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT))


def fixed(names, word):
    return [(x + 1) * (1 if v == "1" else -1) for x, v in zip(names, word, strict=True)]


def forbidden(names):
    return [[-v for v in fixed(names, sign)] for sign in SIGNS]


def clauses(laws):
    return [[s * (v + 1) for v in law] for law in laws for s in (1, -1)]


def table(laws, names):
    with Minisat22(bootstrap_with=clauses(laws)) as solver:
        return [w for w in WORDS if solver.solve(assumptions=fixed(names, w))]


def originals(laws, assumptions, extra=()):
    reached = set()
    example = None
    with Minisat22(bootstrap_with=clauses(laws) + list(extra)) as solver:
        while solver.solve(assumptions=assumptions):
            ones = {literal - 1 for literal in solver.get_model() if literal > 0}
            original = sum(1 << i for i in range(27) if i in ones)
            assert original not in reached
            reached.add(original)
            if example is None:
                example = hex(sum(1 << i for i in ones))
            solver.add_clause([-(i + 1) if i in ones else i + 1 for i in range(27)])
    return sorted(reached), example


def serial(numbers):
    return [hex(value) for value in numbers]


def cell(laws, target, qword, rword):
    values, example = originals(laws, fixed(T, target) + fixed(Q, qword) + fixed(R, rword))
    return {"Q": qword, "R": rword, "originals": serial(values), "count": len(values), "example_state": example}


def sign_report(laws, sign):
    opposite_holder = sign[:2] + ("0" if sign[2] == "1" else "1") + sign[3:]
    maybe = sorted((sign, opposite_holder))
    cells = [cell(laws, sign, q, r) for q, r in product(maybe, repeat=2)]
    imposed = {}
    for name, ban_q, ban_r in (("none", False, False), ("Q", True, False), ("R", False, True), ("both", True, True)):
        expected = {v for c in cells if (not ban_q or c["Q"] not in SIGNS)
                    and (not ban_r or c["R"] not in SIGNS) for v in c["originals"]}
        observed, _ = originals(laws, fixed(T, sign), (forbidden(Q) if ban_q else []) + (forbidden(R) if ban_r else []))
        assert expected == set(serial(observed)), "Direct reimposition differs from the joint table"
        imposed[name] = {"count": len(observed), "originals": serial(observed)}
    return {"joint_words": cells, "after_reimposition": imposed}


def siblings(before, after, axes, word):
    flipped = word[:2] + ("0" if word[2] == "1" else "1") + word[3:]
    pre, _ = originals(before, fixed(axes, word))
    post, _ = originals(after, fixed(axes, flipped))
    survivors = sorted(set(pre).intersection(post))
    return {"before": serial(pre), "after_sibling_on_same_original": serial(survivors)}


def single_readings(at, cuts):
    """Could one eligible reading on these three retained names cover every return?"""
    at_repeat = at(46)
    names = sorted(set().union(*at_repeat) - {3, 4, 25})
    measured = []
    for holder in names:
        axes = (3, 4, holder, 25)
        allowed = table(at_repeat, axes)
        missing = sorted(set(WORDS) - set(allowed))
        if len(missing) != 2:
            continue
        assert missing[1] == missing[0].translate(str.maketrans("01", "10"))
        complete_before = len(table(at(45), axes)) == len(WORDS)
        extra = [[-v for v in fixed(axes, word)] for word in missing]
        covered = {}
        for label, removed in cuts.items():
            with Minisat22(bootstrap_with=clauses(at(58, removed)) + extra) as solver:
                covered[label] = [not solver.solve(assumptions=fixed(T, sign)) for sign in SIGNS]
        measured.append({"holder": holder, "axes": axes, "excluded_at_46": missing, "complete_before_46": complete_before,
                         "blocks_both_signs_in": [name for name, sides in covered.items() if all(sides)]})
    return {"readings_examined": len(names), "exact_two_word_exclusions": measured,
            "new_two_word_exclusions": sum(row["complete_before_46"] for row in measured),
            "single_readings_covering_all_four": [row["holder"] for row in measured
                                                  if len(row["blocks_both_signs_in"]) == len(cuts)]}


def main():
    base = artifact(PRIOR, "donors/group-2.json", OLD_SEAL)["base"]
    prefix = artifact(PRIOR, "formation/group-2.json", OLD_SEAL)["births"]
    tape = artifact(CURRENT, "streams/stream-6/N.json", SCIENCE)
    births = prefix + tape["births"]
    index = {"M": len(base) + 24 - 1, "K": len(base) + 46 - 1, "D": 13, "J": len(base) + 20 - 1}
    def at(age, remove=()):
        return [k for i, k in enumerate(base + births[:age]) if i not in {index[n] for n in remove}]
    assert list(at(46)[-1]) == [4, 13, 29] and list(at(58)[-1]) == [6, 15, 44]
    projections = {}
    for age in (24, 45, 46, 57, 58):
        projected = {"Q": table(at(age), Q), "R": table(at(age), R)}
        if age >= 57:
            projected["T"] = table(at(age), T)
        projections[age] = projected
    assert set(projections[45]["R"]) == set(WORDS) and set(projections[46]["R"]) == set(WORDS) - set(SIGNS)
    assert set(projections[57]["T"]) == set(WORDS) and set(projections[58]["T"]) == set(WORDS) - set(SIGNS)
    all_at_K = []
    for slot in range(4):
        axes = (*Q[:slot], 29, *Q[slot + 1:])
        before, after = table(at(45), axes), table(at(46), axes)
        all_at_K.append({"axes": axes, "before": before, "after": after, "lost": sorted(set(before)-set(after))})
    cuts = {}
    for name, removed in (("intact", ()), ("M", ("M",)), ("K", ("K",)), ("MK", ("M", "K")),
                          ("D", ("D",)), ("J", ("J",))):
        laws = at(58, removed)
        cuts[name] = {word: sign_report(laws, word) for word in SIGNS}
        left, right = [cuts[name][w]["after_reimposition"] for w in SIGNS]
        assert all({hex(((1 << 27) - 1) ^ int(v,16)) for v in left[k]["originals"]} == set(right[k]["originals"]) for k in left)
    return {"label": "Retrospective state calculation on one actual free history through birth 58",
            "science": SCIENCE, "stream": 6, "fresh_draws": 0, "Q": Q, "R": R, "T": T, "lost": SIGNS,
            "observed_projections": projections, "all_Q_slot_substitutions_at_46": all_at_K,
            "intact_siblings_46": {w: siblings(at(45), at(46), R, w) for w in SIGNS},
            "intact_siblings_58": {w: siblings(at(57), at(58), T, w) for w in SIGNS},
            "target_58": cuts,
            "same_retained_names_at_46": single_readings(at, {"K": ("K",), "MK": ("M","K"),
                                                               "D": ("D",), "J": ("J",)})}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))

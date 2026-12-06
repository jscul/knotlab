"""Read the immutable birth-46 fork and the three named older calibration points."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINALS = tuple(range(27))
MASK = (1 << 27) - 1
Q = (3, 4, 18, 25)
Q_WORDS = ("0110", "1001")
WORDS = tuple(format(i, "04b") for i in range(16))
OLD = "FROM-UNSELECTED-LAYERS-20261205-001"
FORK = "FREE-FROM-BIRTH-24-20261205-001"
START_SEAL = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
FORK_SEAL = "c35ee4534c1badeaa9ecb8d5e8bd1fcae1f826d7"
CONTROL_SEAL = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
FORK_DIGEST = "559a2caaec74abb867b9374a4ae2b321952e80febce3a52e37a8deb88ee9d1c1"


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def archived(revision, path, refs):
    data = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    refs[path] = {"revision": revision, "sha256": sha256(data).hexdigest()}
    return json.loads(data)


def artifact(study, suffix):
    return f"artifacts/{study}/{study}-E001_free/{suffix}"


def stamp(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def values(state, names):
    return "".join(str((state >> n) & 1) for n in names)


def pins(names, bits):
    return [(1 if bit == "1" else -1) * (n + 1) for n, bit in zip(names, bits, strict=True)]


def cnf(rows):
    return [[direction * (n + 1) for n in row] for row in rows for direction in (1, -1)]


def complement(word):
    return word.translate(str.maketrans("01", "10"))


def ligate(axes, slot, holder):
    return axes[:slot] + (holder,) + axes[slot + 1:]


def omitted(rows, index):
    return rows[:index] + rows[index + 1:]


def projected_cells(rows, axes, required_word, holder):
    """Enumerate all projected (27-original input, holder) cells and one full state each."""
    axes_out = ORIGINALS + (holder,)
    cells = {}
    units = pins(axes, required_word)
    with Minisat22(bootstrap_with=cnf(rows)) as solver:
        while solver.solve(assumptions=units):
            state = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
            key = (state & MASK, (state >> holder) & 1)
            need(key not in cells and values(state, axes) == required_word
                 and all(values(state, k) not in ("000", "111") for k in rows), "Invalid complete assignment")
            cells[key] = state
            solver.add_clause([-lit for lit in pins(axes_out, values(state, axes_out))])
    return cells


def literal_model(solver, rows, assumptions):
    if not solver.solve(assumptions=assumptions):
        return None
    result = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
    need(all(values(result, k) not in ("000", "111") for k in rows)
         and all(bool(result & (1 << (abs(lit) - 1))) == (lit > 0) for lit in assumptions),
         "Literal assignment failed validation")
    return result


def mask_table(rows, axes):
    with Minisat22(bootstrap_with=cnf(rows)) as s:
        return [w for w in WORDS if s.solve(assumptions=pins(axes, w))]


def project_rows(cells, R):
    return [{"original": hex(u), "holder": g, "R": values(full, R), "state": hex(full)}
            for (u, g), full in sorted(cells.items())]


def verify_mirror(low, high):
    expected = {(int(cell["original"], 16) ^ MASK, 1 - cell["holder"], complement(cell["R"])) for cell in low}
    got = {(int(cell["original"], 16), cell["holder"], cell["R"]) for cell in high}
    need(got == expected, "Signed projected cells disagree")


def fits(row, target, slot):
    return all(t == v for i, (t, v) in enumerate(zip(target, row["R"], strict=True)) if i != slot)


def source(base, births, g, slot_in_Q, lost):
    R = ligate(Q, slot_in_Q, g)
    rows = base + births
    need(mask_table(rows[:-1], R) == list(WORDS) and sorted(set(WORDS) - set(mask_table(rows, R))) == list(lost)
         and lost[1] == complement(lost[0]), "This saved birth did not form the declared reading")
    cut = {"D": omitted(rows, 13), "J": omitted(rows, len(base) + 19)}
    roles = {"omit_source_R": {}, "omit_D_Q": {}, "omit_J_Q": {}}
    counts = {}
    with Minisat22(bootstrap_with=cnf(rows)) as intact:
        for word in lost:
            immediate = project_rows(projected_cells(rows[:-1], R, word, g), R)
            for cell in immediate:
                u = int(cell["original"], 16)
                fixed = pins(ORIGINALS, values(u, ORIGINALS))
                cell["intact_by_holder"] = {}
                for b in "01":
                    state = literal_model(intact, rows, fixed + pins((g,), b))
                    if state is not None:
                        cell["intact_by_holder"][b] = hex(state)
                need(str(cell["holder"]) not in cell["intact_by_holder"], "The source sign still survives intact")
            roles["omit_source_R"][word] = immediate
            counts[word] = {"omit_source_returns": len(immediate),
                            "same_original_survives_intact": sum(bool(c["intact_by_holder"]) for c in immediate)}
        for name, stage in cut.items():
            for word in Q_WORDS:
                restored = project_rows(projected_cells(stage, Q, word, g), R)
                roles[f"omit_{name}_Q"][word] = restored
                for cell in restored:
                    u = int(cell["original"], 16)
                    need(not intact.solve(assumptions=pins(ORIGINALS, values(u, ORIGINALS))),
                         "An original input with a forbidden all-original Q word is intact")
    for role in roles.values():
        a, b = role.values()
        verify_mirror(a, b)
    # The future name has no formation law here. Each existing cell permits both hypothetical signs.
    tests = []
    for slot in range(4):
        by_target = {}
        for target in WORDS:
            returned = {}
            for role, signs in roles.items():
                candidates = [row for cells in signs.values() for row in cells if fits(row, target, slot)
                              and (role != "omit_source_R" or row["intact_by_holder"])]
                returned[role] = sorted({row["original"] for row in candidates}, key=lambda u: int(u, 16))
            by_target[target] = returned
        feasible = [t for t, arms in by_target.items() if all(arms.values())]
        need(set(feasible) == {complement(t) for t in feasible}, "Future-word precondition lacks complement")
        for target in feasible:
            a, d, j = (set(by_target[target][role]) for role in roles)
            need(a.isdisjoint(d | j), "Intact-surviving and forbidden-Q inputs overlap")
        tests.append({"slot": slot, "removed": R[slot], "retains_grown": R[slot] != g,
                      "possible_target_words": feasible, "typed_inputs_by_target_word": by_target})
    return {"physical_birth": len(births), "knot": births[-1], "g": g, "R": R, "R_lost": lost,
            "age_and_knot_of_g": [[i, k] for i, k in enumerate(births, 1) if g in k],
            "restoring_cells": roles, "source_survival": counts, "four_slots": tests}


def proof(base, births):
    first, second = base[21], births[45]
    need(first == (3, 13, 25) and second == (4, 13, 29) and base[13] == (4, 13, 21)
         and births[19] == (14, 23, 28), "The two retained laws or nominated omissions changed")
    # The two signed 45-stage examples in the note establish that this is the first enforcing birth.
    for cut_index, with_29 in ((13, 0xc60bfe032), (len(base) + 19, 0xc3897ee30)):
        at45 = omitted(base + births[:-1], cut_index)
        for sign, mask in zip(Q_WORDS, (0, (1 << 39) - 1), strict=True):
            failed = with_29 ^ mask
            allowed = failed ^ (1 << 29)
            need(all(values(state, Q) == sign and all(values(state, k) not in ("000", "111") for k in at45)
                     for state in (failed, allowed))
                 and values(failed, second) in ("000", "111") and values(allowed, second) not in ("000", "111"),
                 "The old complete-state pair does not distinguish birth 46")
    R = (3, 4, 29, 25)
    projected = {}
    for name, rows in (("first_only", (first,)), ("second_only", (second,)), ("both", (first, second))):
        bins = {w: [] for w in WORDS}
        for w, hidden in product(WORDS, "01"):
            vals = dict(zip(R, w, strict=True))
            vals[13] = hidden
            if all(len({vals[x] for x in k}) == 2 for k in rows):
                bins[w].append(int(hidden))
        projected[name] = bins
        need([w for w, choices in bins.items() if not choices] == (list(Q_WORDS) if name == "both" else []),
             "Two-knot finite truth table disagrees")
    return {"starting_index": 21, "starting_knot": first, "second_birth": 46, "second_knot": second,
            "physical_D_index": 13, "J_birth": 20, "R_order": R, "allowed_13_per_word": projected}


def calibration(rows, cut, target, signs, g, h, Q_axes, q_lost, R_axes, r_lost):
    """Replay only the named archived cases. Check intact survivors and each reimposition."""
    need(mask_table(rows[:-1], target) == list(WORDS) and set(WORDS) - set(mask_table(rows, target)) == set(signs),
         "Archived target is not a fresh complementary loss")
    result = {}
    for word in signs:
        signed = {}
        with Minisat22(bootstrap_with=cnf(rows)) as physical:
            for name, i in cut.items():
                stage = omitted(rows, i)
                cells = projected_cells(stage, target, word, g)
                originals = sorted({u for u, _ in cells})
                extra_axes, forbidden = (R_axes, r_lost) if name == "immediate" else (Q_axes, q_lost)
                blocked = [[-v for v in pins(extra_axes, w)] for w in forbidden]
                with Minisat22(bootstrap_with=cnf(stage) + blocked) as restricted:
                    still = restricted.solve(assumptions=pins(target, word))
                entry = {"returned_originals": list(map(hex, originals)), "reimposed_reading": extra_axes,
                         "returns_after_reimposition": still}
                if name == "immediate":
                    live, opposite_g_same_h, example = [], [], None
                    hvalue = word[target.index(h)]
                    for (u, bit), f in sorted(cells.items()):
                        fixed = pins(ORIGINALS, values(u, ORIGINALS))
                        intact = literal_model(physical, rows, fixed)
                        if intact is None:
                            continue
                        live.append(u)
                        need(not physical.solve(assumptions=fixed + pins((g,), str(bit))),
                             "A surviving input can retain the restored grown bit in the nominated calibration")
                        sibling = literal_model(physical, rows, fixed + pins((g, h), str(1-bit) + hvalue))
                        if sibling is not None:
                            opposite_g_same_h.append(u)
                            if example is None:
                                example = {"original": hex(u), "omit_immediate": hex(f), "intact": hex(sibling),
                                           "restored_g_h": values(f, (g,h)), "intact_g_h": values(sibling, (g,h))}
                    entry.update({"surviving_originals": list(map(hex, sorted(set(live)))),
                                  "survivors_allowing_same_h_opposite_g": list(map(hex, sorted(set(opposite_g_same_h)))),
                                  "matched_example": example})
                signed[name] = entry
        result[word] = signed
    for arm in cut:
        low, high = [result[w][arm] for w in signs]
        for field in ("returned_originals", "surviving_originals", "survivors_allowing_same_h_opposite_g"):
            if field in low:
                need({int(u, 16) ^ MASK for u in low[field]} == {int(u, 16) for u in high[field]},
                     "Archived control has unequal complementary cohorts")
    return {"target": target, "lost": signs, "g": g, "h": h, "signs": result}


def study():
    refs = {}
    donor = archived(START_SEAL, artifact(OLD, "donors/group-2.json"), refs)
    origin = archived(START_SEAL, artifact(OLD, "formation/group-2.json"), refs)
    mark = archived(FORK_SEAL, artifact(FORK, "streams/stream-6/K.json"), refs)
    base = tuple(map(tuple, donor["base"]))
    initial = tuple(map(tuple, origin["births"]))
    births = initial + tuple(map(tuple, mark["births"]))
    need(len(base) == 34 and len(initial) == 24 and len(births) == 46 and mark["group"] == 6 and
         stamp(base + births) == mark["stage_sha256"] == FORK_DIGEST and max(map(max, base + births)) == 38,
         "Wrong sealed physical fork")
    two_rows = proof(base, births)
    # Exhaust just the 12 x 4 substitutions at the sealed fork, before looking at the old controls.
    complete, fork_sources = [], []
    for g, slot in product(range(27, 39), range(4)):
        axes = ligate(Q, slot, g)
        pre = mask_table(base + births[:-1], axes)
        post = mask_table(base + births, axes)
        missing = sorted(set(WORDS) - set(post))
        complete.append({"holder": g, "slot": slot, "before": pre, "after": post})
        if pre == list(WORDS) and len(missing) == 2 and missing[1] == complement(missing[0]):
            fork_sources.append(source(base, births, g, slot, missing))
    need([(s["g"], s["R_lost"]) for s in fork_sources] == [(29, list(Q_WORDS)), (31, ["0100", "1011"])],
         "Different admissible formed readings among the 48 fork choices")
    read29, read31 = fork_sources
    expected = {2: ["0100", "0110", "1001", "1011"]}
    for study_row, k, n in ((read29, 24, 17), (read31, 7, 0)):
        need(all(c == {"omit_source_returns": k, "same_original_survives_intact": n}
                 for c in study_row["source_survival"].values()), "Fork input counts disagree")
        need(all(s["possible_target_words"] == (expected.get(s["slot"], []) if study_row is read29 else [])
                 for s in study_row["four_slots"]), "Different reachable signed fork sectors")
    tape = archived(FORK_SEAL, artifact(FORK, "streams/stream-6/N.json"), refs)
    older = initial + tuple(map(tuple, tape["births"][:77-24]))
    need(older[:46] == births and older[57] == (6, 15, 44) and older[76] == (3, 13, 44)
         and all(stamp(base + older[:event["birth"]]) == event["stage_sha256"]
                 for event in tape["accepted_events"][:77-24]), "Wrong retrospective calibration suffix")
    alternative = source(base, older[:58], 44, 2, Q_WORDS)
    need(all(x == {"omit_source_returns": 12, "same_original_survives_intact": 12}
             for x in alternative["source_survival"].values())
         and all(len(s["possible_target_words"]) == 4 for s in alternative["four_slots"]),
         "The nominated 58 alternative lacks a compatible conditioning sector")
    for w in Q_WORDS:
        for arm, m in (("D",1), ("J",2)):
            cells = alternative["restoring_cells"][f"omit_{arm}_Q"][w]
            originals = {c["original"] for c in cells}
            permitted = {c["original"] for c in cells if c["R"] == w}
            need(len(originals) == m and originals == permitted, "An ancestor input cannot reach the later source word")
    at77 = base + older
    cuts77 = {"immediate": len(base)+45, "D": 13, "J": len(base)+19}
    checks = {
        "77_retains_29": calibration(at77, cuts77, (3,4,29,44), Q_WORDS, 29,44,Q,Q_WORDS,read29["R"],Q_WORDS),
        "77_ancestral": calibration(at77, cuts77, (44,4,29,25), ("0011","1100"), 29,44,Q,Q_WORDS,read29["R"],Q_WORDS),
    }
    winner = archived(CONTROL_SEAL, "research/FREE-TWO-GENERATION-20261205-001/witness.json", refs)
    old_base = tuple(map(tuple, winner["initial_knots"]))
    old_births = tuple(tuple(k["knot"]) for k in winner["physical_prefix"])
    need(len(old_base) == 30 and len(old_births) == 114 and old_base[4] == (1,11,21)
         and old_births[12] == (20,27,28) and old_births[113] == (17,58,60), "Wrong archived positive control")
    checks["114_both_dependencies"] = calibration(
        old_base+old_births, {"immediate":len(old_base)+98,"D":4,"J":len(old_base)+12},
        tuple(winner["target"]), tuple(winner["excluded"]), 45,60,
        (0,1,6,10), ("0101","1010"), (0,1,45,10), ("0111","1000"))
    predictions = {"77_retains_29": (16,13,0,0), "77_ancestral": (0,0,1,2), "114_both_dependencies": (32,32,6,2)}
    for name, control in checks.items():
        for s in control["signs"].values():
            seen = (len(s["immediate"]["returned_originals"]), len(s["immediate"]["survivors_allowing_same_h_opposite_g"]),
                    len(s["D"]["returned_originals"]), len(s["J"]["returned_originals"]))
            need(seen == predictions[name] and all(not arm["returns_after_reimposition"] for arm in s.values()),
                 "Archived positive or adverse calibration differs")
    return {"references": refs, "fork_stage_sha256": FORK_DIGEST, "Q": Q, "Q_forbidden": Q_WORDS,
            "two_knot_certificate": two_rows, "all_48_fork_substitutions": complete,
            "fork_sources": fork_sources, "archived_alternative_at_58": alternative, "calibration": checks,
            "new_offers": 0, "future_holder_convention": "A free bit used only for projecting a necessary source condition."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true", help="Write the deterministic receipt or compare with it")
    args = p.parse_args()
    raw = (json.dumps(study(), sort_keys=True, separators=(",", ":")) + "\n").encode()
    target = HERE / "fork.json"
    if args.write:
        if target.exists():
            need(target.read_bytes() == raw, "Stored fork receipt differs")
        else:
            with target.open("xb") as f:
                f.write(raw)
    print(f"Fork and archived controls SHA-256 {sha256(raw).hexdigest()}")

"""Diagnose one sealed attempted birth from its three strict NAE laws; no generator or alternative controls."""

import gzip
import hashlib
import json
import subprocess
from itertools import combinations, product
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
ART = Path("artifacts") / SCOPE / (SCOPE + "-E001_two_arms")
SEAL = "c2b08e02c07b3114dd287c3e85d60734d93c67c6"
WORDS = tuple("".join(bits) for bits in product("01", repeat=3))
CORE = (("b", "g", "d"), ("a", "b", "x"), ("a", "g", "x"))
TARGET = ("a", "d", "x")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def archived(stem):
    file = ART / (stem + ("/deep-7.json.gz" if stem.endswith("readings") else "/deep-7.json"))
    raw = subprocess.check_output(["git", "show", f"{SEAL}:{file}"], cwd=ROOT)
    data = json.loads(gzip.decompress(raw) if file.suffix == ".gz" else raw)
    return data, {"path": str(file), "sha256": hashlib.sha256(raw).hexdigest()}


def all_patterns(names):
    return tuple(dict(zip(names, word, strict=True)) for word in product("01", repeat=len(names)))


def allowed(state, laws):
    return all(len({state[i] for i in k}) == 2 for k in laws)


def word(state, axes):
    return "".join(state[i] for i in axes)


def table(states, axes):
    return {w: sum(word(s, axes) == w for s in states) for w in WORDS}


def exact_gate(states, axes, laws):
    written = {frozenset(k) for k in laws}
    missing = {}
    for k in combinations(axes, 3):
        expected = set(WORDS)
        if frozenset(k) in written:
            expected -= {"000", "111"}
        have = {word(s, k) for s in states}
        if have != expected:
            missing["".join(map(str, k))] = sorted(expected - have)
    return missing


def abstract():
    axes = ("a", "b", "g", "d", "x")
    states = all_patterns(axes)
    good = [s for s in states if allowed(s, CORE)]
    hole = table(good, TARGET)
    require(len(good) == 14 and {w for w in WORDS if not hole[w]} == {"010", "101"}, "unexpected core")
    require(exact_gate(good, axes, CORE) == {"adx": ["010", "101"]}, "unexpected second gate failure")
    subsets = []
    for n in range(len(CORE)):
        for indices in combinations(range(len(CORE)), n):
            laws = [CORE[i] for i in indices]
            permitted = [s for s in states if allowed(s, laws)]
            ex = {w: next(word(s, axes) for s in permitted if word(s, TARGET) == w) for w in ("010", "101")}
            require(not exact_gate(permitted, axes, laws), "some proper subset fails")
            subsets.append({"retained_law_indices": indices, "states": len(permitted), "hole_witnesses": ex})
    folded = {}
    for d in ("a", "x"):
        names = ("a", "b", "g", "x")
        laws = tuple(tuple(d if v == "d" else v for v in k) for k in CORE)
        permitted = [s for s in all_patterns(names) if allowed(s, laws)]
        require(len(permitted) == 8 and not exact_gate(permitted, names, laws), "wrong exceptional case")
        folded[d] = {"state_order": names, "states": [word(s, names) for s in permitted], "passes_local_gate": True,
                     "J_words": table(permitted, ("a", "b", "g"))}
    smaller = {}
    # Two distinct written triples overlap in exactly zero, one, or two names.
    # Three extra isolated names cover every possible location of the tested triple.
    for shared in range(3):
        first = (0, 1, 2)
        second = tuple(range(shared)) + tuple(range(3, 6 - shared))
        names = tuple(range(9 - shared))
        possible = [s for s in all_patterns(names) if allowed(s, (first, second))]
        require(not exact_gate(possible, names, (first, second)), "two-knot counterexample")
        smaller[shared] = {"laws": [first, second], "isolated_test_names": 3,
                           "triples_checked": len(list(combinations(names, 3)))}
    writing_tested = CORE + (TARGET,)
    written_states = [s for s in good if allowed(s, (TARGET,))]
    return {"state_order": axes, "target_order": TARGET, "laws": CORE, "positive_count": len(good),
            "all_32": [{"assignment": word(s, axes), "law_bits": "".join("1" if allowed(s, (k,)) else "0" for k in CORE)}
                       for s in states],
            "target_counts": hole, "minimality_proper_subsets": subsets, "two_law_overlap_types": smaller,
            "would_writing_target_recover_mixed_words": False,
            "target_counts_after_writing_target": table(written_states, TARGET),
            "still_required_missing_if_target_written": exact_gate(written_states, axes, writing_tested)["adx"],
            "exceptional_d": folded}


def literal_table(stage, axes):
    rows = {}
    n = max(map(max, stage)) + 1
    formula = [[sign * (v + 1) for v in k] for k in stage for sign in (1, -1)]
    with Minisat22(bootstrap_with=formula) as solver:
        for w in WORDS:
            pins = [(v + 1) * (1 if bit == "1" else -1) for v, bit in zip(axes, w, strict=True)]
            if not solver.solve(assumptions=pins):
                rows[w] = None
                continue
            val = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
            require(val < (1 << n) and all(0 < sum(val >> v & 1 for v in k) < 3 for k in stage)
                    and "".join(str(val >> v & 1) for v in axes) == w, "invalid SAT assignment")
            rows[w] = hex(val)
    return {"stage_laws": len(stage), "stage_sha256": digest(stage), "full_width": n,
            "axes": axes, "possible": [w for w in WORDS if rows[w] is not None], "complete_states": rows}


def payers(base, births, offers, founder):
    raw = list(base)
    dropped = list(base)
    counts, changes, original_j_aliases = {}, [], []
    only_original, only_other = [], []
    for i, (law, row) in enumerate(zip(births, offers, strict=True), 1):
        pair = tuple(row["held_pair"])
        require(i == row["birth"] and row["verdict"] == "accepted" and law == tuple(row["knot"]),
                "mismatched actual paid event")
        def donors(stage):
            return [(j, k) for j, k in enumerate(stage) if set(pair) <= set(k)]
        raw_donors, cut_donors = donors(raw), donors(dropped)
        require([j for j, _ in raw_donors] == row["payer_roster_indices"] and raw_donors,
                "actual drawn donor indices changed")
        if i > founder:
            if not cut_donors:
                changes.append(i)
            if pair == (20, 28):
                only_original.append(i)
            if pair == (10, 28):
                only_other.append(i)
            if 20 in law and 28 in law:
                original_j_aliases.append(i)
            if i in (72, len(births)):
                counts[str(i)] = {"retained_births": i - founder, "actual_pair_unavailable_bare_omit_J": list(changes),
                                  "drawn_20_28": list(only_original), "drawn_10_28": list(only_other),
                                  "additional_written_laws_containing_20_28": list(original_j_aliases)}
        raw.append(law)
        if i != founder:
            dropped.append(law)
    return counts


def run():
    donor, f1 = archived("donors")
    actual, f2 = archived("later")
    issued, f3 = archived("later-readings")
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, actual["births"]))
    offers = actual["accepted_events"]
    selected = issued["J"]["source"]["selection"]
    n, first, last = 12, 59, 72
    a, b, g, x = 10, 20, 28, 42
    j = births[n - 1]
    k59, k72 = births[first - 1], births[last - 1]
    require(j == (a, b, g) and k59 == (a, b, x) and k72 == (a, g, x), "different physical roster pattern")
    require(max(map(max, base + births[:n - 1])) == g - 1 and offers[n - 1]["gate_reason"] == "fresh"
            and max(map(max, base + births[:first - 1])) == x - 1 and offers[first - 1]["gate_reason"] == "fresh",
            "fresh physical distinctions did not enter at their declared births")
    require(births[n - 2] == (6, a, b) and tuple(offers[n - 1]["held_pair"]) == (a, b), "different donor for J")
    recorded = issued["J"]["first_paid_failure"]
    branch = recorded["paid"]
    private = tuple(map(tuple, selected["template"]))
    r, p = selected["r"], selected["p"]
    require((r, p, selected["mapped_g"], selected["companion"]) == (28, 29, 30, 6), "wrong selected template")
    def mapped(law):
        return tuple(v + 2 if v >= g else v for v in law)
    d = p
    target = (a, d, mapped((x,))[0])
    before = base + births[:n - 1] + private + tuple(mapped(k) for k in births[n:last - 1])
    after = before + (mapped(k72),)
    require(len(set(after)) == len(after) and branch["before_sha256"] == digest(before)
            and branch["gate"]["ordered_stage_sha256"] == digest(after) and not branch["passes"] and
            branch["gate"]["missing_triple"] == list(target) and branch["gate"]["missing_word"] == "010"
            and recorded["birth"] == last, "wrong recorded private failure")
    local = ((b, d, mapped((g,))[0]), mapped(k59), mapped(k72))
    require(all(k in after for k in local) and target not in after, "wrong or unwritten local donor")
    full_checks = {"before": literal_table(before, target), "after_attempt": literal_table(after, target)}
    for label, knot in zip(("without_private_donor", "without_59", "without_72"), local, strict=True):
        full_checks[label] = literal_table(tuple(k for k in after if k != knot), target)
    require(full_checks["before"]["possible"] == list(WORDS) and set(full_checks["after_attempt"]["possible"])
            == set(WORDS) - {"010", "101"}, "signed physical/private gate transition differs")
    require(all(w in full_checks[label]["possible"] for label in ("without_private_donor", "without_59", "without_72")
                for w in ("010", "101")), "full-stage necessity is stronger than the archived single-removal queries")
    bare = base + births[:n - 1] + births[n:last]
    real = base + births[:last]
    raw_checks = {}
    for arm, stage in (("intact", real), ("literal_omit_J", bare)):
        for age, cutoff in (("71", -1), ("72", len(stage))):
            raw_checks[f"{arm}_{age}"] = {label: literal_table(stage[:cutoff], axes) for label, axes in (("J", j), ("birth72", k72))}
    require(all(raw_checks["literal_omit_J_" + age]["J"]["possible"] == list(WORDS) for age in ("71", "72")),
            "bare J was not unrestricted at the two matched stages")
    require(raw_checks["intact_71"]["birth72"]["possible"] == list(WORDS) and
            raw_checks["intact_72"]["birth72"]["possible"] == list(WORDS[1:-1]), "intact physical NAE did not enter")
    signed = issued["J"]["source"]["signed_source_J_switches"]
    require(all(signed[w]["with_J"] == [] and signed[w]["paid_restorations"] for w in signed),
            "original source switch was not free on both signs")
    actual_donors = payers(base, births, offers, n)
    require(all(not row["actual_pair_unavailable_bare_omit_J"] for row in actual_donors.values()),
            "one recorded payer in fact depended on a donor lost with J")
    return {"kind": "retrospective finite obstruction on sealed deep group 7 only", "stop_seal": SEAL,
            "sources": [f1, f2, f3], "actual_base_laws": len(base), "source_birth": 26,
            "physical_ids": {"a": a, "b": b, "g": g, "x": x},
            "registered_private_ids": {"a": a, "b": b, "g": mapped((g,))[0], "x": mapped((x,))[0], "d": d,
                                       "other_private": r},
            "actual_events": {i + 1: offers[i] for i in (n - 2, n - 1, first - 1, last - 1)},
            "birth_72_chosen_payers": {"actual": recorded["actual_funding"]["chosen"],
                                       "bare_omit_J": recorded["bare_J_omission_funding"]["chosen"],
                                       "private_image": branch["funding"]["chosen"]},
            "available_early_public_thirds_other_than_a_b": [v for v in range(g) if v not in (a, b)],
            "retained_private_core": local, "private_gate_axes": target, "signed_actual_private_stages": full_checks,
            "single_omissions_are_static": True, "before_after_real": raw_checks, "actual_payments": actual_donors,
            "enrollment_signed_J_switches": signed, "abstract": abstract()}


if __name__ == "__main__":
    result = run()
    data = (json.dumps(result, indent=2) + "\n").encode()
    path = HERE / "receipt.json"
    if path.exists():
        require(path.read_bytes() == data, "changed finite result")
    else:
        with path.open("xb") as f:
            f.write(data)
    print(path.name, hashlib.sha256(data).hexdigest())

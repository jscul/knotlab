"""Explain the source-word split at the registered stopping birth, 446."""
from contextlib import ExitStack
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "mechanism"
OLDER = next((ROOT / "experiments/SAME-INPUT-397-20261204-001").glob("*/mechanism"))
sys.path.insert(0, str(OLDER))
from source import ALL_ORIGINAL, clauses, keep, lit, pin, read, satisfies, state, val
sys.path.pop(0)
SOURCE = next((ROOT / "artifacts/FIRST-USE-157-20261204-001").glob("*/replay/source.json"))
HISTORY = next((ROOT / "artifacts/FOLLOW-HOLDER-30-20261204-001").glob("*/stream/terminal.json"))
SOURCE_SHA = "ab624929ae9cb4f222bebb31f2bc41a17d6c109a56e0670302fccffb00763b7d"
HISTORY_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
COHORT_SHA = "5af3bfcea5ade4fb201ebb7aad46564d79b4851afc6b78ba329747d917457423"

# Each (birth, output) infers the output from its two equal mates. The order
# of logical inference need not be the dates on which its laws were written.
CHAINS = {
    "75_equals_held": [(33, 33), (35, 28), (63, 36), (160, 73), (175, 90), (234, 75)],
    "75_opposes_held": [(40, 31), (74, 39), (145, 75)],
    "156_opposes_held": [(33, 33), (35, 28), (84, 45), (64, 44), (385, 156)],
}


def infer(word, births, chain):
    known = {v: word >> v & 1 for v in range(27)}
    for birth, output in chain:
        a, b = [v for v in births[birth - 1] if v != output]
        assert output not in known and known[a] == known[b]
        known[output] = 1 - known[a]
    return known[chain[-1][1]]


def main():
    selected = read(SOURCE, SOURCE_SHA)["selected"]
    signed = sorted((r["original"], r["sign_157"]) for r in selected)
    assert sha256(json.dumps(signed, separators=(",", ":")).encode()).hexdigest() == COHORT_SHA
    history = read(HISTORY, HISTORY_SHA)
    base = list(map(tuple, history["base"]))
    births = list(map(tuple, history["births"][:446]))
    assert [(i, law) for i, law in enumerate(births, 1) if 157 in law] == [
        (351, (75, 104, 157)), (397, (21, 30, 157)), (442, (21, 157, 172)), (446, (75, 156, 157))]
    pre_laws = base + births[:-1]
    post_laws = base + births
    without_397 = base + births[:396] + births[397:]
    tables = []
    with ExitStack() as stack:
        def solver(laws):
            return stack.enter_context(Cadical195(bootstrap_with=clauses(laws)))

        pre, post, omitted = (solver(laws) for laws in (pre_laws, post_laws, without_397))
        first_dates = {max(k for k, _ in chain) for chain in CHAINS.values()}
        just_before = {k: solver(base + births[:k - 1]) for k in first_dates}
        for src in sorted(selected, key=lambda r: r["original"]):
            w, t = src["original"], src["sign_157"]
            s = 1 - t
            fixed = pin(w)
            reference = int(src["actual_397_hex"], 16)
            assert reference & ALL_ORIGINAL == w and satisfies(reference, base + births[:397])
            assert val(reference, (21, 30, 157)) == f"{s}{s}{t}"
            assert not pre.solve(assumptions=fixed + [lit(157, s)])
            old, new = {}, []
            for a, b in product((0, 1), repeat=2):
                bits = f"{a}{b}"
                pins = fixed + [lit(75, a), lit(156, b)]
                m = state(pre, pins)
                if m is not None:
                    assert m & ALL_ORIGINAL == w and val(m, (75, 156, 157)) == bits + str(t)
                    assert satisfies(m, pre_laws)
                    old[bits] = hex(m)
                if post.solve(assumptions=pins):
                    new.append(bits)
            equal = str(t) * 2
            assert set(new) == set(old) - {equal}
            chains = []
            predicted = {75: {0, 1}, 156: {0, 1}}
            if ((w >> 9) & 1) == s:
                chains.append(("75_opposes_held", s))
            if ((w >> 14) & 1) == t:
                chains.append(("75_equals_held", t))
            if ((w >> 12) & 1) == t:
                chains.append(("156_opposes_held", s))
            proofs = []
            for label, value in chains:
                steps = CHAINS[label]
                endpoint = steps[-1][1]
                assert infer(w, births, steps) == value and predicted[endpoint] == {0, 1}
                predicted[endpoint] = {value}
                k = max(i for i, _ in steps)
                m = state(just_before[k], fixed + [lit(endpoint, 1 - value)])
                assert m is not None and m & ALL_ORIGINAL == w
                assert satisfies(m, base + births[:k - 1]) and val(m, (endpoint,)) == str(1 - value)
                # The short inference proves impossibility by k. The literal
                # model at k-1 proves that the sign had not been fixed earlier.
                proofs.append({"chain": label, "fixed_at": k, "opposite_state_at_previous_birth": hex(m)})
            assert set(old) == {f"{a}{b}" for a, b in product(predicted[75], predicted[156])}
            assert all(satisfies(int(old[p], 16), post_laws) for p in new)
            newly_fixed = [n for j, n in enumerate((75, 156))
                           if len({p[j] for p in old}) == 2 and len({p[j] for p in new}) == 1]
            row = {"original": src["hex"], "held_157": t, "reference_at_397": hex(reference),
                   "pre_witness_by_75_156_word": old, "post_75_156_words": new,
                   "newly_fixed": newly_fixed, "earlier_forcings": proofs}
            if equal in old:
                assert new
                pins = fixed + [lit(name, t) for name in (75, 156, 157)]
                # Both values of 172 are possible on the actual all-equal
                # prestate. Only 172=t permits changing 157 alone through 442.
                moves = []
                for v in (s, t):
                    old_m = state(pre, pins + [lit(172, v)])
                    assert old_m is not None and satisfies(old_m, pre_laws)
                    assert old_m & ALL_ORIGINAL == w and val(old_m, (75, 156, 157, 172)) == f"{t}{t}{t}{v}"
                    flipped = old_m ^ (1 << 157)
                    failed = [i for i, law in enumerate(births, 1) if len(set(val(flipped, law))) == 1]
                    assert satisfies(flipped, base)
                    assert failed == ([397] if v == t else [397, 442])
                    moves.append({"pre_172": v, "pre_real": hex(old_m), "after_flipping_157": hex(flipped),
                                  "violated_births_in_intact_446": failed})
                    if v == t:
                        assert satisfies(flipped, without_397) and val(flipped, (21, 30, 157)) == str(s) * 3
                        assert omitted.solve(assumptions=fixed + [lit(157, s), lit(75, t), lit(156, t)])
                row.update(one_bit_trials=moves, minimum_changed_names_for_exact_equal_recovery=1)
            tables.append(row)
    fixed = [r["original"] for r in tables if r["newly_fixed"]]
    joint_only = [r["original"] for r in tables if "one_bit_trials" in r and not r["newly_fixed"]]
    assert len(tables) == 12 and len(fixed) == len(joint_only) == 2
    assert all((int(a, 16) ^ int(b, 16)) == 1 << 14 for a, b in zip(fixed, joint_only))
    return {
        "stage": 446, "joining": births[-1], "history_sha256": HISTORY_SHA,
        "signed_source_sha256": SOURCE_SHA, "cohort_sha256": COHORT_SHA,
        "partner_order": [75, 156],
        "source_chain_steps": {name: [{"birth": k, "knot": births[k - 1], "infer": n} for k, n in steps]
                               for name, steps in CHAINS.items()},
        "selected_input_comparison": {
            "individual_and_joint": fixed, "joint_only": joint_only,
            "initial_difference_each_same_sign_pair": [14],
        },
        "rows": tables,
    }


if __name__ == "__main__":
    keep(OUT / "explanation.json", main())

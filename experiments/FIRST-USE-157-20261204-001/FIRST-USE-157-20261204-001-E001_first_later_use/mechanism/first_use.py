"""Explain the first post-397 use of 157 using its actual partner pair and full states."""
from collections import Counter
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
OLD = next((ROOT / "experiments/SAME-INPUT-397-20261204-001").glob("*/mechanism"))
sys.path.insert(0, str(OLD))
from source import ALL_ORIGINAL, clauses, keep, lit, pin, read, satisfies, state, val
sys.path.pop(0)
SOURCE = next((ROOT / "artifacts/SAME-INPUT-397-20261204-001").glob("*/mechanism/partners.json"))
SOURCE_SHA = "86ca6b9558929248fb1633551e8e4ce5fef6b776419be78e1b5ef2c93a71f2cd"
HISTORY = next((ROOT / "artifacts/FOLLOW-HOLDER-30-20261204-001").glob("*/stream/terminal.json"))
HISTORY_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
HOLDER = 157


def permitted(solver, fixed, pair):
    results = {}
    for word in product((0, 1), repeat=2):
        witness = state(solver, [*fixed, *(lit(v, b) for v, b in zip(pair, word))])
        if witness is not None:
            results["".join(map(str, word))] = witness
    return results


def first_loss(low, high, example):
    """The word is present at low and absent at high, and only laws are added."""
    assert example(low) is not None and example(high) is None
    while high - low > 1:
        mid = (high + low) // 2
        if example(mid) is None:
            high = mid
        else:
            low = mid
    return high, example(low)


def source():
    last = read(SOURCE, SOURCE_SHA)
    items = [(int(r["original"], 16), 1 - r["source_sign"]) for r in last["all_source_inputs"]
             if r["outcome"] == "same original word exposed"]
    assert len(items) == 12 and all((w ^ ALL_ORIGINAL, 1 - s) in items for w, s in items)
    canonical = json.dumps(sorted(items), separators=(",", ":")).encode("ascii")
    assert sha256(canonical).hexdigest() == "5af3bfcea5ade4fb201ebb7aad46564d79b4851afc6b78ba329747d917457423"
    return items


def first_using_prefix():
    h = read(HISTORY, HISTORY_SHA)
    base = list(map(tuple, h["base"]))
    births = []
    for i, raw in enumerate(h["births"], 1):
        law = tuple(raw)
        births.append(law)
        if i > 397 and HOLDER in law:
            return base, births, i
    return base, births, None


def relative(words, sign):
    return sorted("".join(str(int(x) ^ sign) for x in w) for w in words)


def inspect():
    cohort = source()
    base, births, use = first_using_prefix()
    end = len(births)
    assert [(i, k) for i, k in enumerate(births[:397], 1) if HOLDER in k] == [
        (351, (75, 104, 157)), (397, (21, 30, 157))]
    if use is not None:
        before = base + births[:use - 1]
        after = before + [births[-1]]
        pair = [v for v in births[-1] if v != HOLDER]
        present = {v for k in before for v in k}
        fresh = sorted(set(pair) - present)
    else:
        assert end == 798
        before = after = base + births
        pair, fresh = [], []
    rows = []
    with ExitStack() as stack:
        cache = {}

        def at(step):
            if step not in cache:
                cache[step] = stack.enter_context(Cadical195(bootstrap_with=clauses(base + births[:step])))
            return cache[step]

        age = end - 1 if use else end
        full_pre, full_post = at(age), at(end)
        for word, sign in cohort:
            pins = pin(word)
            row = {"original": f"0x{word:07x}", "held_157": sign}
            feasible = state(full_pre, pins)
            if feasible is None:
                death, last = first_loss(397, age, lambda k: state(at(k), pins))
                assert last is not None and satisfies(last, base + births[:death - 1])
                assert len(set(val(last, births[death - 1]))) == 1
                row.update(outcome="erased before use or cap", first_erasure=death, erasing_knot=births[death - 1],
                           last_pre_erasure_state=hex(last))
                rows.append(row)
                continue
            assert (feasible >> HOLDER) & 1 == sign and not full_pre.solve(assumptions=pins + [lit(HOLDER, 1-sign)])
            if not use:
                row.update(outcome="survives at cap without a use", state=hex(feasible))
                rows.append(row)
                continue
            pre = permitted(full_pre, pins, pair)
            post = permitted(full_post, pins, pair)
            equal = str(sign) * 2
            assert pre and set(post) == set(pre) - {equal}
            for laws, models in ((before, pre), (after, post)):
                for pair_word, m in models.items():
                    assert m & ALL_ORIGINAL == word and val(m, pair) == pair_word and m >> HOLDER & 1 == sign and satisfies(m, laws)
            row.update(pre_pair_states={w:hex(m) for w,m in pre.items()}, post_pair_states={w:hex(m) for w,m in post.items()},
                       pre_relative_to_held_bit=relative(pre,sign), post_relative_to_held_bit=relative(post,sign))
            if equal not in pre:
                right_sign = str(sign)
                blocked = [name for j,name in enumerate(pair) if all(w[j] != right_sign for w in pre)]
                row.update(outcome="no effect: pre-existing individual restriction" if blocked else
                           "no effect: joint restriction on otherwise possible values", individually_missing_equal=blocked)
            else:
                m = pre[equal]
                changed = m ^ (1 << HOLDER)
                weakened = base + births[:396] + births[397:]
                assert satisfies(changed, weakened) and val(changed, (21,30,157)) == str(1-sign)*3
                assert val(changed,pair) == equal and (changed ^ m) == 1 << HOLDER
                gains = [name for j,name in enumerate(pair) if len({w[j] for w in pre}) == 2
                         and len({w[j] for w in post}) == 1]
                row.update(outcome=("full original erased by the use" if not post else "a partner becomes fixed" if gains
                                    else "joint restriction with no newly fixed partner"),
                           partners_newly_fixed=gains, real_pre_use_equal_state=hex(m), post_use_without_397=hex(changed),
                           one_bit_changed=HOLDER, omitted_397_word=val(changed,(21,30,157)))
            rows.append(row)
    counts = Counter(r["outcome"] for r in rows)
    assert all(next(x for x in rows if int(x["original"],16) == (int(row["original"],16)^ALL_ORIGINAL))["outcome"]
               == row["outcome"] for row in rows)
    return {"source_sha256":SOURCE_SHA,"history_sha256":HISTORY_SHA,"originals":len(rows),
            "first_later_use":use,"end":end,"using_knot":births[-1] if use else None,"other_ports":pair,
            "genuinely_new_other_names":fresh,"outcome_counts":dict(counts),"rows":rows}


if __name__ == "__main__":
    keep(OUT / "first_use.json", inspect())

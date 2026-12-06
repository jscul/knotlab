"""Check an output introduced between two paid first joins and their enclosing close."""

import argparse
import gzip
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
PRIOR = "COMPOSE-GROWN-JOINS-20261206-001"
sys.path.insert(0, str(ROOT / "research" / PRIOR / "referee"))
from replay import Source, base_input, candidates_for_anchor, fixed, GateFailure, laws, missing, model_original, replay, signed_models
from paid_checks import matched_lower, matched_old
from top_replay import paid_earlier

LEFT = Source((3, 21, 7, 19), (3, 7), (0, 11), (5, 10))


def frame(shared_private, swap=False):
    v = 7 if shared_private else 8
    right = Source((5, 22, v, 18), (5, v), (2, 11), (3, 9))
    left, right = (right, LEFT) if swap else (LEFT, right)
    original = tuple(sorted(set(left.external + right.external))) + tuple(sorted(set(left.private + right.private)))
    return left, right, left.steps() + right.steps(30), original


def complement(word):
    return word.translate(str.maketrans("01", "10"))


def test_source(shared_private, swap, anchor, certification=True):
    base = base_input()
    left, right, first, original = frame(shared_private, swap)
    roots = left.pair_roots + right.pair_roots
    cuts = left.cuts + right.cuts
    steps = first + (((tuple(sorted((anchor, 29)))), 33, True), ((29, 33), 32, False))
    rows = laws(steps)
    axes = original + (33,)
    before = base + rows[:-1]
    after = base + rows
    rec = {"private_shared": shared_private, "source_order_reversed": swap, "steps": steps, "axes": axes,
           "lower_cuts": cuts, "lower_rows": [base[c] for c in cuts], "output": 33, "sponsor": anchor}
    try:
        rec["real_prefixes"] = replay(base, steps)
    except (GateFailure, AssertionError) as err:
        return dict(rec, passes=False, failure="physical prefix", reason=str(err))
    table = missing(before, after, axes)
    rec["relation"] = table
    goal = "000" + "1" * (len(axes) - 3)
    signs = (goal, complement(goal))
    if (len(table["before"]) != 1 << len(axes) or set(table["lost"]) != set(signs)
            or not table["full_proper_projections"]):
        return dict(rec, passes=False, failure="complete reading")
    if not certification:
        return dict(rec, passes=True, validation="physical and projected pilot only")
    excluded = set(axes + roots)
    variants = [("intact", base, steps)]
    for i, index in enumerate((3, 7)):
        variants.append((f"source_{i}", base, steps[:index] + steps[index + 1:]))
    for i, c in enumerate(cuts):
        variants.append((f"lower_{i}", base[:c] + base[c + 1:], steps))
        excluded.update(base[c])
    precut = [org + laws(seq[:-1]) for _, org, seq in variants]
    rec["individual_interventions"] = {}
    rec["fixed_original"] = {}
    for w in signs:
        t = int(w[-1])
        pins = fixed(original, w[:-1])
        pre_models = signed_models(before, (33,), pins)
        orig, units = model_original(pre_models[str(t)])
        variable = signed_models(before, (33,), pins + units)
        fixed_after = signed_models(after, (33,), pins + units)
        if set(variable) != {"0", "1"} or set(fixed_after) != {str(1 - t)}:
            return dict(rec, passes=False, failure="common original for genuinely grown output", word=w)
        neighbors = sorted({x for r in rows if 33 in r for x in r if x != 33})
        same_sign = [x for x in neighbors if signed_models(after, (), units + ((x, 1 - t), (33, 1 - t)))]
        rec["fixed_original"][w] = {"original": hex(orig), "before": variable, "after": fixed_after,
                                    "held_neighbors": neighbors, "equal_sign_neighbors": same_sign}
        for name, org, seq in variants[1:]:
            stage = org + laws(seq)
            origin_pins = units if name.startswith("source") else ()
            restored = signed_models(stage, (29, 32), pins + origin_pins + ((33, t),))
            side = int(name[-1]) if name.startswith("source") else int(name[-1]) // 2
            expected = (str(1 - t) + str(t), str(t) + str(1 - t))[side]
            comparison = rec["individual_interventions"].setdefault(name, {})
            if set(restored) != {expected}:
                return dict(rec, passes=False, failure="crossed individual return", intervention=name, word=w, actual=restored)
            model = int(restored[expected], 16)
            if name.startswith("lower"):
                i = int(name[-1])
                feeder = (27, 28, 30, 31)
                if tuple((model >> x) & 1 for x in feeder) != tuple(t if k == i else 1 - t for k in range(4)):
                    return dict(rec, passes=False, failure="crossed feeder signs", intervention=name, word=w)
                assert len({(model >> x) & 1 for x in base[cuts[i]]}) == 1
            comparison[w] = {"outputs": restored, "at_intact_original": bool(origin_pins),
                              "own_reading_reimposed_return": bool(signed_models(stage, (), pins + ((33, t), ((29, 32)[side], t))))}
            assert not comparison[w]["own_reading_reimposed_return"]
    for name, org, seq in variants[1:]:
        try:
            rec["individual_interventions"][name]["paid_history"] = replay(org, seq)
        except (GateFailure, AssertionError) as err:
            return dict(rec, passes=False, failure="literal intervention prefix", intervention=name, detail=str(err))
    rec["source_alone"] = [replay(base, part.steps()) for part in (left, right)]
    rec["matched_top"] = matched_old(precut, steps[-1], excluded, axes=axes)
    if not rec["matched_top"]["paid"]:
        return dict(rec, passes=False, failure="matched final payment")
    rec["matched_earlier"] = []
    for i in (3, 7):
        prefix = base + laws(steps[:i])
        match = None
        for a in candidates_for_anchor((prefix,), excluded, None):
            match = paid_earlier(base, steps, i, excluded, a, axes)
            if match:
                break
        if not match:
            return dict(rec, passes=False, failure="matched source payment", source=i)
        rec["matched_earlier"].append(match)
    for c in cuts:
        match = matched_lower(base, c, steps, excluded, axes=axes)
        if not match["paid"]:
            return dict(rec, passes=False, failure="matched lower payment", cut=c)
        rec["matched_earlier"].append(match)
    return dict(rec, passes=True, validation="physical and signed, six earlier omissions, seven paid final controls and same-original survival")


def menu():
    for shared in (True, False):
        for swap in (False, True):
            left, right, first, original = frame(shared, swap)
            neighbors = sorted({x for r in laws(first[:4]) if 29 in r for x in r if x != 29}, key=lambda x: (x != 27, x))
            for neighbor in neighbors:
                yield shared, swap, neighbor


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    cases = list(menu())
    start = time.monotonic()
    results = []
    for case in cases[:1] if args.pilot else cases:
        result = test_source(*case, certification=not args.pilot)
        results.append(result)
        if result["passes"]:
            break
    output = {"pilot": args.pilot, "menu": cases, "opened": len(results), "cases": results, "seconds": time.monotonic() - start}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as outf:
        outf.write(gzip.compress(json.dumps(output, sort_keys=True).encode(), mtime=0))
    for row in results:
        print(row["private_shared"], row["source_order_reversed"], row["sponsor"], row["passes"], row.get("failure"))
    print(f"{output['seconds']:.3f} seconds for {len(results)} of {len(cases)} cases")


if __name__ == "__main__":
    main()


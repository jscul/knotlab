"""After-stop checks of the one selected birth, with original inputs fixed completely."""
import hashlib
import json
from collections import Counter
from itertools import product
from pathlib import Path

from pysat.solvers import Glucose4

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name


def clauses(stage):
    return [[sign * (v + 1) for v in knot] for knot in stage for sign in (1, -1)]


def assign(names, values):
    return [(v + 1) * (1 if bit else -1) for v, bit in zip(names, values, strict=True)]


def mixed(word, law):
    return len({(word >> v) & 1 for v in law}) == 2


def projected_inputs(stage, pins):
    """Enumerate original words and the attainable value of physical holder 28."""
    values = {}
    names = [*range(27), 28]
    with Glucose4(bootstrap_with=clauses(stage) + [[lit] for lit in pins]) as solver:
        while solver.solve():
            bits = {abs(lit) - 1: int(lit > 0) for lit in solver.get_model()}
            original = sum(bits[i] << i for i in range(27))
            values[original] = values.get(original, 0) | (1 << bits[28])
            solver.add_clause([-v for v in assign(names, [bits[i] for i in names])])
    return values


def full_inputs(before, after, pin_word, sign):
    pins = assign((3, 6, 22), pin_word)
    pre = projected_inputs(before, pins)
    post = projected_inputs(after, pins)
    assert post.keys() <= pre.keys() and all(mask & ~pre[x] == 0 for x, mask in post.items())
    lost = 1 - sign
    pre_has = {x for x, mask in pre.items() if (x >> 24) & 1 == sign and mask & (1 << lost)}
    assert all(not post.get(x, 0) & (1 << lost) for x in pre_has)
    survived = pre_has & post.keys()
    assert all(pre[x] == 3 and post[x] == 1 << sign for x in survived)
    flips = []
    for x in sorted(survived):
        for other in product((0, 1), repeat=3):
            state = x + sum(bit << i for i, bit in zip((27, 29, 30), other, strict=True))
            same_lost = state | (lost << 28)
            same_kept = state | (sign << 28)
            if all(mixed(same_lost, k) for k in before) and all(mixed(same_kept, k) for k in after):
                assert not mixed(same_lost, after[-1])
                flips.append((x, same_lost, same_kept))
                break
    table = Counter((pre[x], post.get(x, 0)) for x in pre)
    return {"pins": pin_word, "t": sign, "original_words_before": len(pre), "original_words_after": len(post),
            "pre_inputs_with_lost_reading": len(pre_has), "these_inputs_still_live_after": len(survived),
            "these_inputs_expire": len(pre_has - survived), "live_with_a_one_bit_flip_on_28_before": len(flips),
            "example_original_pre_lost_post_kept_hex": [hex(w) for w in flips[0]] if flips else None,
            "holder_masks_before_after_for_all_inputs": {f"{a}:{b}": count for (a, b), count in sorted(table.items())}}


def lower_deletions(stage, base):
    rows = []
    for index, law in enumerate(base):
        cut = stage[:index] + stage[index+1:]
        bins = []
        with Glucose4(bootstrap_with=clauses(cut)) as solver:
            for pins, t in [((0, 1, 0), 1), ((1, 0, 1), 0)]:
                fix = assign((3, 6, 22, 28, 24), (*pins, 1 - t, t))
                restored = solver.solve(assumptions=fix)
                pairs = [v for v in product((0, 1), repeat=2)
                         if solver.solve(assumptions=fix + assign((5, 24), v))]
                assert bool(pairs) == restored
                bins.append({"restored": restored, "all_pair_values": pairs})
        rows.append({"index": index, "knot": law, "bins": bins})
    return rows


def mechanism():
    rows = []
    for t in (1, 0):
        # Physical 30=t and pin 22=1-t. Quantify only 5 to find the (28,24) projection.
        forms = {}
        for use_23, use_24 in product((False, True), repeat=2):
            allowed = set()
            for five, holder, partner in product((0, 1), repeat=3):
                law23 = len({five, partner, t}) == 2
                law24 = len({five, 1-t, holder}) == 2
                if (not use_23 or law23) and (not use_24 or law24):
                    allowed.add(f"{holder}{partner}")
            forms[f"23={int(use_23)},24={int(use_24)}"] = sorted(allowed)
        rows.append({"t": t, "tables": forms})
    return rows


def main():
    result = json.loads((OUT / "result.json").read_bytes())
    assert result["winner"]["knot"] == [5, 22, 28] and result["counts"]["tested_funded_triples"] == 1206
    src = result["winner"]["raw"]
    data = (ROOT / src["file"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == src["sha256"]
    raw = json.loads(data)
    stage = raw["base"] + raw["births"]
    orig = [full_inputs(stage[:-1], stage, (0, 1, 0), 1),
            full_inputs(stage[:-1], stage, (1, 0, 1), 0)]
    for key in ('original_words_before', 'original_words_after', 'pre_inputs_with_lost_reading',
                'these_inputs_still_live_after', 'these_inputs_expire', 'live_with_a_one_bit_flip_on_28_before'):
        assert orig[0][key] == orig[1][key]
    simple = mechanism()
    for i in (0, 1):
        assert simple[i]['tables']['23=1,24=1'] == raw['after'][i]
        assert all(simple[i]['tables'][other] == raw['before'][i] for other in ('23=0,24=0','23=0,24=1','23=1,24=0'))
    panel = lower_deletions(stage, raw["base"])
    report = {"post_stop": True, "winning_actual_record": src, "full_original_inputs": orig,
              "lower_single_omissions": panel, "two_knot_explanation_given_30_and_22": simple}
    text = json.dumps(report, indent=2) + "\n"
    out = OUT / "explanation.json"
    if out.exists():
        assert out.read_text() == text
    else:
        out.write_text(text)
    print(json.dumps({"full_original_inputs": orig, "lower_omissions_restoring": [r["index"] for r in panel if any(b["restored"] for b in r["bins"])]}))

if __name__ == "__main__":
    main()

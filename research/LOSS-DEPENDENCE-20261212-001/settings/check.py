"""Check the matched change on joint states, including settings outside the reused six."""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / "UNTOUCHED-GROUPS-20261212-001/tensor_replay/check.py"
spec = spec_from_file_location("counts_on_one_four_birth_block", path)
old = module_from_spec(spec)
spec.loader.exec_module(old)
rules = old.archive

Q = tuple(range(39, 45))
B, C, D = (tuple(range(i, i+6)) for i in (51, 57, 63))
PREFIX = ((39, 40), (41, 42), (45, 46), (43, 47))
SWAP = ((39, 40), (41, 47), (45, 46), (42, 43))
TAIL = ((51, 52), (53, 54), (69, 70), (55, 71))
J = (75, 81)


def advance(tape, calls):
    result = tape.copy()
    for i, pair in enumerate(calls):
        assert set(pair) <= result.live
        start = result.last + 1
        assert old.literal.advance(result, pair, str(i)) == tuple(range(start, start+6))
    return result


def count_settings(d, missing, live):
    # For each assignment on B compare the ENTIRE remaining truth table.
    outside = live - set(B)
    by_parity = [set(), set()]
    for word in product((0,1), repeat=6):
        f = rules.fixed(d, missing, dict(zip(B, word, strict=True)))
        if 0 < sum(word) < 6:
            by_parity[sum(word)%2].add(f)
        else:
            assert f == 0
    assert all(len(z) == 1 for z in by_parity)
    co = [next(iter(z)) for z in by_parity]
    assert d.both(*co) == 0
    return co, [d.count(f, outside) for f in co]


def compare_at_four(first, other, fixed):
    """Count common, lost and new settings by membership and parity."""
    d = rules.Diagram()
    tables = [rules.fixed(d, d.negate(t.dd.copy_to(t.allowed, d)), fixed)
              for t in (first, other)]
    assert first.live == other.live
    live = first.live - fixed.keys()
    co, n = count_settings(d, tables[0], live)
    alt, n2 = count_settings(d, tables[1], live)
    common = [[d.count(d.both(a,b), live-set(B)) for b in alt] for a in co]
    assert common[0][1] == common[1][0] == 0
    identity = dict(zip(live, live))
    rename = {**identity, **dict(zip(B,D)), **dict(zip(D,B))}
    mapped = old.literal.translated(d, tables[0], rename, d)
    assert mapped == tables[1]
    return dict(original=n, changed=n2, same_exterior=common,
                same_table=tables[0] == tables[1], same_after_exchanging_B_D=True)


def expected_entrance(s):
    # For fixed B parity the last loose original bit is determined. Sum only
    # over actual mixed C,D words and all three unused A letters. C must be
    # even if the three are constant.
    mixed = Counter(sum(w)%2 for w in product((0,1), repeat=6) if 0<sum(w)<6)
    total = even_d = 0
    for r in product((0,1), repeat=3):
        ways_c = sum(mixed.values()) if min(r) != max(r) else mixed[0]
        total += ways_c * sum(mixed.values())
        even_d += ways_c * mixed[0]
    return ([total, total], [total, total]) if s else ([total,0],[even_d,even_d])


def check_tail(tape, cases):
    before = advance(tape, TAIL[:3])
    after = advance(before, TAIL[3:])
    values = []
    # One J represents all 36 by permutations of each intact output.
    for pin, settings in cases:
        pred = old.mix_exteriors(list(zip(settings, LOCAL, strict=True)))
        obs = old.literal_counts(old.projected(before, pin), TAIL[-1], J)
        assert pred == obs
        actual = old.literal_successor(old.projected(after, pin), J)
        assert pred.successor() == actual
        assert bool(actual["watched_two_completion_fibres"]) == bool(settings[1])
        values.append(pred.summary())
    return values


# Independent re-use of the four-letter count formula at EVEN and ODD
# settings of the second source. The supplier order within it has not changed.
LOCAL = [old.compressed(p, (0,1,2,3)) for p in (0,1)]


def run(pilot):
    arms = rules.initial()
    _, q, _ = rules.first_round(arms)
    assert q == Q
    result = {}
    for arm, start in zip(rules.ARM_NAMES, arms, strict=True):
        first, other = (advance(start, prefix) for prefix in (PREFIX,SWAP))
        weights = old.parity_contexts(start,Q)
        outside = start.live - set(Q)
        rows = {}
        cases = []
        for s,w in enumerate(weights):
            if not w:
                continue
            pin = {x: int(x in old.EXTERIOR_ONES[s]) for x in outside}
            measured = compare_at_four(first,other,pin)
            assert (measured["original"], measured["changed"]) == expected_entrance(s)
            rows[f"fixed_{s}"] = measured
            cases.append((pin, measured))
        whole = compare_at_four(first,other,{})
        for k in ("original","changed"):
            assert whole[k] == [sum(w*expected_entrance(s)[k=="changed"][t]
                                    for s,w in enumerate(weights)) for t in (0,1)]
        rows["full"] = whole
        cases.append(({},whole))
        if not pilot:
            for tape,label in zip((first, other),("original","changed")):
                out = check_tail(tape, [(p,r[label]) for p,r in cases])
                for (_,r),v in zip(cases,out,strict=True):
                    r[label+"_tail"] = v
        result[arm] = rows
    return result


if __name__ == "__main__":
    opts = argparse.ArgumentParser()
    opts.add_argument("--pilot", action="store_true")
    print(json.dumps(run(opts.parse_args().pilot), indent=2, sort_keys=True))

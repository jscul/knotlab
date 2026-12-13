"""Compare full named relations and single physical omissions in the sixteen-row choice."""

import argparse
import importlib.util
from itertools import combinations, product
from pathlib import Path

from knotlab.knots import check_knot
from knotlab.relations import Relation


SOURCE = Path(__file__).resolve().parents[2] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("physical_present", SOURCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def plan(bits, even_restart=False):
    rows, losses, cuts = [], {}, set()

    def emit(pair):
        birth = R.step(f"slot {len(rows) + 1}", pair, 9 + 6*len(rows))
        rows.append(birth)
        return birth.output

    def high(source):
        b = emit(source[:2])
        d = emit(source[2:4])
        c = emit(source[4:])
        i = emit(b[:2])
        s = emit(b[2:4])
        t = emit(i[:2])
        w = emit((b[4], i[2]))
        j = emit((t[0], w[0]))
        emit((s[0], i[3]))
        return c, d, s, t, w, (i[4], j[0])

    q = emit((1, 2))
    spare = (3, 4, 5, 6, 7, 8)
    if even_restart:
        for pair in ((3, 9), (4, 10), (5, 11), (6, 12)):
            emit(pair)
        even = emit((7, 8))
        q = emit(even[:2])
        spare = even[2:]
    reserve, active, *_ = high(q)
    for bit in bits:
        leaf, active, s, t, w, watch = high(active)
        losses[len(rows)] = watch
        single, double = (t, s) if bit else (s, t)
        emit((single[1], w[1]))
        v = emit(double[1:3])
        emit((single[2], w[2]))
        first = emit(v[:2])
        second = emit(v[2:4])
        emit((first[0], second[0]))
        emit((v[4], first[1]))
        cuts.add(len(rows))
    receipt = emit((reserve[0], spare[0]))
    return rows, losses, cuts, (leaf[0], active[0]), receipt


def meets(state, pair):
    child, _ = R.attempt(state, R.step("watched pair", pair, 1001))
    return child is not None


def seed_check():
    state = R.POLICY.seed()
    names = tuple(sorted(state.live))
    words = set()
    for word in product((False, True), repeat=8):
        allowed = sum(word) in (0, 8) or sum(word) % 2 == 1
        assert allowed == bool(state.dd.evaluate(state.allowed, dict(zip(names, word))))
        if allowed:
            words.add(word)
    relation = Relation(tuple(map(str, names)), frozenset(words))
    assert check_knot(relation, relation.variables[:-1], relation.variables[-1]).is_knot


def common_positive(state, f, watch, restored, shared):
    d, prior = shared
    full = d.negate(state.dd.copy_to(state.allowed, d))
    root = 1
    for p, q in product((0, 1), repeat=2):
        term = full
        for name, bit in zip((*f, *watch), (p, 1-p, q, 1-q)):
            term = d.fix(term, name, bit)
        root = d.both(root, term)
    # The restored high inputs may be fitted separately in each omission.
    # Every common name keeps one setting across ALL four orientations.
    for name in restored:
        root = d.hide(root, name)
    shared[1] = d.both(prior, root)
    assert shared[1]


def run(spec, omitted, expected, baseline, shared):
    rows, losses, cuts, final_watch, receipt = spec
    state = R.POLICY.seed()
    for slot, row in enumerate(rows, 1):
        watched = losses.get(slot, final_watch if slot == len(rows) else None)
        if watched:
            assert meets(state, watched), (slot, "precondition", omitted)
        if slot == len(rows) and expected:
            restored_names = tuple(n for mark in omitted for n in rows[mark - 1].pair)
            common_positive(state, row.pair, final_watch, restored_names, shared)
        if slot not in omitted:
            state, _ = R.write(state, row)
        if watched:
            restored = expected if slot == len(rows) else slot in omitted
            assert meets(state, watched) == restored, (slot, "postcondition", omitted)
        if not omitted and (slot in cuts or slot == len(rows)):
            if slot in baseline:
                assert R.exact_equality(state, baseline[slot]), slot
            else:
                baseline[slot] = state
    assert meets(state, receipt[:2])
    assert not meets(state, (receipt[0], final_watch[0]))


def check(length, even_restart):
    baseline = {}
    shared = [R.FIRST.DIAGRAM(), 1]
    for bits in product((0, 1), repeat=length):
        spec = plan(bits, even_restart)
        marks = tuple(spec[1])
        for size in range(length + 1):
            for subset in combinations(range(length), size):
                omitted = tuple(marks[i] for i in subset)
                run(spec, omitted, any(bits[i] for i in subset), baseline, shared)
        print(f"word {bits}, all omission subsets of {marks} verified, final row {len(spec[0])}", flush=True)
    print("all positive comparisons share one setting for all four final orientations")


def menu_check():
    signatures = []
    stages = []
    for bit in (0, 1):
        rows, losses, *_ = plan((bit,))
        e, = losses
        state = R.POLICY.seed()
        signature = []
        before_and_after = []
        for slot, row in enumerate(rows, 1):
            if e < slot <= e + 7:
                d, missing = R.missing_diagram(state)
                pairs = R.FIRST.READER.meeting_pairs(d, missing, state.live)
                parts = R.FIRST.READER.components(state.live, pairs)
                part, = (p for p in parts if row.pair[0] in p)
                c = 28 + 4*(slot - e - 1)
                assert len(part) == c and row.pair[1] in part
                assert len(pairs) == 656 + c*(c-1)//2
                signature.append((len(state.live), c, len(pairs)))
            state, _ = R.write(state, row)
            if slot in (e + 3, e + 7):
                before_and_after.append(state)
        signatures.append(signature)
        stages.append(before_and_after)
    assert signatures[0] == signatures[1]
    assert stages[0][0].live == stages[1][0].live
    assert not R.exact_equality(stages[0][0], stages[1][0])
    assert R.exact_equality(stages[0][1], stages[1][1])
    print("roster, acting menu, whole unordered menu:", signatures[0])
    print("same physical roster at both cuts; named relations differ before the four-row selector and agree after it")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--even-restart", action="store_true")
    parser.add_argument("--menus", action="store_true", help="check the matched menu sizes in both one-bit histories")
    args = parser.parse_args()
    seed_check()
    if args.menus:
        menu_check()
    else:
        check(1 if args.pilot else 2, args.even_restart)

"""Recover legal and preferred pairs from *only* the current Boolean function."""
from argparse import ArgumentParser
from itertools import combinations, product
import importlib.util
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "CHOICE-FROM-CHOICE-20261212-001"
spec = importlib.util.spec_from_file_location("physical", PRIOR / "replay" / "check.py")
physical = importlib.util.module_from_spec(spec)
spec.loader.exec_module(physical)

SEEDS = [9001, 9043, 9119, 9199]


def pair(i, j):
    return (i, j) if i < j else (j, i)


def flip(d, f, two):
    g = {0: 0, 1: 1}
    for node in d.reachable(f):
        var, low, high = d.nodes[node]
        if var in two:
            low, high = high, low
        g[node] = d.node(var, g[low], g[high])
    return g[f]


def joint(d, missing, pairs):
    # Each pass doubles the combinations tested, at a common but unpinned setting.
    used = set()
    for ij in pairs:
        assert len(set(ij)) == 2 and not used.intersection(ij)
        used.update(ij)
        missing = d.both(missing, flip(d, missing, ij))
        if not missing:
            return False
    return True


def components(names, offers):
    blocks = {v: {v} for v in names}
    for a, b in offers:
        if blocks[a] is not blocks[b]:
            merged = blocks[a] | blocks[b]
            for v in merged:
                blocks[v] = merged
    return set(map(frozenset, blocks.values()))


def read(diagram, allowed, columns):
    """columns maps arbitrary public names to the input positions of the diagram."""
    d = physical.PHYSICAL.Diagram()
    h = d.negate(diagram.copy_to(allowed, d))
    # Partition by transpositions. Use one representative per class for offers.
    classes = []
    for v in sorted(columns):
        i = columns[v]
        for group in classes:
            j = columns[group[0]]
            a, b = pair(i, j)
            if d.fix(d.fix(h, b, 1), a, 0) == d.fix(d.fix(h, b, 0), a, 1):
                group.append(v)
                break
        else:
            classes.append([v])
    offers = set()
    for k, first in enumerate(classes):
        for second in classes[k:]:
            choices = (combinations(first, 2) if first is second else product(first, second))
            choices = [pair(i, j) for i, j in choices]
            if not choices:
                continue
            a, b = choices[0]
            i, j = pair(columns[a], columns[b])
            # Fix one trial input both ways and require opposite changes of the other.
            def at(x, y):
                return d.fix(d.fix(h, j, y), i, x)
            if any(d.both(at(0, y), at(1, 1-y)) for y in (0, 1)):
                offers.update(choices)
    blocks = components(columns, offers)
    candidates = [g for g in blocks if len(g) >= 2]
    assert candidates
    def score(g):
        return (len(g) % 4 != 0, len(g))
    best = max(map(score, candidates))
    chosen = [g for g in candidates if score(g) == best]
    preferred = set()
    diagnostics = []
    for block in chosen:
        groups = [set(g) & block for g in classes if block.intersection(g)]
        size = {i: len(g) for g in groups for i in g}
        sizes = sorted(map(len, groups))
        diagnostics.append(sizes)
        inside = len(groups) == 1 or (sizes[0] > 2 and sizes[0] < sizes[1])
        for a, b in offers:
            if a not in block:
                continue
            same = any(a in g and b in g for g in groups)
            if inside and same and size[a] == sizes[0]:
                preferred.add((a, b))
            if not inside and not same and sorted((size[a], size[b])) == sizes[:2]:
                preferred.add((a, b))
    return offers, preferred or offers, blocks, sorted(diagnostics), not preferred


def seed():
    d = physical.PHYSICAL.Diagram()
    names = tuple(range(1, 9))
    allowed = d.weight(names, physical.WRITER.PHYSICAL)
    assert sum(d.evaluate(allowed, dict(zip(names, x))) for x in product((0, 1), repeat=8)) == 130
    return physical.State((names,), frozenset(names), d, allowed)


def rename_test(s, rand):
    names = sorted(s.live)
    views = read(s.dd, s.allowed, dict(zip(names, names)))
    hidden = rand.sample(range(1000, 1000000), len(names))
    rename = dict(zip(names, hidden))
    other = read(s.dd, s.allowed, dict(zip(hidden, names)))
    for j in (0, 1):
        assert {pair(rename[a], rename[b]) for a, b in views[j]} == other[j]
    assert {frozenset(map(rename.get, g)) for g in views[2]} == other[2]
    assert views[3:] == other[3:]
    return views


def test_prediction(s, sequence, expected=None):
    d = physical.PHYSICAL.Diagram()
    h = d.negate(s.dd.copy_to(s.allowed, d))
    pred = joint(d, h, [b.pair for b in sequence])
    if expected is not None:
        assert pred == expected, (sequence, pred)
    for order in (sequence, sequence[::-1]):
        current = s
        for item in order:
            current, receipt = current.attempt(item)
            if current is None:
                assert receipt["status"] == "refused"
                break
        assert pred == (current is not None), (order, pred)
    return pred


def trial(ab, n):
    return physical.Birth(str(n), ab, tuple(range(9+6*n, 15+6*n)))


def general_probes(s, offers, n, rand):
    # Independently choose one-, two- and three-proposal probes by disjoint inputs.
    pairs = sorted(offers)
    rand.shuffle(pairs)
    matching = []
    for ab in pairs:
        if not any(set(t.pair).intersection(ab) for t in matching):
            matching.append(trial(ab, n + len(matching)))
        if len(matching) == 3:
            break
    assert len(matching) == 3
    return [{"pairs": [x.pair for x in matching[:j]],
             "joint": test_prediction(s, matching[:j])} for j in range(1, 4)]


def joint_control(before, block, cross, Y, Z):
    # Verify next proposals after the two later preparations have identical inputs.
    X, prep1, prep2 = block
    postponed = physical.write_all(before, [prep1, prep2])[0]
    assert test_prediction(postponed, [Y, Z], True)
    assert not test_prediction(postponed, [X, Y, Z], False)
    after = physical.write_all(postponed, [Y, Z])[0]
    assert set(X.pair) <= after.live
    assert after.attempt(X)[1]["status"] == "refused"
    assert not test_prediction(cross, [Y, Z], False)
    return {"postponed": X.pair, "later": [Y.pair, Z.pair], "third": "refused"}


def run(mode, free=False, limit=None):
    rng = Random(mode)
    permutations = Random(7361)
    probes = Random(95341)
    s = seed()
    trace, tests, controls = [], [], []
    steps = limit or (8 if free else 18)
    previous, births = None, []
    for n in range(steps):
        all_pairs, preferred, blocks, class_sizes, fallback = rename_test(s, permutations)
        choices = sorted(all_pairs if free else preferred)
        i = 0 if mode == 'least' else -1 if mode == 'greatest' else rng.randrange(len(choices))
        x = trial(choices[i], n)
        if free:
            tests.extend(general_probes(s, all_pairs, n, probes))
        else:
            assert not fallback
            expected = [28, 36, 25, 16, 9, 2][n] if n < 6 else (15, 6, 24)[n % 3]
            assert expected == len(preferred), (n, class_sizes, len(preferred), expected)
            if n >= 6 and n % 3 == 2:
                # No role information. Search *all* eligible disjoint rivals by their joint test.
                d = physical.PHYSICAL.Diagram()
                h = d.negate(s.dd.copy_to(s.allowed, d))
                rivals = [p for p in sorted(preferred) if set(x.pair).isdisjoint(p)
                          and not joint(d, h, (x.pair, p))]
                assert len(rivals) == 6
                y = trial(rivals[0], n + 10)
                assert not test_prediction(s, [x, y], False)
                assert test_prediction(s, [x], True) and test_prediction(s, [y], True)
                if previous is not None:
                    prev_state, prev_trial = previous
                    controls.append(joint_control(prev_state, [prev_trial, *births[-2:]], s, x, y))
                previous = s, x
        births.append(x)
        trace.append({"live": len(s.live), "components": sorted(map(len, blocks)),
                      "classes_in_preferred_components": class_sizes, "all": len(all_pairs),
                      "preferred": len(preferred), "pair": x.pair})
        s, result = s.attempt(x)
        assert s is not None, result
    if not free and steps == 18:
        _, preferred, blocks, sizes, fallback = rename_test(s, permutations)
        assert not fallback and len(preferred) == 15 and sizes == [[6]]
    return {"tie_rule_or_seed": mode, "trace": trace, "probes": tests, "postponements": controls}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    if args.pilot:
        print(json.dumps(run('least', limit=9), indent=2))
    else:
        print(json.dumps({"preference": [run(k) for k in ['least', 'greatest', *SEEDS]],
                          "uniform_legal_pairs": [run(k, True) for k in SEEDS]}, indent=2))

"""Independent physical replay for named recovery and a deep-part switch."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
from math import isclose, prod, sqrt
from pathlib import Path
from random import Random
from subprocess import run
import sys
from time import monotonic

from physical import PhysicalCounter, TRIPLES, combine, full_part, raw_count, roster_for, visible_groups, word_pins
from recover import decode, expanded_tree, pair, pairings, raw_matrix, signature, verify_formula

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001/replay"))
from diagram import Diagram


Z = (1 + sqrt(65)) / 8
K = 1 / Z
EPSILON = 1 / (4 * Z)


def check_prefixes(roster):
    counts = Counter()
    for end, row in enumerate(roster, 1):
        seen = tuple(n for n in row if counts[n])
        if end > 1:
            assert len(seen) == 2 and all(counts[n] == 1 for n in seen)
            assert sum(set(seen) <= set(old) for old in roster[:end - 1]) == 1
        counts.update(row)
        assert len(set(row)) == 6 and max(counts.values()) == (1 if end == 1 else 2)
        groups = [g for g in visible_groups(roster[:end]) if g]
        pins = {n: int(k < len(g) // 2 + (i == 0)) for i, g in enumerate(groups) for k, n in enumerate(g)}
        physical = PhysicalCounter(roster[:end])
        assert physical.count(pins) == 0
        assert physical.count(dict.fromkeys(pins, 0)) > 0
        # K2 also has a structural certificate: root at the erased visible name.
        # Each nonroot copy fills one hidden letter towards its parent to make odd weight;
        # the root uses the erased name for the same repair.
        assert all(len(physical.tree[i]) * 2 + len(g) == 6 for i, g in enumerate(physical.groups))
    return len(roster)


def emd(vector):
    a, p, q, b = vector
    return a + b, p + q, a - b  # Twice the three messages in the proof.


def normalized(vector):
    e, m, d = emd(vector)
    q = e + K * m
    assert q > 0
    return q / 2, (e - Z * m) / q, d / q, e / q, m / q


def same(x, y):
    assert isclose(x, y, rel_tol=3e-12, abs_tol=3e-12), (x, y)


@lru_cache(maxsize=None)
def checked_combine(left, right):
    actual = combine(left, right)
    e1, m1, d1 = emd(left)
    e2, m2, d2 = emd(right)
    e, m, d = emd(actual)
    assert actual[1] == actual[2]
    assert 2 * e == e1 * e2 + 4 * (e1 * m2 + m1 * e2) + d1 * d2
    assert 2 * m == 4 * (e1 * e2 + m1 * m2)
    assert 2 * d == e1 * d2 + d1 * e2
    q, t, d, _, _ = normalized(actual)
    q1, t1, s1, a1, _ = normalized(left)
    q2, t2, s2, a2, _ = normalized(right)
    norm = 1 + EPSILON * s1 * s2
    same(q, 4 * Z * q1 * q2 * norm)
    same(t, (-(K / Z) * t1 * t2 + EPSILON * s1 * s2) / norm)
    same(d, EPSILON * (a1 * s2 + a2 * s1) / norm)
    return actual


@lru_cache(maxsize=None)
def messages(part):
    if part is None:
        return {tuple(int(i == j) for j in range(4)): (1, (i,)) for i in range(4)}
    combined = Counter()
    example = {}
    for (x, (nx, wx)), (y, (ny, wy)) in product(messages(part[0]).items(), messages(part[1]).items()):
        out = checked_combine(x, y)
        combined[out] += nx * ny
        example.setdefault(out, wx + wy)
    return {key: (value, example[key]) for key, value in combined.items()}


def moments(table):
    values = [(n, normalized(f)) for f, (n, _) in table.items()]
    weight = sum(n * q for n, (q, *_rest) in values)
    return {"message_types": len(table), "max_abs_d": max(abs(d) for _, (_, _, d, _, _) in values),
            "mean_d_squared": sum(n * q * d * d for n, (q, _, d, _, _) in values) / weight,
            "mean_t_squared": sum(n * q * t * t for n, (q, t, _, _, _) in values) / weight}


def formal_cancellation():
    # A term label is the chosen letter a, b or d in each of four factors.
    e = {"aa": 1, "ab": 4, "ba": 4, "dd": 1}
    m = {"aa": 4, "bb": 4}
    j = {"ad": 1, "da": 1}

    def as_poly(order):
        out = Counter()
        for local in (e, m, j):
            for x, y in product(local, repeat=2):
                choices = dict(zip(order, x + y))
                term = "".join(choices[i] for i in range(4))
                out[term] += local[x] * local[y]
        return out

    a, b = as_poly(range(4)), as_poly((0, 2, 1, 3))
    for word in map("".join, product("ab", repeat=4)):
        assert a[word] == b[word] == (17, 4, 16, 0, 16)[word.count("b")]
    changed = [word for word in a.keys() | b.keys() if a[word] != b[word]]
    assert all(t.count("d") >= 2 for t in changed)
    return {"no_d_coefficients_by_number_of_b": [17, 4, 16, 0, 16],
            "number_of_different_monomials": len(changed)}


def basic_messages():
    symmetric = [(e, m, m, e) for e, m in product(range(3), repeat=2)]
    for a, b, c in product(symmetric, repeat=3):
        assert combine(combine(a, b), c) == combine(a, combine(b, c))
    signs = (1, 0, 0, -1)
    for side in symmetric:
        observed = tuple(sum(signs[q] * side[r] for q, r in hits) for hits in TRIPLES)
        assert observed == tuple(s * side[0] for s in signs)
    return {"symmetric_associativity_trials": len(symmetric) ** 3, "transmission_trials": len(symmetric)}


def count_two(a, b):
    # Combine at each middle knot, then sum over the *same* middle pair.
    return a[0] * b[0] + 2 * a[1] * b[1] + a[3] * b[3]


def whole_switch(parts, unordered_word_check=False):
    histories = [roster_for(parts, switch) for switch in (False, True)]
    nodes = [PhysicalCounter(rows) for rows, _ in histories]
    assert histories[0][1] == histories[1][1]
    tables = [messages(p) for p in parts]
    group_by_message = [tuple(table) for table in tables]
    large = prod(len(table) for table in tables) > 50000
    total_a = total_b = abs_sum = only_a = only_b = both_zero = 0
    squared_root = 0.
    counts = Counter()
    differing = None
    ab, ac, bd, cd = [{(x, y): checked_combine(x, y) for x, y in product(group_by_message[i], group_by_message[j])}
                      for i, j in ((0, 1), (0, 2), (1, 3), (2, 3))]
    for a, b, c, d in product(*group_by_message):
        both_a = count_two(ab[a, b], cd[c, d])
        both_b = count_two(ac[a, c], bd[b, d])
        multiplicity = tables[0][a][0] * tables[1][b][0] * tables[2][c][0] * tables[3][d][0]
        total_a += multiplicity * both_a
        total_b += multiplicity * both_b
        if not large:
            counts[both_a, both_b] += multiplicity
        if both_a != both_b:
            differing = differing or ((a, b, c, d), (both_a, both_b))
            abs_sum += multiplicity * abs(both_a - both_b)
            only_a += multiplicity * (both_b == 0)
            only_b += multiplicity * (both_a == 0)
            squared_root += multiplicity * (both_a - both_b) ** 2 / (sqrt(both_a) + sqrt(both_b)) ** 2
        both_zero += multiplicity * (both_a == both_b == 0)
    assert total_a == total_b == nodes[0].count() == nodes[1].count() and differing

    representative, values = differing
    visible_pins = {}
    for i, pairs in enumerate(histories[0][1]):
        visible_pins.update(word_pins(pairs, tables[i][representative[i]][1]))
    assert tuple(n.count(visible_pins) for n in nodes) == values
    qs, _, ds, aa, bb = zip(*(normalized(m) for m in representative))

    def normalized_center(i, j, k, l):
        ab, cd = [(aa[x] * aa[y] + 4 * (aa[x] * bb[y] + bb[x] * aa[y]) + ds[x] * ds[y],
                   4 * (aa[x] * aa[y] + bb[x] * bb[y]), aa[x] * ds[y] + aa[y] * ds[x])
                  for x, y in ((i, j), (k, l))]
        return 2 * prod(qs) * sum(x * y for x, y in zip(ab, cd))

    same(normalized_center(0, 1, 2, 3), values[0])
    same(normalized_center(0, 2, 1, 3), values[1])
    if unordered_word_check:
        assert tuple(raw_count(tuple(reversed(rows)), visible_pins) for rows, _ in histories) == values
    words = prod(sum(mult for mult, _ in table.values()) for table in tables)
    assert words == 1 << len(nodes[0].visible)
    out = {"physical_knots": len(histories[0][0]), "visible_letters": len(nodes[0].visible),
           "completely_hidden_knots": sum(not g for g in nodes[0].groups),
           "legal_prefixes_per_history": [check_prefixes(rows) for rows, _ in histories],
           "part_moments": [moments(table) for table in tables], "complete_assignments_per_history": total_a,
           "full_visible_alphabet_size": words,
           "pairs_of_counts_on_words": [[*k, v] for k, v in sorted(counts.items())],
           "visible_words_allowed_in_just_one_history": [only_a, only_b], "missing_in_both": both_zero,
           "total_variation_exact": str(Fraction(abs_sum, 2 * total_a)),
           "squared_Hellinger_approximation": squared_root / (2 * total_a),
           "example_named_pins": visible_pins, "completion_counts_for_example": values}
    return out, nodes


def named_recovery(physical, seed):
    matrix = raw_matrix(physical)
    verify_formula(physical, matrix)
    verify_formula(physical, matrix, reverse=True)
    original = {g for g in physical.groups if g}
    origin, _ = expanded_tree(physical, pairings(physical.groups))
    groups, guessed, merges, hidden = decode(matrix, physical.visible)
    assert set(groups) == original and guessed == signature(origin)
    random = Random(seed)
    names = sorted({n for knot in physical.roster for n in knot})
    translation = dict(zip(names, random.sample(range(100, 22001), len(names))))
    changed = [tuple(translation[n] for n in row) for row in physical.roster]
    random.shuffle(changed)
    shuffled = PhysicalCounter(changed)
    permuted = {pair(translation[a], translation[b]): value for (a, b), value in matrix.items()}
    probes = random.sample(list(permuted), min(16, len(permuted)))
    for a, b in probes:
        assert Fraction(4 * shuffled.count({a: 0, b: 0}) - shuffled.count(), shuffled.count()) == permuted[a, b]
    g2, guessed2, _, hidden2 = decode(permuted, shuffled.visible)
    source2, _ = expanded_tree(shuffled, pairings(shuffled.groups))
    assert set(g2) == {g for g in shuffled.groups if g} and guessed2 == signature(source2)
    assert hidden == hidden2 == sum(not g for g in physical.groups)
    return {"pair_correlations_checked": len(matrix), "visible_holder_groups": groups, "incidence": guessed,
            "completely_hidden_knots_recovered": hidden, "merged_part_sizes": merges,
            "renamed_groups": g2, "renamed_incidence": guessed2, "physical_renaming": translation,
            "recomputed_renamed_correlations": len(probes)}


def birth(dag, relation, shown, selected, new):
    a, b = selected
    result = dag.both(relation, dag.physical_knot((a, b, *new)))
    return dag.hide(dag.hide(result, a), b), shown - {a, b} | set(new)


def projected(dag, roster):
    shown = set(roster[0])
    relation = dag.physical_knot(roster[0])
    for k in roster[1:]:
        relation, shown = birth(dag, relation, shown, k[:2], k[2:])
        assert relation not in (0, 1) and all(dag.hide(relation, n) == 1 for n in shown)
    return relation, shown


def menu(dag, relation, shown):
    missing = dag.negate(relation)
    out = set()
    for a, b in combinations(sorted(shown), 2):
        corners = [dag.fix(dag.fix(missing, a, x), b, y) for x, y in product((0, 1), repeat=2)]
        if dag.both(corners[0], corners[3]) or dag.both(corners[1], corners[2]):
            out.add((a, b))
    return out


def menu_controls(nodes):
    dag = Diagram()
    first, shown = projected(dag, nodes[0].roster)
    second, other = projected(dag, nodes[1].roster)
    assert shown == other and first == second
    assert menu(dag, first, shown) == set(combinations(sorted(shown), 2))
    groups = [g for g in nodes[0].groups if g]
    origin = {n: i for i, g in enumerate(groups) for n in g}
    x, y = groups[0][0], groups[1][0]
    within_test = (x, groups[0][1])
    transpose = {x: y, y: x}
    altered = [tuple(transpose.get(n, n) for n in k) for k in nodes[0].roster]
    third, names3 = projected(dag, altered)
    assert names3 == shown and third != first
    assert menu(dag, third, shown) == menu(dag, first, shown)
    arm = None
    for _ in range(4):
        arm = (None, arm)
    chain, _ = roster_for((None, arm, None, None))
    chain_visible = set(n for g in visible_groups(chain) for n in g)
    chain_hidden = {n for knot in chain for n in knot} - chain_visible
    mapping = dict(zip(sorted(chain_visible), sorted(shown)))
    mapping.update(zip(sorted(chain_hidden), range(max(shown) + 1, max(shown) + 1 + len(chain_hidden))))
    changed_chain = [tuple(mapping[n] for n in k) for k in chain]
    path_read, path_names = projected(dag, changed_chain)
    assert path_names == shown and path_read != first and all(visible_groups(changed_chain))
    assert menu(dag, path_read, path_names) == menu(dag, first, shown)
    fresh = tuple(range(max(max(k) for k in altered) + 1, max(max(k) for k in altered) + 5))
    after1, now = birth(dag, first, shown, within_test, fresh)
    after2, _ = birth(dag, second, shown, within_test, fresh)
    after3, _ = birth(dag, third, shown, within_test, fresh)
    sizes = [len(menu(dag, root, now)) for root in (after1, after2, after3)]
    assert after1 == after2 and after1 != after3 and sizes[0] == sizes[1] > sizes[2]
    continuation = pair(groups[0][2], groups[1][1])
    assert continuation in menu(dag, after1, now)
    fresh2 = tuple(range(max(fresh) + 1, max(fresh) + 5))
    final1, names4 = birth(dag, after1, now, continuation, fresh2)
    final2, _ = birth(dag, after2, now, continuation, fresh2)
    assert final1 == final2

    missing = dag.negate(first)
    n_missing = dag.count(missing, shown)
    for a, b in combinations(sorted(shown), 2):
        both0 = dag.count(dag.fix(dag.fix(missing, a, 0), b, 0), shown - {a, b})
        sign = Fraction(4 * both0 - n_missing, n_missing)
        assert sign == (Fraction(-1, 4) if origin[a] == origin[b] else 0)
    return {"same_switch_support": True, "different_partition_same_initial_menu": True,
            "same_initial_menu_with_no_hidden_knots_in_equal_size_chain": check_prefixes(changed_chain),
            "initial_offers_each": len(menu(dag, first, shown)), "missing_word_count": n_missing,
            "named_first_use": within_test, "next_offer_counts": sizes,
            "named_second_use": continuation, "two_step_switch_menu": len(menu(dag, final1, names4))}


def canonical_small(nodes):
    physical = nodes[0]
    labels = [f"v{n}" for n in physical.visible]
    all_words = set(product((0, 1), repeat=len(labels)))
    missing = set()
    for word in all_words:
        pins = dict(zip(physical.visible, word))
        count = raw_count(physical.roster, pins)
        assert count == physical.count(pins)
        if not count:
            missing.add(word)
    cnf = "; ".join(" ".join(("~" if b else "") + label for b, label in zip(w, labels)) for w in sorted(missing))
    cmd = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf, "--loops", *labels[:-1],
           "--contact", labels[-1], "--json"]
    out = json.loads(run(cmd, text=True, capture_output=True, check=True).stdout)
    assert set(out["allowed"]) == {"".join(map(str, w)) for w in all_words - missing}
    assert all(out[k] for k in ("binding", "loss_on_erasure", "coexistence"))
    return {"complete_physical_projected_relation_agrees": True, "K1_K2_K3": [True, True, True]}


def check(pilot):
    start = monotonic()
    base, base_physical = whole_switch((None,) * 4, unordered_word_check=True)
    assert base["pairs_of_counts_on_words"] == [[0, 0, 80], [0, 1, 16], [1, 0, 16], [1, 1, 16], [2, 2, 126], [3, 3, 2]]
    result = {"bare_pairs_switch": base, "canonical_bare_switch": canonical_small(base_physical),
              "formal_cancellation": formal_cancellation(), "linear_messages": basic_messages()}
    one, nodes = whole_switch((full_part(1),) * 4, unordered_word_check=True)
    assert one["visible_words_allowed_in_just_one_history"] == [0, 0] and one["completely_hidden_knots"] == 2
    result["four_single_knot_parts"] = one
    result["named_recovery_small"] = [named_recovery(n, 418) for n in nodes]
    assert result["named_recovery_small"][0]["incidence"] != result["named_recovery_small"][1]["incidence"]
    result["menus_and_support"] = menu_controls(nodes)
    if not pilot:
        padded = tuple(full_part(2, marks) for marks in ((0,), (1, 3), (), (3,)))
        pad, pads = whole_switch(padded)
        assert pad["visible_words_allowed_in_just_one_history"] == [0, 0]
        result["padded_switch"] = pad
        result["named_recovery_padded"] = named_recovery(pads[1], 419)
        deep, _ = whole_switch((full_part(3),) * 4)
        assert deep["visible_words_allowed_in_just_one_history"] == [0, 0]
        result["switch_depth_three"] = deep
    proc = Path("/proc/self/status").read_text().splitlines()
    result["checked_conditioned_message_combinations"] = checked_combine.cache_info().currsize
    result["seconds"] = round(monotonic() - start, 6)
    result["peak_kib"] = int(next(row.split()[1] for row in proc if row.startswith("VmHWM:")))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(check(parser.parse_args().pilot), separators=(",", ":")))


if __name__ == "__main__":
    main()

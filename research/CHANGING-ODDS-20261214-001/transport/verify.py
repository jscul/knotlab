"""Check the named-memory control and transport both continuations from birth 140."""

import argparse
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
from time import perf_counter
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
CUT = 140
END = 266
SEED = tuple(range(1, 9))


def load(name, relative_path):
    spec = spec_from_file_location(name, RESEARCH / relative_path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MASK = load("mask_control", "PRODUCTIVE-CHOICES-20261214-001/continuation/mask.py")
LAW = load("transport_law", "KEPT-CHANGES-20261214-001/code/law3.py")
RAW = MASK.direct.RAW


def original(x):
    checks = []
    inspect = MASK.inspect

    def observe(rows, options):
        checks.append((tuple(rows), tuple(options)))
        return inspect(rows, options)

    with patch.object(MASK, "inspect", observe):
        result = MASK.example(tuple(map(int, x)), (1, 0))
    prefix, options = checks[0]
    assert len(prefix) == END - 1 and result["cut"] == CUT
    assert [option.pair for option in options] == result["proposals"]
    return prefix + (options[result["result"]],), options, result


def offered(parts, pair):
    a, b = pair
    return any(a in part.varof and b in part.varof and LAW.meets(part, a, b)
               for part in parts)


def write(parts, row):
    a, b = row.pair
    part = next(part for part in parts if a in part.varof)
    assert b in part.varof and LAW.meets(part, a, b), row
    return [p for p in parts if p is not part] + LAW.birth(part, a, b, row.output)


def issued(rows):
    return {name for group in (SEED, *(row.output for row in rows)) for name in group}


def live(parts):
    names = [name for part in parts for name in part.names]
    assert len(names) == len(set(names))
    return set(names)


def block_kind(block):
    return tuple(len(LAW.var_names(v)) for v in block.vars), tuple(sorted(block.words))


def part_kind(part):
    return part.parity, tuple(sorted(map(block_kind, part.blocks)))


def block_order(block):
    return block_kind(block), tuple(map(LAW.var_names, block.vars))


def match(left, right):
    """Exhibit one all-name map and check the two block descriptions under it."""
    left, right = (sorted(parts, key=lambda p: (part_kind(p), p.names))
                   for parts in (left, right))
    bijection = {}
    for a, b in zip(left, right, strict=True):
        assert part_kind(a) == part_kind(b)
        a_blocks, b_blocks = (sorted(p.blocks, key=block_order) for p in (a, b))
        for aa, bb in zip(a_blocks, b_blocks, strict=True):
            assert block_kind(aa) == block_kind(bb)
            for u, v in zip(aa.vars, bb.vars, strict=True):
                bijection.update(zip(LAW.var_names(u), LAW.var_names(v), strict=True))
    assert set(bijection) == live(left)
    assert set(bijection.values()) == live(right) and len(bijection) == len(live(right))
    assert description(left, bijection) == description(right)
    return bijection


def description(parts, names=None):
    """Put each represented condition in the order of its physical names."""
    def block_description(block):
        groups = [tuple(sorted(n if names is None else names[n] for n in LAW.var_names(v)))
                  for v in block.vars]
        order = sorted(range(len(groups)), key=groups.__getitem__)
        words = tuple(sorted(sum(((word >> i) & 1) << j for j, i in enumerate(order))
                             for word in block.words))
        return tuple(groups[i] for i in order), words

    return sorted((p.parity, tuple(sorted(map(block_description, p.blocks)))) for p in parts)


def reduced_equations(rows):
    """Canonical binary equations, with the right-hand value in bit zero."""
    basis = {}
    for row in rows:
        for pivot in sorted(basis, reverse=True):
            if row & pivot:
                row ^= basis[pivot]
        if row == 1:
            return None
        if row:
            pivot = 1 << (row.bit_length() - 1)
            for other in basis:
                if basis[other] & pivot:
                    basis[other] ^= row
            basis[pivot] = row
    return tuple((p, basis[p]) for p in sorted(basis, reverse=True))


def forbidden_regions(rows, indices, names=None):
    """Read the constant exceptions directly from the physical knot incidences."""
    query = RAW.MissingQuery(rows)

    def mask(group):
        return sum(indices[n if names is None else names[n]] for n in group)

    total = mask(query.live) | query.total
    regions = set()
    for v, exterior in enumerate(query.holders):
        outside = []
        for comp in query.rest(v):
            group = set().union(*(query.holders[w] for w in comp))
            joins = sum(query.adjacent[v][w] for w in comp) % 2
            outside.append((mask(group), len(comp) % 2, joins))
        for bit in (0, 1):
            equations = [total] + [mask((x,)) | bit for x in exterior]
            equations.extend(m | (p ^ (bit * joins)) for m, p, joins in outside)
            region = reduced_equations(equations)
            if region is not None:
                regions.add(region)
    return query.total, regions


def contains(first, second):
    """Whether every solution of the first equations satisfies the second."""
    if len(first) < len(second):
        return False
    for _, row in second:
        for pivot, value in first:
            if row & pivot:
                row ^= value
        if row:
            return False
    return True


def raw_compare(left, right, names):
    indices = {n: 1 << i for i, n in enumerate(sorted(names.values()), 1)}
    h1, aa = forbidden_regions(left, indices, names)
    h2, bb = forbidden_regions(right, indices)
    assert h1 == h2
    return {"consistent_regions": [len(aa), len(bb)],
            "same_region": len(aa & bb),
            "uncovered_by_single_region": [sum(not any(contains(a, b) for b in target) for a in source - target)
                                            for source, target in ((aa, bb), (bb, aa))]}


def all_steps(rows, after):
    parts = [LAW.seed_part()]
    cuts = {}
    all_names = set(SEED)
    for birth, row in enumerate(rows, 1):
        assert len(set(row.output)) == 6 and all_names.isdisjoint(row.output)
        all_names.update(row.output)
        parts = write(parts, row)
        assert sum(len(p.names) for p in parts) == 8 + 4 * birth
        if birth in after:
            cuts[birth] = parts
    return cuts


def permissions(parts, rows, options):
    query = RAW.MissingQuery(rows)
    assert query.live == live(parts)
    compressed = tuple(offered(parts, option.pair) for option in options)
    literal = tuple(query.offered(option.pair) for option in options)
    assert compressed == literal and sum(literal) == 1
    return literal


def identity_attempt(source, target, parts):
    for i, row in enumerate(source[CUT:], CUT + 1):
        absent = sorted(set(row.pair) - live(parts))
        if absent or not offered(parts, row.pair):
            query = RAW.MissingQuery(target)
            assert absent == sorted(set(row.pair) - query.live)
            assert absent or not query.offered(row.pair)
            return {"first_impossible_birth": i, "pair": row.pair, "missing_names": absent}
        parts = write(parts, row)
        target = (*target, row)
    return {"first_impossible_birth": None}


def transport(source, target, source_cuts, target_parts, matching, options, expected):
    names = matching.copy()
    rows = list(target)
    all_names = issued(target)
    same_descriptions = []
    changed_inputs = []
    for i, row in enumerate(source[CUT:], CUT + 1):
        assert all_names.isdisjoint(row.output), "fresh alias overlaps with the target history"
        assert set(row.output).isdisjoint(names)
        pair = tuple(names[n] for n in row.pair)
        if set(pair) != set(row.pair):
            changed_inputs.append((i, row.pair, pair))
        translated = RAW.Birth(pair, row.output)
        if i == END:
            alternatives = [RAW.Birth(tuple(names[n] for n in option.pair), option.output)
                            for option in options]
            actual = permissions(target_parts, rows, alternatives)
            assert actual == expected and translated.pair == alternatives[actual.index(True)].pair
        target_parts = write(target_parts, translated)
        all_names.update(row.output)
        names.update(zip(row.output, row.output, strict=True))
        rows.append(translated)
        assert {names[n] for n in live(source_cuts[i])} == live(target_parts)
        same_descriptions.append(description(source_cuts[i], names) == description(target_parts))
    assert len(rows) == END
    return {"births_replayed": len(rows) - CUT, "unchanged_fresh_names": 6 * (len(rows) - CUT),
            "births_with_renamed_inputs": len(changed_inputs),
            "first_input_renaming": next(iter(changed_inputs), None),
            "matching_exact_descriptions": sum(same_descriptions),
            "first_description_difference": next((i for i, equal in enumerate(same_descriptions, CUT + 1)
                                                  if not equal), None),
            "final_options": [option.pair for option in alternatives], "permissions": actual,
            "replay_sha256": digest(rows)}


def digest(rows):
    return sha256(json.dumps([(row.pair, row.output) for row in rows]).encode()).hexdigest()


def name_controls(left, right, matching):
    def issued_at(rows):
        return {n: (i, group[0], slot) for i, group in enumerate((SEED, *(r.output for r in rows)))
                for slot, n in enumerate(group)}

    aa, bb = issued_at(left), issued_at(right)
    controls = {"names_fixed": sum(a == b for a, b in matching.items()),
                "same_live_names": set(matching) == set(matching.values())}
    for i, label in enumerate(("birth_number", "issuer_first_name", "within_issuer_slot")):
        counts_a = Counter(aa[a][i] for a in matching)
        counts_b = Counter(bb[b][i] for b in matching.values())
        controls[label] = {"fixed_by_matching": sum(aa[a][i] == bb[b][i] for a, b in matching.items()),
                           "same_multiset": counts_a == counts_b,
                           "first_count_difference": next(((n, counts_a[n], counts_b[n])
                                                          for n in sorted(counts_a.keys() | counts_b.keys())
                                                          if counts_a[n] != counts_b[n]), None)}
    return controls


def full():
    start = perf_counter()
    a, options_a, result_a = original("0000")
    b, options_b, result_b = original("0101")
    assert a[CUT - 1].pair == b[CUT - 1].pair and a[CUT - 1].output == b[CUT - 1].output
    assert [row.pair for row in options_a] == [row.pair for row in options_b]
    cuts_a, cuts_b = (all_steps(rows, range(CUT, END + 1)) for rows in (a, b))
    literal_a = permissions(cuts_a[END - 1], a[:-1], options_a)
    literal_b = permissions(cuts_b[END - 1], b[:-1], options_b)
    assert literal_a != literal_b
    f = match(cuts_a[CUT], cuts_b[CUT])
    assert len(f) == 568
    inverse = {b: a for a, b in f.items()}
    raw = raw_compare(a[:CUT], b[:CUT], f)
    assert raw["uncovered_by_single_region"] == [0, 0]
    first_difference = next(i for i, (aa, bb) in enumerate(zip(a[CUT:], b[CUT:]), CUT + 1)
                            if aa.pair != bb.pair or aa.output != bb.output)
    record = {"cut_birth": CUT, "last_birth": END, "cut_payment": a[CUT - 1].pair,
              "cut_part_sizes": sorted(len(p.names) for p in cuts_a[CUT]),
              "cut_available_names": len(f), "cut_full_renaming": sorted(f.items()),
              "cut_raw_region_certificate": raw, "name_controls": name_controls(a[:CUT], b[:CUT], f),
              "first_literal_birth_difference": first_difference,
              "named": {"0000": {"result": result_a, "sha256": digest(a)},
                        "0101": {"result": result_b, "sha256": digest(b)}},
              "identity_attempts": {"0000_into_0101": identity_attempt(a, b[:CUT], cuts_b[CUT]),
                                    "0101_into_0000": identity_attempt(b, a[:CUT], cuts_a[CUT])},
              "transport": {"0000_into_0101": transport(a, b[:CUT], cuts_a, cuts_b[CUT], f,
                                                      options_a, literal_a),
                            "0101_into_0000": transport(b, a[:CUT], cuts_b, cuts_a[CUT], inverse,
                                                      options_b, literal_b)}}
    print(f"Full replay took {perf_counter() - start:.3f} s", flush=True)
    return record


def pilot():
    """Use the actual shared opening and a swap in the latest six."""
    new = MASK.direct.Numbering()
    rows = [new.row("pay", 1, 2)]
    six = [SEED[2:], rows[-1].output]
    for _ in range(10):
        a, b, *six = six
        for i in range(3):
            rows.append(new.row("pay", a[i], b[i]))
            six.append(rows[-1].output)
    for end in (4, 16, 31):
        started = perf_counter()
        history = rows[:end]
        parts = all_steps(history, (end,))[end]
        f = {n: n for n in live(parts)}
        a, b = history[-1].output[:2]
        f[a], f[b] = b, a
        assert description(parts) == description(parts, f)
        raw = raw_compare(history, history, f)
        assert raw["uncovered_by_single_region"] == [0, 0]
        assert RAW.MissingQuery(history).offered((a, b))
        print(f"{end} births, {len(f)} available names, {raw['consistent_regions'][0]} raw regions, "
              f"{perf_counter() - started:.3f} s")


if __name__ == "__main__":
    sys.setrecursionlimit(12000)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    if args.pilot:
        pilot()
    else:
        evidence = full()
        args.output.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")

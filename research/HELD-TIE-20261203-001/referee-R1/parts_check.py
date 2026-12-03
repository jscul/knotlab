"""Check one-way extension on parts of the stated height-two construction.

Run with OMP_NUM_THREADS=1, a 3 GB address-space limit and the workspace
interpreter with -B. Use --pilot first. The full command writes parts_counts.json.
All arrays of distinction names in witnesses use zero-based names, 0 through 26.
"""

import argparse
import json
import resource
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
PLAIN = tuple((j, j, (j + step) % 3) for step in range(2) for j in range(3))
SWAPPED = tuple(tuple(map(int, w)) for w in "001 012 021 022 110 112 222".split())
RECORDED = tuple(tuple(map(int, w)) for w in "000 002 012 111 211 212 222".split())
COPY_NAMES = tuple((a, 3 + b, 6 + c) for a, b, c in PLAIN)


def construct(kind):
    """Use the six-knot cover and the replacement lists in the replay description."""
    knots = set()
    for slots in PLAIN:
        i, _, k = slots
        diagonal = i == k
        replace = kind in ("supplied", "recorded") or (kind == "one exchange" and i == 1)
        pattern = PLAIN
        if kind in ("supplied", "recorded") and not diagonal:
            pattern = SWAPPED if kind == "supplied" else RECORDED
        for a, b, c in pattern:
            if replace and diagonal and (a, b, c) == (0, 0, 0):
                continue
            knots.add((3 * i + a, 9 + 3 * i + b, 18 + 3 * k + c))
        if replace and diagonal:
            for b, c in product((1, 2), repeat=2):
                knots.add((3 * ((i - 1) % 3), 9 + 3 * i + b, 18 + 3 * i + c))
    return tuple(sorted(knots))


def clauses(knots):
    return [tuple(sign * (x + 1) for x in knot)
            for knot in knots for sign in (1, -1)]


def distinctions(knots):
    return {x for knot in knots for x in knot}


def checked_state(knots, model):
    state = {abs(lit) - 1: int(lit > 0) for lit in model}
    assert all(len({state[x] for x in k}) == 2 for k in knots)
    return state


def shared_read(part, rest):
    """Search for a part state on shared distinctions that the rest rejects.

    Each successful extension supplies one fixed assignment on the rest's
    private distinctions. Keep enough shared literals true to satisfy all
    remaining clauses. Every assignment agreeing there extends by the same
    private assignment, so one clause can remove that entire set from search.
    """
    common = sorted(distinctions(part) & distinctions(rest))
    shared_vars = {x + 1 for x in common}
    right = clauses(rest)
    covers = 0
    with Solver(bootstrap_with=clauses(part)) as left_solver:
        with Solver(bootstrap_with=right) as right_solver:
            while left_solver.solve():
                model = left_solver.get_model()
                word = [model[x] for x in common]
                if not right_solver.solve(assumptions=word):
                    state = checked_state(part, model)
                    return {
                        "restricted": True,
                        "shared": common,
                        "shared word": "".join(str(state[x]) for x in common),
                        "source distinctions at one": sorted(x for x in distinctions(part) if state[x]),
                        "extension sets removed": covers,
                    }
                true_lits = set(right_solver.get_model())
                demands = []
                for clause in right:
                    hits = true_lits.intersection(clause)
                    if all(abs(lit) in shared_vars for lit in hits):
                        assert hits
                        demands.append(hits)
                keep = []
                while demands:
                    counts = Counter(lit for options in demands for lit in options)
                    lit = max(counts, key=lambda n: (counts[n], -abs(n)))
                    keep.append(lit)
                    demands = [options for options in demands if lit not in options]
                left_solver.add_clause([-lit for lit in keep])
                covers += 1
    return {"restricted": False, "shared": common, "extension sets removed": covers}


def shared_table(part, rest):
    """Independent small-boundary check that tries every word explicitly."""
    common = sorted(distinctions(part) & distinctions(rest))
    counts = Counter()
    with Solver(bootstrap_with=clauses(part)) as left_solver:
        with Solver(bootstrap_with=clauses(rest)) as right_solver:
            for word in product((0, 1), repeat=len(common)):
                fixed = [(x + 1) if bit else -x - 1 for x, bit in zip(common, word)]
                left = left_solver.solve(assumptions=fixed)
                right = right_solver.solve(assumptions=fixed)
                counts["both" if left and right else "part only" if left
                       else "rest only" if right else "neither"] += 1
    return {"shared": common, **{k: counts[k] for k in ("both", "part only", "rest only", "neither")}}


def select(items, mask):
    return [item for i, item in enumerate(items) if (mask >> i) & 1]


def copy_parts(knots):
    by_copy = [[k for k in knots if tuple(x // 3 for x in k) == name] for name in COPY_NAMES]
    off = sorted(set(knots).difference(*(set(p) for p in by_copy)))
    return by_copy, off


def need_groups(knots):
    output = []
    for blocks in COPY_NAMES:
        # A zero block majority allows at most one 1. Complement symmetry
        # supplies the other monochromatic reading.
        read_zero = [(-a - 1, -b - 1) for block in blocks
                     for a, b in combinations(range(3 * block, 3 * block + 3), 2)]
        with Solver(bootstrap_with=clauses(knots) + read_zero) as solver:
            assert not solver.solve()
        needed = []
        for k in knots:
            others = set(knots) - {k}
            with Solver(bootstrap_with=clauses(others) + read_zero) as solver:
                if solver.solve():
                    needed.append(k)
        output.append(needed)
    assert sorted(k for group in output for k in group) == list(knots)
    return output


def copies_and_boundaries(knots):
    copies, _ = copy_parts(knots)
    result = []
    for name, copy in zip(COPY_NAMES, copies):
        rest = set(knots) - set(copy)
        table = shared_table(copy, rest)
        assert shared_read(copy, rest)["restricted"] == (table["part only"] != 0)
        result.append({"copy": name, "knots": len(copy), **table})
    return result


def all_height_certificate(knots, i, extra_rows=()):
    """Check the finite parent cases of a construction valid for every suffix."""
    left = (i - 1) % 3
    right = (i + 1) % 3
    q = [k for k in knots if (k[1] - 9) // 3 == i]
    extra = [k for k in knots if k[0] == 3 * i and (k[1] - 9) // 3 == right and k[1] % 3 in extra_rows]
    assert len(extra) == 2 * len(extra_rows)
    q += extra
    out = sorted(set(knots) - set(q))
    rules = {}
    # x[w],y[w] are read on A_(i-1)[0],A_i[0] of the given Q descendants.
    for b in range(3):
        rules[3 * left + b] = "x"
        rules[9 + 3 * left + b] = "1-x"
    rules[3 * i] = "y"
    for b in (1, 2):
        if b in extra_rows:
            # The added pair of joining knots puts this B word in the part.
            # Leave it as supplied and set the corresponding private A word.
            rules[3 * right + b] = f"1-u{b}"
            rules[9 + 3 * right + b] = f"u{b}"
        else:
            rules[3 * right + b] = "y"
            rules[9 + 3 * right + b] = "1-y"
        rules[18 + 3 * left + b] = 1
    rules[3 * right] = 0
    rules[9 + 3 * right] = 1
    given = {3 * left, 3 * i} | {9 + 3 * right + b for b in extra_rows}
    assert set(rules) & distinctions(q) == given
    assert rules[3 * left] == "x" and rules[3 * i] == "y"
    assert all(rules[9 + 3 * right + b] == f"u{b}" for b in extra_rows)
    assert all(a == b for a, b, _ in PLAIN)
    cases = Counter()
    for a, b, c in out:
        values = [rules.get(x) for x in (a, b, c)]
        if tuple(values[:2]) in (("x", "1-x"), ("y", "1-y"), ("1-u1", "u1"), ("1-u2", "u2")):
            cases["A and B opposite on the same suffix"] += 1
        elif 0 in values and 1 in values:
            cases["two constant opposite values, any suffixes"] += 1
        else:
            raise AssertionError((i, a, b, c, values))
    escaping_birth = next((held, new) for held in q for new in out if len(set(held) & set(new)) == 2)
    return {"B block index": i, "extra joining pairs at B members": extra_rows, "part knots": len(q),
            "outside cases": dict(cases), "boundary table": shared_table(q, out),
            "reverse restriction witness": shared_read(out, q),
            "forward restriction": shared_read(q, out)["restricted"],
            "held knot and possible birth outside Q": escaping_birth}


def majority_readings():
    counts = Counter()
    for word in product((0, 1), repeat=9):
        if all(len({word[d] for d in knot}) == 2 for knot in COPY_NAMES):
            reading = "".join(str(int(sum(word[j:j + 3]) >= 2)) for j in (0, 3, 6))
            counts[reading] += 1
    assert set(counts) == {"001", "010", "011", "100", "101", "110"}
    return {"assignments checked": 512, "allowed assignments by triple of block majorities": dict(counts)}


def exact_raw_union_check(knots):
    copies, joining = copy_parts(knots)
    index = {name: c for c, name in enumerate(COPY_NAMES)}
    result = []
    for file_name, include in (("replay", False), ("nextheight", True)):
        stored = json.loads((HERE.parent / "out" / (file_name + ".json")).read_text())
        rows = next(value for value in stored.values() if isinstance(value, list)
                    and len(value) == 62 and "copies" in value[0])
        seen = set()
        for row in rows:
            mask = sum(1 << index[tuple(name)] for name in row["copies"])
            part = {k for piece in select(copies, mask) for k in piece}
            if include:
                part.update(joining)
            rest = set(knots) - part
            into = shared_read(part, rest)
            out = shared_read(rest, part)
            assert into["restricted"] == row["rest reaches it"]
            assert out["restricted"] == row["it reaches the rest"]
            assert mask not in seen
            seen.add(mask)
            result.append({"copy mask": mask, "all joins in part": include,
                           "rest restricts part": into, "part restricts rest": out})
        assert seen == set(range(1, 63))
    return result


def subset_mask(indices):
    return sum(1 << i for i in indices)


def union_table(masks):
    out = [0]
    for mask in masks:
        out.extend([existing | mask for existing in out])
    return out


def free_deletions(knots):
    # Each missing knot has an explicit state satisfying every other knot
    # with its own three distinctions zero.
    states = {}
    for i, knot in enumerate(knots):
        rest = set(knots) - {knot}
        with Solver(bootstrap_with=clauses(rest)) as solver:
            assert solver.solve(assumptions=[-x - 1 for x in knot])
            state = checked_state(rest, solver.get_model())
        assert all(state[x] == 0 for x in knot)
        states[i] = subset_mask(x for x, val in state.items() if val)
    return states


def placement_census(knots, masks_to_check):
    copies, joins = copy_parts(knots)
    position = {k: i for i, k in enumerate(knots)}
    copy_bits = [subset_mask(position[k] for k in group) for group in copies]
    join_bits = [1 << position[k] for k in joins]
    knot_variables = [subset_mask(k) for k in knots]
    copy_variables = [subset_mask(distinctions(group)) for group in copies]
    join_variables = [subset_mask(k) for k in joins]
    copy_unions, join_unions = union_table(copy_bits), union_table(join_bits)
    copy_names, join_names = union_table(copy_variables), union_table(join_variables)
    irredundancy = free_deletions(knots)
    induced = {}
    counts = Counter()
    unrestricted = []
    for cm in masks_to_check:
        for jm, jbits in enumerate(join_unions):
            part = copy_unions[cm] | jbits
            names = copy_names[cm] | join_names[jm]
            if names not in induced:
                induced[names] = subset_mask(i for i, v in enumerate(knot_variables) if v & names == v)
            if part != induced[names]:
                # A missing knot on the part's own distinctions is zero in
                # its deletion certificate, which satisfies this entire part.
                assert not (part & ~induced[names])
                counts["restricted by a missing knot on the part's distinctions"] += 1
                continue
            group = select(knots, part)
            rest = set(knots) - set(group)
            read = shared_read(group, rest)
            if read["restricted"]:
                counts["restricted, induced on its distinctions"] += 1
            else:
                counts["unrestricted"] += 1
                table = shared_table(group, rest)
                assert table["part only"] == 0 and table["rest only"] > 0
                unrestricted.append({"copy mask": cm, "joining mask": jm, "knots": len(group),
                                     "extension sets removed": read["extension sets removed"],
                                     "all shared words": table})
    return {"counts of directed parts": dict(counts), "unrestricted directed parts": unrestricted,
            "joining bit order": joins, "deletion witnesses as 27-bit states": irredundancy}


def small_parts(knots, sizes):
    result = {}
    for size in sizes:
        counts = Counter()
        examples = {}
        for part in combinations(knots, size):
            rest = set(knots) - set(part)
            read = shared_read(part, rest)
            shared = len(part[0]) if size == 1 else len(set(part[0]) & set(part[1]))
            key = (shared, read["restricted"])
            counts[key] += 1
            if read["restricted"] and key not in examples:
                examples[key] = {"part": part, "table": shared_table(part, rest), "witness": read}
        result[size] = [{"common distinctions in the two knots": share if size == 2 else None,
                         "restricted": restricted, "count": count, "example": examples.get((share, restricted))}
                        for (share, restricted), count in sorted(counts.items())]
    return result


def proper_subcopies(knots):
    copies, _ = copy_parts(knots)
    full = set(knots)
    output = []
    for name, copy in zip(COPY_NAMES, copies):
        counts = []
        examples = {}
        for size in range(1, len(copy)):
            n_restricted = 0
            total = 0
            for part in combinations(copy, size):
                rest = full - set(part)
                table = shared_table(part, rest)
                restricted = table["part only"] != 0
                assert shared_read(part, rest)["restricted"] == restricted
                n_restricted += int(restricted)
                total += 1
                if size > 1:
                    key = "restricted" if restricted else "unrestricted"
                    examples.setdefault(key, {"part": part, "boundary table": table})
            counts.append({"part size": size, "restricted": n_restricted, "unrestricted": total - n_restricted})
        output.append({"copy": name, "knots in copy": len(copy), "counts": counts, "examples": examples})
    return output


def run(pilot):
    knots = construct("supplied")
    assert len(knots) == len(set(knots)) == 48
    assert sorted(map(len, copy_parts(knots)[0])) == [5, 5, 5, 7, 7, 7]
    started = perf_counter()
    if pilot:
        counts = placement_census(knots, (1, 7, 9, 31))
        print(json.dumps({"pilot copy masks": [1, 7, 9, 31], "joining placements per mask": 4096,
                          "counts": counts["counts of directed parts"], "seconds": perf_counter() - started,
                          "KiB peak resident": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
        return

    result = {"copy bit order (group names at height one)": COPY_NAMES,
              "one-way read": "restricted iff a state on the part's own distinctions has no extension",
              "timings in seconds": {}}
    previous = started

    def record(label, answer):
        nonlocal previous
        result[label] = answer
        now = perf_counter()
        result["timings in seconds"][label] = round(now - previous, 6)
        previous = now

    record("all joining placements with a nonempty proper union of the six copies",
           placement_census(knots, range(1, 63)))
    record("recorded directed unions checked in both directions", exact_raw_union_check(knots))
    record("Q parts by the index of their B block", [all_height_certificate(knots, i) for i in range(3)])
    extra = [all_height_certificate(knots, i, rows) for i in range(3) for rows in ((1,), (2,), (1, 2))]
    assert all(v["forward restriction"] is False and v["reverse restriction witness"]["restricted"] for v in extra)
    record("written descendants of the nine unrestricted larger parts", extra)
    record("the written cover reads back to a permitted parent state by majority", majority_readings())
    groups = need_groups(knots)
    work = []
    for mask in range(1, 63):
        part = {k for group in select(groups, mask) for k in group}
        read = shared_read(part, set(knots) - part)
        work.append({"mask": mask, "knots": len(part), "restricted": read["restricted"]})
    for i in range(3):
        assert set(groups[i] + groups[i + 3]) == {k for k in knots if (k[1] - 9) // 3 == i}
    record("six need groups and all their nonempty proper unions", {"groups": groups, "unions": work})
    previous_file = HERE.parents[1] / "TIED-COPIES-20261203-001/referee-R1/proof_witness.json"
    old = json.loads(previous_file.read_text())["construction"]["height_two_39_knots_three_cyclic_replacements"]
    old_knots = tuple(tuple(k) for k in old)
    controls = {name: copies_and_boundaries(construct(name))
                for name in ("plain", "one exchange", "recorded", "supplied")}
    controls["prior 39-knot stage with six knots moved to a different C block"] = copies_and_boundaries(old_knots)
    record("copies including controls and earlier example", controls)
    old_copies, old_off = copy_parts(old_knots)
    old_groups = []
    for i in range(3):
        original = set(old_copies[i] + old_copies[i + 3])
        enlarged = {k for k in old_knots if k[0] // 3 == i}
        assert all((k[1] - 9) // 3 == i for k in enlarged)
        old_groups.append({"original pair size": len(original), "enlarged pair size": len(enlarged),
                           "original pair restricted": shared_read(original, set(old_knots) - original)["restricted"],
                           "enlarged pair restricted": shared_read(enlarged, set(old_knots) - enlarged)["restricted"],
                           "enlarged pair restricts rest": shared_read(set(old_knots) - enlarged, enlarged)["restricted"]})
    record("earlier 39-knot example original and enlarged pairs",
           {"outside every copy": old_off, "pairs": old_groups})
    record("arbitrary one- and two-knot parts", small_parts(knots, (1, 2)))
    record("nonempty proper parts inside a single copy", proper_subcopies(knots))
    result["scope"] = ("All 62 proper nonempty unions of whole copies with any subset of 12 joining knots, "
                       "all 62 nonempty proper unions of need groups, all single knots and pairs of knots, "
                       "and all 468 nonempty proper subsets of a single copy. "
                       "A general census of every subset of 48 knots was not run.")
    result["height certificate"] = (
        "For any number of written substitutions, A and B children always have the same suffix. "
        "Given Q, copy its A_(i-1)[0] word x to all A_(i-1), complement it on B_(i-1); "
        "copy its A_i[0] word y onto A_(i+1)[1,2], complement it on B_(i+1)[1,2]; "
        "set A_(i+1)[0] constantly 0, B_(i+1)[0] and C_(i-1)[1,2] constantly 1. "
        "For each added pair of joining knots with B_(i+1)[r] in common, preserve its given word u_r, and "
        "set A_(i+1)[r] to its complement instead. Unspecified private values may be arbitrary. All outside cases "
        "here hold independently of the C suffix. A height-two restriction also persists: assign descendants of "
        "the nonextending part state constantly their parent's value. This satisfies the descendants of the part. "
        "A whole extension would decode by repeated block majority to a whole extension of the parent state, "
        "as checked on all 512 assignments of the written cover. Exactly these 12 of the 253,952 base placements "
        "have unrestricted descendants at every finite written height. This statement follows the same base parts.")
    result["closure"] = ("Q is closed under taking all written descendants. A Q at height two is a proper "
                         "subset of the single component under sharing a pair and is therefore not closed "
                         "under adding every available held-pair birth even within this stage.")
    result["peak resident KiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (HERE / "parts_counts.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({"seconds": round(perf_counter() - started, 4), "peak resident KiB": result["peak resident KiB"],
                      "timings": result["timings in seconds"]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    run(parser.parse_args().pilot)

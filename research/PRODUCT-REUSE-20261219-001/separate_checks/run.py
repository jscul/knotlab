"""Compare matched memberships, common suffixes, and one actual free draw."""

import argparse
import json
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import log2

from literal import (
    demand, exact_mixed_product, factors, fixed_word, live_menu, mixed_reference,
    named_price, parity_counts, parts, project_counts, resources, seed, witness, words,
)


def reference_record(state, groups, selected=None):
    root = state.root
    if selected is None:
        actual = parity_counts(root)
    else:
        actual = project_counts(root, selected)
    reference = mixed_reference(groups)
    assert sum(n > 0 for n in actual) == 1
    sign = int(actual[1] > 0)
    ratio = Fraction(actual[sign], reference[sign])
    return {"parity": sign, "words": actual[sign], "reference": reference[sign],
            "ratio": str(ratio), "bits": -log2(ratio)}


def prepare(m):
    state, right, opening = seed()
    left = tuple(range(3, 9))
    steps = []
    first, second, third = (demand(state, (a, b), steps, "three crosses")
                             for a, b in zip(left[:3], right[:3]))
    a, reserve = left[3:], right[3:]
    requirements = [(a, first)]
    if m == 1:
        groups = [a, reserve, first, second, third]
    else:
        new = [demand(state, (a, b), steps, "three further crosses")
               for a, b in zip(second[:3], third[:3])]
        requirements.append((second[3:], new[0]))
        groups = [a, reserve, first, second[3:], third[3:], *new]
    return state, groups, requirements, reserve, {
        "opening": opening, "steps": steps, "price": named_price(steps),
        "exact_reference": exact_mixed_product(state.root, groups),
    }


def offered(start, pair, role):
    copy = start.copy()
    steps = []
    pays = bool(copy.birth(pair, steps, role))
    return {"pays": pays, **steps[0]}


def match(start, groups, requirements, reserve, setting):
    state = start.copy()
    mixed = list(groups)
    steps, roles, answers = [], [], []
    for (a, donor), within_first in zip(requirements, setting):
        if within_first == "I":
            first, second = (a[0], a[1]), (a[2], donor[0])
        else:
            first, second = (a[0], donor[0]), (a[2], a[1])
        x = demand(state, first, steps, "X")
        y = demand(state, second, steps, "Y")
        mixed.remove(a)
        mixed.remove(donor)
        mixed.extend((donor[1:], x, y))
        roles.append({"X": x, "Y": y, "released": x if within_first == "I" else y})
    for role in roles:
        answers.append({label: offered(state, (role[label][0], reserve[0]), "meet reserve")
                        for label in ("X", "Y")})
    return state, roles, {
        "setting": setting, "steps": steps, "price": named_price(steps), "roles": roles,
        "reserve": reserve, "questions": answers, "cut_menu": live_menu(state.root),
        "parts": exact_mixed_product(state.root, mixed),
        "overall_reference": reference_record(state, mixed),
    }


def fingerprint(ledger, permutation):
    def image(group):
        return tuple(sorted(permutation.get(n, n) for n in group))
    return sorted((part["total"], tuple(sorted(image(group) for group in part["mixed"])))
                  for part in ledger["parts"])


def check_swaps(rows):
    comparisons = []
    base = rows[0]
    for row in rows:
        permutation = {}
        for old, new in zip(base["roles"], row["roles"]):
            if old["released"] != new["released"]:
                permutation.update(zip(old["X"], old["Y"]))
                permutation.update(zip(old["Y"], old["X"]))
        aligned = fingerprint(base["parts"], permutation) == fingerprint(row["parts"], {})
        assert aligned
        comparisons.append({"setting": row["setting"], "role_swap": sorted(permutation.items()),
                            "exact_product_reference_matches": aligned})
    return comparisons


def suffix(start, roles):
    state = start.copy()
    x, y = roles["X"], roles["Y"]
    steps = []
    f = demand(state, x[:2], steps, "X double")
    g = demand(state, (x[2], f[0]), steps, "X cross")
    h = demand(state, y[:2], steps, "Y double")
    j = demand(state, y[2:4], steps, "Y second double")
    return state, {"X": x[3:] + f[1:] + g, "Y": y[4:] + h + j}, {
        "steps": steps, "price": named_price(steps), "menu": live_menu(state.root),
    }


def active_local_counts(before, after, inlet, outlet):
    earlier_part = next(p for p in parts(before.root) if p.issuperset(inlet))
    wanted = earlier_part - set(inlet)
    groups = []
    for sign in (0, 1):
        one_count = 1 if sign else 2
        inlet_mark = tuple((name, i < one_count) for i, name in enumerate(inlet))
        old_word = witness(before.root, inlet_mark)
        assert old_word is not None
        exterior = tuple((n, n in old_word) for n in sorted(wanted))
        current = fixed_word(after.root, exterior)
        counts = project_counts(current, outlet)
        groups.append({"inlet_sign": sign, "exterior_ones": sorted(wanted & old_word),
                       "projected_local_even": counts[0], "projected_local_odd": counts[1],
                       "words": sum(counts)})
    return groups


def next_draw(start, release_names, limit=None):
    release = set(release_names)
    assert len(release) == 14 and release in parts(start.root)
    row_count = Counter()
    local_weight = event_weight = Fraction(0)
    event_example = None
    rows = []
    for pair in combinations(sorted(release), 2):
        state = start.copy()
        steps = []
        new = state.birth(pair, steps, "draw in fourteen-name part")
        assert new
        local = (release - set(pair)).union(new)
        descendants = [p for p in parts(state.root) if p <= local]
        assert set.union(*descendants) == local
        sizes = tuple(sorted(map(len, descendants)))
        row_count[sizes] += 1
        actual = Fraction(steps[0]["price"])
        local_weight += actual
        if sizes == (2, 16):
            event_weight += actual
            if event_example is None:
                released_pair = next(p for p in descendants if len(p) == 2)
                event_example = {"pair": pair, "resulting_pair": sorted(released_pair),
                                 "pair_even_odd": project_counts(state.root, released_pair),
                                 "factors": factors(state.root)}
        rows.append({**steps[0], "descendant_sizes": sizes})
        if limit and len(rows) == limit:
            break
    return {
        "examined": len(rows), "steps": rows,
        "counts_by_descendant_sizes": [[sizes, n] for sizes, n in sorted(row_count.items())],
        "probability_in_global_draw_examined": str(local_weight),
        "split_probability_in_global_draw_examined": str(event_weight),
        "split_probability_conditional_on_local_draw": str(event_weight/local_weight) if not limit else None,
        "first_split": event_example,
    }


def suffix_check(cut, roles, pilot):
    after, descendants, trace = suffix(cut, roles)
    released = "X" if roles["released"] == roles["X"] else "Y"
    continuing = "Y" if released == "X" else "X"
    return {
        **trace, "release_role": released, "continuing_role": continuing,
        "descendants": descendants, "parts": factors(after.root),
        "continuing_local_counts": active_local_counts(
            cut, after, roles[continuing], descendants[continuing]
        ),
        "next_draw": next_draw(after, descendants[released], limit=5 if pilot else None),
    }


def omissions(start, steps):
    outcomes = []
    for retained in (0, 1):
        state, trace = start.copy(), []
        new = demand(state, steps[retained]["pair"], trace, "only one matching payment")
        outcomes.append({
            "retained_payment": retained+1, "step": trace[0],
            "new_issue_even_odd": project_counts(state.root, new), "parts": factors(state.root),
        })
    return outcomes


def six_slot_matching():
    opening, source, prepared = seed(isolated=True)
    rows, groups_at_cut = [], []
    for copy in (True, False):
        state = opening.copy()
        steps = []
        a, b, c = [demand(state, source[i:i+2], steps, "triple double") for i in (0, 2, 4)]
        payers = ((a[0], a[1]), (c[0], b[0]), (b[1], c[1])) if copy else (
            (a[0], b[0]), (c[0], c[1]), (b[1], a[1])
        )
        x, y, z = [demand(state, pair, steps, role) for pair, role in zip(payers, "XYZ")]
        local_groups = [a[2:], b[2:], c[2:], x, y, z]
        local = set(n for group in local_groups for n in group)
        outside = [(13, 14), *(step["issued"] for step in prepared["steps"][1:5])]
        rows.append({
            "copy": copy, "steps": steps, "price": named_price(steps), "menu": live_menu(state.root),
            "parts": exact_mixed_product(state.root, outside + local_groups),
            "local_reference": reference_record(state, local_groups, local),
            "X_B": offered(state, (x[0], b[2]), "X with first B survivor"),
            "Y_B": offered(state, (y[0], b[2]), "Y with first B survivor"),
        })
        groups_at_cut.append(local_groups)
    first = groups_at_cut[0]
    perm = {**dict(zip(first[0], first[2])), **dict(zip(first[2], first[0])),
            **dict(zip(first[3], first[4])), **dict(zip(first[4], first[3]))}
    assert fingerprint(rows[0]["parts"], perm) == fingerprint(rows[1]["parts"], {})
    return {"opening": prepared, "rows": rows, "role_swap": sorted(perm.items())}


def run(m, pilot):
    start, groups, requirements, reserve, preparation = prepare(m)
    rows = []
    cases = ["I"] if pilot else ["".join(setting) for setting in product("IC", repeat=m)]
    for setting in cases:
        cut, roles, row = match(start, groups, requirements, reserve, setting)
        if m == 1:
            row["suffix"] = suffix_check(cut, roles[0], pilot)
            if not pilot:
                row["omissions"] = omissions(start, row["steps"])
                if setting == "C":
                    x, y = roles[0]["X"], roles[0]["Y"]
                    swapped = {"X": y, "Y": x, "released": roles[0]["released"]}
                    row["post_score_role_swap_suffix"] = suffix_check(cut, swapped, pilot=False)
        rows.append(row)
    result = {"m": m, "preparation": preparation, "rows": rows, "role_swaps": check_swaps(rows)}
    if m == 1 and not pilot:
        result["six_slot_matching"] = six_slot_matching()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("m", type=int, choices=(1, 2))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.m != 1:
        parser.error("pilot is limited to one choice")
    began = time.monotonic()
    output = run(args.m, args.pilot)
    output["resources"] = resources(began)
    print(json.dumps(output, separators=(",", ":")))


if __name__ == "__main__":
    main()

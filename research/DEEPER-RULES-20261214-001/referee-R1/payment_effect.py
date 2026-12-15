"""Check when the named readings first hold and which use the newest six."""

import json
from collections import Counter
from itertools import combinations

from fixed_incidence import base, gate_steps, read, read_menus


def pair_outcomes(menus, pair):
    return [read(menu, pair) for menu in menus]


def bit_pattern(outcomes):
    return tuple(state == "legal" for state in outcomes)


def is_function(bits, columns):
    table = {}
    for values, bit in zip(zip(*columns), bits):
        if table.setdefault(values, bit) != bit:
            return False
    return True


def fresh_reads(menus, start, private, columns):
    names = set().union(*menus) - private
    pairs = {tuple(sorted((x,y))) for x in range(start,start+6) for y in names if x != y}
    counts = Counter()
    examples = {}
    for pair in sorted(pairs):
        states = pair_outcomes(menus, pair)
        bits = bit_pattern(states)
        counts["all_pairs_with_a_new_name"] += 1
        if len(set(bits)) < 2:
            continue
        counts["variable"] += 1
        if any(is_function(bits,[c]) for c in columns):
            continue
        supports = [(i,j) for i,j in combinations(range(len(columns)),2)
                    if is_function(bits,[columns[i],columns[j]])]
        if not any(j == len(columns)-1 for i,j in supports):
            continue
        counts["newest_and_one_other"] += 1
        examples.setdefault("newest_and_one_other",pair)
        if "spent" not in states:
            counts["newest_and_one_other_always_live"] += 1
            examples.setdefault("newest_and_one_other_always_live",pair)
    return {"counts":counts,"examples":examples}


def payment_comparison(menus, alternatives, start, private, columns):
    """Compare the selective payment to using its legal rival in all histories."""
    names = set().union(*menus,*alternatives) - private
    counts = Counter()
    examples = {}
    for pair in combinations(sorted(names),2):
        states = pair_outcomes(menus,pair)
        bits = bit_pattern(states)
        if len(set(bits)) < 2 or any(is_function(bits,[c]) for c in columns):
            continue
        if not any(is_function(bits,[c,columns[-1]]) for c in columns[:-1]):
            continue
        others = pair_outcomes(alternatives,pair)
        changed = sum(a != b for a,b in zip(bits,bit_pattern(others)))
        if not changed:
            continue
        flags = ["any"]
        if "spent" not in states and "spent" not in others:
            flags.append("both_unpaid_in_all_histories_under_both_policies")
        if max(pair) >= start:
            flags.append("uses_just_issued_name")
        for flag in flags:
            counts[flag] += 1
            examples.setdefault(flag,{"pair":pair, "histories_changed":changed,
                                      "actual":Counter(states),"always_rival":Counter(others)})
    return {"counts":counts,"examples":examples}


def run(g):
    gates = gate_steps(g)
    families, private = base(g,False)
    queries = ([(20,219),(26,219)] if g == 2 else
               [(20,327),(328,36),(36,37),(330,38),(339,36),(327,328),(327,339),(20,345),(36,351)])
    result = {}
    original_menus = {}
    for override in ([None] if g == 2 else [None,3,4]):
        positions = [p.copy() for p in families.values()]
        columns = []
        stages = []
        for n in range(len(gates)+1):
            menus = [read_menus(p.knots) for p in positions]
            record = {"payments":n, "queries":{}}
            for pair in queries:
                states = pair_outcomes(menus,pair)
                if not any(pair[0] in menu for menu in menus) or not any(pair[1] in menu for menu in menus):
                    continue
                bits = bit_pattern(states)
                table = {}
                for mask, bit in zip(families,bits):
                    key = "".join(str(int((mask >> (2*i)) & 3 != 3)) for i in range(g))
                    assert table.setdefault(key,bit) == bit
                record["queries"][str(pair)] = {"legal_for":[k for k in sorted(table) if table[k]],
                                               "status_counts":Counter(states)}
            if n >= g and override is None:
                record["reads_using_an_immediately_issued_name"] = fresh_reads(
                    menus,gates[n-1]["issued"],private,columns)
                original_menus[n] = menus
            if override is not None and n == override + 1:
                record["selective_vs_always_rival"] = payment_comparison(
                    original_menus[n],menus,gates[n-1]["issued"],private,columns)
            stages.append(record)
            if n < len(gates):
                gate = gates[n]
                bits = bit_pattern(pair_outcomes(menus,gate["probe"]))
                for pos,menu,bit in zip(positions,menus,bits):
                    chosen = gate["probe"] if bit and n != override else gate["rival"]
                    assert read(menu,chosen) == "legal"
                    pos.pay(chosen,(g,override,n))
                columns.append(bits)
        result["as specified" if override is None else f"always pay rival for gate {override+1}"] = stages
    return result


if __name__ == "__main__":
    print(json.dumps({f"g{g}":run(g) for g in (2,3)}, indent=2))

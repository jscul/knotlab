"""Independent all-original four-name formation screen using exact original projections."""

from itertools import combinations, product
from time import perf_counter

from relations370 import FLIP, Glucose4, Project, alphabet, clauses, held, mask, obeys, read_at, require, shape, word


def original_words(roster, axes):
    """Project by blocking only the original identities, then restore complements."""
    require(bool(axes), "Complement enumeration needs at least one named original")
    originals = mask(axes)
    ground = tuple(map(mask, roster))
    exact = set()
    with Glucose4(bootstrap_with=clauses(roster)) as solver:
        solver.add_clause([-axes[0] - 1])
        while solver.solve():
            complete = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
            require(obeys(complete, ground), "Projected enumeration found a state violating its roster")
            projected = complete & originals
            require(projected not in exact, "Original projected blockers missed a repeated state")
            exact.add(projected)
            solver.add_clause([-v for v in held(axes, word(projected, axes))])
    return exact | {u ^ originals for u in exact}


def columns_from_population(before, after, originals):
    require(after <= before, "An actual append adds a complete original assignment")
    rows = sorted(before)
    bits_by_name = {v: bytearray((len(rows) + 7) // 8) for v in originals}
    bits_after = bytearray((len(rows) + 7) // 8)
    for i, raw in enumerate(rows):
        byte, step = divmod(i, 8)
        one = 1 << step
        if raw in after:
            bits_after[byte] |= one
        for v in originals:
            if raw >> v & 1:
                bits_by_name[v][byte] |= one
    return {v: int.from_bytes(col, "little") for v, col in bits_by_name.items()}, int.from_bytes(bits_after, "little")


def new_quartets(before, born, originals, *, require_two_old_offer_operands=False):
    """Report all 16→14 canonical four-name original readings in numeric order."""
    older = {x for law in before for x in law}
    fresh = set(born) - older
    if len(fresh) == 1:
        # A newcomer can always take the value opposite the first held input.
        return {"fresh_third_preserves_every_old_state": True, "quartets_whole_projected": 0, "rows": []}
    require(not fresh, "An issued upper law introduces more than one new distinction")
    lower = original_words(before, originals)
    if set(born) <= set(originals):
        offered = mask(born)
        upper = {i for i in lower if i & offered not in (0, offered)}
    else:
        upper = original_words(before + (born,), originals)
    rows = []
    if lower == upper:
        return {"same_complete_original_domain": True, "quartets_whole_projected": 0, "original_before": len(lower), "original_after": len(upper), "rows": rows}
    col, retained = columns_from_population(lower, upper, originals)
    old_full = (1 << len(lower)) - 1
    written = set(before + (born,))
    tab = {w for w in alphabet(4)}
    reached = 0
    for q in combinations(originals, 4):
        if require_two_old_offer_operands and len(set(q) & set(born)) < 2:
            continue
        if any(t in written for t in combinations(q, 3)):
            continue
        reached += 1
        diffs = [col[q[0]] ^ col[v] for v in q[1:]]
        negated = [old_full ^ d for d in diffs]
        pairs = tuple(("0" + w, negated[0] if w[0] == "0" else diffs[0],
                       negated[1] if w[1] == "0" else diffs[1], negated[2] if w[2] == "0" else diffs[2]) for w in alphabet(3))
        absent_after, pre_free = [], True
        for w, a, b, c in pairs:
            permitted = a & b & c
            if permitted & retained:
                continue
            if not permitted:
                pre_free = False
                break
            absent_after.append(w)
        if pre_free and len(absent_after) == 1:
            lost = absent_after[0]
            missing = [lost, lost.translate(FLIP)]
            allowed = sorted(tab - set(missing))
            require(all(shape(allowed, 4).values()), "The 16→14 complementary loss does not pass the direct literal knot criterion")
            rows.append({"axes": q, "forbidden": missing, "exact_after": allowed})
    return {"original_before": len(lower), "original_after": len(upper), "quartets_whole_projected": reached, "rows": rows}


def pilot():
    """The older B366 winner and its archived known fresh write are the only trials measured here."""
    family = "REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use"
    saved = read_at("8f568f215f42f27f21cfda89fc700beea1f885d2", f"artifacts/{family}/result.json")["witness"]
    base = tuple(map(tuple, saved["base"]))
    births = tuple(map(tuple, saved["births"]))
    originals = tuple(range(27))
    timer = perf_counter()
    cases = {}
    for age in (4, 25, 27):
        clock = perf_counter()
        cases[age] = new_quartets(base + births[:age - 1], births[age - 1], originals)
        cases[age]["seconds"] = round(perf_counter() - clock, 4)
    require(cases[4]["fresh_third_preserves_every_old_state"], "The archived fresh write cannot calibrate the old-word preservation rule")
    expected = next(r for r in cases[27]["rows"] if list(r["axes"]) == saved["old_quartet"])
    require(expected["forbidden"] == saved["old_excluded"], "The archived source does not reproduce under all-quartet bitsets")
    for age, result in cases.items():
        for row in result["rows"]:
            older = base + births[:age - 1]
            before_after = (older, older + (births[age - 1],))
            for stage, expected in zip(before_after, (list(alphabet(4)), row["exact_after"]), strict=True):
                with Project(stage) as query:
                    require(list(query.table(row["axes"])) == expected, "An exact bitset formation disagrees with literal SAT")
    return {"archived_only": cases, "total_seconds": round(perf_counter() - timer, 3)}


if __name__ == "__main__":
    import json
    print(json.dumps(pilot(), indent=2))

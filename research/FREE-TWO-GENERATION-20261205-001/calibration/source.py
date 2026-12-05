"""Check source quantifiers and archived positive and negative controls before new growth.

Run with .venv/bin/python -B from any directory. No fresh continuation is an input.
"""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEAL99 = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
SEAL51 = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
SEAL_OLD_SUFFIX = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
SEAL72 = "e861747297537ac23f2f27dee9c74e604c98b267"
OLD99 = "DIRECT-DEEP-REUSE-20261205-001"
OLD51 = "PAIRED-SOURCE-GROWTH-20261205-001"
OLD_FURTHER = "REQUEST-AND-FURTHER-USE-20261205-001"
OLD72 = "BOTH-GENERATIONS-AT-71-20261205-001"
O = tuple(range(27))
ORIGINAL_MASK = (1 << len(O)) - 1
WORDS = tuple("".join(w) for w in product("01", repeat=4))
Q = (0, 1, 6, 10)
R = (0, 1, 45, 10)
Q_BAD = ("0101", "1010")
R_BAD = ("0111", "1000")
OLDER_Q = (0, 3, 8, 15)
OLDER_R = (0, 3, 32, 15)
OLDER_Q_BAD = ("0000", "1111")
OLDER_R_BAD = ("0010", "1101")


def require(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def archived(ticket, family, filename, revision, refs):
    path = Path("artifacts") / ticket / (ticket + family) / filename
    raw = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    refs[str(path)] = {"revision": revision, "sha256": sha256(raw).hexdigest()}
    if path.suffix == ".gz":
        import gzip
        raw = gzip.decompress(raw)
    return json.loads(raw)


def word(state, axes):
    return "".join(str(state >> x & 1) for x in axes)


def complement(bits):
    return bits.translate(str.maketrans("01", "10"))


def sibling(bits, slot):
    return bits[:slot] + complement(bits[slot]) + bits[slot + 1:]


def pins(axes, bits):
    return tuple(x + 1 if b == "1" else -x - 1 for x, b in zip(axes, bits, strict=True))


def forbid(axes, words):
    return [tuple(-lit for lit in pins(axes, w)) for w in words]


def cnf(stage):
    return [tuple(sign * (x + 1) for x in k) for k in stage for sign in (1, -1)]


def valid(state, stage):
    return all(0 < sum(state >> x & 1 for x in k) < 3 for k in stage)


def state(solver, units, stage, extra=()):
    if not solver.solve(assumptions=units):
        return None
    result = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
    def true(lit):
        return (result >> (abs(lit) - 1) & 1) == (lit > 0)
    require(valid(result, stage) and all(map(true, units))
            and all(any(map(true, clause)) for clause in extra), "invalid literal witness")
    return result


def projected(stage, units, extra=()):
    """Map every feasible full original to a checked extension, blocking originals only."""
    found = {}
    with Minisat22(bootstrap_with=cnf(stage) + list(extra)) as solver:
        while (model := state(solver, units, stage, extra)) is not None:
            original = model & ORIGINAL_MASK
            require(original not in found, "original projected twice")
            found[original] = model
            solver.add_clause([-lit for lit in pins(O, word(original, O))])
    return found


def full_table(stage, axes):
    with Minisat22(bootstrap_with=cnf(stage)) as solver:
        return [w for w in WORDS if state(solver, pins(axes, w), stage) is not None]


def rosters(base, births, indices):
    written = base + births
    return {arm: tuple(k for j, k in enumerate(written) if j not in cut) for arm, cut in indices.items()}


def source_inputs(refs):
    donor = archived(OLD99, "-E001_direct", "donors/group-6.json", SEAL99, refs)
    history = archived(OLD99, "-E001_direct", "later/group-6.json", SEAL99, refs)
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, history["births"][:99]))
    events = history["accepted_events"][:99]
    require(len(base) == 30 and donor["base_sha256"] == digest(base)
            and donor["seed"] == 202612051373048 and len(births) == 99, "unexpected donor or prefix")
    require(all(e["birth"] == b and e["knot"] == list(births[b - 1])
                and e["stage_sha256"] == digest(base + births[:b])
                for b, e in enumerate(events, 1)), "old real stages changed")
    require(base[4] == (1, 11, 21) and [births[i - 1] for i in (13, 18, 22, 99)]
            == [(20, 27, 28), (3, 7, 28), (6, 13, 21), (11, 42, 45)], "wrong source cuts")
    return base, births, events[-1]


def cut_indices(base, last, m, k, d, j):
    offset = len(base) - 1
    return {"intact": (), "immediate": (offset + last,), "M": (offset + m,),
            "K": (offset + k,), "MK": (offset + m, offset + k), "D": (d,), "J": (offset + j,)}


def same_input(stage, after, axes, slot, signs):
    rows = {}
    with Minisat22(bootstrap_with=cnf(after)) as solver:
        for w in signs:
            before_cells = projected(stage, pins(axes, w))
            retained = {}
            for u in before_cells:
                post = state(solver, pins(O, word(u, O)) + pins(axes, sibling(w, slot)), after)
                if post is not None:
                    retained[u] = post
            rows[w] = (before_cells, retained)
    lo, hi = (rows[w] for w in signs)
    require(all({u ^ ORIGINAL_MASK for u in lo[j]} == hi[j].keys() for j in (0, 1)),
            "the cohorts are not complements")
    return rows


def flipped_cnf(clauses, names):
    variables = {n + 1 for n in names}
    return [tuple(-lit if abs(lit) in variables else lit for lit in clause) for clause in clauses]


def sparse_flips(before, after, cohorts):
    """Fix one full original and ask whether one, or one plus any second grown bit, suffices."""
    h = 45
    width = max(map(max, after)) + 1
    pre_cnf, post_cnf = cnf(before), cnf(after)
    incident = [(birth, k) for birth, k in enumerate(before[30:], 1) if h in k]
    require(width == 58 and all(h not in k for k in before[:30]), "wrong grown labels")
    result = {}
    for sign, (old, ordinary) in cohorts.items():
        require(old.keys() == ordinary.keys(), "some original lacks its sibling")
        todo = {}
        universal = set()
        with (Minisat22(bootstrap_with=pre_cnf) as pre,
              Minisat22(bootstrap_with=pre_cnf + flipped_cnf(post_cnf, (h,))) as solo):
            for u in old:
                query = pins(O, word(u, O)) + pins(R, sign)
                model = state(solo, query, before)
                if model is not None:
                    require(valid(model ^ (1 << h), after), "unrealizable solo flip")
                # Only an old incident law can fail: the new law originally saw three equal bits.
                blockers = {}
                for birth, k in incident:
                    others = tuple(n for n in k if n != h)
                    opposite = complement(sign[2]) * 2
                    counter = state(pre, query + pins(others, opposite), before)
                    if counter is not None:
                        require(not valid(counter ^ (1 << h), after), "solo obstruction not reproduced")
                        blockers[birth] = counter
                if not blockers:
                    universal.add(u)
                if model is None:
                    require(blockers, "solo flip failed without a blocking law")
                    todo[u] = {"blockers": {b: hex(s) for b, s in sorted(blockers.items())}, "other_names": [],
                               "state_pairs": {}}
        for v in range(27, width):
            if v == h:
                continue
            translated = flipped_cnf(post_cnf, (v, h))
            with Minisat22(bootstrap_with=pre_cnf + translated) as solver:
                for u, row in todo.items():
                    query = pins(O, word(u, O)) + pins(R, sign)
                    model = state(solver, query, before)
                    if model is None:
                        continue
                    partner = model ^ (1 << v) ^ (1 << h)
                    require(valid(partner, after) and word(partner, R) == sibling(sign, 2)
                            and partner & ORIGINAL_MASK == u, "invalid two-name flip")
                    row["other_names"].append(v)
                    row["state_pairs"][v] = [hex(model), hex(partner)]
        with (Minisat22(bootstrap_with=pre_cnf) as pre, Minisat22(bootstrap_with=post_cnf) as post):
            for u, row in todo.items():
                require(set(row["blockers"]) == {75} and before[30 + 74] == (29, 38, 45),
                        "the archived non-solo input has a different incident blocker")
                fixed = pins(O, word(u, O))
                for label, stage, solver, w in (("before", before, pre, sign), ("after", after, post, sibling(sign, 2))):
                    row[label + "_29_38"] = ["".join(p) for p in product("01", repeat=2)
                                             if state(solver, fixed + pins(R, w) + pins((29, 38), p), stage) is not None]
                expected = ("00", "10") if sign == R_BAD[0] else ("11", "01")
                require((row["before_29_38"], row["after_29_38"]) == ([expected[0]], [expected[1]]),
                        "a non-solo sibling permits another value of 29 or 38")
        result[sign] = {"supporting_originals": len(old), "same_input_siblings": len(ordinary),
                        "a_solo_flip_is_possible": len(old) - len(todo),
                        "all_full_states_permit_solo": len(universal),
                        "minimum_is_exactly_two": sum(bool(row["other_names"]) for row in todo.values()),
                        "remaining_have_minimum_at_least_three": sum(not row["other_names"] for row in todo.values()),
                        "no_solo_inputs": {hex(u): todo[u] for u in sorted(todo)}}
    a, b = (result[sign]["no_solo_inputs"] for sign in R_BAD)
    require({hex(int(u, 16) ^ ORIGINAL_MASK) for u in a} == b.keys(), "solo exception sets disagree")
    require(all(row["other_names"] == b[hex(int(u, 16) ^ ORIGINAL_MASK)]["other_names"] for u, row in a.items()),
            "signs have different available second changes")
    return result


def source_implications(histories):
    """Signed implications and their converses at 99, prior to any new extension."""
    rows = {}
    for arm, stage in histories.items():
        signs = {}
        for r_bad, q_bad in zip(R_BAD, Q_BAD, strict=True):
            r_cells = projected(stage, pins(R, r_bad))
            r_without_q = projected(stage, pins(R, r_bad), forbid(Q, Q_BAD))
            q_without_r = projected(stage, pins(Q, q_bad), forbid(R, R_BAD))
            qr = {word(s, Q) for s in r_cells.values()}
            if arm in ("MK", "D", "J"):
                require(r_cells and not r_without_q and qr == {q_bad},
                        "an ancestral source return bypasses the earlier Q")
            if arm == "immediate":
                require(qr == {sibling(q_bad, 2)} and r_without_q.keys() == r_cells.keys(),
                        "the immediate source cut no longer differs from ancestry")
            lower = [(u, r_cells[u]) for u in sorted(r_cells)]
            converse = min(q_without_r.items(), default=None)
            signs[r_bad] = {"Q_sign": q_bad, "R_support_originals": [hex(u) for u, _ in lower],
                            "Q_words_found_with_R_sign": sorted(qr),
                            "R_originals_if_Q_reimposed": len(r_without_q),
                            "Q_originals_if_R_reimposed": len(q_without_r),
                            "R_example": hex(lower[0][1]) if lower else None,
                            "Q_without_R_example": hex(converse[1]) if converse else None}
        require({hex(int(v, 16) ^ ORIGINAL_MASK) for v in signs[R_BAD[0]]["R_support_originals"]}
                == set(signs[R_BAD[1]]["R_support_originals"]), "source supports differ by sign")
        rows[arm] = signs
    return rows


def older_inputs(refs):
    donor = archived(OLD51, "-E001_free", "donors/group-1.json", SEAL51, refs)
    tape = archived(OLD51, "-E001_free", "later/group-1.json", SEAL51, refs)
    base = tuple(map(tuple, donor["base"]))
    parent = tuple(map(tuple, tape["births"][:51]))
    require(len(base) == 32 and base[5] == (2, 9, 22) and digest(base + parent) == tape["accepted_events"][50]["stage_sha256"],
            "old b51 calibration parent differs")
    return base, parent


def older_case(base, parent, event, group, age, axes, slot, signs, fixed=False):
    from_tape = age - 51 - int(fixed)
    births = parent + tuple(map(tuple, event["births"][:from_tape]))
    require(digest(base + births) == event["accepted_events"][from_tape - 1]["stage_sha256"], "calibration tape differs")
    if fixed:
        births += ((9, 15, 46),)
    before, after = base + births[:-1], base + births
    pre_table, post_table = full_table(before, axes), full_table(after, axes)
    require(pre_table == list(WORDS) and sorted(set(WORDS) - set(post_table)) == list(signs)
            and all(len({w[:j] + w[j + 1:] for w in post_table}) == 8 for j in range(4)),
            "historical target mask differs")
    cohorts = same_input(before, after, axes, slot, signs)
    branches = rosters(base, births, cut_indices(base, 51, 22, 30, 5, 16))
    signed = {}
    for name, stage in branches.items():
        panels = {}
        for sign in signs:
            values = {}
            for mode, extra in (("raw", []), ("forbid_R", forbid(OLDER_R, OLDER_R_BAD)),
                                ("forbid_Q", forbid(OLDER_Q, OLDER_Q_BAD))):
                raw = projected(stage, pins(axes, sign), extra)
                values[mode] = len(raw)
                values[mode + "_example"] = hex(raw[min(raw)]) if raw else None
            panels[sign] = values
        require(all(panels[signs[0]][key] == panels[signs[1]][key] for key in ("raw", "forbid_R", "forbid_Q")),
                "signed control counts differ")
        signed[name] = panels
    s = signs[0]
    immediate = signed["immediate"][s]["raw"] > 0 and signed["immediate"][s]["forbid_R"] == 0
    deep = (all(signed[name][s]["raw"] == 0 for name in ("M", "K"))
            and all(signed[name][s]["raw"] > 0 and signed[name][s]["forbid_R"] == 0
                    and signed[name][s]["forbid_Q"] == 0 for name in ("MK", "D", "J")))
    require(all(a.keys() == b.keys() for a, b in cohorts.values()), "a registered calibration sibling is absent")
    return {"kind": "fixed-stage offered knot" if fixed else "freely drawn", "group": group,
            "birth": age, "knot": births[-1], "stage_sha256": digest(after),
            "target": axes, "lost": signs, "siblings_per_sign": len(cohorts[s][0]),
            "immediate_exclusive": immediate, "ancestral_exclusive": deep, "signed_raw_and_reinstated_counts": signed}


def controls(refs):
    base, parent = older_inputs(refs)
    lookups = {g: archived(OLD_FURTHER, "-E001_two_tests", f"physical/group-{g}.json", SEAL_OLD_SUFFIX, refs) for g in (0, 2)}
    issued = archived(OLD72, "-E001_offers", "scan.json.gz", SEAL72, refs)
    winner = issued["winner"]
    require(winner["rank"] == issued["bound"] == 134 and tuple(winner["knot"]) == (9, 15, 46)
            and tuple(winner["payer"]) == (15, 46), "wrong fixed-stage comparison")
    cases = [(0, 60, (0, 3, 38, 15), 2, ("0010", "1101"), False),
             (2, 55, (35, 3, 32, 15), 0, ("0010", "1101"), False),
             (2, 101, (0, 3, 32, 46), 3, ("0011", "1100"), False),
             (2, 72, (0, 3, 32, 46), 3, ("0011", "1100"), True)]
    found = [older_case(base, parent, lookups[g], g, age, axes, pos, signs, fixed)
             for g, age, axes, pos, signs, fixed in cases]
    require([(r["immediate_exclusive"], r["ancestral_exclusive"], r["siblings_per_sign"]) for r in found]
            == [(False, True, 14), (False, False, 28), (True, False, 18), (True, True, 36)],
            "calibration does not resolve both kinds of dependence")
    return found


def run():
    refs = {}
    base, births, event = source_inputs(refs)
    before, after = base + births[:-1], base + births
    cohorts = same_input(before, after, R, 2, R_BAD)
    tables = [full_table(s, R) for s in (before, after)]
    require(tables[0] == list(WORDS) and sorted(set(WORDS) - set(tables[1])) == list(R_BAD)
            and all(len({w[:j] + w[j + 1:] for w in tables[1]}) == 8 for j in range(4)),
            "birth 99 is not the registered 16-to-14 case")
    histories = rosters(base, births, cut_indices(base, 99, 18, 22, 4, 13))
    implications = source_implications(histories)
    for name, count in (("intact", 0), ("immediate", 34), ("M", 0), ("K", 0), ("MK", 17), ("D", 6), ("J", 2)):
        require(all(len(r["R_support_originals"]) == count for r in implications[name].values()), "source original count differs")
    return {"scope": "sealed historical parent through b99 and four named archived controls on the other donor",
            "donor_laws": len(base), "donor_sha256": digest(base), "source_event": event,
            "R": R, "R_bad": R_BAD, "Q": Q, "Q_bad": Q_BAD, "before_R": tables[0], "after_R": tables[1],
            "source_implications": implications, "source_siblings": sparse_flips(before, after, cohorts),
            "archived_controls": controls(refs), "inputs": refs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="create the deterministic historical calibration receipt")
    args = parser.parse_args()
    result = run()
    encoding = json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n"
    if args.write:
        receipt = HERE / "source.json"
        if receipt.exists():
            require(receipt.read_text() == encoding, "existing calibration receipt differs")
        else:
            receipt.write_text(encoding)
    print(json.dumps({"siblings": {w: {k: n for k, n in r.items() if isinstance(n, int)}
                                  for w, r in result["source_siblings"].items()},
                      "older": [[p["birth"], p["immediate_exclusive"], p["ancestral_exclusive"]]
                                for p in result["archived_controls"]]}))

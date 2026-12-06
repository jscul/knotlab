"""Reconstruct the registered two-pair reading and its signed interventions."""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from time import process_time
import gzip
import json
import os
import subprocess
import sys

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT / "research/GROWN-LOWER-SUPPLY-20261206-001D/referee"
CASE = "GROWN-LOWER-SUPPLY-20261206-001D"
PACK = ROOT / "artifacts" / CASE / (CASE + "-E001_older_words/paid_native/stream-0-thinned-35270-458129.json.gz")
FORMATION = ROOT / "artifacts/GROWN-LOWER-SUPPLY-20261206-001B/GROWN-LOWER-SUPPLY-20261206-001B-E001_size_and_supply/growth-0.json"
sys.path.insert(0, str(PREVIOUS))
import paid_winner as older


def cnf(stage):
    return [[s * (v + 1) for v in row] for row in stage for s in (1, -1)]


def pins(names, values):
    return [(v + 1) * (1 if int(b) else -1) for v, b in zip(names, values, strict=True)]


def original_pins(state, n):
    return pins(range(n), [(state >> v) & 1 for v in range(n)])


def char(state, names):
    return "".join(str((state >> v) & 1) for v in names)


def admitted(state, stage):
    return all(0 < sum((state >> v) & 1 for v in row) < 3 for row in stage)


def face_clauses(parent):
    return [[-p for p in pins(parent["axes"], s)] for s in parent["losses"]]


def word_states(stage, assumptions, extra_clauses=()):
    with Cadical195(bootstrap_with=cnf(stage) + list(extra_clauses)) as solver:
        if not solver.solve(assumptions=assumptions):
            return None
        state = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
        assert admitted(state, stage)
        assert all(((state >> (abs(lit)-1)) & 1) == (lit > 0) for lit in assumptions)
        return state


def on_complete_original(n, stages_and_pins):
    """One complete original, with separate freely chosen upper assignments per copy."""
    joint = []
    for copy, (stage, fixed) in enumerate(stages_and_pins):
        def rename(lit):
            v = abs(lit) - 1
            raw = 1 + v + (copy * 256 if v >= n else 0)
            return raw if lit > 0 else -raw
        joint.extend([[rename(lit) for lit in row] for row in cnf(stage)])
        joint.extend([[rename(lit)] for lit in fixed])
    with Cadical195(bootstrap_with=joint) as board:
        if not board.solve():
            return None
        high = {v for v in board.get_model() if v > 0}
        common = sum(1 << v for v in range(n) if v + 1 in high)
        witnesses = []
        for copy, (stage, fixed) in enumerate(stages_and_pins):
            state = common
            for v in {v for k in stage for v in k if v >= n}:
                if v + 1 + copy * 256 in high:
                    state |= 1 << v
            assert admitted(state, stage) and all(((state >> (abs(x)-1)) & 1) == (x > 0) for x in fixed)
            witnesses.append(hex(state))
        return {"all_originals": hex(common), "states": witnesses}


def complement(word):
    return "".join("0" if x == "1" else "1" for x in word)


def words(n):
    return (format(i, f"0{n}b") for i in range(1 << n))


@lru_cache(maxsize=2048)
def table(stage, axes):
    seen = {v for row in stage for v in row}
    assert set(axes) <= seen
    with Cadical195(bootstrap_with=cnf(stage)) as board:
        return tuple(w for w in words(len(axes)) if not board.solve(assumptions=pins(axes, w)))


def signs_class(holes, n, chronological=()):
    """Canonical orbit for at most two antipodal pairs; retain arity even if full."""
    absent = set(holes)
    assert {complement(w) for w in absent} == absent
    reps = sorted(w for w in holes if w[0] == "0")
    single_deletions = []
    for j in range(n):
        forbidden = {w[:j]+w[j+1:] for w in absent if w[:j]+complement(w[j])+w[j+1:] in absent}
        single_deletions.append((1 << (n-1)) - len(forbidden))
    result = {"arity": n, "missing": list(holes), "allowed": (1 << n)-len(holes),
              "coordinate_deletion_counts": single_deletions}
    if len(reps) == 1:
        w = reps[0]
        result.update(independent_sign_class=[n, 1], global_sign_class=[n, 1, min(w.count("1"), w.count("0"))])
    elif len(reps) == 2:
        d = sum(a != b for a, b in zip(*reps, strict=True))
        def types(pair):
            count = Counter(zip(*pair, strict=True))
            return tuple(count[v] for v in product("01", repeat=2))
        def global_key(orders):
            return min(types(pair) for x, y in orders for pair in product((x, complement(x)), (y, complement(y))))
        result.update(independent_sign_class=[n, 2, min(d, n-d)],
                      global_sign_column_counts=global_key(permutations(reps)))
        if chronological:
            result["global_sign_column_counts_in_age_order"] = global_key([chronological])
    return result


def canonical(axes, holes):
    names = ["v" + str(v) for v in axes]
    forbidden = [" ".join(("-" if c == "1" else "")+v for v, c in zip(names, w, strict=True)) for w in holes]
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools"))
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", ";".join(forbidden),
               "--loops", *names[:-1], "--contact", names[-1], "--json"]
    checked = json.loads(subprocess.check_output(command, env=env, cwd=ROOT))
    allowed = checked.pop("allowed")
    assert len(allowed) == (1 << len(axes))-len(holes)
    assert checked["is_knot"] and checked["minimum_width"] == len(axes)
    return checked


def physical_prefixes(base, tape):
    prefixes = [base]
    donors = []
    for payer, third, fresh in tape:
        stage = prefixes[-1]
        active = {v for r in stage for v in r}
        assert (third == 1+max(active)) if fresh else (third in active)
        candidates = [i for i, row in enumerate(stage) if set(payer) <= set(row)]
        row = tuple(sorted((*payer, third)))
        assert candidates and row not in stage and len(set(row)) == 3
        donors.append({"indices": candidates, "rows": [stage[i] for i in candidates]})
        prefixes.append(stage + (row,))
    return prefixes, donors


def endpoint_products(stage, fixed, names):
    return [w for w in words(len(names)) if word_states(stage, fixed + pins(names, w)) is not None]


def cut_reading(axes, stage, own, opposite, oriented, readouts):
    fixed = pins(axes, oriented)
    actual = word_states(stage, fixed)
    if actual is None:
        return {"returns": False}
    events = endpoint_products(stage, fixed, readouts)
    own_held = word_states(stage, fixed, face_clauses(own))
    opposite_held = word_states(stage, fixed, face_clauses(opposite))
    return {"returns": True, "state": hex(actual), "complete_original": hex(actual & ((1 << 81)-1)),
            "values_on_9_87_94": events,
            "own_projected_reading_reinstalled_still_returns": own_held is not None,
            "opposite_projected_reading_reinstalled_still_returns": opposite_held is not None}


def preclose_forks(base, tape, cuts, paid, real, axes):
    """Compare each paid true/fresh source arm at the prefix just after the 95 preparation."""
    all_rows = {}
    for label, (lower, birth) in cuts.items():
        fork = paid["earlier_forks"][label]
        start = base[:lower] + base[lower+1:] if lower is not None else real[birth-1]
        stages = start
        for row in fork["sponsors"]:
            stages += (tuple(row["knot"]),)
        scope = tuple(fork["encoded_axes"])
        found = {}
        for arm, item in fork["arms"].items():
            trace = item["trace"]
            assert trace[-1]["birth"] == len(tape) and trace[-2]["birth"] == len(tape)-1
            stage = stages + tuple(tuple(k["knot"]) for k in trace[:-1])
            removed = base[lower] if lower is not None else real[birth][-1]
            reference = real[-2] if arm == "true" else tuple(k for k in real[-2] if k != removed)
            measured = table(stage, scope)
            assert measured == table(reference, axes)
            found[arm] = {"forbidden_at_preparation": measured,
                          "sha256": sha256(bytes(w not in measured for w in words(len(scope)))).hexdigest()}
        all_rows[label] = found
    return all_rows


def main():
    start = process_time()
    packed = PACK.read_bytes()
    source = json.loads(gzip.decompress(packed))
    fraw = FORMATION.read_bytes()
    history = json.loads(fraw)
    authenticated = source["source_receipt"]
    assert sha256(fraw).hexdigest() == authenticated["sha256"]
    measured, = [x for x in history["snapshots"] if "thinned" in x["target_sizes"]]
    base = tuple(map(tuple, measured["roster"]))
    assert older.digest(base) == source["base_sha256"] == measured["physical_roster_sha256"]
    physical = history["all_retained_raw_knots"]
    where = [physical.index(list(row)) for row in base]
    assert where == sorted(set(where)) and len(base) == 170
    n = source["n"]
    assert n == 81 and measured["physical_name_for_original_index"] == list(range(n))
    winner = source["results"][0]["top"]["winner"]
    proposal = winner["proposal"]
    tape = tuple(map(older.canonical, proposal["tape"]))
    axes = tuple(proposal["axes"])
    real, donors = physical_prefixes(base, tape)
    assert len(tape) == 24 and tuple(winner["paid"]["literal"]["intact"]["stage"][-1]) == real[-1][-1]
    assert axes == (0, 8, 14, 15, 17, 21, 22, 27, 29, 34, 95)
    old = table(real[23], axes)
    final = table(real[24], axes)
    new = sorted(set(final) - set(old))
    assert set(old) <= set(final) and len(old) == len(new) == 2 and new == proposal["losses"]
    states = {str(age): signs_class(table(stage, axes[:-1]), len(axes)-1)
              for age, stage in enumerate(real) if age in (0,22,23,24)}
    assert 95 not in {v for k in real[22] for v in k}
    previous = signs_class(old, len(axes))
    after = signs_class(final, len(axes), (old[0], new[0]))
    grades = {"older": previous, "final": after, "new_at_final": signs_class(new, len(axes)),
              "canonical_23": canonical(axes, old), "canonical_24": canonical(axes, final)}
    parents = proposal["parents"]
    parent_tables = []
    for p, reference in zip(parents, winner["both_paid_parents"], strict=True):
        solo = reference["physical_parent"]
        moves = tuple(map(older.canonical, solo["moves"]))
        own_prefix, own_donors = physical_prefixes(base, moves)
        own_axes = tuple(solo["axes"])
        own_holes = table(own_prefix[-1], own_axes)
        physical_holes = table(real[p["mark"]], tuple(p["axes"]))
        assert own_holes == tuple(sorted(p["losses"])) == physical_holes
        parent_group = older.control(n, base, moves, own_axes, reference["signed"], reference["paid"])
        parent_tables.append({"actual_measurements": p["axes"], "actual_mark_age": p["mark"],
                              "standalone_measurements": own_axes, "table": signs_class(own_holes,len(own_axes)),
                              "standalone_donors": own_donors, "standalone_paid": parent_group,
                              "at_22": table(real[22], tuple(p["axes"]))})
    cut_defs = winner["raw"]["interventions"]
    controls = {}
    products = (9, 87, 94)
    for label, (lower, birth) in cut_defs.items():
        culprit = base[lower] if lower is not None else real[birth][-1]
        side, = [j for j, p in enumerate(parents) if (lower in p["cuts"] if lower is not None else birth == p["mark"])]
        frames = {}
        for age, candidates in ((23, old), (24, (*old, *new))):
            arm = tuple(k for k in real[age] if k != culprit)
            assert len(arm) + 1 == len(real[age])
            signed = {}
            for w in candidates:
                c = cut_reading(axes, arm, parents[side], parents[1-side], w, products)
                if c["returns"]:
                    state = int(c["state"],16)
                    assert not admitted(state, (culprit,)) and char(state,axes) == w
                    other = int(w[-1])
                    c["intended_parent_crossed_other_held"] = any(
                        int(x[1+side]) == 1-other and int(x[2-side]) == other for x in c["values_on_9_87_94"])
                    # Older 95 is absent before 23. Share all originals with a real
                    # pre-birth original word, or with the earlier eleven-name word at 24.
                    base_pin = pins(axes[:-1],w[:-1]) if age == 23 else pins(axes,w)
                    c["returned_on_common_complete_original_with_prebirth"] = on_complete_original(
                        n, [(real[age-1], base_pin), (arm, pins(axes,w))])
                signed[w] = c
            for w in candidates:
                assert signed[w]["returns"] == signed[complement(w)]["returns"]
            frames[age] = signed
        controls[label] = {"side": side, "removed": culprit, "age": frames}
    contexts = {}
    for w in (*old, *new):
        z = pins(axes[:-1],w[:-1])
        sibling = w[:-1]+complement(w[-1])
        contexts[w] = {"before_23_binding_operands": endpoint_products(real[22], z, (9,87,94)),
                       "after23_values_of_95": endpoint_products(real[23], z, (95,)),
                       "after24_values_of_95": endpoint_products(real[24], z, (95,)),
                       "at23_grown_output_siblings_on_one_original":
                           on_complete_original(n, [(real[23], pins(axes,w)), (real[23],pins(axes,sibling))]),
                       "pre24_and_post24_sibling_on_one_original":
                           on_complete_original(n, [(real[23], pins(axes,w)), (real[24],pins(axes,sibling))])}
        if w in old:
            required = w[-1] * 2
            assert all(pair[:2] == required for pair in contexts[w]["before_23_binding_operands"])
    upper_price = older.control(n, base, tape, axes, winner["raw"], winner["paid"], parents)
    prep_comparisons = preclose_forks(base, tape, cut_defs, winner["paid"], real, axes)
    return {"receipt": str(PACK.relative_to(ROOT)), "receipt_sha256": sha256(packed).hexdigest(),
            "original": str(FORMATION.relative_to(ROOT)), "original_sha256": sha256(fraw).hexdigest(),
            "original_roster_sha256": source["base_sha256"], "original_retained_births": len(base),
            "upper_offers": tape, "direct_payers_by_age": donors, "ten_original_readings": states, "eleven_name_readings": grades,
            "parent_signed_readings":parent_tables, "complete_original_contexts":contexts, "literal_interventions":controls,
            "matched_earlier_interventions_through_birth_23":prep_comparisons, "top_paid_control_replay":upper_price,
            "elapsed_cpu_seconds":round(process_time()-start,3)}


if __name__ == "__main__":
    result = main()
    (HERE / "result.json").write_text(json.dumps(result,indent=2)+"\n")
    print("Both births and all signed nominated interventions checked", result["elapsed_cpu_seconds"])

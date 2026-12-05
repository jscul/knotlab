"""Check the issued fourth offer only, using its literal clauses and the full ordinary states."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
import os
import subprocess
import sys

from layout import HERE, ROOT, SOURCE, SOURCE_SHA, raw_states
from pre_use import ORIGINAL_MASK, word


AXES = (0, 10, 5, 27)
FIVE = AXES + (30,)
J = (5, 27, 30)
L = (0, 10, 30)
ORIGINALS = (0xbcabc, 0x7f43543)
FAMILY = ROOT / "artifacts/INDIRECT-27-20261205-001/INDIRECT-27-20261205-001-E001_next_birth"


def words(n):
    return {"".join(bits) for bits in product("01", repeat=n)}


def mixed(state, knots):
    return all(len(set(word(state, knot))) == 2 for knot in knots)


def canonical(laws):
    labels = [f"x{v}" for v in AXES]
    cnf = "; ".join(" ".join(f"{sign}x{v}" for v in knot) for knot in laws for sign in ("", "-"))
    if not laws:
        cnf = "x30 -x30"
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf, "--loops", *labels[:3],
               "--contact", labels[3], "--witnesses", "x30", "--erasure", "forgetting", "--json"]
    run = subprocess.run(command, cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
                         check=True, text=True, capture_output=True)
    return {"literal_cnf": cnf, "witness": "x30", "result": json.loads(run.stdout)}


def stage_observation(states, additions):
    full_five = {}
    for s in states:
        full_five.setdefault(word(s, FIVE), hex(s))
    bare = {w for w in words(5) if all(len({w[FIVE.index(i)] for i in knot}) == 2 for knot in additions)}
    assert set(full_five) == bare
    endpoint = {w[:4] for w in full_five}
    proper = {}
    for n in range(1,4):
        for subset in combinations(range(4), n):
            visible = {"".join(w[i] for i in subset) for w in endpoint}
            assert visible == words(n)
            proper[",".join(str(AXES[i]) for i in subset)] = sorted(visible)
    native = canonical(additions)
    report = native["result"]
    assert report["variables"] == [f"x{i}" for i in AXES] and set(report["allowed"]) == endpoint
    assert report["is_knot"] == (len(additions) == 2)
    assert report["loss_on_erasure"] and report["coexistence"]
    return {"real_complete_state_count": len(states), "five_name_word_count": len(full_five),
            "one_complete_real_state_per_allowed_five_name_word": dict(sorted(full_five.items())),
            "four_name_allowed": sorted(endpoint), "four_name_missing": sorted(words(4) - endpoint),
            "all_nonempty_proper_projections": proper, "literal_canonical_check": native}


def paired_witness(grouped, u):
    x = u >> 5 & 1
    a = 1 - x
    assert word(u, (0,10,5)) == str(a) * 2 + str(x)
    states = {k: [s for s in rows if s & ORIGINAL_MASK == u] for k, rows in grouped.items()}
    signed_tables = {k: sorted({word(s, (27,30)) for s in rows}) for k, rows in states.items()}
    actual, = set(signed_tables["both"])
    assert actual == str(a) + str(x)
    post = min(states["both"])
    earlier = post ^ (1 << 27) ^ (1 << 30)
    recovered = post ^ (1 << 27)
    assert earlier in states["only_J"] and earlier not in states["both"]
    assert recovered in states["only_L"] and recovered not in states["both"]
    assert word(earlier, (27,30)) == str(x) + str(a) and word(recovered, (27,30)) == str(x) * 2
    lost_pre = [s for s in states["only_J"] if s >> 27 & 1 == x]
    recovered_cut = [s for s in states["only_L"] if s >> 27 & 1 == x]
    assert min((s ^ t).bit_count() for s in lost_pre for t in states["both"]) == 2
    assert min((s ^ t).bit_count() for s in recovered_cut for t in states["both"]) == 1
    return {"input_hex": hex(u), "0_10_5": word(u,(0,10,5)), "paid_anchor_1_18": word(u,(1,18)),
            "pair_order_27_30": signed_tables, "pre_J_present_losing_state": hex(earlier),
            "post_J_L_surviving_state": hex(post), "post_omit_J_restoring_state": hex(recovered),
            "minimum_pre_lost_to_post_surviving_changed_names": [27,30],
            "minimum_cut_restored_to_intact_post_changed_names": [27]}


def input_census(grouped):
    tables = {}
    for label, states in grouped.items():
        by_u = {}
        for state in states:
            by_u.setdefault(state & ORIGINAL_MASK, set()).add(word(state,(27,30)))
        tables[label] = by_u
    counts = Counter()
    for u, pairs in tables["neither"].items():
        if len(pairs) != 4:
            continue
        x = u >> 5 & 1
        a, b = (u >> i & 1 for i in (0,10))
        if a != b:
            category = "unchanged"
            assert tables["both"][u] == tables["only_J"][u]
        elif a == x:
            category = "only_30_settles"
            assert tables["both"][u] == {str(k) + str(1-x) for k in (0,1)}
        else:
            category = "27_settles_via_30"
            assert tables["both"][u] == {str(1-x) + str(x)}
            assert tables["only_L"][u] == {str(k) + str(x) for k in (0,1)}
        counts[(x, category)] += 1
    assert sum(counts.values()) == 302
    return {str(x): {k: counts[x,k] for k in ("unchanged","only_30_settles","27_settles_via_30")}
            for x in (0,1)}


def check_one_hidden_distinction():
    signs = (set(), {0}, {1}, {0,1})
    detected = [(s,a,b) for s,a,b in product(signs, repeat=3) if s & a and s & b and not s & a & b]
    assert detected == [({0,1}, {0}, {1}), ({0,1}, {1}, {0})]
    s, a, b = {0,1}, {0,2}, {1,2}
    assert s & a and s & b and a & b and not s & a & b


if __name__ == "__main__":
    check_one_hidden_distinction()
    issued = (FAMILY / "result.json").read_bytes()
    assert sha256(issued).hexdigest() == "947a6de43d1b79f50b6d34006b7493853dddc33a0200cc30e45f14dee9a3fd25"
    winner = json.loads(issued)["witness"]
    assert winner["rank"] == 4 and tuple(winner["knot"]) == L
    assert tuple(winner["orientation"]) == (1,18)
    source = SOURCE.read_bytes()
    assert sha256(source).hexdigest() == SOURCE_SHA
    d = json.loads(source)
    p24 = raw_states(d["base"] + d["births"])
    labels = {"neither": [], "only_J": [J], "only_L": [L], "both": [J,L]}
    grouped = {k: [s for s in p24 if mixed(s, laws)] for k,laws in labels.items()}
    r = {"earlier_J": J, "issued_later_L": L, "four_name_order": AXES, "five_name_order": FIVE,
         "stages": {k: stage_observation(grouped[k], laws) for k,laws in labels.items()},
         "first_registered_signed_inputs": [paired_witness(grouped,u) for u in ORIGINALS],
         "all_302_inputs_classified_by_earlier_0_10_5": input_census(grouped)}
    data = json.dumps(r, indent=2) + "\n"
    p = HERE / "endpoint.json"
    if p.exists():
        assert p.read_text() == data
    else:
        p.write_text(data)
    print(sha256(data.encode()).hexdigest())

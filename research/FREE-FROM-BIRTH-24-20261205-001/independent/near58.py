"""Check the reported stream-6 near miss and its paid signed states."""

from collections import defaultdict

from fixed383 import MARK, fixed, locator, read_at, require, save
from intermediate381 import ANCESTORS, Ancestry, eligible_panels
from paired_reader import cut_rosters, independent_loss
from payment381 import exact_paid_read
from relations370 import Project, held, mask, word
from transfer381 import ORIGINALS, complete_input_classes


SEAL = "c35ee4534c1badeaa9ecb8d5e8bd1fcae1f826d7"
GROUP, AGE, K = 6, 58, 46


def exact_original_routes(roster, axes, signs, q, missing):
    report = {}
    original_mask = mask(ORIGINALS)
    for local in signs:
        groups = defaultdict(list)
        with Project(roster) as query:
            while (state := query.obtain(axes, local)) is not None:
                u = state & original_mask
                original = word(u, ORIGINALS)
                q_word = word(u, q)
                groups["forbidden_Q" if q_word in missing else "allowed_Q"].append(u)
                query.sat.add_clause([-p for p in held(ORIGINALS, original)])
        report[local] = {label: list(map(hex, sorted(groups[label]))) for label in ("forbidden_Q", "allowed_Q")}
    return report


def measure():
    root = fixed()
    base, source = root["base"], root["source"]
    saved = read_at(SEAL, locator("N", GROUP))
    reached = root["births"] + tuple(map(tuple, saved["births"][:AGE - MARK]))
    payers = root["payers"] + tuple(tuple(x["held_pair"]) for x in saved["accepted_events"][:AGE - MARK])
    require(reached[AGE - 1] == (6, 15, 44) and payers[AGE - 1] == (6, 15)
            and reached[K - 1] == (4, 13, 29) and payers[K - 1] == (13, 29), "The sealed near miss uses a different actual payer or source")
    payment = Ancestry(base, reached[:MARK], source, root["roots"])
    for i, (law, payer) in enumerate(zip(reached[MARK:], payers[MARK:], strict=True), MARK + 1):
        row = payment.retain(i, law, payer, first_K=i == K)
    require(all(row["selected_comparisons"][arm]["drew_actual"] for arm in ANCESTORS),
            "A paid near-miss branch lacks the physical payer at birth 58")
    repeated = {"birth": K, "knot": reached[K - 1]}
    pre, post = base + reached[:-1], base + reached
    panel, = [r for r in eligible_panels(pre, reached[-1], source["axes"]) if r["axes"] == (3, 4, 44, 25)]
    signs = ("0110", "1001")
    require(panel["losses"] == signs and panel["canonical"], "The archived near miss changes its ordered complementary loss")
    exact = independent_loss(base, reached, AGE, source, repeated, panel, signs[0])
    cohorts = complete_input_classes(pre, post, panel["axes"], signs, panel["slot"], None)
    require(all(r["counts"] == {"same": 12} for r in cohorts.values()), "The exact signed original set differs")
    arms = {k: v.arm for k, v in payment.selected().items()}
    q, bad = source["axes"], source["forbidden"]
    paid_rows = exact_paid_read(arms, panel["axes"], signs, {"open": None, "Q": (q, bad)})
    cuts = cut_rosters(base, reached, AGE, source, repeated)
    restored = {k: exact_original_routes(roster, panel["axes"], signs, q, bad) for k, (roster, _) in cuts.items()}
    for k in restored:
        pane = paid_rows[k]["results"]
        require({w for w in signs if any(restored[k][w].values())} == set(pane["open"]["possible"])
                and {w for w in signs if restored[k][w]["allowed_Q"]} == set(pane["Q"]["possible"]),
                "The exact full-original restored sets differ from the funded same-payer projection")
    require(not exact["raw_full_direct"] and all(exact["cuts"][k]["exclusive_via_Q"] for k in ("omit_D", "omit_J"))
            and all(restored[k][w]["allowed_Q"] for k in ("omit_K", "omit_M_K") for w in signs)
            and all(not restored["omit_K"][w]["forbidden_Q"] for w in signs),
            "The independently verified near case loses its distinctive K-bypass obstruction")
    q_liveness = {}
    for i in (93, 94):
        extension = root["births"] + tuple(map(tuple, saved["births"][:i - MARK]))
        checks = {}
        for k, (roster, _) in cut_rosters(base, extension, i, source, repeated).items():
            with Project(roster) as query:
                checks[k] = {w: (hex(s) if (s := query.obtain(q, w)) is not None else None) for w in bad}
        q_liveness[i] = {"accepted_knot": extension[-1], "literal_Q": checks}
    require(all(all(q_liveness[93]["literal_Q"][k].values()) and not any(q_liveness[94]["literal_Q"][k].values())
                for k in ("omit_M_K", "omit_J")), "The two literal source closures differ from the archived boundary")
    require(reached[24] == (8, 28, 30), "The first incidence has a different fresh third")
    first_roster = base + reached[:25]
    first_incidence = {}
    for cut, n, desired in (("omit_M", MARK, ("1", "0")), ("omit_J", 20, ("01", "01"))):
        i = len(base) + n - 1
        reduced = first_roster[:i] + first_roster[i + 1:]
        first_incidence[cut] = {}
        with Project(reduced) as solver:
            for s, expected in zip(bad, desired, strict=True):
                states = {bit: hex(x) for bit in "01" if (x := solver.obtain((30,), bit, held(q, s))) is not None}
                require("".join(states) == expected, "The fresh third does not have the recorded signed asymmetry")
                first_incidence[cut][s] = states
    return {"seal": SEAL, "group": GROUP, "birth": AGE, "K": repeated, "ordered_loss": panel, "exact_lost_inputs": cohorts,
            "both_signs_restored_exact_originals": restored, "paid_signed_comparisons": paid_rows, "paid_at_58": row,
            "D_request_by_58": payment.request, "literal_Q_closure_checks": q_liveness, "first_28_incidence_b25_value_of_30": first_incidence}


if __name__ == "__main__":
    r = measure()
    print(save("near58_refereed.json", r))
    print({label: {w: {k: len(v) for k, v in p.items()} for w, p in rows.items()}
           for label, rows in r["both_signs_restored_exact_originals"].items()})

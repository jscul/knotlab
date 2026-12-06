"""Calibrate the closed first birth-66 witness and the elementary series reduction."""

from functools import cache
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
I = "GROWN-RECURSION-20261205-001I"
I_SEAL = "f65c305929f2dd6817129c06769202d6f6cff8ac"
I_REFEREE = "b97c22714f"
START = 66
AXES = (45, 48, 44, 46)
RETAINED = (45, 44, 46)
SIGNS = ("0000", "1111")
sys.path.insert(0, str(ROOT / "research" / I / "independent"))

from source398 import ROUTES as PREVIOUS, W, fixed_source_returns, fresh_status, opening, translated
from chronology370 import names
from origin387 import origin
from payment381 import audit_layout, matched_N
from relations370 import Project, digest, read_at, require
from replay379 import native
from replay385 import equal
from retained_originals import Comparison, gate
from score398 import exact_payments


ROUTES = {"omit_66": "R66"} | PREVIOUS


def save(filename, document, *, zipped=False):
    options = {"separators": (",", ":")} if zipped else {"indent": 2}
    raw = (json.dumps(document, **options) + "\n").encode()
    data = gzip.compress(raw, mtime=0) if zipped else raw
    (HERE / filename).write_bytes(data)
    return sha256(data).hexdigest()


@cache
def archived_source():
    source = opening()
    saved = read_at(I_SEAL, f"artifacts/{I}/{I}-E001_next_grown/census.json.gz")
    assessed = read_at(I_REFEREE, f"research/{I}/independent/census66_referee.json.gz")
    bye, pay_intro, pay_final = ((1, 47, 48), (1, 47), (47, 48))
    law = (44, 47, 48)
    group, = (t for t in saved["all_donors"] if t["introduction"]["offer"]["held_pair"] == list(pay_intro))
    selected, = (t for t in group["witnesses"] if t["offer"]["knot"] == list(law))
    independent = assessed["qualified"][0]
    equal((group["rank"], independent["physical_laws"], selected["observed_draw"], independent["observed_draw"], independent["intro_rank"]),
          (22, (bye, law), False, False, 22), "the first fully paid birth-66 witness, explicitly enumerated")
    proposed, arms, prep, _ = fresh_status(source, pay_intro, crosscheck_all=True)
    require(proposed == bye and all(x["passes"] for x in prep.values()), "A fresh registered b65 does not pass every prior whole-stage gate")
    before = source["stage"] + (bye,)
    actual = before + (law,)
    final, checked = exact_payments(arms, START, law, pay_final)
    require(all(x["passes"] for x in checked.values()) and digest(actual) == selected["offer"]["stage_sha256"], "One of the twenty inherited histories fails at b66")
    for name in final:
        official = selected["closing_payments"][name]
        require(official["specified_payer_used"] and official["gate"]["ordered_stage_sha256"] == digest(final[name].arm.paid),
                "An issued through-66 comparator uses a substitute payer or a different ordered roster")
    source0 = origin()
    additional, audit = matched_N(before, law, pay_final, source0["source"], source0["repeated"], AXES)
    check = audit["first_success"]
    require(additional is not None and check["rank"] == 2 and tuple(check["anchors"]) == (0, 10) and check["actual_third"] == 44
            and audit["attempts"][0]["anchors"] == (0, 2) and not audit["attempts"][0]["written"][0]["passes"],
            "The seeded local true/neutral chronology uses a different first lawful anchor or misses the earlier refusal")
    final |= {label: Comparison(additional[original]) for label, original in
              (("omit_66", "omit_N"), ("fresh_true_66", "fresh_true"), ("fresh_null_66", "fresh_null"))}
    require(len(final) == 23 and len(names(actual)) == 49, "There should be twenty inherited and three genuinely prepared local source roles")
    controls = {label: audit_layout(context.arm) for label, context in final.items()}
    with Project(actual) as p:
        allowed = p.table(AXES)
    equal((len(allowed), sorted(set(f"{i:04b}" for i in range(16)) - allowed.keys())), (14, SIGNS), "the starting four-grown reading's exact free-to-fourteen loss")
    native(AXES, allowed, 1)
    mapping = {s: {"R66": s, **source["configuration"]["alignment"][w]} for s, w in zip(SIGNS, source["configuration"]["words"], strict=True)}
    relations = source["configuration"]["axes"] | {"R66": AXES}
    exact = independent["fully_checked_closing"]["panels"][0]["signed"]
    signed = {w: {"intact_old_originals": detail["intact_siblings"]["cohort"],
                  "all_old_originals_survive": detail["intact_siblings"]["all_survive"],
                  "earlier_exact_restorations": {k: v["count"] for k, v in detail["restorations"].items()}} for w, detail in exact.items()}
    return {"base_size": len(source["base"]), "source_65": before, "stage": actual,
            "source_digest": digest(actual), "arms": final, "axes": relations, "alignment": mapping,
            "initial_gate_and_projection": controls, "newest_private_preparation": audit, "archived_signed_source": signed,
            "closing_offer": selected["offer"], "source_ref": {"science_commit": I_SEAL, "referee_commit": I_REFEREE, "archived_paid_spelling_rank": 22}}


def transition(a, y):
    return tuple(tuple(int(len({a, p, q}) == len({y, p, q}) == 2) for q in (0, 1)) for p in (0, 1))


def compose(left, right):
    return tuple(tuple(int(any(left[i][k] and right[k][j] for k in (0, 1))) for j in (0, 1)) for i in (0, 1))


def matrix_certificate():
    identity = ((1, 0), (0, 1))
    distinct, checked = set(), []
    for a, odd, even in product((0, 1), repeat=3):
        for parity in range(2):
            operators = tuple(transition(a, y) for y in ((odd, even) if parity == 0 else (even, odd)))
            period = compose(*operators)
            require(compose(period, period) == period, "One fixed-core pair of transitions is not Boolean-idempotent")
            distinct.add(period)
            step, earlier = identity, {}
            for n in range(1, 11):
                step = compose(step, operators[(n - 1) % 2])
                earlier[n] = step
                if n >= 4:
                    require(earlier[2 + n % 2] == step, "Length shortening changes one exact endpoint relation")
            checked.append({"persistent_anchor": a, "odd_partner": odd, "even_partner": even, "initial_schedule_parity": parity,
                            "period": period, "two_steps": earlier[2], "three_steps": earlier[3]})
    require(len(distinct) == 4, "The Boolean period classification is incomplete")
    return {"verified_anchor_cases": checked, "distinct_period_products": sorted(distinct), "checks_through_steps": 10,
            "fixed_core_assumption": "The two ordinary anchor values and schedule parity are unchanged across each contracted stretch"}


if __name__ == "__main__":
    began = perf_counter()
    prepared = archived_source()
    content = {k: value for k, value in prepared.items() if k != "arms"}
    content["base_case_hours"] = 0
    content["runtime_seconds"] = round(perf_counter() - began, 3)
    box = {"archived_source_only": content, "boolean_transition_check": matrix_certificate(), "new_draws": 0}
    print(save("closed_source405.json.gz", box, zipped=True))
    print(content["source_digest"], len(prepared["arms"]), content["runtime_seconds"])

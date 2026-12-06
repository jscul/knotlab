"""Seal exact A sign survivors and send only those physical parents to C's controls."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from zero_step_job import HERE, OUT, PLAN, ROOT, enforce, input_certificate, load_case, search, strong_refusal, write_output
from zero_step_sign_menu import whole_sign_menu
from role_menu import Branch


ORDER = (1, 3)


def prepare(output):
    plan_bytes = PLAN.read_bytes()
    plan = json.loads(plan_bytes)
    all_cases = []
    for ordinal in ORDER:
        row = plan["cases"][ordinal-1]
        doc, binding = input_certificate(ROOT / row["path"], row["sha256"])
        n, base, candidates = search.enrollment(doc)
        parents, _, _ = load_case(candidates[0], n, base)
        side, = (i for i, p in enumerate(parents) if p.family == "A")
        accepted = []
        grade = whole_sign_menu(n, base, parents[side], accepted=accepted)
        earlier = OUT / f"zero_step_{ordinal:02d}_full_sign.json.gz"
        old = json.loads(gzip.decompress(earlier.read_bytes()))["parent_sign_sweeps"][0]
        enforce(all(grade[k] == old[k] for k in ("counts", "role_menu_sha256", "source_parent_id")) and len(accepted) == 20,
                "The frozen list differs from the first exact semantic sweep")
        all_cases.append({"ordinal": ordinal, "case_id": row["case_id"], "source": binding, "A_side": side,
                          "signed_compatible_A_spellings": [asdict(b) for b in accepted], "complete_raw_sign_sweep": grade,
                          "prior_unchanged_C_cap_sha256": sha256((OUT / f'zero_step_{ordinal:02d}.json.gz').read_bytes()).hexdigest()})
    sealed = {"docket_sha256": sha256(plan_bytes).hexdigest(),
              "filter_method_sha256": sha256((HERE / 'zero_step_sign_menu.py').read_bytes()).hexdigest(),
              "role_menu_sha256": sha256(Path(search.__file__).with_name('role_menu.py').read_bytes()).hexdigest(),
              "method_and_bounds_sha256": sha256((HERE / 'zero_step_ac_tail.md').read_bytes()).hexdigest(),
              "control_limits": {"A_parent_paid": 20, "C_parent_paid": 16, "top_raw": 4096, "top_paid": 8},
              "order": ORDER, "cases": all_cases}
    print(json.dumps({"sha256": write_output(output, sealed), "counts": [(x['ordinal'], len(x['signed_compatible_A_spellings'])) for x in all_cases]}))


def tuples(value):
    return tuple(tuples(x) for x in value) if isinstance(value, list) else value


def check_A(n, base, candidates, cached_paid):
    counts = Counter()
    tested = []
    kept = []
    for rank, branch in enumerate(candidates, 1):
        cut_list = {f"lower_{i}": (i, None) for i in branch.cuts}
        cut_list.update((f"birth_{i}", (None, i)) for i in branch.ancestors)
        cheap = search.cheap_roles(base, branch.moves, cut_list)
        detail = {"case": rank, "chronological_tape": branch.moves}
        if cheap:
            stage = "payer_or_fresh_gate_refused"
            evidence = cheap
        else:
            raw = search.parent_raw(n, base, branch)
            enforce(raw.get("stage") != "parent_output_sign", "A certified sign survivor fails the unfiltered sign test")
            if not raw["passes"]:
                stage = raw["stage"]
                evidence = raw
            else:
                counts["used_paid_budget"] += 1
                paid = cached_paid(branch, tuple(raw["interventions"].items()), json.dumps(raw["signs"], sort_keys=True))
                if not paid["passes"]:
                    stage = paid["stage"]
                    evidence = search.summarize_refusal(paid)
                else:
                    stage = "fully_controlled_A"
                    evidence = {"signs": raw["signs"], "replay": paid}
                    kept.append((branch, raw, paid))
        counts[stage] += 1
        tested.append(detail | {"stage": stage, "receipt": evidence})
    enforce(len(candidates) == len(tested) == 20 and counts["used_paid_budget"] <= 20, "The A filter plan missed a case")
    return tuple(kept), {"complete": True, "counts": counts, "signed_candidates": tested}


def replay(ordinal, enrolled, enrolled_sha, output):
    blob = enrolled.read_bytes()
    enforce(sha256(blob).hexdigest() == enrolled_sha, "The frozen sign-survivor roster changed")
    fixed = json.loads(gzip.decompress(blob))
    enforce(tuple(fixed["order"]) == ORDER and fixed["docket_sha256"] == sha256(PLAN.read_bytes()).hexdigest()
            and fixed["role_menu_sha256"] == sha256(Path(search.__file__).with_name('role_menu.py').read_bytes()).hexdigest()
            and fixed["method_and_bounds_sha256"] == sha256((HERE / 'zero_step_ac_tail.md').read_bytes()).hexdigest(), "The paid grammar or plan changed")
    if ordinal == 3:
        prior = OUT / "zero_step_01_ac_tail.json.gz"
        earlier = json.loads(gzip.decompress(prior.read_bytes()))
        enforce(not earlier["paid_top"] and earlier["sealed_clipped_sign_menu_sha256"] == enrolled_sha, "Do not pass a zero-step paid winner")
    row = json.loads(PLAN.read_bytes())["cases"][ordinal-1]
    scope = next(x for x in fixed["cases"] if x["ordinal"] == ordinal)
    selected = tuple(Branch(**{k: tuples(v) for k, v in x.items()}) for x in scope["signed_compatible_A_spellings"])
    starting = perf_counter()
    doc, source = input_certificate(ROOT / row["path"], row["sha256"])
    n, base, candidates = search.enrollment(doc)
    case, = candidates
    roles, measured, _ = load_case(case, n, base)

    @lru_cache(maxsize=20)
    def cached_paid(branch, interventions, models):
        return search.controls(n, base, branch.moves, branch.axes, json.loads(models), dict(interventions))

    A, grade_A = check_A(n, base, selected, cached_paid)
    result = {"ordinal": ordinal, "case_id": row["case_id"], "source": source, "unreversed_seven": strong_refusal(row),
              "sealed_clipped_sign_menu_sha256": enrolled_sha, "A": grade_A, "paid_top": False, "new_growth_draws": 0}
    if not A:
        result.update(outcome="exact_no_fully_controlled_A_parent", all_registered_spellings_settled=True)
    else:
        side_A = scope["A_side"]
        C, grade_C = search.parent_trials(n, base, roles[1-side_A], cached_paid)
        result["C"] = grade_C
        if not C:
            result.update(outcome="no_fully_controlled_C_in_bound", all_registered_spellings_settled=grade_C["menu_complete"])
        else:
            both = (A, C) if side_A == 0 else (C, A)
            top = search.top_trials(n, base, both, measured, case["shared_public"], roles[0].held_sign)
            result.update(outcome="paid_top" if top["winner"] else "no_paid_top_in_bound", paid_top=bool(top["winner"]),
                          top=top, all_registered_spellings_settled=not top["winner"] and grade_C["menu_complete"] and top["menu_complete"])
    result["seconds"] = perf_counter()-starting
    digest = write_output(output, result)
    print(json.dumps({"case": ordinal, "outcome": result["outcome"], "paid_top": result["paid_top"],
                      "counts": grade_A["counts"], "seconds": result["seconds"], "sha256": digest}))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--prepare", action="store_true")
    cli.add_argument("--case", type=int, choices=ORDER)
    cli.add_argument("--enrollment", type=Path)
    cli.add_argument("--enrollment-sha256")
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    if args.prepare:
        enforce(args.case is None, "Preparation cannot run the paid test")
        prepare(args.output)
    else:
        enforce(args.case is not None and args.enrollment and args.enrollment_sha256, "The paid continuation needs the sealed enrollment")
        replay(args.case, args.enrollment, args.enrollment_sha256, args.output)

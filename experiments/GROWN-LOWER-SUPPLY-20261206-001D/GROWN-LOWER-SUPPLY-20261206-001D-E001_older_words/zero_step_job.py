"""Apply the fixed C paid comparison to the 42 sampled zero-step spellings."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical153, Minisat22

from paid_native import assess, input_certificate, search, write_output
from role_menu import load_case


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN = HERE / "zero_step_plan.json"
TICKET = HERE.parent.name
OUT = ROOT / "artifacts" / TICKET / HERE.name / "paid_zero"
OPTIONS = {}


def enforce(condition, detail):
    if not condition:
        raise ValueError(detail)


def clauses(base):
    return [[side*(v+1) for v in row] for row in base for side in (1, -1)]


def pins(axes, word):
    return tuple((v+1) if word >> i & 1 else -(v+1) for i, v in enumerate(axes))


def lossy_word(base, axes, extra=()):
    """Sweep a proper projection, checking every negative certificate in two solvers."""
    formula = clauses(base) + list(extra)
    with Cadical153(bootstrap_with=formula) as board:
        for word in range(1 << (len(axes)-1)):
            values = pins(axes, word)
            if board.solve(assumptions=list(values)):
                continue
            core = list(board.get_core() or values)
            for p in tuple(core):
                trial = [v for v in core if v != p]
                if not board.solve(assumptions=trial):
                    core = trial
            with Minisat22(bootstrap_with=formula) as other:
                enforce(all(not other.solve(assumptions=[sign*v for v in core]) for sign in (1, -1)),
                        "The independent solver found an extension for the exact family refusal")
            return {"axes": axes, "word": tuple((word >> i) & 1 for i in range(len(axes))),
                    "forbidden_pins": [(abs(v)-1, int(v > 0)) for v in sorted(core, key=abs)]}
    return None


def whole_family_refusal(base, parents, kept):
    orphan = search.unavailable_root_payer(base, parents)
    if orphan:
        return {"outcome": "all_parent_spellings_lose_their_initial_payer_in_one_lower_cut", "evidence": orphan}
    measured = set(kept)
    forbidden = []
    for side, source in enumerate(parents):
        if source.family != "A":
            continue
        old_axes = tuple(v for v, _ in source.old_pins)
        for forgotten in old_axes:
            proper = tuple(v for v in old_axes if v != forgotten)
            if set(proper) <= measured:
                continue  # A subprojection of the already certified full new original panel.
            absent = lossy_word(base, proper)
            if absent:
                return {"outcome": "all_A_spellings_have_an_older_improper_parent_projection", "parent_side": side,
                        "forgotten_old_original": forgotten, "older_axes": old_axes, "evidence": absent}
        reject = [-(v+1) if b else v+1 for v, b in source.old_pins]
        forbidden.extend((reject, [-v for v in reject]))
    if forbidden:
        old_reimposed = lossy_word(base, tuple(sorted(kept)), forbidden)
        if old_reimposed:
            return {"outcome": "all_registered_tops_keep_an_older_A_word_refusal", "older_A_clauses": forbidden, "evidence": old_reimposed}
    return None


def strong_refusal(case):
    a, b = case["hidden_roles"]
    exact = sorted(set(a) & set(b))
    enforce(exact == case["repeated_hidden"] and exact, "The nominated zero-step case lost its shared hidden identity")
    h = exact[0]
    return {"status": "impossible_for_either_intact_sign", "shared_hidden_original": h, "roles": [[0, a.index(h)], [1, b.index(h)]],
            "reason": "The cut returning the first role would require the same physical original both reversed and unreversed."}


def analyze(row, plan_sha):
    start = perf_counter()
    signed, source = input_certificate(ROOT / row["path"], row["sha256"])
    n = signed["n"]
    base = tuple(map(tuple, signed["base"]))
    case, = signed["passing_candidates"]
    enforce(n == 80 and case["rank"] == row["source_rank"] and case["physical_variant_indices"] == row["variant_indices"],
            "The source packet does not belong to the frozen zero-step match")
    parents, measured, _ = load_case(case, n, base)
    names = tuple(tuple(feed.hidden for leaf in parent.leaves for feed in leaf.feeds) for parent in parents)
    enforce(names == tuple(map(tuple, row["hidden_roles"])), "A hidden role changed during physical loading")
    descriptor = {"frozen_plan_sha256": plan_sha, "ordinal": row["ordinal"], "source": source, "case_id": row["case_id"],
                  "family": row["family"], "sample_draw": row["source_rank"], "lower_originals": n,
                  "shared_public": row["shared_public"], "hidden_roles": row["hidden_roles"], "unreversed_seven": strong_refusal(row)}
    static = whole_family_refusal(base, parents, measured)
    if static:
        return descriptor | {"baseline": static, "all_registered_spellings_settled": True, "seconds": perf_counter()-start}
    replay = assess(signed, source)
    verdict, = replay["results"]
    kind = verdict["outcome"]
    full_menus = all(x["menu_complete"] for x in verdict.get("parent_sides", [])) and verdict.get("top", {}).get("menu_complete", True)
    if "parent_sides" in verdict:
        # One exhausted parent with no paid witness suffices, even if the other
        # parent still has an unopened tail. Otherwise every relevant menu matters.
        blocked_parent = any(s["menu_complete"] and not s["counts"].get("fully_controlled_parent", 0) for s in verdict["parent_sides"])
        complete = (full_menus or blocked_parent) and not replay["paid_top"]
    else:
        complete = True
    if replay["paid_top"]:
        raw = verdict["top"]["winner"]["raw"]
        sibling = [v["distinct_fixed_original_four_to_three"]["passes"] for v in raw["signs"]]
        descriptor["four_to_three_at_a_fixed_original_both_signs"] = all(sibling)
    return descriptor | {"baseline": {"outcome": kind, "replay": replay}, "all_registered_spellings_settled": complete,
                         "seconds": perf_counter()-start}


def setup(params):
    blob = PLAN.read_bytes()
    plan = json.loads(blob)
    actual = sha256(blob).hexdigest()
    enforce(actual == params["plan_sha256"], "The frozen zero-step docket changed")
    source = ROOT / plan["source"]
    enforce(sha256(source.read_bytes()).hexdigest() == plan["source_sha256"], "The frozen sample changed")
    enforce(all(search.BOUNDS[k] == v for k, v in plan["paid_caps"].items()), "The native paid limits changed")
    batch = params["batch"]
    enforce(batch in {"pilot", "remaining"}, "The fixed docket has only its pilot and remaining waves")
    OPTIONS.update(plan=plan, sha=actual, batch=batch)


def cases():
    for row in OPTIONS["plan"]["cases"]:
        if (OPTIONS["batch"] == "pilot") == (row["ordinal"] <= 4):
            yield f"{row['ordinal']:02d}", row


def run(case_id, row):
    result = analyze(row, OPTIONS["sha"])
    path = OUT / f"zero_step_{case_id}.json.gz"
    digest = write_output(path, result)
    return {"ordinal": row["ordinal"], "outcome": result["baseline"]["outcome"], "complete": result["all_registered_spellings_settled"],
            "case_seconds": result["seconds"], "path": str(path.relative_to(ROOT)), "sha256": digest}

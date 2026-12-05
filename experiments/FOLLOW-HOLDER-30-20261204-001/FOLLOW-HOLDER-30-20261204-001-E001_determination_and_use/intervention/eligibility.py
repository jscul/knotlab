"""Verify the gate for the 33 original-knot intervention on a sealed history."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Minisat22

from census import ARCHIVE, ARCHIVE_SHA, BASE_AGE, HOLDER, ORIGINAL_MASK, ROOT, digest, laws


CAP = 798
OUT = ROOT / "artifacts" / Path(__file__).resolve().parents[2].name / Path(__file__).resolve().parents[1].name / "intervention"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_sealed(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, f"unexpected SHA-256 for {path}")
    return json.loads(raw)


def satisfies(bits, stage):
    return all(len({(bits >> x) & 1 for x in knot}) == 2 for knot in stage)


def twin_check(stage):
    """Share exactly original names 0..26; preserve both full models when 30 is open."""
    width = max(max(knot) for knot in stage) + 1
    right = [name if name < 27 else width + name - 27 for name in range(width)]
    duplicate = [tuple(right[x] for x in knot) for knot in stage]
    with Minisat22(bootstrap_with=laws([*stage, *duplicate])) as solver:
        opposing = solver.solve(assumptions=[-HOLDER - 1, right[HOLDER] + 1])
        row = {"determined_on_all_feasible_originals": not opposing, "width": width}
        if opposing:
            positive = {x - 1 for x in solver.get_model() if x > 0}
            lhs = sum(1 << name for name in range(width) if name in positive)
            rhs = sum(1 << name for name in range(width) if right[name] in positive)
            require(satisfies(lhs, stage) and satisfies(rhs, stage)
                    and lhs & ORIGINAL_MASK == rhs & ORIGINAL_MASK
                    and not ((lhs >> HOLDER) & 1) and ((rhs >> HOLDER) & 1),
                    "opposing twin model failed independent law/identity verification")
            row.update(original_word_hex=f"0x{lhs & ORIGINAL_MASK:07x}",
                       full_states_by_holder_sign=[hex(lhs), hex(rhs)])
        else:
            signed = []
            for sign in (0, 1):
                require(solver.solve(assumptions=[(HOLDER + 1) * (1 if sign else -1)]),
                        "global function lacks a nonempty domain or an output sign")
                positive = {lit - 1 for lit in solver.get_model() if lit > 0}
                model = sum(1 << name for name in range(width) if name in positive)
                require(satisfies(model, stage) and ((model >> HOLDER) & 1) == sign,
                        "global-function sign witness failed replay")
                signed.append(hex(model))
            row.update(opposing_pair_exists=False, surviving_full_states_by_holder_sign=signed)
    return row


def clause_stages(record, reference):
    base = record["base"]
    births = record["births"]
    require(base == reference["base"] and births[:BASE_AGE] == reference["births"], "incorrect source history")
    require(len(base) == 33 and set().union(*map(set, base)) == set(range(27))
            and BASE_AGE < len(births) <= CAP and record.get("holder", HOLDER) == HOLDER,
            "invalid starting layer, holder or observation interval")
    require(all(len(t) == len(set(t)) == 3 and t == sorted(t) for t in base + births)
            and len(set(map(tuple, base + births))) == len(base) + len(births),
            "history contains an unsorted, degenerate or duplicate law")
    if "terminal_birth" in record:
        require(record["terminal_birth"] == len(births), "wrong terminal birth ordinal")
    return base, births


def assess(path, expected):
    record = read_sealed(path, expected)
    reference = read_sealed(ROOT / ARCHIVE, ARCHIVE_SHA)
    base, births = clause_stages(record, reference)
    final = len(births)
    tested = {}

    def at(step):
        if step not in tested:
            tested[step] = twin_check(base + births[:step])
        return tested[step]

    require(not at(BASE_AGE)["determined_on_all_feasible_originals"], "holder was already globally determined at 198")
    if at(final)["determined_on_all_feasible_originals"]:
        left, right = BASE_AGE, final
        while right > left + 1:
            mid = (left + right) // 2
            if at(mid)["determined_on_all_feasible_originals"]:
                right = mid
            else:
                left = mid
        d = right
        require(not at(d - 1)["determined_on_all_feasible_originals"]
                and at(d)["determined_on_all_feasible_originals"], "no determination boundary")
    else:
        d = None
    incidences = [(i, law) for i, law in enumerate(births, 1) if HOLDER in law]
    use = next((i for i, _ in incidences if d is not None and i > d), None)
    require(final == (use if use is not None else CAP), "history did not stop at the first qualifying use or cap")
    require(record["determined_at"] == d and record["use"] == use,
            "producer and independent intervention eligibility differ")
    require(record["stage_sha256"] == digest(base + births), "producer and reconstructed stage hashes differ")
    if use is not None:
        snapshots = sorted({BASE_AGE, d - 1, d, use - 1, use})
        reason = "first strictly later accepted incidence after global determination"
    elif d is None:
        snapshots = [BASE_AGE, final]
        reason = ("the terminal opposing states restrict to every prefix since 198; "
                  "every observed 30-incidence was prior to global determination")
    else:
        snapshots = sorted({BASE_AGE, d - 1, d, final})
        reason = "global determination occurred; the capped suffix contained no strictly later 30-incidence"
    report = {
        "source": str(path.resolve().relative_to(ROOT)), "source_sha256": expected,
        "archive_198_sha256": ARCHIVE_SHA, "holder": HOLDER, "terminal_birth": final,
        "raw_stage_sha256": digest(base + births), "first_global_determination": d,
        "first_strictly_subsequent_30_use": use, "both_gates_met": use is not None,
        "reason": reason, "census_checkpoints": snapshots,
        "actual_30_incidences_after_198": [{"birth": i, "knot": knot} for i, knot in incidences if i > BASE_AGE],
        "baseline_certificate": at(BASE_AGE), "terminal_certificate": at(final),
    }
    if d is not None:
        report["before_determination"] = at(d - 1)
        report["after_determination"] = at(d)
    if use is None:
        report["conditional_interventions"] = {
            "status": "untested: no eligible use", "orders": ["ascending", "descending"],
            "single_starting_laws_per_order_if_triggered": len(base),
            "unordered_pairs_per_order_if_triggered": len(base) * (len(base) - 1) // 2,
            "actual_releasing_singles": None, "actual_minimal_releasing_pairs": None,
            "matched_private_singles": None, "matched_private_pairs": None,
            "support_selection_applied": False, "private_roster_constructed": False,
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history", type=Path)
    parser.add_argument("sha256")
    args = parser.parse_args()
    record = assess(args.history.resolve(), args.sha256)
    path = OUT / "eligibility.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(json.loads(path.read_text()) == record, "sealed eligibility receipt disagrees with replay")
    else:
        with path.open("x") as target:
            json.dump(record, target, indent=2)
            target.write("\n")
    print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()

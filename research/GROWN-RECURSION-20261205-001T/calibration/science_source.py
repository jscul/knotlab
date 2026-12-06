"""Reconstruct the nine paid comparisons at the sealed N replicate-7 birth 58."""

import argparse
from collections import defaultdict
from copy import deepcopy
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from runpy import run_path

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
N = Path("artifacts/GROWN-RECURSION-20261205-001N/GROWN-RECURSION-20261205-001N-E001_strict")
L = Path("artifacts/GROWN-RECURSION-20261205-001L/GROWN-RECURSION-20261205-001L-E001_free_marks")
N_SEAL = "1b50a4bae295536cea01290699c7a4bde2aaefbd"
L_SEAL = "be77c53e887ec501e3e1d933c138d3fc07120c51"
N_CHECK_SEAL = "082fc38995"
N_CHECK = Path("research/GROWN-RECURSION-20261205-001N/calibration/source_check.py")

D_INDEX, J, M, AGE = 11, 8, 54, 58
R = (28, 29, 32, 35)
T = (28, 32, 35, 45)
R_WORDS = ("0100", "1011")
T_WORDS = ("0000", "1111")
ROUTES = {"omit_D": "R", "omit_J": "R", "omit_54": "R", "fresh_null_54": "R",
          "omit_58": "T", "fresh_null_58": "T"}
ALIGNMENT = {t: {"R": r, "T": t} for t, r in zip(T_WORDS, R_WORDS, strict=True)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def sealed(path, seal, expected, refs):
    raw = (ROOT / path).read_bytes()
    require(sha256(raw).hexdigest() == expected, f"Archive bytes differ from {seal}: {path}")
    refs[str(path)] = {"seal": seal, "path": str(path), "sha256": expected}
    return raw


def archived_json(path, seal, expected, refs):
    raw = sealed(path, seal, expected, refs)
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def real_prefix(refs):
    binding = archived_json(N / "binding.json", N_SEAL,
                            "baa006c8c3762bf73b200e3719495a56fd8422314116785a00a60079e887d9f2", refs)
    source_path = L / "sources/group-5.json.gz"
    source = archived_json(source_path, L_SEAL,
                           "36f55bb6f0b01d681125b8449301f7373fa0d2724801b90b2e8bb6c52a33821b", refs)
    tape_path = N / "suffixes/rep-7/physical.json.gz"
    tape = archived_json(tape_path, N_SEAL,
                         "90b547b4a5aa6fb45aaa4ac8e9e5773aa34501451f606b0728bccfb8394963b6", refs)
    start_ref = binding["source"]
    old = source["origin"]
    cutoff = AGE - old["birth"]
    base = tuple(map(tuple, old["base"]))
    require(source["group"] == 5 and old["birth"] == tape["birth_offset"] == 49
            and start_ref["sealed_L_source"] == refs[str(source_path)]
            and tape["whole_source_stage"] == start_ref["source_stage_sha256"] == digest(old["stage"])
            and old["stage"] == old["base"] + old["births"]
            and len(base) == 32 and {v for law in base for v in law} == set(range(27)),
            "The N tape starts from a different R49 source")
    seed = next(row["seed"] for row in binding["schedule"] if row["replicate"] == 7 and row["source_group"] == 5)
    require(tape["seed"] == seed and tape["predecessor_rng_reused"] is False,
            "The N suffix seed differs from the sealed schedule")
    records = old["events"] + tape["absolute_accepted_events"][:cutoff]
    births = tuple(map(tuple, old["births"] + tape["births"][:cutoff]))
    drawn = set()
    events = []
    stage = base
    for age, (event, law) in enumerate(zip(records, births, strict=True), 1):
        suffix = age > old["birth"]
        raw = tape["raw"] if suffix else source["raw_through_R"]
        clock = age - old["birth"] if suffix else age
        offer = raw[event["raw_draw"] - 1]
        require(event["birth"] == age and tuple(event["knot"]) == law
                and offer == [event["raw_draw"], clock, event["held_pair"], event["third"],
                              event["knot"], "accepted", event["gate_reason"]]
                and tuple(sorted((*event["held_pair"], event["third"]))) == law,
                f"Accepted birth {age} is detached from its actual raw offer")
        key = suffix, event["raw_draw"]
        require(key not in drawn, f"Two retained births use the same raw draw: {age}")
        drawn.add(key)
        stage += (law,)
        require(event["stage_sha256"] == digest(stage), f"Physical digest differs at {age}")
        events.append({**event, "stage_sha": event["stage_sha256"],
                       "archive_seed": seed if suffix else source["reference"]["seed"]})
    require(len(events) == AGE and base[D_INDEX] == (4, 12, 23)
            and births[J - 1] == (12, 24, 28) and births[M - 1] == (23, 28, 35)
            and births[AGE - 1] == (29, 35, 45) and births[55] == (35, 36, 45),
            "The designated lower or observed source writes differ")
    provenance = {"kind": "retrospective recognition on an actual sealed tape", "historical_source": "N",
                  "source_group": 5, "replicate": 7, "seed": seed, "absolute_birth": AGE,
                  "suffix_raw_draw": events[-1]["raw_draw"], "original_rng_reused": False,
                  "earlier_source_seed": source["reference"]["seed"], "earlier_source_birth": old["birth"]}
    return base, births, tuple(events), provenance


def physical_names(roster):
    return {v for law in roster for v in law}


def mapped(names, shifts):
    return tuple(v + sum(delta for threshold, delta in shifts if v >= threshold) for v in names)


def incidence(roster):
    index = defaultdict(list)
    for i, knot in enumerate(roster):
        for pair in combinations(knot, 2):
            index[pair].append(i)
    return index


def fork(base, births, events, age, excluded):
    before = base + births[:age - 1]
    event = events[age - 1]
    p = 1 + max(physical_names(before))
    q = p + 1
    law, third = tuple(event["knot"]), event["third"]
    eligible = tuple(pair for pair in sorted(incidence(before)) if pair[1] < 27 and excluded.isdisjoint(pair))
    require(max(law) < p and eligible and eligible[0] == (0, 9), f"Birth {age} lacks its fixed first sponsor")
    a, b = eligible[0]
    private = ((p, a, 1), (q, third, 1))
    prep = (((a, b, p), (a, b)), ((a, p, q), (a, p)))
    neutral = (tuple(sorted((third, p, q))), (p, q))
    return {"age": age, "anchor_rank": 1, "anchor": (a, b), "eligible_original_pairs": len(eligible),
            "excluded_names": tuple(sorted(excluded)), "excluded_original_names": tuple(sorted(v for v in excluded if v < 27)),
            "private_bits": private,
            "shifts": ((p, 2),), "preparation": prep, "neutral": neutral, "third": third,
            "actual_payer": tuple(event["held_pair"])}


def replay(role, base, births, events, cuts, shifts, private, inserts, gate_prefixes):
    """Check each actual payer against precisely the laws already written in that arm."""
    start = tuple(law for i, law in enumerate(base) if i not in cuts)
    stage = list(start)
    held = incidence(start)
    seen = physical_names(start)
    history, age_rosters = [], {}

    def write(age, law, payer, kind):
        require(len(law) == len(set(law)) == 3 and law not in stage and set(payer) < set(law)
                and set(law) - seen <= {len(seen)} and seen == set(range(len(seen))),
                f"{role}: malformed write at birth {age}: {law}")
        donors = list(held.get(payer, ()))
        require(donors, f"{role}: payer {payer} absent at birth {age}: {law}")
        history.append((age, kind, law, payer, donors))
        for pair in combinations(law, 2):
            held[pair].append(len(stage))
        stage.append(law)
        seen.update(law)

    require(seen == set(range(27)), f"{role}: lower cut loses an original distinction")
    for age, (law, event) in enumerate(zip(births, events, strict=True), 1):
        for private_law, private_payer in inserts.get(age, ()):
            write(age, private_law, private_payer, "private")
        if len(base) + age - 1 not in cuts:
            write(age, mapped(law, shifts), mapped(event["held_pair"], shifts), "actual")
        if age in (M, AGE):
            age_rosters[age] = tuple(stage)
    roster = tuple(stage)
    actual_names = tuple(sorted(physical_names(base + births)))
    real = dict(zip(mapped(actual_names, shifts), actual_names, strict=True))
    auxiliary = {name: (ref, flip) for name, ref, flip in private}
    require(not set(real).intersection(auxiliary) and seen == set(real) | set(auxiliary),
            f"{role}: physical and private name maps overlap or omit a distinction")
    require(tuple(row for row in roster if set(row).isdisjoint(auxiliary)) ==
            tuple(mapped(row, shifts) for i, row in enumerate(base + births) if i not in cuts),
            f"{role}: a retained physical law differs or has moved")
    for law in roster:
        if set(law).isdisjoint(auxiliary):
            continue
        rule = [auxiliary[v] if v in auxiliary else (real[v], 0) for v in law]
        refs = sorted({v for v, _ in rule})
        for values in product((0, 1), repeat=len(refs)):
            assignment = dict(zip(refs, values, strict=True))
            require(len({assignment[v] ^ flip for v, flip in rule}) == 2,
                    f"{role}: constructive paid lift can exclude a real state")
    report = {"paid_stage_sha256": digest(roster), "history_sha256": digest(history),
              "physical_writes_checked": sum(row[1] == "actual" for row in history), "law_count": len(roster),
              "private_writes_checked": sum(row[1] == "private" for row in history),
              "first_failed_payment": None, "whole_gate": gate_prefixes(roster, len(start))}
    return {"roster": roster, "shifts": shifts, "private_bits": private}, report, age_rosters


def pins(axes, word):
    return [v + 1 if bit == "1" else -v - 1 for v, bit in zip(axes, word, strict=True)]


def solver(roster):
    cnf = [[sign * (v + 1) for v in law] for law in roster for sign in (-1, 1)]
    return Glucose4(bootstrap_with=cnf)


def words_at(board, axes):
    return [f"{v:04b}" for v in range(16) if board.solve(assumptions=pins(axes, f"{v:04b}"))]


def marked_readings(base, births, layouts, checkpoints):
    physical = base + births
    observations = {}
    for age, axes, lost in ((M, R, R_WORDS), (AGE, T, T_WORDS)):
        with solver(physical[:len(base) + age - 1]) as before, solver(physical[:len(base) + age]) as after:
            prior, post = words_at(before, axes), words_at(after, axes)
        require(len(prior) == 16 and set(prior) - set(post) == set(lost), f"Physical birth {age} has the wrong reading")
        observations[str(age)] = {"before": len(prior), "after": len(post), "lost": lost}
    for role in ("omit_D", "omit_J", "omit_54", "fresh_null_54"):
        with solver(checkpoints[role][M]) as board:
            require(len(words_at(board, mapped(R, layouts[role]["shifts"]))) == 16,
                    f"{role}: the earlier matched reading fails to reopen")
    for role, layout in layouts.items():
        with solver(layout["roster"]) as board:
            axes = mapped(T, layout["shifts"])
            words = words_at(board, axes)
            should_restore = role in ROUTES
            expected = 16 if should_restore else 14
            require(len(words) == expected and all((sign in words) == should_restore for sign in T_WORDS),
                    f"{role}: current paid reading differs from its literal role")
            signs = {}
            for sign in T_WORDS if should_restore else ():
                units = pins(axes, sign)
                if ROUTES[role] == "R":
                    older = pins(mapped(R, layout["shifts"]), ALIGNMENT[sign]["R"])
                    require(all(not board.solve(assumptions=units + [-bit]) for bit in older),
                            f"{role}: {sign} has a bypass of the named earlier reading")
                require(board.solve(assumptions=units), f"{role}: missing {sign} witness")
                signs[sign] = hex(sum(1 << (v - 1) for v in board.get_model() if v > 0))
            observations[role] = {"terminal_words": len(words), "signed_returns": signs,
                                  "exclusive_alignment": ROUTES.get(role)}
    return observations


@cache
def _origin():
    refs = {}
    base, births, events, provenance = real_prefix(refs)
    sealed(N_CHECK, N_CHECK_SEAL, "24dbaa44751550795b7d2042fb378fa51fece7c9453f015f69cac02036980739", refs)
    gate_prefixes = run_path(str(ROOT / N_CHECK))["gate_prefixes"]
    n = len(base)
    cuts = {"physical": (), "omit_D": (D_INDEX,), "omit_J": (n + J - 1,),
            "omit_54": (n + M - 1,), "fresh_true_54": (), "fresh_null_54": (n + M - 1,),
            "omit_58": (n + AGE - 1,), "fresh_true_58": (), "fresh_null_58": (n + AGE - 1,)}
    excluded_54 = set(R) | set(base[D_INDEX]) | set(births[J - 1]) | set(births[M - 1])
    excluded_58 = excluded_54 | set(T) | set(births[AGE - 1])
    matches = {M: fork(base, births, events, M, excluded_54), AGE: fork(base, births, events, AGE, excluded_58)}
    a, b, g = births[J - 1]
    require((a, b) == tuple(events[J - 1]["held_pair"]) and g == events[J - 1]["third"]
            and g == len(physical_names(base + births[:J - 1])), "J is not the next-name introduction")
    replacements = {"omit_J": (((g, 1),), ((g, a, 1),), {J: (((a, b, g), (a, b)), ((a, g, g + 1), (a, g)))})}
    for age, match in matches.items():
        for arm in ("true", "null"):
            writes = match["preparation"] + ((match["neutral"],) if arm == "null" else ())
            replacements[f"fresh_{arm}_{age}"] = (match["shifts"], match["private_bits"], {age: writes})
    layouts, payments, checkpoints = {}, {}, {}
    for role, indexes in cuts.items():
        shifts, private, inserts = replacements.get(role, ((), (), {}))
        layouts[role], payments[role], checkpoints[role] = replay(role, base, births, events, indexes, shifts,
                                                                 private, inserts, gate_prefixes)
    stage = base + births
    require(layouts["physical"]["roster"] == stage, "The source physical arm differs from the actual tape")
    marks = marked_readings(base, births, layouts, checkpoints)
    configuration = {"birth": AGE, "R_birth": M, "T_birth": AGE, "R": R, "R_words": R_WORDS,
                     "T": T, "T_words": T_WORDS, "D": base[D_INDEX], "D_index": D_INDEX, "J": J, "M": M,
                     "source_holder": 28, "current_holder": 45, "retired_holder": 29, "original_names": tuple(range(27)),
                     "routes": dict(ROUTES), "alignment": deepcopy(ALIGNMENT)}
    return {"birth": AGE, "base": base, "stage": stage, "births": births, "events": events, "cuts": cuts,
            "layouts": layouts, "routes": dict(ROUTES), "alignment": deepcopy(ALIGNMENT), "refs": refs,
            "R": R, "R_words": R_WORDS, "T": T, "T_words": T_WORDS, "configuration": configuration,
            "source_stage_sha256": digest(stage), "stage_sha256": digest(stage), "seed": provenance["seed"],
            "provenance": provenance, "matches": matches, "proof": {"payments": payments, "marked_readings": marks}}


def origin():
    """Return an isolated copy of the verified historical source for the T observer."""
    return deepcopy(_origin())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    source = origin()
    keys = ("birth", "R", "R_words", "T", "T_words", "stage_sha256", "refs", "provenance", "matches", "cuts", "proof")
    receipt = {key: source[key] for key in keys}
    receipt["layouts_sha256"] = digest(source["layouts"])
    receipt["events_sha256"] = digest(source["events"])
    raw = (json.dumps(receipt, indent=2) + "\n").encode("ascii")
    path = HERE / "science_source.json"
    if args.write_receipt:
        path.write_bytes(raw)
    else:
        require(path.read_bytes() == raw, "The saved source receipt differs from replay")
    print(sha256(raw).hexdigest())


if __name__ == "__main__":
    main()

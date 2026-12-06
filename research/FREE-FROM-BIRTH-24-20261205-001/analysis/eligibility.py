"""Check existing-holder preconditions at the two already studied birth-25 rosters."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = "research/FROM-UNSELECTED-LAYERS-20261205-001"
REPLAY_SEAL = "a4c8187fc29c4cd301a2f54cc30d7b493e9d36db"
PREFIX_SHA = "2af4116ba2ec3620ecade5a51f5220cd6382bbf50639635b6bd273a99402cdf2"
Q, Q_SIGNS = (3, 4, 18, 25), ("0110", "1001")
CUTS = ("MK", "D", "J")
ORIGINAL_MASK = (1 << 27) - 1
WORDS = tuple(f"{w:04b}" for w in range(16))


def need(condition, issue):
    if not condition:
        raise ValueError(issue)


def hash_value(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def read(path, revision, refs, expected=None):
    blob = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    digest = sha256(blob).hexdigest()
    need(expected is None or digest == expected, f"Sealed input differs for {path}")
    refs[path] = {"revision": revision, "sha256": digest}
    return json.loads(blob)


def load():
    refs = {}
    issued = read(f"{ARCHIVE}/same_pair/result.json", REPLAY_SEAL, refs)
    independent = read(f"{ARCHIVE}/independent/same_pair_referee.json", REPLAY_SEAL, refs)
    donor, formation, repeated = (read(r["path"], r["seal"], refs, r["sha256"]) for r in issued["references"])
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, formation["births"][:24]))
    stage = base + births
    names = tuple(sorted({v for knot in stage for v in knot}))
    d_index, j_birth = issued["D_index"], issued["J"]
    observed, alternative = (tuple(issued["tested_cases"][name]["knot"]) for name in ("observed", "static"))
    drawn = tuple(issued["actual_observed_offer"]["held_pair"])
    need(issued["group"] == independent["group"] == 2 and issued["actual_prefix_birth"] == independent["sealed_start_birth"] == 24
         and len(base) == 34 and len(births) == 24 and names == tuple(range(30))
         and hash_value(stage) == issued["actual_prefix_sha256"] == independent["physical_before_sha256"] == PREFIX_SHA
         and tuple(issued["Q"]) == Q and tuple(issued["signs"]) == Q_SIGNS
         and d_index == 13 and j_birth == 20 and base[d_index] == (4,13,21) and births[j_birth-1] == (14,23,28)
         and births[-1] == (8,21,28), "The fixed birth-24 source differs")
    need(repeated["terminal_birth"] == 25 and repeated["births"][:24] == formation["births"][:24]
         and observed == tuple(repeated["births"][24]) == (0,21,22) and alternative == (0,21,28)
         and hash_value(stage + (observed,)) == issued["actual_observed_offer"]["stage_sha256"]
         and drawn == (0,21) and all(set(drawn) < set(k) and max(k) < len(names) and k not in stage for k in (observed, alternative))
         and all(item["actual_payer"] == list(drawn) for item in issued["tested_cases"].values())
         and independent["all_five_gate_legal"] and independent["only_one_fixed_alternative"]
         and independent["last_fixed_birth_inspected"] == 25, "The recorded alternatives do not share the fixed payer and prefix")
    earlier = {"physical": stage, "MK": base + births[:-1], "D": base[:d_index] + base[d_index + 1:] + births,
               "J": base + births[:j_birth - 1] + births[j_birth:]}
    donors = {name: [(i,k) for i,k in enumerate(roster) if set(drawn) <= set(k)] for name,roster in earlier.items()}
    need(all([law for _,law in options] == [(0,10,21)] for options in donors.values())
         and [list(law) for _,law in donors["D"]] == independent["retained_literal_D_paying_knots"],
         "The earlier payer has a different donor")
    starts = {}
    older = set(range(27))
    for age,knot in enumerate(births,1):
        for name in set(knot) - older:
            starts[name] = {"birth": age, "knot": knot}
        older.update(knot)
    return refs, earlier, {"observed": observed, "recorded_alternative": alternative}, starts, {"held_pair": drawn, "donors": donors}


def clauses(roster):
    return [lits for law in roster for lits in (tuple(n+1 for n in law), tuple(-n-1 for n in law))]


def pins(axes, word):
    return [v+1 if bit == "1" else -v-1 for v,bit in zip(axes,word,strict=True)]


def physical_masks(stage, starts):
    with Minisat22(bootstrap_with=clauses(stage)) as sat:
        return {(h,slot): sum(1 << i for i,word in enumerate(WORDS)
                              if sat.solve(assumptions=pins(Q[:slot] + (h,) + Q[slot + 1:], word)))
                for h in starts for slot in range(4)}


def project_originals(stage, assumptions):
    found = set()
    with Minisat22(bootstrap_with=clauses(stage)) as sat:
        while sat.solve(assumptions=assumptions):
            model = sat.get_model()
            old = [x for x in model if abs(x) <= 27]
            input_word = sum(1 << (x-1) for x in old if x > 0)
            need(len(old) == 27 and input_word not in found, "A projected original input was incomplete or repeated")
            found.add(input_word)
            sat.add_clause([-x for x in old])
    return found


def all_projections(cuts, starts):
    projection = {}
    for name,stage in cuts.items():
        for h in starts:
            for sign in Q_SIGNS:
                for bit in (0,1):
                    query = pins(Q + (h,), sign + str(bit))
                    projection[name,h,sign,bit] = project_originals(stage, query)
    need(all({ORIGINAL_MASK ^ x for x in projection[name,h,Q_SIGNS[0],bit]} == projection[name,h,Q_SIGNS[1],1-bit]
             for name in CUTS for h in starts for bit in (0,1)), "Original projections disagree under complement")
    return projection


def original_counts(projection, starts):
    result = {}
    for h in starts:
        result[h] = {}
        for cut in CUTS:
            signs = {}
            for sign in Q_SIGNS:
                zero, one = (projection[cut,h,sign,bit] for bit in (0,1))
                signs[sign] = {"bit_0": len(zero), "bit_1": len(one), "either": len(zero | one), "both": len(zero & one),
                               "bit_0_inputs_sha256": hash_value(sorted(zero)), "bit_1_inputs_sha256": hash_value(sorted(one))}
            result[h][cut] = signs
    return result


def orientation_rows(pre, physical, projection, starts):
    rows = []
    for (h,slot), mask in physical.items():
        orient = []
        for bit in (0,1):
            low = Q_SIGNS[0][:slot] + str(bit) + Q_SIGNS[0][slot+1:]
            high = Q_SIGNS[1][:slot] + str(1-bit) + Q_SIGNS[1][slot+1:]
            supported = {cut: all(projection[cut,h,s,b] for s,b in zip(Q_SIGNS,(bit,1-bit),strict=True)) for cut in CUTS}
            orient.append({"holder_value_on_0110": bit, "target_words_in_Q_sign_order": [low,high],
                           "both_signs_realized_by_cut": supported, "all_three_raw_cuts": all(supported.values())})
        rows.append({"holder":h,"holder_born_at":starts[h]["birth"],"Q_slot":slot,"target_axes":Q[:slot]+(h,)+Q[slot+1:],
                     "physical_mask_at_24": pre[h,slot], "physical_pre_N_mask_at_25": mask,
                     "physical_pre_N_full_16": mask == 65535, "orientations": orient if mask == 65535 else []})
    return rows


def differences(observed, alternative, starts):
    result = {}
    for cut in CUTS:
        result[cut] = {}
        for h in starts:
            rows = []
            for bit in (0,1):
                a,b = observed[cut,h,Q_SIGNS[0],bit],alternative[cut,h,Q_SIGNS[0],bit]
                rows.append({"holder_value_on_0110": bit, "shared": len(a & b),
                             "observed_only": len(a - b), "alternative_only": len(b - a)})
            result[cut][h] = rows
    return result


def run():
    refs, earlier, offers, starts, funding = load()
    pre = physical_masks(earlier["physical"], starts)
    result, projections = {}, {}
    for label,knot in offers.items():
        physical = earlier["physical"] + (knot,)
        cuts = {name: stage if name == "MK" else stage + (knot,) for name,stage in earlier.items() if name in CUTS}
        at_25 = all_projections(cuts,starts)
        projections[label] = at_25
        targets = orientation_rows(pre,physical_masks(physical,starts),at_25,starts)
        counts = original_counts(at_25,starts)
        result[label] = {"written_knot":knot,"physical_sha256": hash_value(physical),"holder_original_counts": counts,
                         "target_panels":targets,"full_16_panels":sum(r["physical_pre_N_full_16"] for r in targets),
                         "panels_with_an_exposed_orientation":sum(any(x["all_three_raw_cuts"] for x in r["orientations"]) for r in targets),
                         "exposed_orientations":sum(x["all_three_raw_cuts"] for r in targets for x in r["orientations"])}
    delta = differences(projections["observed"],projections["recorded_alternative"],starts)
    need({h:r["birth"] for h,r in starts.items()} == {27:17,28:20,29:22}
         and all(row["full_16_panels"] == 12 for row in result.values())
         and result["observed"]["exposed_orientations"] == 0
         and result["recorded_alternative"]["exposed_orientations"] == 12
         and result["recorded_alternative"]["panels_with_an_exposed_orientation"] == 8
         and all(not (item["observed_only"] or item["alternative_only"]) for cut in ("MK","D") for h in delta[cut].values() for item in h),
         "The fixed birth-25 logical discriminator differs")
    return {"archives": refs,"birth_of_M":24,"birth_of_K":25,"Q":Q,"Q_forbidden":Q_SIGNS,
            "existing_holders":starts,"same_payer":funding,"branches":result,
            "Q_0110_original_input_differences":delta,
            "criterion":"A target panel has all 16 physical words at birth 25. Each of its two complementary orientations pins the old Q sign and the designated holder value. The three raw cuts supply separate completions.",
            "scope":"This is a necessary condition on an eventual exclusive restoration through Q. A later retained law can only narrow these old-name projections. New holders, actual later payers, the whole-stage gate and a possible loss at N are future conditions."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    data = (json.dumps(run(), indent=2, sort_keys=True) + "\n").encode("ascii")
    if parser.parse_args().write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            need(path.read_bytes() == data,"The saved eligibility check differs")
        else:
            with path.open("xb") as handle:
                handle.write(data)
    print(f"Fixed birth-25 exposure receipt SHA-256 {sha256(data).hexdigest()}")

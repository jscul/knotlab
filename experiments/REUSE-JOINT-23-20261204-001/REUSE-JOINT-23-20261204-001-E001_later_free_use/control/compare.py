"""Test the paid upstream replacement of birth 23 on one sealed later raw release."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Cadical195, Minisat22

import replay_gates

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "control"
SUPPORT = (3, 6, 22)
ANCHORS = (0x000D1F7, 0x7FF2E08)
SIGNS = (1, 0)
PAIR = (5, 24)
OLD_HOLDER = 30
LOWER = 13
SOURCE_BIRTH = 21
REPLACED_BIRTH = 23
SIGNED = tuple(zip(ANCHORS, SIGNS, strict=True))


def integer(x):
    return int(x, 0) if isinstance(x, str) else int(x)


def members(laws):
    return {v for law in laws for v in law}


def bit(state, v):
    return (state >> v) & 1


def literal(v, sign):
    return v + 1 if sign else -v - 1


def clauses(laws):
    for law in laws:
        lits = tuple(v + 1 for v in law)
        yield lits
        yield tuple(-k for k in lits)


def obeys(state, laws):
    return all(len({bit(state, v) for v in law}) > 1 for law in laws)


def truth(state, names):
    return "".join(str(bit(state, v)) for v in names)


def signed_pins(anchor):
    return [literal(v, bit(anchor, v)) for v in SUPPORT]


def cube(names, word):
    return [literal(v, int(b)) for v, b in zip(names, word, strict=True)]


def words(size):
    return ["".join(bits) for bits in product("01", repeat=size)]


def identity(v):
    return v


def translated(laws, rename):
    return tuple(tuple(rename(v) for v in law) for law in laws)


def raw_prefix(base, births, cut=None, replace=False):
    lower = tuple(law for i, law in enumerate(base) if i != cut)
    return lower + tuple(law for i, law in enumerate(births, 1)
                         if not (replace and i == REPLACED_BIRTH))


@dataclass(frozen=True)
class Placement:
    name: str
    rename_raw: object
    copied: tuple
    paid: tuple
    q: int
    h: int

    def cut_worlds(self):
        if self.name == "chronological":
            # Raw birth 23 was replaced by the private construction in either context.
            return {"intact": (None, True), "cut13": (LOWER, True)}
        return {"intact": (None, False), "omit23": (None, True), "cut13": (LOWER, False)}

    def stage(self, ctx, births, world, substitute):
        cut, omit23 = self.cut_worlds()[world]
        raw = raw_prefix(ctx["base"], births, cut=cut, replace=omit23)
        return translated(raw, self.rename_raw) + self.copied + self.paid[:2 + int(substitute)]


def chronological(ctx):
    return Placement("chronological", replay_gates.rename, tuple(ctx["copied_laws"]),
                     tuple(ctx["paid_laws"]), ctx["private_holder"], ctx["private_sponsor"])


def at_endpoint(ctx, births):
    material = replay_gates.endpoint_material(ctx, births)
    return Placement("fixed_endpoint", identity, tuple(material["copied_laws"]),
                     tuple(material["paid_laws"]), material["q"], material["h"])



def reference_copy(reference, private):
    start = 1 + max(members(private))
    remap = {v: v if v in SUPPORT else start + v for v in members(reference)}
    assert members(private) & set(remap.values()) == set(SUPPORT)
    return translated(reference, remap.__getitem__), remap


def exact_projection(solver, ordered_names, fixed):
    return [w for w in words(len(ordered_names)) if solver.solve(assumptions=fixed + cube(ordered_names, w))]


def signed_read(stage, reference, observable, rename):
    """Marginal and joint tables, independently existentially quantifying all other names."""
    measured = tuple(dict.fromkeys((*PAIR, *observable)))
    mirror, ref_names = reference_copy(reference, stage)
    result = []
    with Cadical195(bootstrap_with=clauses(stage + mirror)) as solver:
        for anchor, t in SIGNED:
            fixed = signed_pins(anchor)
            ref_values = exact_projection(solver, (ref_names[OLD_HOLDER],), fixed)
            fixed += [literal(ref_names[OLD_HOLDER], t)]
            raw_names = tuple(rename(v) for v in measured)
            tab = exact_projection(solver, raw_names, fixed)
            marginal = sorted({"".join(w[measured.index(v)] for v in observable) for w in tab})
            if ref_values != ([str(t)] if tab else []):
                raise ValueError("Independent source on the conditioned input changed its licensed sign")
            result.append({"t": t, "reference_signs": ref_values, "observable": marginal,
                           "physical_pair_and_observable": tab})
    return {"raw_name_order": measured, "bins": result}


@dataclass(frozen=True)
class Case:
    base: tuple
    births: tuple
    observable: tuple
    lost: tuple
    use: int

    @property
    def reference(self):
        return self.base + self.births[:SOURCE_BIRTH]


def read_case(raw, ctx):
    base = tuple(map(tuple, raw["base"]))
    births = tuple(map(tuple, raw["births"]))
    use = int(raw["use"])
    if base != tuple(ctx["base"]) or births[:23] != tuple(ctx["births"]) or not 23 < use == len(births):
        raise ValueError("Candidate does not continue the exact source chronology")
    if base[LOWER] != (3, 14, 22) or births[22] != (5, 24, 30):
        raise ValueError("Different original intervention")
    observable = (raw["target"],) if raw.get("partner") is None else (raw["target"], raw["partner"])
    lost = tuple(raw["lost_by_bin"])
    if (len(lost) != 2 or any(w not in words(len(observable)) for w in lost)
            or any(b == c for b, c in zip(*lost, strict=True))
            or len(set(observable)) != len(observable) or not set(observable) <= members(base + births[:-1])):
        raise ValueError("Invalid preexisting target or complementary lost words")
    return Case(base, births, observable, lost, use)


def actual_tables(case):
    results = {}
    for key, cut, remove in (("intact", None, False), ("omit_birth23", None, True), ("omit_lower13", LOWER, False)):
        results[key] = {phase: signed_read(raw_prefix(case.base, births, cut, remove), case.reference,
                                            case.observable, identity)
                        for phase, births in (("pre", case.births[:-1]), ("post", case.births))}
    return results


def private_tables(case, ctx, placement):
    results = {}
    for world in placement.cut_worlds():
        for enabled in (False, True):
            key = f"private_{world}_{'on' if enabled else 'off'}"
            results[key] = {phase: signed_read(placement.stage(ctx, births, world, enabled), case.reference,
                                               case.observable, placement.rename_raw)
                            for phase, births in (("pre", case.births[:-1]), ("post", case.births))}
    return results


def loss_outcome(before, after, lost):
    # The opposite target value, at the same partner value when conditioned, still has a completion.
    surviving = str(1 - int(lost[0])) + lost[1:]
    return {"before": lost in before, "after": lost in after, "survivor_before": surviving in before,
            "survivor_after": surviving in after,
            "new_loss": lost in before and lost not in after and surviving in after}


def check_semantics(case, placement, r):
    loss = {}
    for name, tab in r.items():
        loss[name] = [loss_outcome(a["observable"], b["observable"], w) for a, b, w in zip(
            tab["pre"]["bins"], tab["post"]["bins"], case.lost, strict=True)]
    control_identity = {}
    universal = {}
    for before_key in placement.cut_worlds():
        on, off = (r[f"private_{before_key}_{choice}"] for choice in ("on", "off"))
        checks = []
        for phase in ("pre", "post"):
            meas = tuple(on[phase]["raw_name_order"])
            for hi, t in enumerate(SIGNS):
                allowed = off[phase]["bins"][hi]["physical_pair_and_observable"]
                expected = [word for word in allowed if any(int(word[meas.index(x)]) != t for x in PAIR)]
                checks.append(expected == on[phase]["bins"][hi]["physical_pair_and_observable"])
        control_identity[before_key] = all(checks)
    control_identity["intact_raw_equals_private_intact_on"] = r["intact"] == r["private_intact_on"]
    restored_world = "intact" if placement.name == "chronological" else "omit23"
    control_identity["omit23_equals_private_off"] = r["omit_birth23"] == r[f"private_{restored_world}_off"]
    if placement.name == "fixed_endpoint":
        control_identity["omit13_equals_private_cut13_off"] = r["omit_lower13"] == r["private_cut13_off"]
        control_identity["intact_equals_private_intact_off"] = r["intact"] == r["private_intact_off"]
        control_identity["intact_equals_private_omit23_on"] = r["intact"] == r["private_omit23_on"]
    for key in ("omit_birth23", "omit_lower13"):
        tab = r[key]["post"]
        meas = tuple(tab["raw_name_order"])
        sides = []
        for hi, (t, missing) in enumerate(zip(SIGNS, case.lost, strict=True)):
            restored = [w for w in tab["bins"][hi]["physical_pair_and_observable"]
                        if "".join(w[meas.index(v)] for v in case.observable) == missing]
            pair_words = sorted({"".join(w[meas.index(v)] for v in PAIR) for w in restored})
            sides.append({"returned": bool(restored), "actual_pair_values_on_all_restorations": pair_words,
                          "all_pass_through_original_equal_pair": pair_words == [str(t) * 2]})
        universal[key] = sides
    actual_ok = all(x["new_loss"] for x in loss["intact"]) and all(
        x["returned"] and x["all_pass_through_original_equal_pair"] for sides in universal.values() for x in sides)
    private_ok = all(control_identity.values()) and all(x["new_loss"] for world in placement.cut_worlds()
                  for x in loss[f"private_{world}_on"]) and all(x["after"] for world in (restored_world, "cut13")
                  for x in loss[f"private_{world}_off"])
    return {"actual_registered_loss_and_two_restorations": actual_ok, "private_reproduces_new_loss": private_ok,
            "loss_per_context": loss, "exact_private_projection_identities": control_identity,
            "actual_post_use_route_over_all_completions": universal}


def source_extension(case, placement):
    raw_names = {placement.rename_raw(v) for v in members(case.base + case.births)}
    source_names = members(placement.copied)
    expected_laws = {frozenset((5, 24, placement.h)), frozenset((5, placement.h, placement.q)),
                     frozenset((5, 24, placement.q))}
    if (raw_names & source_names != set(SUPPORT) or placement.h in (source_names | raw_names)
            or placement.q not in source_names - raw_names
            or {frozenset(law) for law in placement.paid} != expected_laws):
        raise ValueError("The private construction changed raw identities or paid operands")
    records = []
    with Minisat22(bootstrap_with=clauses(placement.copied)) as solver:
        for anchor, t in SIGNED:
            if exact_projection(solver, (placement.q,), signed_pins(anchor)) != [str(t)]:
                raise ValueError("The private source does not fix this bin independently")
            if not solver.solve(assumptions=signed_pins(anchor) + [literal(placement.q, t)]):
                raise ValueError("The licensed source sign has no private state")
            full = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
            assert obeys(full, placement.copied)
            extension = {}
            for a, b in product(range(2), repeat=2):
                values = {5: a, 24: b, placement.q: t, placement.h: 1-a}
                paid = [len({values[v] for v in k}) > 1 for k in placement.paid]
                if paid != [True, True, (a, b) != (t, t)]:
                    raise ValueError("The sponsor itself blocks an old choice or the join changes another")
                extension[f"{a}{b}"] = {"sponsor_h": 1-a, "three_paid_laws_satisfied": paid}
            records.append({"t": t, "standalone_source_state_hex": hex(full), "pair_extension": extension})
    return {"source_shares_exactly": list(SUPPORT), "source_size": len(placement.copied),
            "arbitrary_complete_raw_state_and_intact_reference_share_only_pins": True, "bins": records}


def check_issued_states(case, ctx, placement, witnesses):
    raw_width = 1 + max(members(case.base + case.births))
    ref_width = 1 + max(members(case.reference))
    keys = {(om, i) for om in ("birth23", "lower13") for i in (0, 1)}
    if {(a["omitted"], a["bin_index"]) for a in witnesses} != keys:
        raise ValueError("Incomplete two-omission, two-bin witness table")
    results = []
    for item in witnesses:
        omission, side = item["omitted"], item["bin_index"]
        raw, ref = integer(item["actual_state_hex"]), integer(item["reference_state_hex"])
        cut = LOWER if omission == "lower13" else None
        actual = raw_prefix(case.base, case.births, cut, replace=(omission == "birth23"))
        anchor, t = SIGNED[side]
        if not (0 <= raw < (1 << raw_width) and 0 <= ref < (1 << ref_width)
                and obeys(raw, actual) and obeys(ref, case.reference)
                and not obeys(raw, (case.births[22] if cut is None else case.base[LOWER],))
                and truth(raw, SUPPORT) == truth(anchor, SUPPORT) == truth(ref, SUPPORT)
                and truth(raw, case.observable) == case.lost[side] and bit(ref, OLD_HOLDER) == t):
            raise ValueError("Issued complete assignment fails its literal actual intervention")
        pair = truth(raw, PAIR)
        if cut == LOWER:
            world = "cut13"
        else:
            world = "intact" if placement.name == "chronological" else "omit23"
        off = placement.stage(ctx, case.births, world, False)
        on = placement.stage(ctx, case.births, world, True)
        mirror, names = reference_copy(case.reference, on)
        raw_pins = [literal(placement.rename_raw(v), bit(raw, v)) for v in range(raw_width)]
        ref_pins = [literal(names[v], bit(ref, v)) for v in range(ref_width)]
        pins = raw_pins + ref_pins
        with Minisat22(bootstrap_with=clauses(off + mirror)) as before:
            pre_ok = before.solve(assumptions=pins + [literal(placement.q, t), literal(placement.h, 1 - bit(raw, 5))])
            if pre_ok:
                full = sum(1 << (v - 1) for v in before.get_model() if v > 0)
                assert obeys(full, off + mirror)
                assert all(bit(full, placement.rename_raw(v)) == bit(raw, v) for v in range(raw_width))
                assert all(bit(full, names[v]) == bit(ref, v) for v in range(ref_width))
            else:
                full = None
        with Cadical195(bootstrap_with=clauses(on + mirror)) as after:
            post_ok = after.solve(assumptions=pins)
        results.append({"omitted": omission, "bin": side, "reference_sign": t, "raw_pair": pair,
                        "raw_state_hex": hex(raw), "reference_state_hex": hex(ref),
                        "all_raw_names_fixed": raw_width, "all_reference_names_fixed": ref_width,
                        "private_substitute_absent": {"extends": pre_ok, "q": t, "h": 1 - bit(raw, 5),
                            "complete_joint_state_hex": None if full is None else hex(full),
                            "nonshared_reference_offset": names[OLD_HOLDER] - OLD_HOLDER},
                        "private_substitute_present_q_h_free": {"extends": post_ok},
                        "matches": pre_ok and not post_ok and pair == str(t) * 2})
    return results


def physical_offer(case, rows):
    referee = replay_gates.referee()
    real_pre = case.base + case.births[:-1]
    real_post = real_pre + (case.births[-1],)
    offer = rows[-1]
    pair = tuple(sorted(offer["held_pair"]))
    law, third = case.births[-1], offer["third"]
    if tuple(sorted((*pair, third))) != law or not any(set(pair) <= set(k) for k in real_pre):
        raise ValueError("The actual issued sponsor is absent before the candidate")
    fresh = set(law) - members(real_pre)
    if law in real_pre or (fresh and fresh != {1 + max(members(real_pre))}):
        raise ValueError("Repeated or incorrectly issued physical knot")
    result = {}
    for key, stage in (("pre", real_pre), ("post", real_post)):
        with Minisat22(bootstrap_with=clauses(stage)) as solver:
            result[key] = exact_projection(solver, law, [])
    endpoint = referee.endpoint_gate(real_post)
    prefixes = (referee.certified_prefixes(case.base, case.births, endpoint) if endpoint["passes"] else None)
    complete = prefixes is not None and prefixes["prefixes_certified"] == len(case.births)
    literal_ok = result["pre"] == words(3) and result["post"] == words(3)[1:-1]
    return {"actual_knot": law, "actual_paid_pair": pair, "actual_third": third, "fresh": sorted(fresh),
            "unrestricted_physical_rows": result, "whole_endpoint": endpoint, "prefixes": prefixes,
            "canonical_after": referee._canonical_check(tuple(result["post"])) if literal_ok else None,
            "passes": complete and literal_ok}


def prefix_key(rows):
    descriptor = [(r["birth"], tuple(r.get("knot", r.get("law"))), tuple(r["held_pair"]), r["third"]) for r in rows]
    return replay_gates.digest(descriptor)


def chronological_gate(ctx, offers, cut, directory=None):
    # Each candidate runs in a fresh process. A stopped native prefix is an enduring
    # obstruction only for the same starting stage and same ordered funding channels.
    cache_dir = OUT / "chronology" if directory is None else directory
    upstream = ctx["certificates"][cut]["stage_sha256"]
    cachefile = cache_dir / f"first-failure-{upstream}.json"
    cached = json.loads(cachefile.read_bytes()) if cachefile.exists() else None

    def receipt(proof):
        return {"passes": False, "cut": cut, "first_failure_birth": proof["first_failure_birth"],
                "tested_through": proof["first_failure_birth"], "requested_offers": len(offers),
                "failed_prefix_receipt": str(cachefile.name),
                "failed_prefix_sha256": sha256(cachefile.read_bytes()).hexdigest()}

    if cached is not None:
        n = cached["proof"]["first_failure_birth"] - REPLACED_BIRTH
        if (cached["starting_stage"] == upstream and 0 < n <= len(offers)
                and cached["same_offers"] == prefix_key(offers[:n])):
            return receipt(cached["proof"])
    measured = replay_gates.check_gates(ctx, offers, cut)
    if measured["passes"]:
        return measured
    n = measured["first_failure_birth"] - REPLACED_BIRTH
    # Store a prefix certificate independent of how much of the later stream was submitted.
    proof = replay_gates.check_gates(ctx, offers[:n], cut) if n < len(offers) else measured
    record = {"starting_stage": upstream, "same_offers": prefix_key(offers[:n]), "proof": proof}
    if cached is not None:
        # A different ordered input cannot borrow or overwrite this cached counterexample.
        return measured
    cache_dir.mkdir(parents=True,exist_ok=True)
    with cachefile.open("x") as handle:
        json.dump(record,handle,indent=2)
        handle.write("\n")
    return receipt(proof)


def run(candidate, expected):
    raw_bytes = Path(candidate).read_bytes()
    if sha256(raw_bytes).hexdigest() != expected:
        raise ValueError("The candidate bytes do not match their announced seal")
    raw = json.loads(raw_bytes)
    ctx = replay_gates.source()
    case = read_case(raw, ctx)
    offers = raw["later_offers"]
    if len(offers) != case.use-23 or any(tuple(r.get("knot", r.get("law"))) != k or r["birth"] != i
            for i, (r, k) in enumerate(zip(offers, case.births[23:], strict=True), 24)):
        raise ValueError("Wrong chronological offer ledger")
    actual = actual_tables(case)
    actual_gate = physical_offer(case, offers)
    placements = []
    qualified = None
    for shape in ("chronological", "fixed_endpoint"):
        layout = chronological(ctx) if shape == "chronological" else at_endpoint(ctx, case.births)
        priv = private_tables(case, ctx, layout)
        checks = check_semantics(case, layout, {**actual, **priv})
        extension = source_extension(case, layout)
        same_states = check_issued_states(case, ctx, layout, raw["actual_witnesses"])
        if shape == "chronological":
            gates = {key: chronological_gate(ctx, offers, cut) for key, (cut, _) in layout.cut_worlds().items()}
        else:
            gates = {key: replay_gates.check_endpoint_placement(ctx, case.births, cut, omit23=remove)
                     for key, (cut, remove) in layout.cut_worlds().items()}
        passes = (actual_gate["passes"] and checks["actual_registered_loss_and_two_restorations"] and
                  checks["private_reproduces_new_loss"] and all(x["matches"] for x in same_states) and
                  all(g["passes"] for g in gates.values()))
        placements.append({"placement": shape, "qualified": passes, "q": layout.q, "h": layout.h,
                           "private_paid_laws": layout.paid, "private_gates": gates, "signed_private_tables": priv,
                           "checks": checks, "complete_issued_states": same_states, "universal_source": extension})
        if passes:
            qualified = shape
            break
    return {"candidate_sha256": expected, "use": case.use, "observable_order": case.observable,
            "lost_by_bin": case.lost, "licensed_source_signs": SIGNS, "support": SUPPORT,
            "qualified": qualified is not None, "qualified_placement": qualified, "placements": placements,
            "actual_offer_gate": actual_gate, "actual_tables": actual, "sealed_upstream": ctx["upstream"],
            "private_source": "Supplied 53-law copy of the intact birth-21 source, sharing only (3,6,22). "
                              "The same three offers are tested at the recorded source time, then at the endpoint if needed.",
            "universal_extension": "For any raw state in either signed bin, choose its independent private "
                "source state with q=t and h=1-raw5. Both sponsor laws are satisfied for any raw5 and raw24. "
                "With all later actual laws retained, the private source substitute admits this state iff "
                "raw5 and raw24 do not both equal t. The independent full birth-21 reference shares only the pins.",
            "phases": "Pre/post in the signed tables bracket the physical later use. Full-state extension "
                      "compares private birth 23 OFF/ON with the later physical use present on both sides."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate", required=True, type=Path)
    p.add_argument("--sha", required=True)
    args = p.parse_args()
    result = run(args.candidate, args.sha)
    output = OUT / f"birth-{result['use']:04d}-{args.sha}" / "comparison.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, indent=2) + "\n"
    if output.exists():
        if json.loads(output.read_bytes()) != json.loads(payload):
            raise ValueError("Replay differs from the sealed comparison")
    else:
        with output.open("x") as f:
            f.write(payload)
    print(json.dumps({"file": str(output.relative_to(ROOT)), "qualified": result["qualified"],
                      "qualified_placement": result["qualified_placement"],
                      "sha256": sha256(output.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()

"""Exercise both comparison placements on predecessor evidence and explicit synthetic tables."""
from itertools import product
import json
from time import monotonic

from pysat.solvers import Glucose4

import compare as c


def historical_full_states(ctx, case):
    raw = c.replay_gates.load(c.replay_gates.CASE, c.replay_gates.CASE_SHA)
    rows = []
    for released in raw["actual_witnesses"]:
        side = released["bin_index"]
        t, anchor = c.SIGNS[side], c.ANCHORS[side]
        ref = released["reference_state_hex"]
        lower = {"omitted": "lower13", "bin_index": side, "actual_state_hex": released["actual_state_hex"],
                 "reference_state_hex": ref}
        rows.append(lower)
        with Glucose4(bootstrap_with=c.clauses(case.base + case.births[:-1])) as solver:
            assert solver.solve(assumptions=c.signed_pins(anchor) + c.cube(c.PAIR, str(t)*2))
            state = sum(1 << (v-1) for v in solver.get_model() if v > 0)
        rows.append({"omitted": "birth23", "bin_index": side, "actual_state_hex": hex(state),
                     "reference_state_hex": ref})
    return rows


def literal_fixture(case, shape, mode, phase, bypass=False):
    """Define all toy states on the pair and a distinct target directly, with no sampled history."""
    positions = (*c.PAIR, *case.observable)
    out = []
    for t in c.SIGNS:
        table = []
        for bits in product(range(2), repeat=len(positions)):
            a, b, x = bits[:3]
            cell = bits[2:]
            # Unary target t, or the joint all-t word. In the four-name example both
            # coordinates stay individually open after the candidate in both bins.
            lost = all(value == t for value in cell)
            on = mode.endswith("_on")
            original23 = mode == "intact" or (shape == "fixed_endpoint" and mode.startswith("private_intact_"))
            if (original23 or on) and (a,b) == (t,t):
                continue
            if phase == "post" and lost and (a,b) != (t,t):
                if not (bypass and mode in {"omit_lower13", "private_cut13_off", "private_cut13_on"}
                        and (a,b) == (1-t,t)):
                    continue
            table.append("".join(map(str,bits)))
        obs = sorted({word[2:] for word in table})
        out.append({"t":t,"reference_signs":[str(t)],"observable":obs,
                    "physical_pair_and_observable":table})
    return {"raw_name_order":positions,"bins":out}


def synthetic_checks(ctx):
    results = []
    for names in ((101,), (101,102)):
        case = c.Case((),(),names,("1"*len(names),"0"*len(names)),0)
        for layout in (c.chronological(ctx), c.at_endpoint(ctx,ctx["births"])):
            actual_names = ["intact","omit_birth23","omit_lower13"]
            private_names = [f"private_{w}_{s}" for w in layout.cut_worlds() for s in ("on","off")]
            for bypass in (False,True):
                tables = {mode:{phase:literal_fixture(case,layout.name,mode,phase,bypass) for phase in ("pre","post")}
                          for mode in actual_names+private_names}
                checks = c.check_semantics(case,layout,tables)
                assert checks["actual_registered_loss_and_two_restorations"] == (not bypass)
                assert checks["private_reproduces_new_loss"] == (not bypass)
                results.append({"readout_arity":len(names),"placement":layout.name,"cut13_bypass":bypass,
                                "qualifies_semantically":not bypass})
    return results


def run():
    ctx = c.replay_gates.source()
    # This is the earlier joint restriction itself. It is intentionally ineligible as a later use.
    case = c.Case(ctx["base"],ctx["births"],c.PAIR,("11","00"),23)
    actual = c.actual_tables(case)
    examples = historical_full_states(ctx,case)
    checks = []
    for placement in (c.chronological(ctx),c.at_endpoint(ctx,case.births)):
        tabs = c.private_tables(case,ctx,placement)
        rows = c.check_issued_states(case,ctx,placement,examples)
        source = c.source_extension(case,placement)
        assert all(r["matches"] for r in rows)
        for label in ("intact","cut13") if placement.name=="chronological" else ("omit23","cut13"):
            pre=tabs[f"private_{label}_off"]["post"]["bins"]
            post=tabs[f"private_{label}_on"]["post"]["bins"]
            assert [row["observable"] for row in pre] == [c.words(2)] * 2
            assert [row["observable"] for row in post] == [["00","01","10"],["01","10","11"]]
        old_switch = c.check_semantics(case,placement,{**actual,**tabs})
        assert not old_switch["private_reproduces_new_loss"]
        assert len(source["bins"])==2
        # Placing these paid offers on the saved OMIT-23 raw roster reproduces the
        # registered predecessor with the 32 lower laws and with the 31 retained laws.
        gates = []
        for cut in (None,c.LOWER):
            if placement.name == "chronological":
                g = c.replay_gates.check_gates(ctx,[],cut)
                endpoint_hash = g["last_certified_stage_sha256"]
            else:
                g = c.replay_gates.check_endpoint_placement(ctx,case.births,cut,omit23=True)
                endpoint_hash=g["post_stage_sha256"]
                assert len(g["paid_offers"])==3 and g["supplied_gate"]["passes"]
            assert g["passes"] and endpoint_hash==ctx["certificates"][cut]["stage_sha256"]
            gates.append({"cut":cut,"exact_old_endpoint_sha256":endpoint_hash,"three_offers_paid":True})
        checks.append({"placement":placement.name,"historical_example_matches":rows,"two_known_paid_endpoints":gates,
                      "previous_joint_sector_only":True,"upstream_restriction_cannot_score_as_new":True,
                      "universal_source":source})
    return {"predecessor":ctx["upstream"],"known_source_birth":21,"known_use":23,
            "new_study_candidate_examined":False,"registered_later_controls_run":0,
            "qualifying_later_comparisons":None,"predecessor_placements":checks,"synthetic_checks":synthetic_checks(ctx)}


if __name__ == "__main__":
    start=monotonic()
    result=run()
    path=c.OUT/"calibration.json"
    path.parent.mkdir(parents=True,exist_ok=True)
    text=json.dumps(result,indent=2)+"\n"
    if path.exists() and json.loads(path.read_bytes()) != json.loads(text):
        raise ValueError("Archived calibration changed")
    if not path.exists(): path.write_text(text)
    print(f"{len(result['predecessor_placements'])} predecessor placements, {len(result['synthetic_checks'])} "
          f"synthetic table checks, {monotonic()-start:.3f} s; new-study controls untested")

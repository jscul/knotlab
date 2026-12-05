"""Certify the already stopped roster, all selected source words and the single permitted omission."""
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22

import carry_source as C
import scan
import omit_397 as old_omission


def stopped_roster():
    z = C.saved_prefix()
    result = C.SRC.read(C.OUT/"scan.json")
    assert result["freeze"] == scan.freeze()
    suffix = C.OUT/"scanned_raw.json.gz"
    assert C.SRC.ref(suffix)==result["suffix_raw"]
    trace = C.SRC.read(suffix)
    new = trace["rows"]
    assert C.SRC.digest(new)==trace["rows_sha256"] and new[-1][0]==result["stopped_at_raw"]
    births = z["births"]+tuple(tuple(r[4]) for r in new if r[5]=="accepted")
    assert result["absolute_stop_birth"]==len(births) and C.SRC.digest(z["base"]+births)==result["ordered_stage_sha256"]
    z.update(births=births,raw=z["raw"]+new,late=z["late"]+new,
             germane=z["germane"]+[r for r in new if C.HOLDER in r[4]],
             target=len(births) if C.HOLDER in births[-1] else None)
    return result,z


def survival(z, sources):
    """Literal physical 157 signs across each accepted birth, including non-incidences."""
    clock = []
    for age in range(C.START,len(z["births"])+1):
        stage = z["base"]+z["births"][:age]
        width = 1+max(map(max,stage))
        words = []
        mask = 0
        with Cadical195(bootstrap_with=C.SAT.clauses(stage)) as sol, Minisat22(bootstrap_with=C.SAT.clauses(stage)) as cross:
            for index,r in enumerate(sources):
                w,t = r["original"],r["sign_157"]
                pins = C.SAT.pins(w)
                allowed = []
                for sign in (0,1):
                    query=pins+[C.SAT.literal(C.HOLDER,sign)]
                    ok=sol.solve(assumptions=query)
                    assert ok==cross.solve(assumptions=query)
                    if ok:
                        state=C.SAT.packed(sol,width)
                        assert state & C.SRC.ORIGINAL_MASK == w and state>>C.HOLDER&1==sign
                        assert all(C.SAT.allows(state,k) for k in stage) and sign==t
                        mask |= 1<<index
                        allowed.append([sign,hex(state)])
                words.append([w,allowed])
        if clock:
            assert mask & ~clock[-1]["survival_mask"]==0
        clock.append({"birth":age,"stage_sha256":C.SRC.digest(stage),"survival_mask":mask,
                      "surviving":mask.bit_count(),"source_signed_models":words})
    return {"original_order":[r["original"] for r in sources],"names":list(range(27)),"clock":clock}


def earlier_controls(z,sources):
    words = [r["original"] for r in sources]
    baseline=[]
    for age in (396,397):
        stage=z["base"]+z["births"][:age]
        tables,_ = C.old.exact_panel(stage,(30,21,157),words)
        rows=[]
        for r in sources:
            t=r["sign_157"]
            current = tables[r["original"]]["full_state_hex_by_word"]
            assert {int(u[-1]) for u in current}==({0,1} if age==396 else {t})
            assert all([int(u[0]),int(u[1])]==[1-t,1-t] for u in current)
            rows.append([r["original"],current])
        baseline.append({"birth":age,"axes":[30,21,157],"states":rows,"stage_sha256":C.SRC.digest(stage)})
    return {"signed_originals_sha256":C.SIGNED_SHA,"positive_source_control":baseline,
            "negative_442":C.SRC.ref(C.OUT/"pilot.json")}


def intervention_rows(z,event):
    age=event["birth"]
    base,births=z["base"],z["births"][:age]
    stage=base+births
    idx=len(base)+397-1
    assert stage[idx]==(21,30,157) and stage[len(base)+198-1]==(11,55,58) and stage[len(base)+442-1]==(21,157,172)
    rosters=stage[:idx+1],stage[:-1],stage,stage[:idx]+stage[idx+1:]
    assert len(rosters[-1])==len(stage)-1 and set(stage)-set(rosters[-1])=={(21,30,157)}
    ports=tuple(event["triple_order"][1:])
    losses={r["original"]:r["t"] for r in event["source_rows"] if r["lost"]}
    joints={}
    if losses:
        joints=old_omission.analyze(*rosters,losses,ports)
        joints["negative_queries_replayed"]=old_omission.replay_unsat(*rosters,joints,ports)
        for r in joints["rows"]:
            w,t=r["word"],r["licensed_sign"]
            assert losses[w]==t
            observed=r["by_roster"]["omitted_after"]["equal"][str(1-t)]
            assert observed["sat"] == r["released"]
            if observed["sat"]:
                actual=int(observed["actual_hex"],16)
                reference=int(observed["reference_hex"],16)
                assert all(C.SAT.allows(actual,k) for k in rosters[-1])
                assert all(C.SAT.allows(reference,k) for k in rosters[0])
                assert actual & C.SRC.ORIGINAL_MASK == reference & C.SRC.ORIGINAL_MASK == w
                assert all(actual>>v&1==1-t for v in (21,30,157)) and reference>>157&1 == t
                assert all(actual>>p&1==t for p in ports)
    marginal=event["marginal_tests"]
    result={"birth":age,"lost_input_count":len(losses),"eligible_grown_readings":len(marginal),
            "joint_intervention":joints}
    if marginal:
        import compare_omission
        reads=[{k:r[k] for k in ("original","sign_157","partner","lost_value")} for r in marginal]
        tested=compare_omission.test(base,births,age,ports,reads)
        direct={(r["original"],r["partner"]):r["returned"] for r in marginal}
        routes={r["word"]:r["released"] for r in joints["rows"]}
        assert len(tested["rows"])==len(direct)
        for r in tested["rows"]:
            assert direct[r["original"],r["partner"]]==r["lost_partner_value_returned"]
            assert routes[r["original"]]==r["full_equal_tuple_returned"]
        result["marginal_intervention"]=tested
    return result


def nearest(uses):
    ranks=[]
    for e in uses:
        rows=e["source_rows"]
        failed=sum(not x["returned"] for x in e["marginal_tests"])
        local=[r for r in rows if r["lost"]]
        separate=[r for r in rows if r["both_separately_could_equal_t_but_never_together"]]
        if not (failed or local or separate):
            continue
        rank=1 if failed else 2 if local else 3
        ranks.append({"priority":rank,"birth":e["birth"],"failed_existing_grown_returns":failed,
                      "fresh_fixings":sum(len(r["fresh_born_fixed"]) for r in rows),"joint_or_whole_losses":len(local),
                      "separate_possibility_without_joint_equality":len(separate),"source_outcomes":e["status_counts"]})
    return sorted(ranks,key=lambda x:(x["priority"],x["birth"]))


def certify():
    result,z=stopped_roster()
    sources=C.source_inputs()
    g=C.old.chronology(z)
    gates=C.SRC.store(C.OUT/"validated_chronology.json",g)
    earlier=C.SRC.store(C.OUT/"source_controls.json.gz",earlier_controls(z,sources))
    history=C.SRC.store(C.OUT/"source_survival.json.gz",survival(z,sources))
    controls=[]
    outcome=Counter()
    for event in result["uses"]:
        control=intervention_rows(z,event)
        controls.append(control)
        outcome.update(event["status_counts"])
    interventions=C.SRC.store(C.OUT/"interventions.json.gz",{"ordered_incidence_controls":controls})
    read_count=sum(len(e["marginal_tests"]) for e in result["uses"])
    raw_returns=sum(r["returned"] for e in result["uses"] for r in e["marginal_tests"])
    exposed=sum(c["lost_input_count"] for c in controls)
    joined_returns=sum(c["joint_intervention"].get("counts",{}).get("released",0) for c in controls)
    marginals=[]
    for c in controls:
        for r in c.get("marginal_intervention",{}).get("rows",[]):
            marginals.append({"birth":c["birth"], **{k:r[k] for k in
                ("original_hex","sign_157","partner","lost_value","lost_partner_value_returned","other_partner",
                 "other_partner_values_when_lost_value_returns","other_partner_in_return_witness",
                 "physical_holder_signs_on_return","full_equal_tuple_returned")}})
    strong=sum(r["full_equal_tuple_returned"] for r in marginals)
    code=(Path(__file__),Path(scan.__file__),Path(C.__file__),C.HERE/"compare_omission.py",Path(C.old.__file__),Path(old_omission.__file__))
    final={"signed_originals_sha256":C.SIGNED_SHA,"frozen_design":result["freeze"],"source":result["source"],
           "source_controls":C.SRC.ref(earlier),"survival_all_accepted_ages":C.SRC.ref(history),
           "exact_gate_and_refusal_replay":C.SRC.ref(gates),"scan":C.SRC.ref(C.OUT/"scan.json"),
           "source_omission_controls":C.SRC.ref(interventions),"first_accepted_age":C.START+1,"stop":result["absolute_stop_birth"],
           "reason":result["stop_reason"],"last_raw_draw_read":result["stopped_at_raw"],
           "accepted_incidence_ages":[e["birth"] for e in result["uses"]],"signed_original_incidence_status":dict(outcome),
           "total_grown_partner_fixing_readings":read_count,"genuinely_returned_lost_marginals":raw_returns,
           "exposed_original_incidence_pairs":exposed,"equal_tuple_returns_all_exposed_rows":joined_returns,
           "returned_partner_marginals_with_equal_tuple_return":strong,"grown_partner_outcomes":marginals,
           "earlier_failed_marginal_tests":sum(not r["returned"] for e in result["uses"] for r in e["marginal_tests"]),
           "producer_code":[C.SRC.ref(p) for p in code if p.exists()]}
    if result["stop_reason"]=="cap":
        final["nearest"]=nearest(result["uses"])
    return C.SRC.store(C.OUT/"primary.json",final)


if __name__=="__main__":
    ts=perf_counter()
    path=certify()
    timing={"primary":C.SRC.ref(path),"certification_seconds":round(perf_counter()-ts,6)}
    if not (C.OUT/"certification_timing.json").exists():
        C.SRC.store(C.OUT/"certification_timing.json",timing)
    print(json.dumps(timing))

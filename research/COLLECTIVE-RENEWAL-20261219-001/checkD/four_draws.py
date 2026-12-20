"""Literal replay of the alternative four-payment replacement and a further G use."""

import argparse
import hashlib
import importlib.util
import json
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE / "replay.py"
spec = importlib.util.spec_from_file_location("collective_d_three_draws", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
from literal_parts import fixed_word


def prepare(records):
    state,twelve = base.seed_check_and_state()
    steps = []
    q = base.require(state,(1,2),steps,"seed")
    p = tuple(range(3,9))
    triples,sixes = [],[]
    for _ in range(max(4,3*records-1)+5):
        a,b,c = [base.require(state,(p[i],q[i]),steps,"build ordinary reserve") for i in range(3)]
        triples.extend((p[3:],q[3:]))
        sixes.append(c)
        p,q = a,b
    sixes.extend((p,q))
    plan = {"record_triples":triples[:records],"record_sixes":sixes[:records],
            "donors":sixes[records:2*records],"backups":sixes[2*records:3*records],
            "auxiliary":sixes[3*records],"reference":triples[records],
            "q_partner":triples[records+1][0],"f_partner":triples[records+2][0],
            "refresh_partners":[g[0] for g in triples[records+3:2*records+3]],
            "neutral_pair":tuple(g[0] for g in triples[2*records+3:2*records+5]),
            "replacement_donors":sixes[3*records+1:3*records+5],
            "g_donor":sixes[3*records+5]}
    return state,plan,{"twelve":twelve,"steps":steps,"menu":base.ledger(state)}


def collect(c, units, plan, mask):
    settings = range(len(c.states))
    q,ref = plan["auxiliary"][0],plan["reference"][0]
    selected = [u["X"][0] for u in units]
    spares = [u["X"][1] for u in units]
    q_backups = [u["X"][2] for u in units]
    f_backups = [u["X"][3] for u in units]
    q_checks = []
    for i,(donor,backup) in enumerate(zip(plan["donors"],plan["backups"],strict=True)):
        assert all(c.shares_part(arm,donor[0],backup[0]) for arm in settings)
        assert [c.shares_part(arm,donor[0],selected[i]) for arm in settings] == [not (arm>>i&1) for arm in settings]
        order = [selected[i],backup[0],q] if mask>>i&1 else [selected[i],q,backup[0]]
        choices = []
        for arm in settings:
            if not arm>>i&1:
                choices.append(selected[i])
            elif mask>>i&1 or base.first_changed(arm,mask,i) is not None:
                choices.append(backup[0])
            else:
                choices.append(q)
        c.step(donor[0],order,f"collect record {i+1}",choices)
        first_changes = [base.first_changed(arm,mask,i+1) for arm in settings]
        physical = [q if j is None else selected[j] for j in first_changes]
        assert [c.physical(arm,q) for arm in settings] == physical
        assert [c.shares_part(arm,q,ref) for arm in settings] == [j is None for j in first_changes]
        q_checks.append({"first_unmasked_changes":first_changes,"physical_q":physical})
        if i==0:
            a,b = plan["neutral_pair"]
            c.step(a,[b],"common outside draw",[b]*len(settings))
    first_changes = [base.first_changed(arm,mask,len(units)) for arm in settings]
    truth = [j is None for j in first_changes]
    q_read = c.trial((q,ref),truth)
    q_winner,f_winner = plan["q_partner"],plan["f_partner"]
    f = c.step(q,[q_winner,*q_backups],"issue F",
               [q_winner if j is None else q_backups[j] for j in first_changes],avoid=spares)
    f_trial = c.trial((f[0],f_winner),truth)
    g = c.step(f[0],[f_winner,*f_backups],"use F to issue G",
               [f_winner if j is None else f_backups[j] for j in first_changes],avoid=spares)
    return f,g,truth,spares,{"q_checks":q_checks,"q_trial":q_read,"F_trial":f_trial}


def untouched(c, donor, reference):
    """Verify the six donor slots are live and still in the common part."""
    for arm,state in enumerate(c.states):
        assert set(donor) <= state.at(c.physical(arm,reference)).names
        assert all(c.physical(arm,n)==n for n in donor)


def replace_f(c, f, g, truth, spares, plan):
    settings = range(len(c.states))
    avoid = [*spares,*g]
    ref = plan["reference"][0]
    d2,d4,d6,replacement = plan["replacement_donors"]
    untouched(c,d2,ref)
    t = c.step(f[1],[d2[0],f[2]],"F2 pays to issue T",
               [d2[0] if active else f[2] for active in truth],avoid=avoid)
    untouched(c,d4,ref)
    u = c.step(f[3],[d4[0],f[4]],"F4 pays to issue U",
               [d4[0] if active else f[4] for active in truth],avoid=avoid)
    untouched(c,d6,ref)
    v = c.step(f[5],[d6[0],t[0]],"F6 pays to issue V",
               [d6[0] if active else t[0] for active in truth],avoid=avoid)
    before_fourth = []
    for arm,state in enumerate(c.states):
        a,b = c.physical(arm,f[2]),c.physical(arm,f[4])
        live_f = sorted(state.live() & set(f))
        if truth[arm]:
            part = state.at(a)
            assert (a,b)==(f[2],f[4]) and live_f==sorted((a,b))
            assert part.names=={a,b} and part.even_odd==(0,2)
        else:
            assert (a,b)==(d2[0],d4[0]) and not live_f
            assert c.shares_part(arm,f[2],ref) and c.shares_part(arm,f[4],ref)
            u_part = state.at(c.physical(arm,u[0]))
            assert u_part.names==set(u) and u_part.even_odd==(30,0)
            t_part = state.at(c.physical(arm,t[1]))
            tail = tuple(c.physical(arm,n) for n in t[1:])
            assert set(tail)<=t_part.names
            assert all(not fixed_word(t_part.root,tuple((n,bit) for n in tail)) for bit in (0,1))
        before_fourth.append({"physical_F3_F5":(a,b),"unspent_original_F":live_f,
                              "first_part":sorted(state.at(a).names)})
    untouched(c,replacement,ref)
    w = c.step(f[2],[replacement[0],f[4]],"remaining F3 pays",
               [f[4] if active else replacement[0] for active in truth],avoid=avoid)
    assert all(state.live().isdisjoint(f) for state in c.states)
    assert all(set(g)<=state.live() for state in c.states)
    assert all(all(c.physical(arm,n)==n for n in g) for arm in settings)
    assert all(c.physical(arm,t[1])==t[1] for arm in settings)
    return {"T":t,"U":u,"V":v,"last_issue":w,"before_fourth":before_fourth,
            "unspent_F":[sorted(s.live()&set(f)) for s in c.states],"unspent_G":[sorted(s.live()&set(g)) for s in c.states]}


def finish(c, g, t, truth, spares, units, plan):
    ref = plan["reference"][0]
    donor = plan["g_donor"]
    untouched(c,donor,ref)
    before = c.trial((g[0],donor[0]),truth)
    bypass = c.trial((t[1],ref),truth)
    new = c.step(g[0],[donor[0],g[1]],"use G after full replacement of F",
                 [donor[0] if active else g[1] for active in truth],avoid=[*spares,t[1],ref])
    newcomer = c.trial((new[0],ref),truth)
    bypass_after = c.trial((t[1],ref),truth)
    fresh = []
    for i,(h,w) in enumerate(zip(spares,plan["refresh_partners"],strict=True)):
        assert all(c.physical(arm,h)==h for arm in range(len(c.states)))
        protect = [*spares[i+1:],ref,t[1],new[0],*(issue[0] for issue in fresh)]
        reply = c.step(h,[w,units[i]["X"][4]],f"refresh record {i+1}",avoid=protect)
        assert [e["accepted_actual_label"]==w for e in c.events[-1]["arms"]] == [not (arm>>i&1) for arm in range(len(c.states))]
        fresh.append(reply)
    refreshed = [c.trial((issue[0],ref),[not (arm>>i&1) for arm in range(len(c.states))]) for i,issue in enumerate(fresh)]
    return {"G_payment_trial":before,"T2_before_G_use":bypass,"paid_issue_of_G":new,
            "G_issue_trial":newcomer,"T2_after_G_use":bypass_after,"refreshed_issues":fresh,"refresh_trials":refreshed,
            "T2_after_refresh":c.trial((t[1],ref),truth),"G_issue_after_refresh":c.trial((new[0],ref),truth)}


def replay(openings, units, plan, mask):
    c = base.SameOrder(openings)
    f,g,truth,spares,prefix = collect(c,units,plan,mask)
    replacement = replace_f(c,f,g,truth,spares,plan)
    later = finish(c,g,replacement["T"],truth,spares,units,plan)
    return {"mask":mask,"F":f,"G":g,"expected":truth,"prefix":prefix,"replacement":replacement,
            "later":later,"events":c.events,"end_menus":[base.ledger(s) for s in c.states]}


def actual_trace(path):
    return [(e["stage"],e["actual_first"],e["actual_partner"],e["arms"][0]["receipt"]) for e in path["events"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records",type=int,default=3,choices=(1,2,3))
    parser.add_argument("--mask",type=int)
    args = parser.parse_args()
    began = time.monotonic()
    count = 1<<args.records
    if args.mask is not None and not 0<=args.mask<count:
        parser.error("--mask must fit the number of records")
    state,plan,launch = prepare(args.records)
    rows = [base.opening(state,plan,arm) for arm in range(count)]
    units = rows[0][1]
    assert all([tuple(u[k] for k in ("X","Y","D")) for u in variant] ==
               [tuple(u[k] for k in ("X","Y","D")) for u in units] for _,variant,_ in rows)
    masks = [args.mask] if args.mask is not None else range(count)
    paths = [replay([s for s,_,_ in rows],units,plan,mask) for mask in masks]
    assert all(actual_trace(p)==actual_trace(paths[0]) for p in paths)
    for path in paths:
        for first,second in zip(paths[0]["events"],path["events"],strict=True):
            assert first["avoid_until_tail"]==second["avoid_until_tail"]
            a,b = first["priority"],second["priority"]
            assert a==b or (first["stage"].startswith("collect record") and a[0]==b[0] and a[1:]==b[1:][::-1])
    result = {"records":args.records,"plan":plan,"launch":launch,"ready":[row for _,_,row in rows],
              "roles":units,"paths":paths,"resources":base.resources(began),
              "three_draw_source_sha256":hashlib.sha256(BASE.read_bytes()).hexdigest(),
              "registration_sha256":hashlib.sha256((HERE.parent/"dependence.md").read_bytes()).hexdigest()}
    print(json.dumps(result,separators=(",",":")))


if __name__=="__main__":
    main()

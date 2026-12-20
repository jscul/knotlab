"""A finite literal replay of one paid trace under all designated rank masks."""

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from itertools import combinations
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-BOTH-20261219-001/replayA"))
from literal_parts import ledger, require, resources, seed_check_and_state


def prepare(records):
    state, twelve = seed_check_and_state()
    steps = []
    q = require(state, (1,2), steps, "seed")
    p = tuple(range(3,9))
    triples, sixes = [], []
    for _ in range(max(4, 3*records-1)):
        a,b,c = [require(state, (p[i],q[i]), steps, "build ordinary reserve") for i in range(3)]
        triples.extend((p[3:],q[3:]))
        sixes.append(c)
        p,q = a,b
    sixes.extend((p,q))
    plan = {"record_triples":triples[:records],"record_sixes":sixes[:records],
            "donors":sixes[records:2*records],"backups":sixes[2*records:3*records],
            "auxiliary":sixes[3*records],"reference":triples[records],
            "q_partner":triples[records+1][0],"f_partner":triples[records+2][0],
            "refresh_partners":[g[0] for g in triples[records+3:2*records+3]],
            "neutral_pair":tuple(g[0] for g in triples[2*records+3:2*records+5])}
    assert len(plan["neutral_pair"]) == 2 and len(plan["refresh_partners"]) == records
    return state,plan,{"twelve":twelve,"steps":steps,"menu":ledger(state)}


def opening(state, plan, changed):
    ready = state.copy()
    steps, units = [], []
    for i, (p,a) in enumerate(zip(plan["record_triples"],plan["record_sixes"],strict=True)):
        x = require(ready,(p[0],p[2] if changed>>i&1 else a[0]),steps,"founding record")
        units.append({"X":x,"P":p,"A":a})
    for i, unit in enumerate(units):
        p,a = unit["P"],unit["A"]
        unit["Y"] = require(ready,(p[1],a[0] if changed>>i&1 else p[2]),steps,"redeem waiting pair")
    for i, unit in enumerate(units):
        y = unit["Y"]
        d = require(ready,y[:2],steps,"common second-issue double")
        unit["D"] = d
        continuing = ready.at(plan["reference"][0]).names
        if changed>>i&1:
            assert ready.at(unit["X"][0]).names == set(unit["X"])
            assert ready.at(unit["X"][0]).even_odd == (30,0)
            assert set(y[2:]+d) <= continuing
        else:
            assert ready.at(y[2]).names == set(y[2:]+d)
            assert set(unit["X"]) <= continuing
    return ready,units,{"steps":steps,"menu":ledger(ready)}


def pay_trial(state, physical, expected=None):
    trace = []
    issue = state.copy().birth(physical,trace,"test named pair")
    if expected is not None:
        assert bool(issue) == expected
    return {"pays":bool(issue),**trace[0]}


class SameOrder:
    """Match each rival directly to actual, changing one survivor on a redraw."""

    def __init__(self, openings):
        self.states = [state.copy() for state in openings]
        self.maps = [{n:n for n in state.live()} for state in self.states]
        self.events = []
        roster = self.states[0].live()
        assert all(state.live()==roster for state in self.states)

    def physical(self, arm, name):
        return self.maps[arm][name]

    def shares_part(self, arm, a, b):
        s,m = self.states[arm],self.maps[arm]
        return m[b] in s.at(m[a]).names

    def trial(self, pair, truths):
        return [pay_trial(state,tuple(mapping[n] for n in pair),truth)
                for state,mapping,truth in zip(self.states,self.maps,truths,strict=True)]

    def step(self, first, priority, label, expected=None, avoid=()):
        roster = self.states[0].live()
        assert first in roster and set(priority)<=roster-{first} and len(set(priority))==len(priority)
        assert not set(avoid).intersection(priority)
        tail = roster-{first,*priority}
        order = list(priority)+sorted(tail-set(avoid))+sorted(tail.intersection(avoid))
        assert len(order)==len(roster)-1 and set(order)==roster-{first}
        chosen = []
        selected = []
        for arm,(state,mapping) in enumerate(zip(self.states,self.maps,strict=True)):
            assert mapping.keys()==roster and set(mapping.values())==state.live()
            physical_first = mapping[first]
            partners = state.at(physical_first).names-{physical_first}
            other = next(n for n in order if mapping[n] in partners)
            if expected is not None:
                assert other==expected[arm], (label,arm,other,expected[arm])
            assert other not in avoid, (label,arm,other)
            chosen.append(other)
            selected.append((physical_first,mapping[other],order.index(other)+1))

        winner = chosen[0]
        actual_issue = None
        actions = []
        for arm,(state,mapping) in enumerate(zip(self.states,self.maps,strict=True)):
            a,b,rank = selected[arm]
            receipt = []
            issue = require(state,(a,b),receipt,label)
            if arm==0:
                actual_issue = issue
            previous = mapping.copy()
            other = chosen[arm]
            swap = None
            if other!=winner:
                swap = {"live_actual_label":other,"former_physical":mapping[other],"new_physical":mapping[winner]}
                mapping[other] = mapping[winner]
            del mapping[first],mapping[winner]
            mapping.update(zip(actual_issue,issue,strict=True))
            after = self.states[0].live()
            assert mapping.keys()==after and set(mapping.values())==state.live()
            assert {n for n in previous.keys()&mapping.keys() if previous[n]!=mapping[n]} == ({other} if swap else set())
            row = receipt[0]
            assert row["eligible"] == len(roster)
            assert Fraction(row["price"]) == sum(Fraction(1, len(roster)*d) for d in row["degrees"])
            actions.append({"accepted_actual_label":other,"rank":rank,"receipt":row,
                            "ordered_marginal_price":str(Fraction(1,len(roster)*row["degrees"][0])),
                            "displaced_survivor":swap})
        assert all(n==v for n,v in self.maps[0].items())
        self.events.append({"stage":label,"actual_first":first,"priority":priority,
                            "avoid_until_tail":avoid,"actual_partner":winner,"arms":actions})
        return actual_issue


def first_changed(changed, mask, attempted):
    return next((i for i in range(attempted) if changed>>i&1 and not mask>>i&1),None)


def f_free_test(coupling, f, records):
    actual = coupling.states[0]
    singles = [1<<i for i in range(records)]
    offered = 0
    sets = [0]*(1<<records)
    examples = {}
    for part in actual.factors:
        for a,b in combinations(sorted(part.names-set(f)),2):
            offered += 1
            lost = sum(1<<i for i,s in enumerate(singles) if not coupling.shares_part(s,a,b))
            sets[lost] += 1
            examples.setdefault(lost,(a,b))
    return {"actual_f_free_offers":offered,"lost_single_settings_counts":sets,"examples":examples,
            "f_free_pairs_requiring_all":sets[-1]}


def f_free_list(coupling, spares, partners):
    rows = []
    for changed,(state,mapping) in enumerate(zip(coupling.states,coupling.maps,strict=True)):
        cut = state.copy()
        trace = []
        first_refusal = None
        for i,(h,w) in enumerate(zip(spares,partners,strict=True)):
            if not cut.birth((mapping[h],mapping[w]),trace,"F-free spare and outside partner"):
                first_refusal = i
                break
        expected = next((i for i in range(len(spares)) if changed>>i&1),None)
        assert first_refusal == expected
        rows.append({"first_refusal":first_refusal,"receipts":trace})
    return rows


def redraw(openings, units, plan, mask, cleanup=True):
    records = len(units)
    all_settings = range(1<<records)
    q,ref = plan["auxiliary"][0],plan["reference"][0]
    q_partner,f_partner = plan["q_partner"],plan["f_partner"]
    selected = [u["X"][0] for u in units]
    spares = [u["X"][1] for u in units]
    q_backups = [u["X"][2] for u in units]
    f_backups = [u["X"][3] for u in units]
    refresh_backups = [u["X"][4] for u in units]
    c = SameOrder(openings)
    q_checks = []
    for i, (x,b) in enumerate(zip(plan["donors"],plan["backups"],strict=True)):
        assert all(c.shares_part(arm,x[0],b[0]) for arm in all_settings)
        assert [c.shares_part(arm,x[0],selected[i]) for arm in all_settings] == [not(arm>>i&1) for arm in all_settings]
        order = [selected[i],b[0],q] if mask>>i&1 else [selected[i],q,b[0]]
        choices = []
        for changed in all_settings:
            if not changed>>i&1:
                choices.append(selected[i])
            elif mask>>i&1 or first_changed(changed,mask,i) is not None:
                choices.append(b[0])
            else:
                choices.append(q)
        c.step(x[0],order,f"collect record {i+1}",choices)
        state = []
        for changed in all_settings:
            j = first_changed(changed,mask,i+1)
            physical = c.physical(changed,q)
            assert physical == (q if j is None else selected[j])
            assert c.shares_part(changed,q,ref) == (j is None)
            state.append({"physical_q":physical,"first_unmasked_change":j})
        q_checks.append(state)
        if i == 0:
            n1,n2 = plan["neutral_pair"]
            c.step(n1,[n2],"common outside draw",[n2]*len(all_settings))

    indices = [first_changed(changed,mask,records) for changed in all_settings]
    conjunction = [i is None for i in indices]
    old_q = c.trial((q,ref),conjunction)
    q_choices = [q_partner if j is None else q_backups[j] for j in indices]
    f = c.step(q,[q_partner,*q_backups],"issue F",q_choices,avoid=spares)
    without_f = f_free_test(c,f,records) if mask==0 and records>=3 else None
    if without_f is not None:
        assert not without_f["f_free_pairs_requiring_all"]
        without_f["longer_list"]=f_free_list(c,spares,plan["refresh_partners"])
    f_trials = c.trial((f[0],f_partner),conjunction)
    choices = [f_partner if j is None else f_backups[j] for j in indices]
    g = c.step(f[0],[f_partner,*f_backups],"use F to issue G",choices,avoid=spares)
    g_before = c.trial((g[0],ref),conjunction)

    if cleanup:
        t = c.step(f[1],[f[2]],"spend F slots 2 and 3",[f[2]]*len(all_settings),avoid=spares)
        c.step(f[3],[f[4]],"spend F slots 4 and 5",[f[4]]*len(all_settings),avoid=spares)
        c.step(f[5],[t[0]],"spend F slot 6",[t[0]]*len(all_settings),avoid=spares)
        assert all(state.live().isdisjoint(f) for state in c.states)
    unspent = [sorted(s.live()&set(f)) for s in c.states]
    g_after_cleanup = c.trial((g[0],ref),conjunction)

    fresh = []
    for i,(h,w) in enumerate(zip(spares,plan["refresh_partners"],strict=True)):
        assert all(c.physical(arm,h)==h for arm in all_settings)
        avoid = [*spares[i+1:], g[0],ref,*(issue[0] for issue in fresh)]
        refresh = c.step(h,[w,refresh_backups[i]],f"refresh record {i+1}",avoid=avoid)
        last = c.events[-1]["arms"]
        assert [a["accepted_actual_label"]==w for a in last] == [not(changed>>i&1) for changed in all_settings]
        fresh.append(refresh)
    refreshed = [c.trial((issue[0],ref),[not(mask_>>i&1) for mask_ in all_settings]) for i,issue in enumerate(fresh)]
    g_after_refresh = c.trial((g[0],ref),conjunction)
    actual_trace = [{"actual_first":e["actual_first"],"actual_partner":e["actual_partner"],
                     "actual_issue":e["arms"][0]["receipt"]["issued"]} for e in c.events]
    return {"mask":mask,"events":c.events,"actual_trace":actual_trace,"auxiliary_turns":q_checks,
            "q_test":old_q,"F":f,"F_trial":f_trials,"F_free":without_f,"G":g,
            "G_before_cleanup":g_before,"F_remaining_after_cleanup":unspent,
            "G_after_cleanup":g_after_cleanup,"G_after_refresh":g_after_refresh,"refreshed_issues":fresh,
            "refreshed_trials":refreshed,"end_menus":[ledger(s) for s in c.states]}


def common_list_control(openings, units):
    c = SameOrder(openings)
    born = []
    for i, u in enumerate(units):
        a,b = u["X"][:2]
        born.append(c.step(a,[b],f"common internal double {i+1}",[b]*len(openings)))
    answers = []
    for i,j in combinations(range(len(units)),2):
        answers.append({"records":(i,j),"trial":c.trial((born[i][0],born[j][0]),
                        [not(changed & ((1<<i)|(1<<j))) for changed in range(len(openings))])})
    return {"events":c.events,"answers":answers}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=int, default=3, choices=(1,2,3))
    parser.add_argument("--mask",type=int)
    parser.add_argument("--no-cleanup",action="store_true")
    args = parser.parse_args()
    began = time.monotonic()
    n = 1<<args.records
    if args.mask is not None and not 0<=args.mask<n:
        parser.error("--mask must fit the record count")
    initial,plan,launch = prepare(args.records)
    all_arms = [opening(initial,plan,changed) for changed in range(n)]
    states = [state for state,_,_ in all_arms]
    units = all_arms[0][1]
    assert all([(u["X"],u["Y"],u["D"]) for u in variant]==[(u["X"],u["Y"],u["D"]) for u in units]
               for _,variant,_ in all_arms)
    masks = [args.mask] if args.mask is not None else range(n)
    paths = [redraw(states,units,plan,mask,not args.no_cleanup) for mask in masks]
    assert all(row["actual_trace"]==paths[0]["actual_trace"] for row in paths)
    assert all(e["avoid_until_tail"]==base["avoid_until_tail"]
               for path in paths for e,base in zip(path["events"],paths[0]["events"],strict=True))
    assert all(e["priority"]==base["priority"] or (e["stage"].startswith("collect record") and
               e["priority"][0]==base["priority"][0] and e["priority"][1:]==base["priority"][1:][::-1])
               for path in paths for e,base in zip(path["events"],paths[0]["events"],strict=True))
    result = {"records":args.records,"plan":plan,"launch":launch,"ready":[row for _,_,row in all_arms],
              "roles":units,"paths":paths}
    if args.records>=2 and args.mask in (None,0):
        result["common_list_control"]=common_list_control(states,units)
    result["resources"] = resources(began)
    registration = Path(__file__).parents[1]/"dependence.md"
    result["registration_sha256"]=hashlib.sha256(registration.read_bytes()).hexdigest()
    print(json.dumps(result,separators=(",",":")))


if __name__=="__main__":
    main()

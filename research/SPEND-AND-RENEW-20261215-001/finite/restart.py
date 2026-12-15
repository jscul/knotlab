"""Full issue spending, a literal restart, and earlier-loss controls."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001" / "code"))
import law3 as law

SEED_TO_EVEN = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))
OLD_CROSS_VARIANTS = {"none": (), "first": (0,), "second": (1,), "both": (0,1)}


def design(pilot=False, old_crosses=()):
    tape = [{"tag": f"seed_{i}", "pair": p, "rank": i, "issue": law.six(i)}
            for i,p in enumerate(SEED_TO_EVEN,1)]
    watch, rival, births, relay, restart = {}, {}, {}, [], None

    def pay(pair,tag):
        rank = len(tape)+1
        fresh = law.six(rank)
        tape.append({"tag":tag,"pair":tuple(pair),"rank":rank,"issue":fresh})
        return fresh

    def triple(raw,tag):
        return tuple(pay(raw[i:i+2],f"{tag}{1+i//2}") for i in (0,2,4))

    def entrance(raw,label):
        s,t,d = triple(raw,f"{label}_outer")
        a,b,c = triple(s,f"{label}_inner")
        w = pay((a[0],t[0]),label)
        rank = len(tape)
        watch[rank],rival[rank] = (d[0],t[3]),t[1:3]
        births[rank] = {"tag":label,"even_six_at_entry":raw,"entrance_role_groups":(a,b,c,t,d),
                        "released":d,"arms":(b,c),"parked_spares":(a,t)}
        return rank,w,a,b,c,t

    def advance(prior,raw,b,c,spares,label):
        a1,b1,c1 = triple(raw,f"{label}_retire")
        new = pay((b[0],a1[0]),label)
        rank = len(tape)
        watch[rank] = (c[0],b[1])
        rival[rank] = (spares[0][1],spares[1][4])
        births[rank] = {"tag":label,"released":c,"arms":(b1,c1),"parked_spares":spares}
        relay.append((prior,rank))
        return rank,new,a1,b1,c1

    f,w,a,b,c,t = entrance(law.six(6),"f")
    g,w,a1,b1,c1 = advance(f,w,b,c,(a,t),"g")
    if not pilot:
        h,w,a2,b2,c2 = advance(g,w,b1,c1,(a,t),"h")
        triple(w,"h_distant_retire")
        h_expiry = len(tape)
        possible_crosses = ((a1[1],t[5]),(a2[1],a[5]))
        added = tuple(possible_crosses[i] for i in old_crosses)
        for i,pair in enumerate(added,1):
            pay(pair,f"cut_old_bypass_{i}")
        enter_at = len(tape)
        new,w2,p,q,r,t2 = entrance(c1,"restarted_f")
        relay.append((h,new))
        restart = {"ranks":(f,g,h,new),"entry_six":c1,"spent_h_issue_by":h_expiry,
                   "last_outside_before_entry":enter_at,"older_guard_group":a1,
                   "added_old_crosses":added}
        r1,w2,p1,q1,r1b = advance(new,w2,q,r,(p,t2),"restarted_g")
        advance(r1,w2,q1,r1b,(p,t2),"restarted_h")
    return tape,watch,rival,births,relay,restart


def home(states,name):
    return next((p for p in states if name in p.varof),None)


def meeting(states,pair):
    a,b = (home(states,n) for n in pair)
    if a is None or b is None:
        return "missing"
    return "offered" if a is b and law.meets(a,*pair) else "refused"


def pay(state,pair,rank):
    assert meeting(state,pair) == "offered", (rank,pair,meeting(state,pair))
    p = home(state,pair[0])
    return tuple(q for q in state if p is not q)+tuple(law.birth(p,*pair,law.six(rank)))


def walk(state,tape,start,target,changed,watch,own_watch):
    branch = state
    own = None
    for i in range(start,target+1):
        pair = changed if i == start else tape[i-1]["pair"]
        check = meeting(branch,pair)
        if check != "offered":
            return {"outcome":f"{check} payment","stopped_at":i,"own_watch_after":own}
        before = branch
        try:
            branch = pay(branch,pair,i)
        except law.TooBig as e:
            return {"outcome":"word block limit","stopped_at":i,"needed_width":str(e),"own_watch_after":own}
        if i == start:
            own = meeting(branch,own_watch)
    both = (meeting(before,watch),meeting(branch,watch))
    status = {("offered","offered"):"restored",("offered","refused"):"lost again"}.get(both)
    if status is None:
        status = "missing watch" if "missing" in both else "watch already refused"
    return {"outcome":status,"target_before_after":both,"own_watch_after":own}


def report_census(state,tape,start,stop,source_watch,watch):
    pair = tape[start-1]["pair"]
    protection = {n for row in tape[start-1:stop] for n in row["pair"]}.union(source_watch,watch)
    slots = defaultdict(list)
    for alt in combinations(sorted(home(state,pair[0]).names),2):
        if set(alt) != set(pair):
            key = tuple(sorted((law.origin(n), n if n in protection else 0) for n in alt))
            slots[key].append(alt)
    summary, strong, examples = Counter(),0,{}
    for alts in slots.values():
        representative = alts[0]
        outcome = walk(state,tape,start,stop,representative,watch,source_watch)
        summary[outcome["outcome"]] += len(alts)
        strong += len(alts) if outcome["outcome"] == "restored" and outcome["own_watch_after"] == "offered" else 0
        examples.setdefault(outcome["outcome"],{"alternative":representative,**outcome})
    return {"source":start,"target":stop,"all_pairs":sum(summary.values()),"classes":len(slots),
            "strongly_restored":strong,"outcomes":dict(summary),"representatives":examples}


def family_window(tape,states,start,stop):
    e = tape[start-1]
    a = set(home(states[start-1],e["pair"][0]).names).difference(e["pair"]).union(e["issue"])
    records = []
    for row in tape[start:stop]:
        if row["pair"][0] not in a:
            assert row["pair"][1] not in a
            continue
        c,v = row["acting_part"],len(a)
        assert set(row["pair"]) <= a
        records.append((row["rank"],c,v,F(2,v*(c-1))))
        a.difference_update(row["pair"])
        a.update(row["issue"])
    return records


def verify_words(tape,watch,rival,births,links,restart,bypass,nonloss,distinguish_watches,one_cross_bypass):
    sys.path.insert(0,str(RESEARCH / "FRESH-RETURNS-20261215-001" / "replay"))
    from fresh import Diagram, Row, SEED, factor, verify_factor, odds_at_fixed_exterior
    from fresh import literal_play, names_mask, word_filter, reverse_payment

    d = Diagram()
    actual = [(d.primitive(SEED),frozenset(SEED))]

    def apply(state,step,pair=None):
        a,b = step["pair"] if pair is None else pair
        assert {a,b} <= state[1] and d.meet(state[0],(a,b)), (step["rank"],a,b)
        row = Row(a,b,step["issue"],names_mask(step["issue"]))
        after = literal_play(d,*state,(row,))
        if pair is not None:
            reverse_payment(d,state,after,row)
        return after

    def pre_entrance(groups):
        even_and_odd = [(word_filter(d,g,{2,4}),word_filter(d,g,{1,3,5})) for g in groups]
        expected = 0
        for a,b,c,t,u in product(range(2),repeat=5):
            s = 1 ^ a ^ b ^ c
            if a == b == c == 1 or s+t+u != 1:
                continue
            component = d.negate(0)
            for pair,bit in zip(even_and_odd,(a,b,c,t,u),strict=True):
                component = d.and_(component,pair[bit])
            expected = d.negate(d.and_(d.negate(expected),d.negate(component)))
        return expected

    for row in tape:
        k = row["rank"]
        before = actual[-1]
        after = apply(before,row)
        actual.append(after)
        if k in births:
            assert d.meet(before[0],watch[k]) and not d.meet(after[0],watch[k]),k
            factor(d,after,births[k]["released"],{2,4})
            if "entrance_role_groups" in births[k]:
                groups = births[k]["entrance_role_groups"]
                verify_factor(d,before,(n for g in groups for n in g),pre_entrance(groups))

    def branch(source,target,winner,expect,odd,own_watch=True):
        state = apply(actual[source-1],tape[source-1],winner)
        if own_watch is not None:
            assert d.meet(state[0],watch[source]) == own_watch,(source,winner)
        for row in tape[source:target]:
            if not set(row["pair"]) <= state[1]:
                return "missing payment"
            if not d.meet(state[0],row["pair"]):
                return "refused payment"
            if row["rank"] == target:
                assert d.meet(state[0],watch[target]),(source,target,winner)
            state = apply(state,row)
            if odd and row["rank"] == restart["last_outside_before_entry"]:
                assert odds_at_fixed_exterior(d,state,restart["entry_six"]),(source,target,winner)
        out = "restored" if d.meet(state[0],watch[target]) else "lost again"
        assert expect==out,(source,target,winner,expect,out)
        return out

    primary = {}
    for source,target in links:
        odd = restart is not None and target == restart["ranks"][-1]
        primary[f"{source}->{target}"] = branch(source,target,rival[source],"restored",odd)
        assert primary[f"{source}->{target}"] == "restored"
    if restart:
        _,g,_,target = restart["ranks"]
        out = branch(g,target,rival[g],bypass,bypass == "restored")
        assert out == bypass,(out,bypass)
        primary[f"{g}->{target}"] = out
        if one_cross_bypass:
            restored = branch(g,target,one_cross_bypass,"restored",True)
            assert restored == "restored"
            primary[f"{g}->{target} additional rival {one_cross_bypass}"] = restored
        if nonloss:
            previous,alternative = nonloss
            primary[f"nonloss {previous}->{target}"] = branch(previous,target,alternative,"restored",True,None)
            assert primary[f"nonloss {previous}->{target}"] == "restored"
        for pair,outcome in distinguish_watches:
            saved_own = outcome["own_watch_after"] == "offered"
            d_result = branch(g,restart["ranks"][2],pair,outcome["outcome"],False,saved_own)
            assert d_result == outcome["outcome"]
    return primary


def run(pilot=False,variant="none",all_earlier=False):
    old_crosses = OLD_CROSS_VARIANTS[variant]
    tape,watch,rival,births,links,restart = design(pilot,old_crosses)
    state = (law.seed_part(),)
    states = [state]
    losses = {}
    for row in tape:
        rank,pair = row["rank"],row["pair"]
        part = home(state,pair[0])
        size = len(part.names)
        row["acting_part"] = size
        row["global_size"] = sum(len(p.names) for p in state)
        row["price"] = F(2,row["global_size"]*(size-1))
        state = pay(state,pair,rank)
        states.append(state)
        row["parts_after"] = sorted(len(p.names) for p in state)
        previous = set(part.names).difference(pair)
        gains = [len(previous.intersection(p.names)) for p in state]
        row["old_losses"] = len(previous)*(len(previous)-1)//2 - sum(s*(s-1)//2 for s in gains)
        if rank in births:
            assert row["old_losses"] > 0 and meeting(states[-2],watch[rank]) == "offered"
            assert meeting(state,watch[rank]) == "refused",(rank,watch[rank])
            assert set(home(state,births[rank]["released"][0]).names) == set(births[rank]["released"])
        if row["old_losses"]:
            losses[rank] = row["old_losses"]
            if rank not in watch:
                # Use one actual surviving lost watch when reporting an older unmarked source.
                watch[rank] = next(p for p in combinations(sorted(previous),2) if meeting(state,p) == "refused")

    assert set(losses).intersection(range(7,len(tape)+1)) == set(births),losses
    results = []
    for source,target in links:
        outcomes = walk(states[source-1],tape,source,target,rival[source],watch[target],watch[source])
        assert outcomes["outcome"] == "restored" and outcomes["own_watch_after"] == "offered",(source,target,outcomes)
        source_names = set(tape[source-1]["issue"])
        spending = [(row["rank"], sorted(source_names.intersection(row["pair"])))
                    for row in tape[source:target-1] if source_names.intersection(row["pair"])]
        assert source_names == {n for _,paid in spending for n in paid} and len(spending)==3
        family = family_window(tape,states,source,target)
        results.append({"source":source,"target":target,"rival":rival[source],**outcomes,
                        "source_issue_spending":spending,"literal_omission_stops":spending[0][0],
                        "n_family_payments":len(family),"family_pairs":family,
                        "named_family_path_price":prod(r[3] for r in family),
                        "named_global_path_price":prod(row["price"] for row in tape[source:target])})

    earlier,census,bypass,nonloss,nonloss_result,distinguish_watches = {},[],None,None,None,[]
    one_cross_bypass = None
    if restart:
        f,g,h,again = restart["ranks"]
        earlier = walk(states[g-1],tape,g,again,rival[g],watch[again],watch[g])
        bypass = earlier["outcome"]
        if variant in {"none","both"}:
            assert (bypass == "restored") == (variant == "none"),(variant,earlier)
        targets = {(source,again) for source in losses if source<h}
        targets.update({(f,h),(h,again+4)})
        if all_earlier:
            targets.update((source,target) for target in births for source in losses if source<target-4
                           and (source,target) not in links)
        for source,target in sorted(targets,key=lambda p:(p[1],p[0])):
            case = report_census(states[source-1],tape,source,target,watch[source],watch[target])
            census.append(case)
        older_relay = next(p for p in census if (p["source"],p["target"]) == (g,again))
        assert older_relay["outcomes"].get("word block limit",0) == 0,older_relay
        if variant in {"none","both"}:
            assert (older_relay["outcomes"].get("restored",0)>0) == (variant == "none"),older_relay
        if variant in {"first","second"}:
            one_cross_bypass = older_relay["representatives"]["restored"]["alternative"]
            assert older_relay["representatives"]["restored"]["own_watch_after"] == "offered"
        if variant == "none":
            for pair in ((69,64),(87,64)):
                distinguish_watches.append((pair,walk(states[g-1],tape,g,h,pair,watch[h],watch[g])))
            results_by_watch = [(x["own_watch_after"],x["outcome"]) for _,x in distinguish_watches]
            assert results_by_watch == [("refused","restored"),("offered","lost again")],results_by_watch
        if variant == "both":
            nonloss = g-1,rival[g]
            assert losses.get(g-1,0) == 0
            nonloss_result = walk(states[g-2],tape,g-1,again,rival[g],watch[again],watch[g])
            assert nonloss_result["outcome"] == "restored",nonloss_result

    independent = verify_words(tape,watch,rival,births,links,restart,bypass,nonloss,distinguish_watches,one_cross_bypass)
    return {"source_seed":SEED_TO_EVEN,"old_cross_variant":variant,"added_crosses":len(old_crosses),
            "tape":tape,"watches":watch,
            "rivals":rival,"roles":births,"links":results,"restart":restart,
            "global_named_tape_price":prod(row["price"] for row in tape),"loss_counts":losses,
            "word_check":independent,"earlier_fixed_rival":earlier,"earlier_rival_census":census,
            "nonloss_control":nonloss_result,"two_watches_control":distinguish_watches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    parser.add_argument("--variant",choices=OLD_CROSS_VARIANTS,action="append")
    parser.add_argument("--all-earlier",action="store_true")
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    cases = ("none",) if args.pilot else (args.variant or ("none","both"))
    result = [run(args.pilot,c,args.all_earlier) for c in cases]
    if args.output:
        args.output.write_text(json.dumps(result,default=str,indent=2)+"\n")
    for item in result:
        print("crosses",item["old_cross_variant"],"physical losses",item["loss_counts"],
              "named independent checks",item["word_check"])
        for case in item["earlier_rival_census"]:
            print(case["source"],case["target"],case["all_pairs"],case["outcomes"],
                  "strong restored",case["strongly_restored"])


if __name__ == "__main__":
    main()

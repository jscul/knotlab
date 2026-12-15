"""A fully spent two-join loss, then a fully spent return to J."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import prod
from pathlib import Path
import json
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(RESEARCH / "TWO-RETURNS-20261215-001" / "finite"),
                str(RESEARCH / "SPEND-AND-RENEW-20261215-001" / "finite")]
from endpoints import (Diagram, check_j_pretype, factor, odds_at_fixed_exterior, word_filter,
                       word_pay, word_permission, word_state)
from restart import family_window, home, law, meeting, pay


SEED_PREPARATION = (
    (1,2), (3,9), (4,10), (5,11), (15,21), (16,22), (17,23), (27,33),
    (28,34), (29,35), (39,45), (40,46), (41,47), (57,63), (58,64), (59,60),
)


def design(new_group=True, route="paying_six", pilot=False, retire_filter=False):
    rows = []

    def append(pair,tag):
        rank = len(rows)+1
        issue = law.six(rank)
        rows.append({"rank":rank,"pair":tuple(pair),"issue":issue,"tag":tag})
        return issue

    def retire(names,label):
        return tuple(append(names[i:i+2],label) for i in (0,2,4))

    def open_j(names):
        a = append(names[:2],"J_first_double")
        b = append(names[2:4],"J_second_double")
        append((a[0],b[0]),"J")
        return (names[4:],a,b),(names[4],a[1])

    for pair in SEED_PREPARATION:
        append(pair,"prepare")
    f_issue = append((12,51),"f")
    f = len(rows)
    append((13,14),"redeem_X")
    wait = append((78,82),"make_R" if new_group else "ordinary_wait")
    r = wait if new_group else tuple(range(69,75))
    first_w_child,*_ = retire(f_issue,"retire_f_issue")
    g_issue = append((61,r[0]),"g")
    g = len(rows)
    roles = {"f":f,"f_watch":(13,52),"f_rival":(99,100),"f_issue":f_issue,
             "g":g,"g_watch":(101,first_w_child[0]),"g_rival":(r[0],r[-1]),"g_issue":g_issue,
             "R":r,"R_common_inputs_at_f":(78,82) if new_group else (r[0],),"guard_U":tuple(range(99,105))}
    if pilot:
        return rows,roles
    retire(g_issue,"retire_g_issue")
    if route == "older_guard_six":
        d_names = roles["guard_U"]
        roles["D_entry"] = len(rows)
    else:
        v = append(r[1:3],"make_V_by_original_double")
        v_rank = len(rows)
        a = append(v[:2],"odd_filter_first_double")
        b = append(v[2:4],"odd_filter_second_double")
        append((a[0],b[0]),"odd_filter_cross")
        filter_issue = append((v[4],a[1]),"odd_filter_last_cross")
        roles["V"],roles["V_rank"],roles["V_filter_end"] = v,v_rank,len(rows)
        if retire_filter:
            roles["h"],roles["h_issue"] = len(rows),filter_issue
            retire(filter_issue,"retire_filter_issue")
        d_names = append(r[3:5],"release_D")
        roles["D_entry"] = len(rows)
    groups,watch = open_j(d_names)
    roles.update(J=len(rows),J_groups=groups,J_watch=watch,D_names=d_names)
    return rows,roles


def full_mixed_sections(diagram,state,names):
    missing = diagram.negate(state[0])
    mixed = word_filter(diagram,names,{1,2,3,4,5})
    assert diagram.and_(missing,mixed)==missing
    for weights in ({2,4},{1,3,5}):
        section = word_filter(diagram,names,weights)
        words = diagram.and_(missing,section)
        outside = diagram.exists(words,set(names))
        assert outside and words==diagram.and_(outside,section)


def actual_tape(rows,roles):
    diagram = Diagram()
    words = [word_state(diagram)]
    states = [(law.seed_part(),)]
    watches = {roles[k]:roles[f"{k}_watch"] for k in ("f","g","J") if k in roles}
    for row in rows:
        rank,pair = row["rank"],row["pair"]
        before = states[-1]
        part = home(before,pair[0])
        size = len(part.names)
        total = sum(len(p.names) for p in before)
        assert word_permission(diagram,words[-1],pair)=="offered"
        states.append(pay(before,pair,rank))
        words.append(word_pay(diagram,words[-1],row))
        survivors = set(part.names).difference(pair)
        still_meet = [len(survivors.intersection(q.names)) for q in states[-1]]
        losses = len(survivors)*(len(survivors)-1)//2 - sum(s*(s-1)//2 for s in still_meet)
        row.update(acting_part=size,global_size=total,price=Fraction(2,total*(size-1)),lost_meetings=losses,
                   parts_after=sorted(len(q.names) for q in states[-1]))
        if rank in watches:
            watch = watches[rank]
            assert meeting(before,watch)==word_permission(diagram,words[-2],watch)=="offered"
            assert meeting(states[-1],watch)==word_permission(diagram,words[-1],watch)=="refused"
    full_mixed_sections(diagram,words[roles["g"]-1],roles["R"])
    factor(diagram,words[roles["g"]],roles["guard_U"],{2,4})
    if "J" in roles:
        check_j_pretype(diagram,words[roles["J"]-1],roles["J_groups"])
        factor(diagram,words[roles["D_entry"]],roles["D_names"],{2,4})
    return diagram,words,states


def branch_price(state,words,diagram,pair):
    if state is not None:
        size = len(home(state,pair[0]).names)
    else:
        size = 1 + sum(diagram.meet(words[0],(pair[0],n)) for n in words[1] if n!=pair[0])
    return Fraction(2,len(words[1])*(size-1)),size


def literal_branch(diagram,words,states,rows,roles,source,target,rival,details=True):
    state = words[source-1]
    native = states[source-1]
    watches = {roles[k]:roles[f"{k}_watch"] for k in ("f","g","h","J") if f"{k}_watch" in roles}
    result = {"source":source,"target":target,"rival":rival,"watches":{},"paid_prices":[]}
    for row in rows[source-1:target]:
        rank = row["rank"]
        if rank==source and rival is None:
            native = None
            continue
        pair = rival if rank==source else row["pair"]
        permission = word_permission(diagram,state,pair)
        if permission!="offered":
            result.update(outcome=permission,stopped_at=rank,payment=pair,
                          missing_inputs=sorted(set(pair).difference(state[1])))
            break
        if rank in watches:
            result["watches"][rank] = [word_permission(diagram,state,watches[rank])]
        if details:
            price,size = branch_price(native,state,diagram,pair)
            result["paid_prices"].append((rank,size,len(state[1]),price))
        state = word_pay(diagram,state,row,pair)
        if details and native is not None:
            try:
                native = pay(native,pair,rank)
            except law.TooBig:
                native = None
        if rank in watches:
            result["watches"][rank].append(word_permission(diagram,state,watches[rank]))
        if details and rank==roles.get("D_entry"):
            result["full_odd_at_D"] = odds_at_fixed_exterior(diagram,state,roles["D_names"])
        if details and rank==roles.get("V_rank"):
            result["full_odd_at_V"] = odds_at_fixed_exterior(diagram,state,roles["V"])
    else:
        result["outcome"] = ("saved" if result["watches"][target]==["offered","offered"] else "lost")
    result["named_global_price"] = prod(row[3] for row in result["paid_prices"])
    return result


def filter_test(diagram,words,rows,roles):
    start = roles["V_rank"]
    end = roles["V_filter_end"]
    confirmed = {}
    for label,weights in (("even",{2,4}),("odd",{1,3,5})):
        allowed,names = words[start]
        local = word_filter(diagram,roles["V"],weights)
        missing = diagram.and_(diagram.negate(allowed),local)
        assert missing
        state = diagram.negate(missing),names
        for row in rows[start:end]:
            if word_permission(diagram,state,row["pair"])!="offered":
                confirmed[label] = {"viable":False,"stopped_at":row["rank"]}
                break
            state = word_pay(diagram,state,row)
        else:
            confirmed[label] = {"viable":True}
    return confirmed


def all_j_watches(roles):
    t,a,b = roles["J_groups"]
    return tuple((n,m) for n in t for m in (*a[1:],*b[1:]))


def census_compare(diagram,words,states,rows,roles,source,target,pair):
    native = states[source-1]
    tracked = {roles[k]:roles[f"{k}_watch"] for k in ("f","g","J")}
    measured = {}
    for row in rows[source-1:target]:
        rank = row["rank"]
        paid = pair if rank==source else row["pair"]
        verdict = meeting(native,paid)
        if verdict!="offered":
            return verdict,rank,measured,"native",0
        if rank==target:
            target_candidates = [w for w in all_j_watches(roles) if meeting(native,w)=="offered"]
        if rank in tracked:
            measured[rank] = [meeting(native,tracked[rank])]
        try:
            native = pay(native,paid,rank)
        except law.TooBig:
            result = literal_branch(diagram,words,states,rows,roles,source,target,pair,details=False)
            if result["outcome"] in {"lost","saved"}:
                state = words[source-1]
                for earlier_row in rows[source-1:target-1]:
                    choice = pair if earlier_row["rank"]==source else earlier_row["pair"]
                    state = word_pay(diagram,state,earlier_row,choice)
                observed = word_pay(diagram,state,rows[target-1])
                marks = sum(word_permission(diagram,state,w)==word_permission(diagram,observed,w)=="offered"
                            for w in all_j_watches(roles))
            else:
                marks = 0
            return result["outcome"],result.get("stopped_at"),result["watches"],"literal",marks
        if rank in tracked:
            measured[rank].append(meeting(native,tracked[rank]))
        if "V" in roles and source<roles["g"] and rank==roles["D_entry"]:
            d_part = home(native,roles["D_names"][0])
            assert set(d_part.names)==set(roles["D_names"]) and d_part.parity==0,(source,pair)
    marks = sum(meeting(native,w)=="offered" for w in target_candidates)
    return ("saved" if measured[target]==["offered","offered"] else "lost"),None,measured,"native",marks


def earlier_census(diagram,words,states,rows,roles,source):
    end = roles["J"]
    actual_pair = rows[source-1]["pair"]
    protected = {n for row in rows[source-1:end] for n in row["pair"]}
    protected.update((*roles["f_watch"],*roles["g_watch"]))
    protected.update(n for pair in all_j_watches(roles) for n in pair)
    part = home(states[source-1],actual_pair[0])
    classes = defaultdict(list)
    for pair in combinations(sorted(part.names),2):
        if set(pair)!=set(actual_pair):
            signature = tuple(sorted((law.origin(n),n if n in protected else 0) for n in pair))
            classes[signature].append(pair)
    outcomes,first_stops,watch_outcome,method,watch_counts = Counter(),Counter(),Counter(),Counter(),Counter()
    examples = {}
    for group in classes.values():
        pair = group[0]
        verdict,stopped,measured,checker,marks = census_compare(diagram,words,states,rows,roles,source,end,pair)
        n = len(group)
        outcomes[verdict] += n
        first_stops[stopped] += n
        method[checker] += n
        watch_counts[marks] += n
        if source==roles["f"]:
            fs = measured.get(source,[None,None])[-1]
            gs = measured.get(roles["g"],[])
            label = ("keeps g" if gs==["offered","offered"] else "other")
            watch_outcome[(str(fs),label,verdict)] += n
        examples.setdefault(verdict,{"pair":pair,"stopped_at":stopped,"watches":measured})
    return {"source":source,"classes":len(classes),"outcomes":dict(outcomes),
            "first_stops":dict(first_stops),"method":dict(method),"representatives":examples,
            "all_J_watch_counts":dict(watch_counts),
            "strong_watch_breakdown":[(*k,v) for k,v in watch_outcome.items()]}


def check_spending(rows,states,roles,earlier,later):
    start,end = roles[earlier],roles[later]
    issue = set(roles[f"{earlier}_issue"])
    spent = [(r["rank"],sorted(issue.intersection(r["pair"]))) for r in rows[start:end-1] if issue.intersection(r["pair"])]
    assert {n for _,ns in spent for n in ns}==issue
    family = family_window(rows,states,start,end)
    return {"source":start,"target":end,"spent":spent,"whole_family_prices":family,
            "joint_named_family_price":prod(r[3] for r in family)}


def loss_watches(rows,states,rank):
    before,after=states[rank-1:rank+1]
    paid=rows[rank-1]["pair"]
    part=home(before,paid[0])
    return tuple(w for w in combinations(sorted(set(part.names).difference(paid)),2) if meeting(after,w)=="refused")


def filter_loss_control(diagram,words,states,rows,roles):
    source,target = roles["g"],roles["V_filter_end"]
    branch = words[source-1]
    for row in rows[source-1:target-1]:
        choice = roles["g_rival"] if row["rank"]==source else row["pair"]
        branch = word_pay(diagram,branch,row,choice)
    after = word_pay(diagram,branch,rows[target-1])
    lost = loss_watches(rows,states,target)
    restored = tuple(w for w in lost if word_permission(diagram,branch,w)==word_permission(diagram,after,w)=="offered")
    return {"source":source,"filter_loss":target,"actual_old_meetings_lost":len(lost),
            "saved_by_same_g_rival":len(restored),"example":restored[0] if restored else None,
            "filter_receipt_touches_before_J":[row["rank"] for row in rows[target:roles["J"]-1]
                                              if set(row["pair"]).intersection(rows[target-1]["issue"])]}


def retire_filter_control():
    rows,roles = design(retire_filter=True)
    diagram,words,states = actual_tape(rows,roles)
    h,j = roles["h"],roles["J"]
    h_rival = (6,7)
    after = word_pay(diagram,words[h-1],rows[h-1],h_rival)
    saved = [w for w in loss_watches(rows,states,h) if word_permission(diagram,after,w)=="offered"]
    assert saved
    roles["h_watch"] = saved[0]
    roles["h_rival"] = h_rival
    comparisons = {"g_to_J":literal_branch(diagram,words,states,rows,roles,roles["g"],j,roles["g_rival"]),
                   "filter_to_J":literal_branch(diagram,words,states,rows,roles,h,j,h_rival)}
    assert comparisons["filter_to_J"]["outcome"]=="saved" and comparisons["filter_to_J"]["full_odd_at_D"]
    assert comparisons["filter_to_J"]["watches"][h]==["offered","offered"]
    return {"roles":roles,"tape":rows,"comparisons":comparisons,"filter_watches_saved":len(saved),
            "filter_retirement":check_spending(rows,states,roles,"h","J"),
            "g_retirement":check_spending(rows,states,roles,"g","J")}


def run(new_group=True,route="paying_six",pilot=False,sources="none"):
    rows,roles = design(new_group,route,pilot)
    diagram,words,states = actual_tape(rows,roles)
    f,g = roles["f"],roles["g"]
    checked = {"f_to_g":literal_branch(diagram,words,states,rows,roles,f,g,roles["f_rival"])}
    assert checked["f_to_g"]["outcome"]=="saved"
    assert checked["f_to_g"]["watches"][f]==["offered","offered"]
    spending = [check_spending(rows,states,roles,"f","g")]
    extra = {}
    if not pilot:
        j = roles["J"]
        r1,r6 = roles["R"][0],roles["R"][-1]
        for label,source,rival in (("g_to_J",g,(r1,r6)),("f_to_J",f,roles["f_rival"]),
                                  ("cross_keeping_raw",g,(61,81)),("cross_keeping_six",g,(r1,81)),
                                  ("omit_f",f,None),("omit_g",g,None)):
            checked[label] = literal_branch(diagram,words,states,rows,roles,source,j,rival)
        assert checked["g_to_J"]["outcome"]=="saved" and checked["g_to_J"]["full_odd_at_D"],checked
        assert checked["g_to_J"]["watches"][g]==["offered","offered"],checked
        if route=="paying_six":
            assert checked["f_to_J"]["outcome"]=="lost" and not checked["f_to_J"]["full_odd_at_D"],checked
            extra["V_filter"] = filter_test(diagram,words,rows,roles)
            assert extra["V_filter"]["odd"]["viable"] and not extra["V_filter"]["even"]["viable"],extra
            extra["filter_loss_control"] = filter_loss_control(diagram,words,states,rows,roles)
        spending.append(check_spending(rows,states,roles,"g","J"))
        if sources!="none":
            chosen = (f,) if sources=="f" else range(1,g)
            profiles = []
            for rank in chosen:
                profile = earlier_census(diagram,words,states,rows,roles,rank)
                profiles.append(profile)
                print("profile",rank,profile["classes"],profile["outcomes"],profile["method"],flush=True)
            extra["earlier_profiles"] = profiles
            if sources=="all":
                later_profiles = []
                for rank in range(g+1,j):
                    profile = earlier_census(diagram,words,states,rows,roles,rank)
                    issue = set(rows[rank-1]["issue"])
                    used = issue.intersection(n for row in rows[rank:j-1] for n in row["pair"])
                    profile["issue_names_spent_before_J"] = len(used)
                    profile["source_old_losses"] = rows[rank-1]["lost_meetings"]
                    later_profiles.append(profile)
                    print("intervening",rank,profile["classes"],profile["outcomes"],profile["all_J_watch_counts"],flush=True)
                extra["intervening_profiles"] = later_profiles
    return {"new_group":new_group,"route":route,"roles":roles,"tape":rows,"named_branches":checked,
            "spending_checks":spending,"global_price_from_seed":prod(r["price"] for r in rows),**extra}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    parser.add_argument("--older-group",action="store_true")
    parser.add_argument("--guard-side",action="store_true")
    parser.add_argument("--retire-filter",action="store_true")
    parser.add_argument("--sources",choices=("none","f","all"),default="none")
    parser.add_argument("--width",type=int,default=15)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    law.LIMIT = args.width
    if args.retire_filter:
        result = retire_filter_control()
        branches = result["comparisons"]
    else:
        route = "older_guard_six" if args.guard_side else "paying_six"
        result = run(not args.older_group,route,args.pilot,args.sources)
        branches = result["named_branches"]
    print("paid ranks", {k:result["roles"][k] for k in ("f","g","h","J") if k in result["roles"]})
    for name,row in branches.items():
        print(name,row["outcome"],row.get("stopped_at"),row["watches"],row.get("full_odd_at_D"))
    if args.output:
        args.output.write_text(json.dumps(result,default=str,indent=2)+"\n")


if __name__ == "__main__":
    main()

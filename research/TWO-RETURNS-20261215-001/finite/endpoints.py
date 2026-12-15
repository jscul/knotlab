"""Exact named returns through the pair and paid sixteen controls."""

from argparse import ArgumentParser
from fractions import Fraction
from functools import cache
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(RESEARCH / "SPEND-AND-RENEW-20261215-001" / "finite"),
                str(RESEARCH / "FRESH-RETURNS-20261215-001" / "replay")]
from restart import SEED_TO_EVEN, family_window, home, law, meeting, pay
from fresh import Diagram, Row, SEED, factor, literal_play, names_mask, odds_at_fixed_exterior, verify_factor, word_filter


class Tape:
    def __init__(self):
        self.rows = []
        for pair in SEED_TO_EVEN:
            self.e = self.append(pair, "seed")
        self.a = self.append(self.e[:2], "A")
        self.b = self.append(self.e[2:4], "B")
        self.c = self.append((self.a[0], self.b[0]), "J")
        self.t = self.e[4:]
        self.source = 9
        self.source_watch = (self.t[0], self.a[2])

    def append(self,pair,tag):
        rank = len(self.rows)+1
        issue = law.six(rank)
        self.rows.append({"tag":tag,"rank":rank,"pair":tuple(pair),"issue":issue})
        return issue

    def open_j(self,six,label="target"):
        a = self.append(six[:2],f"{label}_first_double")
        b = self.append(six[2:4],f"{label}_second_double")
        self.append((a[0],b[0]),label)
        return (six[4:],a,b), (six[4],a[1])

    def spend_c(self):
        for k in (0,2,4):
            self.append(self.c[k:k+2],"spend_C")


def quick_words(d, truth, keep):
    missing = d.negate(truth[0])
    outside = truth[1].difference(keep)
    return d.exists(missing,outside) if outside else missing


def cardinality(diagram, root, names):
    positions = {name:i for i,name in enumerate(sorted(names))}

    @cache
    def count(node, i):
        if node <= 1:
            return node << (len(names)-i)
        n,low,high = diagram.nodes[node]
        j = positions[n]
        return (count(low,j+1)+count(high,j+1)) << (j-i)

    return count(root,0)


def check_j_pretype(diagram, truth, groups):
    t,a,b = groups
    names = tuple(sorted((*t,*a,*b)))
    n = len(names)
    expect = word_filter(diagram,names,set(range(0,n+1,2)))
    for group in (a,b):
        expect = diagram.and_(expect,word_filter(diagram,group,{1,2,3,4,5}))
    product_odd = diagram.and_(word_filter(diagram,a,{1,3,5}),word_filter(diagram,b,{1,3,5}))
    expect = diagram.and_(expect,diagram.negate(product_odd))
    verify_factor(diagram,truth,names,expect)
    assert cardinality(diagram,expect,names) == 5640


def word_state(diagram):
    return diagram.primitive(SEED),frozenset(SEED)


def word_permission(diagram,state,pair):
    if not set(pair) <= state[1]:
        return "missing"
    return "offered" if diagram.meet(state[0],pair) else "refused"


def word_pay(diagram,state,step,pair=None):
    pair = step["pair"] if pair is None else pair
    issue = step["issue"]
    return literal_play(diagram,*state,(Row(*pair,issue,names_mask(issue)),))


def actual(tape):
    diagram = Diagram()
    word = [word_state(diagram)]
    physical = [(law.seed_part(),)]
    for row in tape.rows:
        before = physical[-1]
        part = home(before,row["pair"][0])
        c,v = len(part.names),sum(len(p.names) for p in before)
        row.update(acting_part=c,global_size=v,price=Fraction(2,v*(c-1)))
        assert word_permission(diagram,word[-1],row["pair"]) == "offered"
        word.append(word_pay(diagram,word[-1],row))
        state = pay(before,row["pair"],row["rank"])
        physical.append(state)
        row["sizes_after"] = sorted(len(p.names) for p in state)
        old = set(part.names).difference(row["pair"])
        counts = [len(old.intersection(p.names)) for p in state]
        row["lost_meetings"] = len(old)*(len(old)-1)//2-sum(n*(n-1)//2 for n in counts)
    check_j_pretype(diagram,word[tape.source-1],(tape.t,tape.a,tape.b))
    assert word_permission(diagram,word[tape.source],tape.source_watch) == "refused"
    return diagram,word,physical


def analyze(tape,groups,j_watch,rivals,entry=None,mid=None):
    d,word,physical = actual(tape)
    target = len(tape.rows)
    check_j_pretype(d,word[-2],groups)
    assert (word_permission(d,word[-2],j_watch),word_permission(d,word[-1],j_watch)) == ("offered","refused")
    if entry:
        rank,six = entry
        factor(d,word[rank],six,{2,4})
    watched_mid = mid or ()
    if mid:
        rank,watch = mid
        assert (word_permission(d,word[rank-1],watch),word_permission(d,word[rank],watch)) == ("offered","refused")
    outcomes = []
    for rival in rivals:
        state = word[tape.source-1]
        record = {"rival":rival}
        for row in tape.rows[tape.source-1:]:
            rank = row["rank"]
            inputs = rival if rank == tape.source else row["pair"]
            status = word_permission(d,state,inputs)
            if status != "offered":
                record.update(stopped_at=rank,outcome=f"{status} input")
                break
            if rank == target:
                record["target_before"] = word_permission(d,state,j_watch)
            if watched_mid and rank == watched_mid[0]:
                record["middle_watch_before"] = word_permission(d,state,watched_mid[1])
            state = word_pay(d,state,row,inputs)
            if rank == tape.source:
                record["source_watch"] = word_permission(d,state,tape.source_watch)
            if entry and rank == entry[0]:
                record["entry_full_odd_at_fixed_exterior"] = odds_at_fixed_exterior(d,state,entry[1])
            if watched_mid and rank == watched_mid[0]:
                record["middle_watch_after"] = word_permission(d,state,watched_mid[1])
        else:
            record["target_after"] = word_permission(d,state,j_watch)
            record["outcome"] = "restored" if record["target_before"] == record["target_after"] == "offered" else "no restoration"
        outcomes.append(record)
    family = family_window(tape.rows,physical,tape.source,target)
    spent = [row["rank"] for row in tape.rows[tape.source:target-1] if set(row["pair"]).intersection(tape.c)]
    assert {n for rank in spent for n in tape.rows[rank-1]["pair"] if n in tape.c} == set(tape.c)
    j_kinds = [(tape.t,tape.a,tape.b),groups]
    return {"source":tape.source,"target":target,"source_watch":tape.source_watch,"target_watch":j_watch,
            "actual_types":j_kinds,"tape":tape.rows,"named_family_price":prod(row[3] for row in family),
            "named_global_price":prod(row["price"] for row in tape.rows[tape.source:]),"family":family,
            "spent_C_at":spent,"rivals":outcomes}


def pair_return(c_turns,extra_loss=False):
    tape = Tape()
    c_index = 0
    t_index = 0
    for step in range(6):
        if step in c_turns:
            tape.append(tape.c[c_index:c_index+2],"spend_C")
            c_index += 2
        else:
            if t_index == 0:
                r = tape.append(tape.t,"redeem_T")
                entry = len(tape.rows),r
            elif t_index == 1:
                a = tape.append(r[:2],"first_R_double")
            else:
                b = tape.append(r[2:4],"second_R_double")
            t_index += 1
    if extra_loss:
        tape.append((r[4],a[0]),"different_loss_g")
        mid = len(tape.rows),(r[5],b[0])
        groups,watch = tape.open_j(b)
    else:
        tape.append((a[0],b[0]),"target")
        groups,watch,mid = (r[4:],a,b),(r[4],a[1]),None
    rivals = ((tape.a[0],tape.a[-1]),(tape.a[1],tape.b[0]),(tape.t[0],tape.a[1]))
    return analyze(tape,groups,watch,rivals,entry,mid)


def pretype_controls():
    counts = {}
    for mode in ("old_double","cross","issue_double"):
        tape = Tape()
        r = tape.append(tape.t,"redeem_T")
        u = tape.append(r[:2],"first_double")
        pair = {"old_double":r[2:4],"cross":(r[2],u[0]),"issue_double":u[:2]}[mode]
        v = tape.append(pair,"second_use")
        d,word,physical = actual(tape)
        child = home(physical[-1],v[0])
        keep = tuple(child.names)
        counts[mode] = {"part_size":len(keep),"missing_words":cardinality(d,quick_words(d,word[-1],keep),keep)}
        if mode == "old_double":
            check_j_pretype(d,word[-1],(r[4:],u,v))
            split_by_role = {}
            for label,payers in {"T,T":r[4:],"T,A":(r[4],u[0]),"A,A":u[:2],"A,B":(u[0],v[0])}.items():
                children = law.birth(child,*payers,law.six(len(tape.rows)+1))
                split_by_role[label] = sorted(len(p.names) for p in children)
            counts[mode]["parts_after_by_paid_roles"] = split_by_role
    return counts


def sixteen_return(c_turns,all_t_rivals=False):
    tape = Tape()
    tape.append((tape.b[1],tape.c[0]),"shorten_B_first")
    tape.append((tape.b[2],tape.c[1]),"shorten_B_second")
    c_index = 2
    f_index = 0
    for step in range(6):
        if step in c_turns:
            tape.append(tape.c[c_index:c_index+2],"finish_C")
            c_index += 2
        else:
            if f_index == 0:
                f = tape.append(tape.b[3:5],"release_F")
                entry = len(tape.rows),f
            elif f_index == 1:
                a = tape.append(f[:2],"first_F_double")
            elif f_index == 2:
                b = tape.append(f[2:4],"second_F_double")
            else:
                tape.append((a[0],b[0]),"target")
            f_index += 1
    rivals = [(tape.a[0],tape.a[-1]),(tape.t[0],tape.a[1]),tape.t]
    if all_t_rivals:
        rivals = [rivals[0],rivals[2],*((t,p) for t in tape.t for p in (*tape.a,*tape.b))]
    return analyze(tape,(f[4:],a,b),(f[4],a[1]),rivals,entry)


def main_template(t_pay):
    tape = Tape()
    tape.spend_c()
    if t_pay:
        tape.append(tape.t,"redeem_T_outside")
    tape.append((tape.a[2],tape.b[1]),"cross_old_fives_first")
    tape.append((tape.a[3],tape.b[2]),"cross_old_fives_second")
    f = tape.append(tape.b[3:5],"release_F")
    entry = len(tape.rows),f
    groups,watch = tape.open_j(f)
    return analyze(tape,groups,watch,[(tape.a[0],tape.a[1]),(tape.a[0],tape.a[-1])],entry)


def twin_return():
    tape = Tape()
    r = tape.append(tape.t,"redeem_T")
    entry_t = len(tape.rows),r
    tape.append((tape.b[1],tape.c[0]),"shorten_B_first")
    tape.append((tape.b[2],tape.c[1]),"shorten_B_second")
    tape.append(tape.c[2:4],"finish_C_first")
    tape.append(tape.c[4:],"finish_C_second")
    t_groups,t_watch = tape.open_j(r,"target_T")
    pair_end = len(tape.rows)
    f = tape.append(tape.b[3:5],"release_F")
    entry_f = len(tape.rows),f
    f_groups,f_watch = tape.open_j(f,"target_F")
    rivals = [(tape.a[0],tape.a[-1]),(tape.b[0],tape.b[-1])]
    all_rows = tape.rows
    tape.rows = all_rows[:pair_end]
    paired = analyze(tape,t_groups,t_watch,rivals,entry_t)
    tape.rows = all_rows
    sixteen = analyze(tape,f_groups,f_watch,rivals,entry_f)
    _,_,physical = actual(tape)
    source_row = tape.rows[pair_end-1]
    t_part = home(physical[pair_end-1],source_row["pair"][0])
    intact_t = set(t_part.names).difference(source_row["pair"]).union(source_row["issue"])
    assert not any(intact_t.intersection(row["pair"]) for row in tape.rows[pair_end:])
    return {"pair":paired,"sixteen":sixteen,"first_return_remains_unused":sorted(intact_t)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    controls = pretype_controls()
    pair_positions = [(0,1,2)] if args.pilot else combinations(range(6),3)
    pair = [pair_return(positions) for positions in pair_positions]
    assert all(x["rivals"][0]["outcome"] == "restored" and x["rivals"][1]["outcome"] == "no restoration"
               and x["rivals"][2]["outcome"] == "missing input" for x in pair)
    print("pair named schedules",len(pair),"types",controls,flush=True)
    sixteen_positions = [(0,1)] if args.pilot else combinations(range(5),2)
    sixteen = [sixteen_return(p, all_t_rivals=(p==(0,1))) for p in sixteen_positions]
    print("sixteen named schedules",len(sixteen),"restored",sum(p["rivals"][0]["outcome"] == "restored" for p in sixteen),flush=True)
    other = pair_return((0,1,2),extra_loss=True)
    assert other["rivals"][0]["outcome"] == "restored",other["rivals"]
    main_controls = [main_template(t_pay) for t_pay in (False,True)]
    assert all(x["rivals"][0]["outcome"] == "restored" for x in main_controls)
    twins = twin_return()
    result = {"pretype_controls":controls,"pair":pair,"sixteen":sixteen,"intermediate_loss":other,
              "sixteen_C_first_control":main_controls,
              "combined_fixed_age_control":twins,
              "pair_checked_family_mass":90*15*6*36*sum(x["named_family_price"] for x in pair),
              "sixteen_checked_family_mass":2*30*20*3*6*15*6*36*sum(
                  x["named_family_price"] for x in sixteen if x["rivals"][0]["outcome"] == "restored")}
    print("pooled classes",result["pair_checked_family_mass"],result["sixteen_checked_family_mass"])
    if args.output:
        args.output.write_text(json.dumps(result,default=str,indent=2)+"\n")


if __name__ == "__main__":
    main()

"""All service classes from the even and odd fresh-six sections."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(RESEARCH / "SPEND-AND-RENEW-20261215-001" / "finite"),
                str(RESEARCH / "TWO-RETURNS-20261215-001" / "finite")]
from restart import home, law, meeting, pay
from endpoints import Tape, analyze


NAMES = tuple(range(1,7))
LABEL = {"old_double":"disjoint original double", "cross":"original and first issue cross",
         "issue_double":"first issue double"}


def seed(parity):
    return (law.Part([law.Block([NAMES], (0,1))],parity),)


def word_mass(part):
    totals = (1,0)
    for block in part.blocks:
        choices = []
        for var in block.vars:
            if isinstance(var,tuple):
                size = len(var)
                choices.append(tuple(2**(size-1)-(p==0)-(p==size%2) for p in (0,1)))
            else:
                choices.append((1,1))
        values = [0,0]
        for word in block.words:
            multiplicity = 1
            for i,c in enumerate(choices):
                multiplicity *= c[(word>>i)&1]
            values[law.par(word)] += multiplicity
        totals = (totals[0]*values[0]+totals[1]*values[1],totals[0]*values[1]+totals[1]*values[0])
    return totals[part.parity]


def literal_missing(part):
    names = sorted(part.names)
    masks = {n:1<<i for i,n in enumerate(names)}
    masks_by_block = [tuple(sum(masks[n] for n in law.var_names(var)) for var in block.vars) for block in part.blocks]
    result = set()
    for word in range(1<<len(names)):
        if law.par(word)!=part.parity:
            continue
        for block,mapped in zip(part.blocks,masks_by_block,strict=True):
            row = 0
            for i,m in enumerate(mapped):
                used = word & m
                if m.bit_count()>1 and used in (0,m):
                    break
                row |= law.par(used)<<i
            else:
                if row in block.words:
                    continue
            break
        else:
            result.add(word)
    return result,masks


def exact_j(part):
    if len(part.names)!=14 or part.parity!=0 or word_mass(part)!=5640:
        return None
    actual,masks = literal_missing(part)
    groups = []
    unassigned = set(part.names)
    while unassigned:
        a = min(unassigned)
        related = {a}
        for b in unassigned-{a}:
            flip = masks[a] | masks[b]
            if all((w^flip) in actual for w in actual if (w&flip) in (masks[a],masks[b])):
                related.add(b)
        groups.append(tuple(sorted(related)))
        unassigned.difference_update(related)
    groups.sort(key=lambda g:(len(g),g))
    if [len(g) for g in groups] != [2,6,6]:
        return None
    _,a,b = groups
    left,right = (sum(masks[n] for n in group) for group in (a,b))
    expected = {w for w in range(1<<14) if law.par(w)==0 and (w&left) not in (0,left) and (w&right) not in (0,right)
                and not (law.par(w&left) and law.par(w&right))}
    return tuple(groups) if expected==actual else None


def is_even_six(part):
    if len(part.names)!=6 or part.parity!=0 or word_mass(part)!=30:
        return False
    return literal_missing(part)[0] == {w for w in range(1,63) if not law.par(w)}


def odd_support(state,names):
    if state is None:
        return None
    # For an entire unspent issue, each fixed exterior sees its letters only
    # through their sum and mixing, so one odd word certifies the full section.
    part = home(state,names[0])
    if part is None or not all(home(state,n) is part for n in names):
        return None
    block_i,var = part.varof[names[0]]
    if not isinstance(var,tuple) or set(var)!=set(names):
        return None
    block = part.blocks[block_i]
    j = block.vars.index(var)
    sums = {0}
    for i,next_block in enumerate(part.blocks):
        possible = {law.par(w) for w in next_block.words if i!=block_i or (w>>j)&1}
        sums = {a^b for a in sums for b in possible}
    return part.parity in sums


def quotient_menu(state):
    for part in state:
        classes = defaultdict(list)
        for pair in combinations(sorted(part.names),2):
            key = tuple(sorted(law.origin(n) for n in pair))
            classes[key].append(pair)
        for pairs in classes.values():
            yield part,pairs[0],len(pairs)


def family_rank_two(pair):
    used = sum(n in NAMES for n in pair)
    return {2:"old_double",1:"cross",0:"issue_double"}[used]


def neighbors(odd,odd_kind,pair,rank):
    if odd is None:
        return None,odd_kind
    status = meeting(odd,pair)
    if status!="offered":
        return None,status
    try:
        return pay(odd,pair,rank),"offered"
    except law.TooBig:
        return None,"capped"


def target_watches(groups,pair):
    t,a,b = groups
    if not (pair[0] in a and pair[1] in b or pair[1] in a and pair[0] in b):
        return ()
    return tuple((u,v) for u in t for v in (*a,*b) if v not in pair)


def origin_of_target(groups,rows):
    """Which two earlier payers issued the whole sixes in the exact prepart?"""
    t,a,b = groups
    a_origin = {law.origin(n) for n in a}
    b_origin = {law.origin(n) for n in b}
    if len(a_origin)!=1 or len(b_origin)!=1:
        return "mixed_issues",None
    ia,ib = next(iter(a_origin)),next(iter(b_origin))
    if min(ia,ib)==0 or ia==ib:
        return "mixed_issues",None
    names = set((*rows[ia-1],*rows[ib-1],*t))
    parents = {law.origin(n) for n in names}
    if len(names)!=6 or len(parents)!=1:
        return "different_parent_groups",(ia,ib)
    return "same_parent_six",(ia,ib,next(iter(parents)))


def second_tables():
    out = {}
    for label,pair in (("old_double",(3,4)),("cross",(3,9)),("issue_double",(9,10))):
        sections = {}
        for parity in (0,1):
            first = pay(seed(parity),(1,2),1)
            second = pay(first,pair,2)
            assert len(second)==1 and len(second[0].names)==14
            sections[("even","odd")[parity]] = word_mass(second[0])
        out[label] = sections
    return out


def census(bound,target_only_final=False):
    score = defaultdict(Counter)
    examples = {}
    excluded = []

    def mark(category,tag,rank,rows,weight,**extra):
        key = f"{tag}:{rank}:{category}"
        examples.setdefault(key,{"rows":rows,"one_class_weight":weight,**extra})

    def visit(actual,odd,odd_kind,rank,tag,prior,weight):
        j_roles = {p:exact_j(p) for p in actual}
        old_sixes = {frozenset(p.names) for p in actual if len(p.names)==6}
        population = 6+4*(rank-1)
        assert population == sum(len(p.names) for p in actual)
        for part,pair,multiplicity in quotient_menu(actual):
            branch = family_rank_two(pair) if rank==2 else tag
            key = str(rank),branch
            counts = score[key]
            price = Fraction(2,population*(len(part.names)-1))
            mass = weight*price*multiplicity
            rows = (*prior,pair)
            counts["classes"] += 1
            counts["mass"] += mass
            watches = target_watches(j_roles[part],pair) if j_roles[part] else ()
            if target_only_final and rank==bound and not watches:
                counts["final_non_J_pairs_by_full_pretype_mass"] += mass
                continue
            try:
                state = pay(actual,pair,rank)
            except law.TooBig as e:
                counts["actual_capped_mass"] += mass
                excluded.append({"branch":branch,"rank":rank,"rows":rows,"weight":mass,"width":str(e)})
                continue
            other,kind = neighbors(odd,odd_kind,pair,rank)
            if kind=="capped":
                counts["odd_capped_mass"] += mass
            if watches:
                assert len(watches)==20 and all(meeting(state,w)=="refused" for w in watches)
                rescued = tuple(w for w in watches if odd is not None and other is not None
                                and meeting(odd,w)==meeting(other,w)=="offered")
                counts["J_draw_mass"] += mass
                if rescued:
                    counts["saved_J_mass"] += mass
                if watches[0] in rescued:
                    counts["fixed_first_watch_mass"] += mass
                if len(rescued)==len(watches):
                    counts["all_watches_saved_mass"] += mass
                formation,origins = origin_of_target(j_roles[part],rows)
                counts[f"J_with_{formation}_mass"] += mass
                mark("J",branch,rank,rows,mass,groups=j_roles[part],target=pair,
                     restored_watches=rescued,odd_replay=kind)
                parent_kind = f"J_{formation}_{origins}"
                mark(parent_kind,branch,rank,rows,mass,groups=j_roles[part],target=pair,
                     restored_watches=rescued,odd_replay=kind)
            if target_only_final and rank==bound:
                continue
            for offspring in state:
                if frozenset(offspring.names) in old_sixes or not is_even_six(offspring):
                    continue
                names = tuple(sorted(offspring.names))
                label = ("new_issue" if names==law.six(rank) else
                         "earlier_issue" if len({law.origin(n) for n in names})==1 else "combined_names")
                support = odd_support(other,names)
                counts[f"{label}_even_six_weighted_count"] += mass
                if support:
                    counts[f"{label}_with_odd_witness_weighted_count"] += mass
                mark(f"{label}_even_six"+("_odd" if support else ""),branch,rank,rows,mass,names=names,odd=support)
            if rank<bound:
                visit(state,other,kind,rank+1,branch,rows,mass)
    visit(seed(0),seed(1),"offered",1,"first",(),Fraction(1))
    summary = {f"{r}:{tag}":dict(s) for (r,tag),s in score.items()}
    return {"depth":bound,"width_limit":law.LIMIT,"target_only_final":target_only_final,
            "summary":summary,"examples":examples,"excluded":excluded}


def reachable_template(mode,order=None):
    tape = Tape()
    tape.append((tape.b[1],tape.c[0]),"shorten_B_first")
    tape.append((tape.b[2],tape.c[1]),"shorten_B_second")
    tape.append(tape.c[2:4],"finish_original_C")
    tape.append(tape.c[4:],"finish_original_C")
    f = tape.append(tape.b[3:5],"release_F")
    f_rank = len(tape.rows)
    g = tape.append(f[:2],"first_double_F")
    mid = None
    if mode == "cross":
        tape.append((f[2],g[0]),"second_cross_F")
        u = tape.append(f[3:5],"release_after_cross")
        multiplier = 15*24*3*15*6*36
    elif mode == "issue_double":
        h = tape.append(g[:2],"second_double_in_issue")
        tape.append((f[2],h[0]),"cross_original_with_later_issue")
        u = tape.append(f[3:5],"release_after_issue_double")
        multiplier = 15*15*24*3*15*6*36
    elif mode == "different_loss":
        u = tape.append(f[2:4],"second_disjoint_double_F")
        tape.append((f[4],g[0]),"different_intermediate_loss")
        mid = len(tape.rows),(f[5],u[0])
        multiplier = 15*6*24*15*6*36
    elif mode == "return_to_first_issue":
        h = tape.append(g[:2],"first_double_in_G")
        for task in order:
            if task == "prepare_F":
                i = tape.append(f[2:4],"second_double_in_F")
            elif task == "cross_F":
                tape.append((f[4],i[0]),"cross_F_survivor_and_its_issue")
            else:
                k = tape.append(g[2:4],"second_double_in_G")
        tape.append((h[0],k[0]),"target_in_G")
        groups,watch = (g[4:],h,k),(g[4],h[1])
        u,u_rank = f,f_rank
        multiplier = 15*15*6*12*6*36
    else:
        raise ValueError(mode)
    if mode != "return_to_first_issue":
        u_rank = len(tape.rows)
        groups,watch = tape.open_j(u)
    strong = tape.a[0],tape.a[-1]
    permuted = tape.a[1],tape.b[0]
    result = analyze(tape,groups,watch,[strong,permuted],(u_rank,u),mid)
    assert result["rivals"][0]["outcome"]=="restored" and result["rivals"][0]["entry_full_odd_at_fixed_exterior"]
    assert result["rivals"][1]["outcome"]=="no restoration"
    since_f = tape.rows[f_rank:]
    a=Fraction(1)
    b=Fraction(1)
    for i,row in enumerate(since_f):
        c = row["acting_part"]
        n = 6+4*i
        a *= Fraction(2,n*(c-1))
        b *= Fraction(2,(18+4*(row["rank"]-tape.source-1))*(c-1))
    result.update(mode=mode,order=order,F_rank=f_rank,F_names=f,U_rank=u_rank,U_names=u,physical_multiplicity=multiplier,
                  F_family_local_sequence_mass=a*multiplier,source_family_sequence_after_F=b*multiplier)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--depth",type=int,default=4)
    parser.add_argument("--width",type=int,default=15)
    parser.add_argument("--target-only-final",action="store_true")
    parser.add_argument("--skip-seeded",action="store_true")
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    law.LIMIT = args.width
    result = census(args.depth,args.target_only_final)
    result["second_tables"] = second_tables()
    print("second sections",result["second_tables"],flush=True)
    for key,cell in result["summary"].items():
        print(key,cell,flush=True)
    if not args.skip_seeded:
        result["seeded"] = [reachable_template(mode) for mode in ("cross","issue_double","different_loss")]
        for order in (("prepare_F","cross_F","G_double"),("prepare_F","G_double","cross_F"),
                      ("G_double","prepare_F","cross_F")):
            result["seeded"].append(reachable_template("return_to_first_issue",order))
        print("seeded",[(out["mode"],out["target"]-out["F_rank"],str(out["source_family_sequence_after_F"]))
                        for out in result["seeded"]])
    if args.output:
        args.output.write_text(json.dumps(result,default=str,indent=2)+"\n")


if __name__ == "__main__":
    main()

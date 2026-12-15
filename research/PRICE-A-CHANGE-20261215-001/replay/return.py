"""An original five's third single, followed by a fully spent return to fourteen."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from math import prod
from pathlib import Path
import json
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "CHANGE-THE-LOSS-20261215-001" / "finite"))
from transfer import all_j_watches, check_spending, literal_branch
from endpoints import Tape, actual, check_j_pretype, factor, word_pay, word_permission
from restart import home, law, meeting, pay


def design(partner, short, pilot, direct=False):
    tape = Tape()
    b, c = tape.b, tape.c
    issues = {
        "X": tape.append((b[1], c[0]), "first_single"),
        "Y": tape.append((b[2], c[1]), "second_single"),
        "P": tape.append(c[2:4], "first_remaining_C_double"),
        "Q": tape.append(c[4:6], "second_remaining_C_double"),
    }
    if direct:
        entrance = tape.append(tape.t,"redeem_T")
        direct_groups,direct_watch = tape.open_j(entrance,"T_J")
        direct_target = (len(tape.rows),direct_groups,direct_watch,entrance)
    r = issues[partner]
    z = tape.append((b[3], r[0]), "third_single")
    g = len(tape.rows)
    roles = {"f": tape.source, "f_issue": c, "f_watch": tape.source_watch,
             "f_rival": (tape.a[0], tape.a[-1]), "f_groups": (tape.t, tape.a, tape.b),
             "g": g, "g_issue": z, "g_watch": (b[4],tape.a[1]),
             "g_rival": (r[0], r[-1]), "R": r, "first_issues": issues}
    if direct:
        roles["direct_target"] = direct_target
    if pilot:
        return tape, roles
    for i in (0, 2, 4):
        tape.append(z[i:i+2], "spend_Z")
    if short:
        assert partner in ("P","Q")
        d = issues["Q" if partner == "P" else "P"]
        roles["D_entry"] = g
    else:
        v = tape.append(r[1:3], "first_double_in_R_five")
        roles["V"],roles["V_rank"] = v,len(tape.rows)
        left = tape.append(v[:2], "first_filter_double")
        right = tape.append(v[2:4], "second_filter_double")
        tape.append((left[0], right[0]), "filter_first_cross")
        tape.append((v[4], left[1]), "filter_last_cross")
        d = tape.append(r[3:5], "make_D")
        roles["D_entry"] = len(tape.rows)
    groups, watch = tape.open_j(d)
    roles.update(J=len(tape.rows), J_watch=watch, J_groups=groups, D_names=d)
    return tape, roles


def paired_setup(order, direct=False):
    tape, roles = design("P", True, True, direct)
    z = roles["g_issue"]
    for i in (0,2,4):
        tape.append(z[i:i+2],"spend_Z")
    targets = {"T":roles["direct_target"]} if direct else {}
    for key in order:
        if key == "Q":
            six = roles["first_issues"][key]
        else:
            r = roles["R"]
            v = tape.append(r[1:3],"first_double_in_R_five")
            left = tape.append(v[:2],"first_filter_double")
            right = tape.append(v[2:4],"second_filter_double")
            tape.append((left[0],right[0]),"filter_first_cross")
            tape.append((v[4],left[1]),"filter_last_cross")
            six = tape.append(r[3:5],"make_D")
        groups, watch = tape.open_j(six,key+"_J")
        targets[key] = (len(tape.rows),groups,watch,six)

    return tape, roles, targets


def paired(order, direct=False):
    tape, roles, targets = paired_setup(order,direct)
    diagram, words, states = actual(tape)
    rows = tape.rows
    result = {"order":order,"tape":rows,"roles":roles,"targets":targets,"per_target":{},
              "seed_price":prod(r["price"] for r in rows)}
    if direct:
        result["middle_rivals"] = {
            k:literal_branch(diagram,words,states,rows,roles,roles["f"],roles["g"],alt)
            for k,alt in (("A",roles["f_rival"]),("B",(tape.b[0],tape.b[-1])))}
    fresh = set()
    for key,(j,groups,watch,six) in targets.items():
        entry = roles["g"] if key == "Q" else j-3
        comparison = dict(roles,J=j,J_watch=watch,J_groups=groups,D_entry=entry,D_names=six)
        check_j_pretype(diagram,words[j-1],groups)
        factor(diagram,words[entry],six,{2,4})
        assert word_permission(diagram,words[j-1],watch) == "offered"
        assert word_permission(diagram,words[j],watch) == "refused"
        before = home(states[j-1],rows[j-1]["pair"][0])
        daughter_names = set(before.names).difference(rows[j-1]["pair"]).union(rows[j-1]["issue"])
        assert not daughter_names.intersection(n for r in rows[j:] for n in r["pair"])
        assert not daughter_names.intersection(fresh)
        fresh.update(daughter_names)
        item = {
            "f_rival":literal_branch(diagram, words,states,rows,comparison,roles["f"],j,roles["f_rival"]),
            "f_census":all_rivals(tape,comparison,diagram,words,states,roles["f"]),
            "source_window":check_spending(rows,states,comparison,"f","J"),
            "untouched_final_daughters":sorted(daughter_names),
        }
        if roles["g"] < j:
            item.update(g_rival=literal_branch(diagram, words,states,rows,comparison,roles["g"],j,roles["g_rival"]),
                        g_census=all_rivals(tape,comparison,diagram,words,states,roles["g"]),
                        middle_window=check_spending(rows,states,comparison,"g","J"))
            assert item["g_rival"]["outcome"] == "saved"
            assert item["g_rival"]["watches"][roles["g"]] == ["offered","offered"]
            assert item["f_rival"]["outcome"] == "lost"
            assert all(n == 0 for _,_,n,_ in item["f_census"]["profiles"])
        if direct:
            item["f_B_rival"] = literal_branch(diagram,words,states,rows,comparison,roles["f"],j,(tape.b[0],tape.b[-1]))
            if key == "T":
                assert item["f_B_rival"]["outcome"] == "saved"
                assert item["f_B_rival"]["watches"][roles["f"]] == ["offered","offered"]
        result["per_target"][key] = item
    return result


def all_rivals(tape, roles, diagram, words, states, source):
    """All different physical pairs, without dividing by symmetry. Use literal fallback."""
    rows = tape.rows
    f, g, j = (roles[key] for key in ("f","g","J"))
    rank_watches = {r: roles[k+"_watch"] for r,k in [(f,"f"),(g,"g"),(j,"J")]}
    lost = all_j_watches(roles)
    part = home(states[source-1], rows[source-1]["pair"][0])
    summary, methods, profiles = Counter(), Counter(), Counter()
    paired_examples = []
    for rival in combinations(sorted(part.names), 2):
        if set(rival) == set(rows[source-1]["pair"]):
            continue
        assert meeting(states[source-1], rival) == "offered"
        physical = states[source-1]
        truth = None
        record = {}
        saved = ()
        for row in rows[source-1:j]:
            rank = row["rank"]
            pair = rival if rank == source else row["pair"]
            def offered(names):
                if truth is None:
                    return meeting(physical, names)
                return word_permission(diagram, truth, names)
            verdict = offered(pair)
            if verdict != "offered":
                break
            if rank in rank_watches:
                before = offered(rank_watches[rank])
            if rank == j:
                comparable = [w for w in lost if offered(w) == "offered"]
            if truth is None:
                try:
                    physical = pay(physical, pair, rank)
                except law.TooBig:
                    truth = words[source-1]
                    for earlier in rows[source-1:rank-1]:
                        paid = rival if earlier["rank"] == source else earlier["pair"]
                        truth = word_pay(diagram, truth, earlier, paid)
            if truth is not None:
                truth = word_pay(diagram, truth, row, pair)
            if rank in rank_watches:
                record[rank] = before, offered(rank_watches[rank])
            if rank == j:
                saved = tuple(w for w in comparable if offered(w) == "offered")
        else:
            verdict,rank = "complete", j
        methods["native" if truth is None else "literal"] += 1
        summary[(verdict,rank)] += 1
        strong_at = tuple(key for key, r in [("f",f),("g",g),("J",j)]
                          if record.get(r) == ("offered","offered"))
        profiles[(verdict,strong_at,len(saved))] += 1
        if "g" in strong_at or ((source == g or j < g) and saved):
            paired_examples.append((rival,verdict,strong_at,len(saved)))
    return {"alternatives":sum(summary.values()), "method":methods,
            "stops":[(status,rank,n) for (status,rank),n in sorted(summary.items())],
            "profiles":[(status,marks,n_saved,n) for (status,marks,n_saved),n in sorted(profiles.items())],
            "positive_examples":paired_examples}


def run(partner, short, phase):
    pilot = phase == "pilot"
    tape, roles = design(partner, short, pilot)
    rows = tape.rows
    diagram, words, states = actual(tape)
    f, g = roles["f"], roles["g"]
    assert word_permission(diagram, words[g-1], roles["g_watch"]) == "offered"
    assert word_permission(diagram, words[g], roles["g_watch"]) == "refused"
    comparisons = {"f_to_g":literal_branch(diagram, words, states, rows, roles, f, g, roles["f_rival"])}
    assert comparisons["f_to_g"]["outcome"] == "saved"
    assert comparisons["f_to_g"]["watches"][f] == ["offered","offered"]
    windows = [check_spending(rows,states,roles,"f","g")]
    result = {"partner":partner,"short":short,"roles":roles,"tape":rows,"comparisons":comparisons,
              "spending":windows,"exact_seed_price":prod(r["price"] for r in rows)}
    if not pilot:
        j = roles["J"]
        check_j_pretype(diagram, words[j-1], roles["J_groups"])
        factor(diagram, words[roles["D_entry"]], roles["D_names"], {2,4})
        assert len(all_j_watches(roles)) == rows[j-1]["lost_meetings"] == 20
        assert all(word_permission(diagram, words[j-1], w) == "offered" and
                   word_permission(diagram, words[j], w) == "refused" for w in all_j_watches(roles))
        for label, source, alt in (("g_to_J",g,roles["g_rival"]),
                                   ("f_to_J",f,roles["f_rival"]),("omit_f",f,None),("omit_g",g,None)):
            comparisons[label] = literal_branch(diagram, words, states, rows, roles, source, j, alt)
        assert comparisons["g_to_J"]["outcome"] == "saved"
        assert comparisons["g_to_J"]["watches"][g] == ["offered","offered"]
        assert comparisons["f_to_J"]["outcome"] == "lost"
        assert comparisons["omit_f"]["outcome"] == comparisons["omit_g"]["outcome"] == "missing"
        windows.append(check_spending(rows,states,roles,"g","J"))
        result["f_family_through_J"] = check_spending(rows,states,roles,"f","J")
        if phase in ("census","all-prior"):
            sources = range(1,g+1) if phase == "all-prior" else (f,g)
            result["rivals"] = {str(r):all_rivals(tape,roles,diagram,words,states,r) for r in sources}
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--partner",choices="X Y P Q".split(),default="P")
    parser.add_argument("--route",choices=("sibling","filter"),default="sibling")
    parser.add_argument("--phase",choices=("pilot","witness","census","all-prior"),default="witness")
    parser.add_argument("--paired",choices=("QD","DQ"))
    parser.add_argument("--direct",action="store_true")
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    law.LIMIT = 15
    result = paired(args.paired,args.direct) if args.paired else run(args.partner,args.route=="sibling",args.phase)
    for k,v in result.get("comparisons",{}).items():
        print(k, v["outcome"], v.get("stopped_at"), v["watches"], v.get("full_odd_at_D"))
    for k,v in result.get("rivals",{}).items():
        print("rank",k,v["stops"],v["profiles"],v["method"])
    for k,v in result.get("per_target",{}).items():
        print("target",k,{p:(v[p]["outcome"],v[p]["watches"]) for p in ("f_rival","f_B_rival","g_rival") if p in v})
        for p in ("f_census","g_census"):
            if p in v:
                print(p,v[p]["profiles"])
    print("seed price",result.get("exact_seed_price",result.get("seed_price")))
    if args.output:
        args.output.write_text(json.dumps(result, default=str, indent=2)+"\n")


if __name__ == "__main__":
    main()

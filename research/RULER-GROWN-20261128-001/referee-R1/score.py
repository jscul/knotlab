"""Score the independent distances, test tied explanations, and check the hand examples."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json

from audit_archive import archive, HERE, RoundAudit
from bonds import LeastBond, Meetings
from histories import build, members, names, path_score, start_set


def within(search, groups, bound, barred=()):
    search.top_id += 1
    gate = search.top_id
    for g in groups:
        search.require(gate, [search.cut_literals[d] for d in sorted(g)])
    try:
        sol = search.within([gate, *[-search.literal(k) for k in barred]], bound)
        if sol is not None:
            assert search.meetings.valid(sol, groups, set(barred))
            assert len(search.meetings.cut(sol)) == bound  # the known unconstrained optimum
        return sol
    finally:
        search.solver.add_clause([-gate])


def check_hand():
    result = {"start_sets": [], "round_one_held": {}}
    for m,t,i in [(3,2,0), (4,2,0), (3,3,1), (3,2,2)]:
        a = RoundAudit(m,t)
        index = {q:k for k,q in a.label.items()}
        def e(i,r):
            return index["E",i,r]
        def p(*coords):
            return index["P",tuple(coords)+(0,)*(m-len(coords))]
        if i == 0:
            u,v = e(0,2),p(0,1)
            group = a.start | {e(0,1)}
        if i == 1:
            u,v = e(0,3),p(0,1,1)
            group = a.start | {e(0,2),e(0,1),p(0,1),e(1,1)}
        if i == 2:
            u,v = p(1),p(0,1)
            group = a.start | {u,v,e(0,1),e(1,1)}
        size = a.cut(group).bit_count()
        assert a.valid(group,u,v,"B loose" if i==2 else "B",size-1)
        route_size = path_score(m,t,u,v)+2 + (len(a.rows[u])+len(a.rows[v])-4 if i==2 else 0)
        assert size < route_size
        c, _ = a.shape(group)
        assert size == sum(len(a.rows[k])-2 for k in group)+2-2*c
        result["start_sets"].append(dict(m=m,t=t,labels=[a.label[u],a.label[v]],knots=sorted(group),
                                         cut=size,path_cut=route_size,cycles=c))
    for m in (3,4):
        a = RoundAudit(m,1)
        available = [frozenset(k for k in range(a.out) if (word>>k)&1) for word in range(1,1<<a.out)]
        entries = []
        for u,v in combinations(members(m,1),2):
            feasible = [a.cut(g).bit_count()-1 for g in available if a.valid(g,u,v,"B",a.cut(g).bit_count()-1)]
            s = 1 if (a.meets[u]&a.meets[v])-{a.out} else 2
            entries.append(dict(pair=[a.label[u],a.label[v]],B=min(feasible),s=s))
        result["round_one_held"][m] = entries
    return result


def main():
    bonds = json.loads((HERE/"bonds.json").read_text())["rounds"]
    histories = json.loads((HERE/"history_pairs.json").read_text())
    archive_rounds = archive()
    by_round = {}
    classifications = defaultdict(Counter)
    totals = Counter()
    summary = json.loads((HERE.parent/"summary.json").read_text())
    for b,h,ref in zip(bonds,histories,archive_rounds,strict=True):
        m,t = b["m"],b["round"]
        assert all((r["m"],r["round"])==(m,t) for r in (h,ref))
        direct = {(p["u"],p["v"]):p["readings"] for p in b["pairs"]}
        close = {(p["u"],p["v"]):p for p in ref["pairs"]}
        assert set(direct)==set(close)==set(combinations(members(m,t),2))
        audit = RoundAudit(m,t)
        graph = Meetings(audit.rows)
        start_search = LeastBond(graph)
        start_search.solver.add_clause([start_search.literal(k) for k in audit.start])
        other_search = LeastBond(graph)
        if m==3:
            for cycle in audit.cycles:
                other_search.solver.add_clause([-other_search.literal(k) for k in cycle])
        hist = defaultdict(Counter)
        by_steps = defaultdict(Counter)
        one_steps = Counter()
        for p in h["pairs"]:
            u,v = p["pair"]
            s = p["s"]
            expected = close[u,v]
            distances = {tag:ans["distance"] for tag,ans in direct[u,v].items()}
            assert all(expected.get(tag)==value for tag,value in distances.items())
            assert all(ans==direct[tuple(p["representative"])][tag]["distance"] for tag,ans in distances.items())
            if tuple(p["representative"]) != (u,v):
                totals["nonrepresentatives_directly_checked"] += 1
            totals["pairs"] += 1
            B = distances["B"]
            by_steps[s][B] += 1
            assert B >= 2*s
            assert (B==s+1)==p["offshoot pair"]
            totals["B_equals_twice_steps"] += B==2*s
            totals["B_equals_steps_plus_one"] += B==s+1
            if s==1:
                assert p["cheapest common parent bond bound"] == B
                one_steps[B] += 1
                totals["one_step_pairs"] += 1
            hist["B minus contracted W plus one"][B-p["W start as one"]-1] += 1
            if "B loose" in distances:
                hist["loose minus held"][distances["B loose"]-B] += 1
            for tag,value in distances.items():
                if value is None:
                    assert p["separated by S"] and tag.endswith(" S")
                    continue
                newset = frozenset(direct[u,v][tag]["set"])
                assert audit.valid(newset,u,v,tag,value)
                loose = "loose" in tag
                barred = tag.endswith(" S")
                W = p["W S" if barred else "W"]
                predicted = W+1+(len(audit.rows[u])+len(audit.rows[v])-4 if loose else 0)
                saving = predicted-value
                assert saving>=0
                hist[tag+" saving vs path"][saving] += 1
                if saving:
                    needs = graph.needs(u,v,loose)
                    c = classifications[tag]
                    c["departures"] += 1
                    if not barred:
                        has_start = within(start_search,needs,value+1)
                        c["has at least one least set meeting S"] += has_start is not None
                    # Forbid S and, at m=3, forbid completing each listed cycle.
                    other = within(other_search,needs,value+1,barred=audit.start)
                    c["has an optimum avoiding S and every qualifying chain cycle"] += other is not None
            # The two start-barred queries refer to the same separation event.
            totals["pairs separated by S"] += p["separated by S"]
        start_search.close()
        other_search.close()
        means = {s:Fraction(sum(b*n for b,n in bs.items()),sum(bs.values())) for s,bs in by_steps.items()}
        reverse = defaultdict(set)
        for s,bs in by_steps.items():
            for distance in bs:
                reverse[distance].add(s)
        orig = summary["P3"][f"m={m} t={t}"]
        assert {str(s):{str(v):n for v,n in bs.items()} for s,bs in by_steps.items()} == orig["B by s"]
        assert {str(s):round(float(f),3) for s,f in means.items()} == orig["mean B by s"]
        by_round[f"{m},{t}"] = dict(pairs=len(direct), histograms=hist,
            steps_to_B={s:dict(sorted(c.items())) for s,c in sorted(by_steps.items())},
            B_to_steps={b:sorted(ss) for b,ss in sorted(reverse.items())},
            exact_means={s:str(f) for s,f in sorted(means.items())},
            mean_decreases=any(means[s]<means[s-1] for s in range(2,max(means)+1)),one_step_B=one_steps)
    sums = defaultdict(Counter)
    for r in by_round.values():
        for key,counts in r["histograms"].items():
            sums[key].update(counts)
    results = dict(weighting="Each unordered pair in its round counted once per eligible reading.",
                   totals=totals, all_round_histograms=sums, optimum_classification=classifications,
                   rounds=by_round, hand=check_hand())
    (HERE/"recount.json").write_text(json.dumps(results,indent=2)+"\n")
    print(json.dumps(dict(totals=totals,histograms=sums,classification=classifications),indent=1))


if __name__=="__main__":
    main()

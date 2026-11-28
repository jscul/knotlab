"""Check whether cheapest paths and the strict cut savings have the stated witnesses."""
from collections import Counter
from itertools import combinations
from bonds import LeastBond, Meetings
import json

from audit_archive import archive, HERE, RoundAudit
from histories import cheapest_paths, members


def main():
    by_round = {}
    examples = {}
    def example(key, m, t, u, v, audit, **details):
        if key not in examples:
            examples[key] = dict(m=m, t=t, pair=[u, v], labels=[audit.label[u], audit.label[v]], **details)
    for stage in archive():
        m,t = stage["m"], stage["round"]
        audit = RoundAudit(m,t)
        now = set(members(m,t))
        birth = {k:r for r in range(t+1) for k in members(m,r)}
        ancestors = []
        for k in range(audit.out):
            parents = [j for j in audit.meets[k] if j != audit.out and birth[j] < birth[k]]
            ancestors.append(set(parents).union(*(ancestors[p] for p in parents)))
        counts = Counter()
        graph = Meetings(audit.rows)
        solver = LeastBond(graph)
        for row in stage["pairs"]:
            u,v = row["u"],row["v"]
            full = cheapest_paths(m,t,u,v)
            assert full
            counts["pairs"] += 1
            if all(now.intersection(path) for path in full):
                counts["no_cheapest_path_using_only_older_knots"] += 1
                old_set, status = solver.solve(u, v, barred=now)
                assert status == "finite" and graph.valid(old_set,graph.needs(u,v,False),now)
                old_b = len(graph.cut(old_set))-1
                old_path = graph.path_candidate(u,v,False,graph.knots-now)
                old_w = sum(len(graph.supports[k])-2 for k in old_path)
                assert old_w > row["W"]
                assert old_b >= row["B"]
                if old_b > row["B"]:
                    counts["larger_B_when_set_only_older_among_these_pairs"] += 1
                if row["B"] == row["W"]+1:
                    counts["B_equals_W_plus_one_and_every_cheapest_path_uses_current_member"] += 1
                    example("W_plus_one_equality_needing_current_member",m,t,u,v,audit,
                            W=row["W"], B=row["B"], older_knots_only_B=old_b, older_knots_only_W=old_w,
                            cheapest_internal_path=[[k,audit.label[k]] for k in full[0]])
                example("current_member_needed_in_every_cheapest_path",m,t,u,v,audit,
                        W=row["W"], B=row["B"], older_knots_only_B=old_b, older_knots_only_W=old_w,
                        cheapest_internal_path=[[k,audit.label[k]] for k in full[0]],
                        current_members_on_path=sorted(set(full[0])&now))
            counts["some_cheapest_path_uses_a_current_member"] += any(now.intersection(path) for path in full)
            common = ancestors[u] & ancestors[v]
            if not any(set(path) <= common for path in full):
                counts["no_cheapest_path_in_common_ancestors"] += 1
                example("outside_common_ancestors",m,t,u,v,audit, W=row["W"],path=full[0],
                        common_ancestors=sorted(common))
            for key in ("B S","B loose S"):
                if key not in row:
                    continue
                loose = "loose" in key
                extra = sum(row["places"]) - 4 if loose else 0
                saving = row["W S"]+extra+1-row[key]
                if not saving:
                    continue
                counts[key+" departures"] += 1
                paths = cheapest_paths(m,t,u,v,True)
                found = False
                strict = False
                for path in paths:
                    initial = frozenset(path) | ({u,v} if loose else set())
                    # A single added five-place pure sum with three places
                    # inside saves one. Two such additions can save two.
                    pool = audit.pure - initial - audit.start
                    for extra_knots in combinations(sorted(pool),saving):
                        group = initial.union(extra_knots)
                        if audit.cut(group).bit_count() != row[key]+1 or not audit.valid(group,u,v,key,row[key]):
                            continue
                        found = True
                        for order in (extra_knots,extra_knots[::-1]):
                            current = initial
                            works = True
                            for k in order:
                                q = audit.label[k]
                                i = next(i for i,x in enumerate(q[1]) if x)
                                r = q[1][i]
                                passage = {("E",i,j) for j in (r-1,r,r+1)}
                                inside = (audit.meets[k]&current)
                                expected = {("E", i, r)} | {
                                    ("P", tuple(z*(j==i) for j in range(m))) for z in (r-1, r+1)}
                                if ({audit.label[j] for j in inside} != expected or
                                        not passage <= {audit.label[j] for j in current}):
                                    works = False
                                    break
                                current = current | {k}
                            strict |= works
                    if strict:
                        break
                counts[key+" some cheapest path plus one pure sum per unit saved"] += found
                counts[key+" with all three named offshoots"] += strict
                if not found:
                    example("failed_addition_"+key,m,t,u,v,audit,W=row["W S"],B=row[key],saving=saving,paths=paths)
                elif not strict:
                    example("different_passage_"+key,m,t,u,v,audit,W=row["W S"],B=row[key],saving=saving,paths=paths)
        solver.close()
        by_round[f"{m},{t}"] = counts
    totals = sum((Counter(c) for c in by_round.values()), Counter())
    output = dict(rounds=by_round, totals=totals, examples=examples)
    (HERE/"path_claims.json").write_text(json.dumps(output,indent=2)+"\n")
    print(json.dumps(dict(totals=totals,examples=examples),indent=1))


if __name__ == "__main__":
    main()

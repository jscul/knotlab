"""Search subsets of a named 49-law stage for a reachable stage retaining its seven upper laws."""
import argparse
import json
from time import perf_counter

from pysat.solvers import Solver

from growth_other import HERE, lift, nae_clauses, overlap_order, read_clauses


def search(upper, limit, conflicts):
    knots = lift(upper)
    n = len(knots)
    full = set(range(n))
    before = perf_counter()
    with Solver(bootstrap_with=read_clauses()) as separation, Solver() as master:
        for j, law in enumerate(knots):
            for clause in nae_clauses([law]):
                separation.add_clause(clause + [-40-j])

        def separated(sel, e):
            return separation.solve(assumptions=[40+j for j in sel] + [-28-v for v in e])

        mandatory = {j for j in full if any(separated(full-{j}, u) for u in upper)}
        for j in mandatory:
            master.add_clause([j+1])
        for x in range(27):
            master.add_clause([j+1 for j in full if x in knots[j]])
        # If j is selected, a private raw word must realize top 000 once j is absent.
        # Each of these independent witnesses must satisfy all other selected laws.
        for j in range(n):
            shift = n + 39*j
            def rename(clause):
                return [(1 if a > 0 else -1) * (abs(a) + shift) for a in clause]
            for clause in read_clauses():
                master.add_clause(rename(clause))
            for top in range(37,40):
                master.add_clause([-(j+1), -shift-top])
            first, *others = knots[j]
            for x in others:
                for sign in (-1,1):
                    master.add_clause([-(j+1), *rename([sign*(first+1),-sign*(x+1)])])
            for f in full - {j}:
                for clause in nae_clauses([knots[f]]):
                    master.add_clause([-(j+1), -(f+1), *rename(clause)])
        anchor = min(mandatory)
        rows = []
        tested = 0
        status = "iteration limit"
        witness = None
        for step in range(limit):
            master.conf_budget(conflicts)
            dec = master.solve_limited()
            if dec is not True:
                status = "all subsets excluded" if dec is False else "per-query conflict limit"
                break
            model = set(master.get_model())
            ordered = [j for j in range(n) if j+1 in model]
            selected = set(ordered)
            active = [knots[j] for j in ordered]
            tested += 1
            constraints = []
            for e in upper:
                if separated(selected, e):
                    raw = {x-1 for x in separation.get_model() if 0 < x <= 27}
                    bad = sorted(j for j,k in enumerate(knots) if len(set(k) & raw) in (0,3))
                    assert bad and not set(bad) & selected
                    constraints.append([j+1 for j in bad])
            for cc in overlap_order(active):
                part = {ordered[j] for j in cc}
                if anchor in part:
                    continue
                boundary = [j for j in full-part if any(len(set(knots[j]) & set(knots[i])) == 2 for i in part)]
                constraints.extend([[-(i+1), *[j+1 for j in boundary]] for i in part])
            if not constraints:
                status = "qualifying subset"
                witness = [active[i] for i in overlap_order(active)[0]]
                assert all(separation.solve(assumptions=[40+k for k in selected-{j}] + [-37,-38,-39])
                           for j in selected)
                assert not separation.solve(assumptions=[40+k for k in selected] + [-37,-38,-39])
                break
            for c in constraints:
                master.add_clause(c)
            rows.append(len(constraints))
    return dict(upper=upper, pool=len(knots), initially_mandatory=sorted(mandatory),
                tested=tested, constraints_added=sum(rows), per_query_conflicts=conflicts,
                maximum_iterations=limit, status=status, witness=witness, seconds=perf_counter()-before)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pilot",action="store_true")
    p.add_argument("--templates", type=int, default=2)
    p.add_argument("--limit", type=int, default=192)
    p.add_argument("--conflicts", type=int, default=8000)
    a = p.parse_args()
    matched = json.loads((HERE/"growth_other.json").read_text())["7"]["candidate_checks"]
    out = []
    for i in range(1 if a.pilot else a.templates):
        rr = search(matched[i]["template"], 2 if a.pilot else a.limit, a.conflicts)
        out.append(rr)
        print({k:v for k,v in rr.items() if k not in ("witness","upper","initially_mandatory")}, flush=True)
        if rr["witness"]:
            break
    path = HERE / ("growth_subsets_pilot.json" if a.pilot else "growth_subsets.json")
    path.write_text(json.dumps(out, indent=2) + "\n")

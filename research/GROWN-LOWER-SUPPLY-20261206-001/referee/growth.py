"""Redraw the registered three seed streams with a separate offer, gate and stop implementation."""
import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical195


ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/COMPOSE-GROWN-JOINS-20261206-001/referee"))
from replay import base_input

STUDY="GROWN-LOWER-SUPPLY-20261206-001"
FOLDER=ROOT/"artifacts"/(STUDY+"B")/(STUDY+"B-E001_size_and_supply")


def digest(value):
    return sha256(json.dumps(value,separators=(",",":")).encode()).hexdigest()


def ordered_units(base):
    left=set(base)
    out=[]
    while left:
        group={min(left)}
        while True:
            reached={t for t in left if any(len(set(t)&set(existing))>=2 for existing in group)}
            if reached<=group:
                break
            group.update(reached)
        left.difference_update(group)
        out.append(sorted(group))
    return out


def native_clauses(stage):
    return [[(v+1)*s for v in row] for row in stage for s in (1,-1)]


def faithful(stage):
    """Every mixed word has a group-constant witness. Only extra equal words need testing."""
    rows=set(stage)
    pairs={(x,y) for x,y,z in rows}
    third_for_left=defaultdict(set)
    third_for_right=defaultdict(set)
    for x,y,z in rows:
        third_for_left[x].add(z)
        third_for_right[y].add(z)
    with Cadical195(bootstrap_with=native_clauses(stage)) as solver:
        return all(solver.solve(assumptions=[-x-1,-y-1,-z-1])
                   for x,y in pairs for z in third_for_left[x]&third_for_right[y]
                   if (x,y,z) not in rows)


def candidates(base,units):
    # On faithful J each physically unwritten coarse triple has a monochromatic realisation.
    with Cadical195(bootstrap_with=native_clauses(base)) as solver:
        for row in product(range(9),range(9,18),range(18,27)):
            assert solver.solve(assumptions=[-v-1 for v in row])==(row not in base)
    return [sorted({tuple(3*x+i for x,i in zip(row,offset)) for row in unit
                    for offset in product(range(3),repeat=3)}) for unit in units]


def bound_test(all_rows):
    """Assert the selected coarse triple could read zero by block majority; test by SAT."""
    solver=Cadical195()
    for coarse in range(27):
        # 82+j means that at least two of j's three children are zero.
        for x,y in combinations(range(3*coarse+1,3*coarse+4),2):
            solver.add_clause([-82-coarse,-x,-y])
    select={row:109+i for i,row in enumerate(all_rows)}
    for row,active in select.items():
        for clause in native_clauses([row]):
            solver.add_clause([-active]+clause)
    def bound(stage,goals):
        assumptions=[select[row] for row in stage]
        return all(not solver.solve(assumptions=assumptions+[82+x for x in t]) for t in goals)
    return solver,bound


def generate(base,units,pools,seed,limit):
    rng=Random(seed)
    solver,bound=bound_test(sorted(set().union(*[set(p) for p in pools])))
    roster=[]
    visits=[]
    attempts=[]
    ends=[]
    thinned=None
    try:
        for n,(unit,pool) in enumerate(zip(units,pools,strict=True)):
            for attempt in range(1,21):
                held=[]
                skipped=set()
                while not bound(roster+held,unit):
                    menu=[row for row in pool if row not in held and row not in skipped]
                    if not menu:
                        break
                    row=rng.choice(menu)
                    yes=faithful(roster+held+[row])
                    visits.append((len(roster)+len(held)+1,row,yes))
                    if yes:
                        held.append(row)
                        skipped.clear()
                    else:
                        skipped.add(row)
                else:
                    ends.append([len(roster),len(roster)+len(held),n])
                    roster+=held
                    break
            else:
                attempts.append(20)
                return roster,visits,attempts,ends,thinned
            attempts.append(attempt)
            if n+1==limit:
                return roster,visits,attempts,ends,thinned
        thinned=roster.copy()
        while True:
            order=thinned.copy()
            rng.shuffle(order)
            changed=False
            for row in order:
                rem=[k for k in thinned if k!=row]
                if bound(rem,base) and faithful(rem):
                    changed=True
                    thinned=rem
            if not changed:
                break
        return roster,visits,attempts,ends,thinned
    finally:
        solver.delete()


def check(stream,base,units,pools,limit):
    path=FOLDER/f"growth-{stream}.json"
    stored=json.loads(path.read_bytes())
    seed=int.from_bytes(sha256(f"{STUDY}/height-three/{stream}".encode()).digest()[:8],"big")
    assert seed==stored["seed"] and digest(base)==stored["coarse_sha256"] and list(map(len,units))==stored["unit_sizes"]
    roster,visits,attempts,ends,thin=generate(base,units,pools,seed,limit)
    assert roster==[tuple(r) for r in stored["all_retained_raw_knots"][:len(roster)]]
    assert ends==stored["successfully_retained_units"][:len(ends)]
    if limit is None:
        assert len(roster)==stored["retained_count"] and len(visits)==stored["total_proposals"]
        assert digest(visits)==stored["proposals_sha256"] and (thin is not None)==(stored["outcome"]=="complete")
        crossed={}
        names=set()
        for index,row in enumerate(roster,1):
            names.update(row)
            for target in (30,39,51):
                if len(names)>=target and target not in crossed:
                    crossed[target]=index
        assert sorted({30,39,51}-crossed.keys())==stored["unreached_thresholds"]
        assert {t for r in stored["snapshots"] for t in r["target_sizes"]}==set(crossed)|({"thinned"} if thin is not None else set())
        for record in stored["snapshots"]:
            targets=record["target_sizes"]
            physical=thin if targets==["thinned"] else roster[:crossed[targets[0]]]
            assert len(physical)==record["birth_count"] and digest(physical)==record["physical_roster_sha256"]
            names=sorted(set().union(*physical))
            assert names==record["physical_name_for_original_index"] and len(names)==record["original_n"]
            compact=[[names.index(x) for x in row] for row in physical]
            assert compact==record["roster"] and digest(compact)==record["roster_sha256"]
    return {"seed":seed,"stored_sha256":sha256(path.read_bytes()).hexdigest(),"proposals":len(visits),"proposal_sha256":digest(visits),
            "retained":len(roster),"appearing_before_thinning":len(set().union(*roster)),
            "unit_attempts":attempts,"successful_units":len(ends),"finished_and_thinned":thin is not None,
            "snapshots":[[s["target_sizes"][0],s["original_n"],s["birth_count"]] for s in stored["snapshots"]] if limit is None else []}


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("--stream",type=int,nargs="+",default=[0,1,2])
    args.add_argument("--units",type=int)
    options=args.parse_args()
    base=base_input()
    units=ordered_units(base)
    pools=candidates(base,units)
    print(json.dumps({i:check(i,base,units,pools,options.units) for i in options.stream},separators=(",",":")))

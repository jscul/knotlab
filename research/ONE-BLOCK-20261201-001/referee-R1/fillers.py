"""Can four arbitrary strict blocks complete a placed sign to exclude an equal actual top?"""
import argparse
from collections import Counter
import gzip
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

from actual_top import RawCheck
from pattern import sign_families

HERE = Path(__file__).resolve().parent


def placements(pair):
    left,right=pair
    x,=set(left)&set(right)
    b,c=sorted(set(left)-{x})
    d,e=sorted(set(right)-{x})
    return (((x,), (b,d), (c,e)), ((x,), (b,e), (c,d)))


def vote(state, block):
    return sum((state >> x) & 1 for x in block) >= 2


class Fillers:
    def __init__(self, laws, placed):
        self.pool=IDPool()
        self.solver=Solver(name='g4')
        self.placed=placed
        held={x for group in placed for block in group for x in block}
        self.available=sorted(set().union(*laws)-held)
        self.choose=[{x:self.pool.id((i,x)) for x in self.available} for i in range(4)]
        for choices in self.choose:
            cnf=CardEnc.equals(list(choices.values()),3,vpool=self.pool)
            self.solver.append_formula(cnf.clauses)
            for law in laws:
                for a,b in combinations(set(law)&choices.keys(),2):
                    self.solver.add_clause([-choices[a],-choices[b]])
        for x in self.available:
            for a,b in combinations(self.choose,2):
                self.solver.add_clause([-a[x],-b[x]])

    def rule_out_zero(self, state):
        # An admissible roster needs at least one upper group reading one in this raw state.
        fixed=[sum(vote(state,b) for b in group) for group in self.placed]
        if max(fixed)>=2:
            return
        true_options=[x for x in self.available if (state>>x)&1]
        if len(true_options)<2:
            self.solver.add_clause([])
            return
        alternatives=[]
        for need,group in zip([2-n for n in fixed], ((0,1),(2,),(3,))):
            if need>len(group):
                continue
            votes=[]
            for k in group:
                v=self.pool.id()
                bits=[self.choose[k][x] for x in true_options]
                # A claimed majority of one requires two selected true distinctions.
                for i in range(len(bits)):
                    self.solver.add_clause([-v,*bits[:i],*bits[i+1:]])
                votes.append(v)
            if need==1:
                alternatives.extend(votes)
            else:
                together=self.pool.id()
                for v in votes:
                    self.solver.add_clause([-together,v])
                alternatives.append(together)
        self.solver.add_clause(alternatives)

    def candidate(self):
        self.solver.conf_budget(25000)
        ok=self.solver.solve_limited()
        if ok is not True:
            return ok,None
        yes=set(self.solver.get_model())
        blocks=[tuple(x for x,v in choices.items() if v in yes) for choices in self.choose]
        assert all(len(b)==3 for b in blocks)
        a,b,c=self.placed
        return True, (a+tuple(blocks[:2]),b+(blocks[2],),c+(blocks[3],))

    def close(self):
        self.solver.delete()


def solve(laws, placed, bank):
    obj=Fillers(laws,placed)
    reader=RawCheck(laws)
    distinct=set().union(*laws)
    full=sum(1<<x for x in distinct)
    saved=[]
    def add(w):
        assert all(0<sum((w>>x)&1 for x in k)<len(k) for k in laws)
        obj.rule_out_zero(w)
        obj.rule_out_zero(w^full)
    try:
        for w in bank:
            add(w)
        for _ in range(256):
            ok, grouped=obj.candidate()
            if ok is False:
                return dict(verdict='all completions admit an equal top',new_witnesses=saved)
            if ok is None:
                return dict(verdict='conflict budget reached',new_witnesses=saved)
            top=[reader.read(g) for g in grouped]
            w=reader.state([-v for v in top])
            if w is None:
                return dict(verdict='equal top excluded',new_witnesses=saved,exact=reader.bound_result(grouped))
            assert all(sum(vote(w,b) for b in g)<2 for g in grouped)
            assert w not in bank and w^full not in bank
            bank.append(w)
            saved.append(hex(w))
            add(w)
        return dict(verdict='iteration limit reached',new_witnesses=saved)
    finally:
        reader.close()
        obj.close()


def audit(args):
    start=perf_counter()
    if args.control:
        r=json.loads((HERE/'actual_control.json').read_text())['other_route']
        laws=r['laws']
        middle=[tuple(range(3*i,3*i+3)) for i in range(9)]
        # This grouping on the built 39-law control has a top forced on actual states.
        placed=tuple(tuple(middle[i] for i in group) for group in ((7,), (0,1), (3,4)))
        work=[((),0,placed)]
    else:
        matched=json.loads((HERE/'pattern_counts.json').read_text())['stages']
        p=next(s for s in matched if s['start']==args.start and s['round']==8)
        with gzip.open(HERE.parent/'out/later_stages.jsonl.gz','rt') as f:
            laws=next(r['stage'] for r in map(json.loads,f) if r['form']=='MN' and r['start']==args.start and r['round']==8)
        work=[(pair,i,placed) for pair in sorted(sign_families(p['pattern']))
              for i,placed in enumerate(placements(pair))]
    results=[]
    bank=[]
    for pair,i,placed in work[:args.limit]:
        res=solve(laws,placed,bank)
        results.append(dict(pair=pair,placement=i,fixed_groups=placed,**res))
    return dict(stage='built 39-law alternate route' if args.control else ['MN',args.start,8],
                distinct_raw_states=len(bank), rows=results, counts=dict(Counter(r['verdict'] for r in results)),
                conflict_limit_per_proposal=25000, max_proposals_per_placement=256,
                seconds=round(perf_counter()-start,4))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--start',type=int,default=1598)
    p.add_argument('--control',action='store_true')
    p.add_argument('--all-first',action='store_true',help='test all fifteen round-eight sign starts')
    p.add_argument('--limit',type=int)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.all_first:
        matches=json.loads((HERE/'pattern_counts.json').read_text())['stages']
        rows=[]
        for start in sorted({r['start'] for r in matches if r['round']==8}):
            a.start=start
            rows.append(audit(a))
        counts=Counter()
        for row in rows:
            counts.update(row['counts'])
        out=dict(rows=rows,counts=dict(counts),seconds=sum(r['seconds'] for r in rows))
    else:
        out=audit(a)
    a.output.write_text(json.dumps(out,indent=2)+'\n')
    print(out['counts'],out['seconds'])

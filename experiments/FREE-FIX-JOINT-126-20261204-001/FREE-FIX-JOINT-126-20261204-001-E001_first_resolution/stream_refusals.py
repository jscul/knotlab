"""Observe the canonical gate's first failed literal word without changing its RNGs or decisions."""
from contextlib import contextmanager

from pysat.solvers import Minisat22


def fan_word(stage, offer):
    """Reconstruct three actual laws (p,q,u), (p,q,v), (u,v,w) in the tentative stage."""
    a,b,c = offer
    for (x,y),z in (((a,b),c),((a,c),b),((b,c),a)):
        center = (x,y)
        for v in sorted(stage.fans[center]):
            if v==z:
                continue
            for w in sorted(stage.fans.get(tuple(sorted((v,z))),())):
                if w not in center:
                    return fan_certificate(stage,offer,center,v,z,w)
        for pair in sorted(stage.centres[x] & stage.centres[y]):
            if z not in pair:
                return fan_certificate(stage,offer,pair,x,y,z)
    raise ValueError("Canonical three-law refusal has no matching written laws")


def fan_certificate(stage,offer,center,u,v,w):
    laws=[tuple(sorted((*center,u))),tuple(sorted((*center,v))),tuple(sorted((u,v,w)))]
    assert len(set(laws))==3 and set(laws)<=stage.have and offer in laws
    triple=sorted((*center,w))
    word="".join("1" if n==w else "0" for n in triple)
    literals=[n+1 if z=="1" else -n-1 for n,z in zip(triple,word,strict=True)]
    return {"kind":"three_held_laws","missing_triple":triple,"missing_word":word,"sat_assumptions":literals,
            "assumption_origin":"word implied impossible by the three recorded laws",
            "supporting_knots":[list(t) for t in laws],"common_held_pair":list(center),
            "two_followers":[u,v],"remaining_name":w}


class Capture:
    def __init__(self,origin,from_birth):
        self.accepted_through=origin
        self.from_birth=from_birth
        self.pending=None
        self.rejected=[]

    @property
    def active(self):
        return self.accepted_through+1>=self.from_birth

    def keep_sat(self,assumptions):
        if self.active:
            assert self.pending is None and len(assumptions)==3
            triple=[abs(lit)-1 for lit in assumptions]
            assert triple==sorted(set(triple))
            self.pending={"kind":"word_scan","missing_triple":triple,
                          "missing_word":"".join("1" if lit>0 else "0" for lit in assumptions),
                          "sat_assumptions":list(assumptions),"assumption_origin":"literal assumptions of the registered solver's failed call"}

    def trace(self,batch,passed,reason):
        if self.active:
            if passed:
                assert self.pending is None
            else:
                assert self.pending is not None and self.pending["kind"]==reason
                self.rejected.append({"next_birth":self.accepted_through+1,"offer":list(batch[0]),"gate_reason":reason,**self.pending})
        self.pending=None
        self.accepted_through+=int(passed)

    def attach_positions(self,raw):
        rejects=[r for r in raw if r[5]=="rejected"]
        assert len(rejects)==len(self.rejected)
        records=[]
        for offer, cert in zip(rejects,self.rejected,strict=True):
            assert offer[1]==cert["next_birth"] and offer[4]==cert["offer"] and offer[6]==cert["gate_reason"]
            records.append({"raw_draw":offer[0],**cert})
        return records


@contextmanager
def instrument(loader_owner,origin,from_birth):
    """Use an isolated module instance and delegate the solver, decision and trace unaltered."""
    factory=loader_owner.load_growth
    module=factory()
    original_solver=module.Solver
    original_held=module.Held
    original_generate=module.generate
    observer=Capture(origin,from_birth)

    class ObservedSolver(original_solver):
        def solve(self, assumptions=()):
            value=super().solve(assumptions=assumptions)
            if value is False:
                observer.keep_sat(assumptions)
            return value

    class ObservedHeld(original_held):
        def bad_fan(self, added):
            result=super().bad_fan(added)
            if result and observer.active:
                assert len(added)==1 and observer.pending is None
                observer.pending=fan_word(self,added[0])
            return result

    def observed_generate(*args,trace=None,**kwargs):
        def observe(batch,passed,reason):
            observer.trace(batch,passed,reason)
            if trace is not None:
                trace(batch,passed,reason)
        return original_generate(*args,trace=observe,**kwargs)

    module.Solver=ObservedSolver
    module.Held=ObservedHeld
    module.generate=observed_generate
    loader_owner.load_growth=lambda:module
    try:
        yield observer
    finally:
        loader_owner.load_growth=factory


def clause_rows(k):
    row=[v+1 for v in k]
    return [row,[-v for v in row]]


def verify_words(stage_at_start,raw,records):
    """One exact query for the preceding word, another with only this tentative offer added."""
    held=set(stage_at_start)
    base=[c for k in stage_at_start for c in clause_rows(k)]
    certs={r["raw_draw"]:r for r in records}
    assert len(certs)==len(records) and set(certs)=={r[0] for r in raw if r[5]=="rejected"}
    # Place activation variables above every raw name in the observed stream.
    max_name=max(v for r in raw for v in r[4])
    switch_base=max(max_name,max(map(max,stage_at_start)))+2
    verified=0
    with Minisat22(bootstrap_with=base) as sat:
        for i,row in enumerate(raw):
            num,birth,pair,third,knot,verdict,reason=row
            t=tuple(knot)
            if verdict=="repeat":
                continue
            if verdict=="accepted":
                for c in clause_rows(t):
                    sat.add_clause(c)
                held.add(t)
                continue
            cert=certs[num]
            assert (cert["next_birth"],cert["offer"],cert["gate_reason"])==(birth,knot,reason)
            target=tuple(cert["missing_triple"])
            word=cert["missing_word"]
            pins=[v+1 if value=="1" else -v-1 for v,value in zip(target,word,strict=True)]
            assert cert["sat_assumptions"]==pins and len(set(target))==len(word)==3
            assert len(set(word))>1 or target not in held|{t}
            if reason=="three_held_laws":
                center=tuple(cert["common_held_pair"])
                u,v=cert["two_followers"]
                w=cert["remaining_name"]
                support=[tuple(sorted((*center,u))),tuple(sorted((*center,v))),tuple(sorted((u,v,w)))]
                assert list(map(list,support))==cert["supporting_knots"] and t in support and set(support)<=held|{t}
            assert sat.solve(assumptions=pins)
            tag=switch_base+i
            for c in clause_rows(t):
                sat.add_clause([-tag,*c])
            assert not sat.solve(assumptions=[tag,*pins])
            sat.add_clause([-tag])
            verified+=1
    return {"rejections_checked":verified,"previous_word_SAT_checks":verified,"after_offer_word_UNSAT_checks":verified}

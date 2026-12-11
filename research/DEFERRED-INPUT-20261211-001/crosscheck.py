"""Compare actual offers and roles using two independent present-set readers."""
from finite.reader import read_knots
from referee.replay import infer, edge, Witness, relation
from roles import history
import json
from random import Random
from sys import argv


def compare(rows):
    actual = read_knots(list(reversed(rows)))
    assert not actual.error
    offered, readings = infer({edge(*k) for k in rows})
    assert {edge(*p) for p in actual.pairs} == offered
    interpretations = {tuple([c.a,c.helper,*c.seed_names]) for c in actual.assignments}
    if len(rows) >= 6:
        assert readings == interpretations
    return offered, interpretations


def run(small):
    counts = []
    for early,reverse in ([(False,False)] if small else [(x,y) for x in (False,True) for y in (False,True)]):
        rows = history(early,reverse)
        first = None
        for length in range(1,len(rows)+1):
            pairs,roles = compare(rows[:length])
            if length<len(rows):
                assert edge(*rows[length][:2]) in pairs
            if len(roles)==1 and first is None:
                first=length
        assert first==31
        counts.append(first)
    # This deterministic comparison varies the chosen pair order.
    # A perturbation of names changes presentation but never admissibility.
    rows=[(0,1,2)]
    peak=0
    first=None
    rng=Random(6951)
    n=17 if small else 202
    labels=rng.sample(range(100000),n+2)
    for length in range(1,n+1):
        pairs,roles=compare(rows)
        assert pairs
        if length in (6,7,17,40,120,n):
            alt,assignments=compare([tuple(labels[x] for x in row[::-1]) for row in rows])
            assert {edge(*(labels[x] for x in p)) for p in pairs}==alt
            assert {tuple(labels[x] for x in p) for p in roles}==assignments
        if len(roles)==1 and first is None:
            first=length
        peak=max(peak,len(pairs))
        if length<n:
            rows.append((*sorted(pairs)[(length**2+7*length+3)%len(pairs)],length+2))
    # Check every pulse through one more return than the recorded rival replay.
    w=Witness()
    levels=1 if small else 4
    products=w.follow(levels)
    assert len(compare(list(w.raw))[1])==1
    probes=[w.names[("V",1<<j,0)] for j in range(levels+1)]
    def made(raw):
        return [1<<j for j,c in enumerate(probes) if len(relation(raw,(w.a,w.b),c))==6]
    intact=made(w.raw)
    assert len(intact)==levels+1
    tested=0
    for j,p in enumerate(products):
        for removed in w.writes[p]:
            raw=w.raw-{removed}
            assert made(raw)==intact[:j+1]
            assert made(raw|{edge(w.a,w.b,probes[j+1])})==intact[:j+2]
            assert made(raw|{edge(w.a,w.b,w.names[p])})==intact
            tested+=1
    return dict(first_unique=counts,distinct_orders_check=dict(knots=n,first_unique=first,
               peak_menu=peak,final_maps=len(roles)),knots_in_return_check=len(w.raw),
               pulses=intact,cut_and_repair_checks=tested)


if __name__=='__main__':
    print(json.dumps(run('--small' in argv),indent=2))

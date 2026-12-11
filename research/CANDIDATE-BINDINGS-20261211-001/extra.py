"""One extra distinction at a time. No role labels pass into choose()."""
from collections import Counter
from itertools import combinations, product
import json
from random import Random
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Solver

from boundary import Trace, selected, read_knots, formulas


def choose(old, makers, names, possible):
    """Only sets, shared identities and a query on signed assignments."""
    a,=old.intersection(*makers.values())
    choices={}
    for candidate,own in makers.items():
        other,=(v for k,v in makers.items() if k!=candidate)
        exclusive=own-other-{candidate}
        hits={}
        for target in exclusive:
            both=None
            for sign in (-1,1):
                context=[sign*(u if u!=a else -a) for u in old]
                if not all(possible(context+[i]) for i in (target,-target)):
                    both=set()
                    break
                successes=set()
                for z in names-old-{target}:
                    need=context+[sign*z]
                    if possible(need) and not possible(need+[-sign*target]):
                        successes.add(z)
                both=successes if both is None else both & successes
            if both:
                hits[target]=sorted(both)
        if hits:
            choices[candidate]=hits
    return choices


def check_knot(w):
    var=['s'+str(i) for i in range(w)]
    miss=['0'+'1'*(w-2)+'0','1'+'0'*(w-2)+'1']
    cnf=';'.join(' '.join(('~' if b=='1' else '')+x for b,x in zip(word,var)) for word in miss)
    data=json.loads(subprocess.check_output([sys.executable,'-B','-m','knotlab','check','--cnf',cnf,
                                           '--loops',*var[:-1],'--contact',var[-1],'--json']))
    assert data['is_knot'] and data['minimum_width']==w and len(data['allowed'])==2**w-2
    assert not set(data['allowed']) & set(miss)


def stage(core,m,rival):
    t=2**m
    tr=Trace(cyclic=core==5).line(m+1,off_branch=not rival)
    name=tr.name
    s,j,xt=selected(t)
    competitor=('P'+str(s),t,j) if rival else ('A',2,8)
    prefix=sorted((row for row in tr.raw if max(row)<name(xt)-1),key=max)
    order=(xt,competitor) if rival else (competitor,xt)
    for tag in order:
        for row in tr.birth[tag].knots:
            assert frozenset(row[:2]) in read_knots(prefix,seed_count=core).pairs
            prefix.append(row)
    read=read_knots(prefix,seed_count=core)
    assert len(read.assignments)==1
    a=tr.a
    x,y=name(xt),name(competitor)
    h=name(('H',t,0))
    assert frozenset((x,h)) in read.pairs and frozenset((y,h)) not in read.pairs
    old={a,h,name(('H',1,0)),name(('H',t//2,0))}
    previous=[]
    carry=[]
    for z in range(m):
        p=2**z
        e,jp,guide=selected(p)
        previous.append(name(guide))
        old.add(name(guide))
        old.update(name(('R'+str(e),p+i,jp//p*(p-i))) for i in (1,2) if i<p)
        for i in range(1,p+1):
            tag=(guide[0],p+i,jp+(9 if guide[0]=='B' else 3)*i)
            carry.extend(tr.birth[tag].knots)
    makers={name(tag):{a,name(tag),*tr.birth[tag].knots[0][:2]} for tag in order}
    pair_counts=Counter(frozenset(pair) for row in prefix for pair in combinations(row,2))
    hub,=[pair for pair,n in pair_counts.items() if n>1]
    thirds={v for row in prefix if hub.issubset(row) for v in row if v not in hub}
    assert len(thirds)==core
    visible={v for row in prefix for v in row}
    key=name(('A',1,5))
    arriving=name(tr.birth[xt].inputs[1])
    v=name(('V',t,j))
    assert set(tr.birth[xt].knots[0][:2])=={v,arriving}
    with Solver(name='glucose4',bootstrap_with=formulas(prefix)) as sat:
        def possible(lits):
            return sat.solve(assumptions=lits)
        small=choose(old,makers,thirds,possible)
        broad=choose(old,makers,visible,possible)
        assert set(small)==set(broad)=={x}, (small,broad)
        assert small=={x:{arriving:[key]}} and key in broad[x][arriving]
        # Hide the original name order, swap the maker order, and run the decision again.
        order=sorted(visible)
        Random(564193).shuffle(order)
        ren=dict(zip(sorted(visible),order,strict=True))
        back={v:u for u,v in ren.items()}
        def anonymous(lits):
            return possible([back[abs(i)]*(1 if i>0 else -1) for i in lits])
        relabel=lambda names:{ren[u] for u in names}
        other=choose(relabel(old),{ren[u]:relabel(s) for u,s in reversed(list(makers.items()))},
                     relabel(thirds),anonymous)
        assert other=={ren[x]:{ren[arriving]:[ren[key]]}}
        # In particular the apparent success must not need a guessed signal name.
        reports=[]
        for target in ([a,key,*previous,arriving],[a,key,*previous,v,x]):
            w=len(target)
            check_knot(w)
            lost=[''.join(map(str,bits)) for bits in product((0,1),repeat=w)
                  if not possible([i if b else -i for i,b in zip(target,bits)])]
            assert lost==['0'+'1'*(w-2)+'0','1'+'0'*(w-2)+'1'],lost
            reports.append(dict(width=w,names=target,allowed=2**w-2,missing=lost,knotlab=True))

    # A selector deactivates one physical knot only. No missing target or change of identity.
    chosen=carry+list(tr.birth[xt].knots)
    controls=[*tr.birth[selected(1)[2]].knots,*tr.birth[competitor].knots]
    selectors={row:i+1+max(visible) for i,row in enumerate(chosen+controls)}
    assert set(selectors)<=set(prefix) and len(selectors)==2*t+4
    with Solver(name='glucose4') as sat:
        for row in prefix:
            for clause in formulas([row]):
                sat.add_clause(clause+((-selectors[row],) if row in selectors else ()))
        for ix,report in enumerate(reports):
            ncut=0
            for row,c in selectors.items():
                assumptions=[z if z!=c else -c for z in selectors.values()]
                released=row in carry or (ix==1 and row in chosen)
                for word in report['missing']:
                    assert sat.solve(assumptions=assumptions+[
                        k if b=='1' else -k for k,b in zip(report['names'],word)])==released
                ncut+=int(released)
            report.update(releasing_cuts=ncut,preserving_cuts=len(selectors)-ncut)
    return dict(start=core,T=t,case='two meetings' if rival else 'saved',old=sorted(old),
                candidates=sorted(makers),actual_offer=[h,x],thirds=sorted(thirds),
                original_tests=small,renaming_checked=True,all_tests=broad,external_names=len(visible-old),readings=reports)


if __name__=='__main__':
    m=int(sys.argv[1]) if len(sys.argv)>1 else 7
    rows=[stage(c,i,r) for i in range(2,m+1) for c in (5,6)
          for r in ((False,True) if i<=4 else (True,))]
    print(json.dumps(rows,indent=2))

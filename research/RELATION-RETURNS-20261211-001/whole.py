"""Whole-prefix and two-relation comparisons on completed signals. Run with PYTHONPATH=tools."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
import subprocess
import sys

from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'PRODUCT-HELPER-20261211-001'))
from finite.reader import read_knots
from referee.replay import Trace, selected


def exclusions(obs, show):
    bits = ('0' + '1' * (len(obs)-2) + '0' if show
            else '1111' + '0' * (len(obs)-5) + '1')
    row = tuple(x if b=='0' else -x for x,b in zip(obs,bits,strict=True))
    return [row, tuple(-x for x in row)]


def physical(knots):
    return [tuple(s*x for x in row) for row in knots for s in (1,-1)]


@lru_cache(None)
def knotlab(width, show):
    obs = list(range(1,width+1))
    names = ['n'+str(j) for j in obs]
    cnf = ';'.join(' '.join(('~' if x<0 else '')+'n'+str(abs(x)) for x in row)
                   for row in exclusions(obs,show))
    cmd = [sys.executable,'-B','-m','knotlab','check','--cnf',cnf,
           '--loops',*names[:-1],'--contact',names[-1],'--json']
    verdict = json.loads(subprocess.check_output(cmd))
    assert verdict['is_knot'] and verdict['invisible_in_parts']
    assert verdict['minimum_width']==width and len(verdict['allowed'])==2**width-2
    return True


def compare(clauses, obs, expected, full=False):
    """Every tested alteration is a relaxation, except the independently checked two-table join."""
    with Solver(name='glucose4', bootstrap_with=clauses) as sat:
        if full:
            absent = [word for word in product(*[(x,-x) for x in obs])
                      if not sat.solve(assumptions=[-x for x in word])]
            assert set(absent)==set(expected), (obs, absent[:3], expected)
        else:
            for row in expected:
                assert not sat.solve(assumptions=[-x for x in row]), row


def inspect(core,m):
    tr = Trace(cyclic=core==5).line(m)
    name = tr.name
    h = lambda t: name(('H',t,0))
    def guards(p):
        e,j,x=selected(p)
        return [name(x)] + [name(('R'+str(e),p+i,(j//p)*(p-i))) for i in (1,2) if i<p]

    def reading(t,show):
        base = [tr.a,h(1)] if show else [
            h(1),name(('A',1,5)),name(('V',1,5)),name(('V',2,14)),h(3),name(('R1',3,7))]
        p=1 if show else 4
        while p<t:
            base+=guards(p)
            p*=2
        return base+[h(t)]

    seq=sorted((k for k in tr.raw if max(k)<=h(2**m)),key=max)
    assert all(max(row)==i+3 for i,row in enumerate(seq))
    for i in range(1,len(seq)):
        assert frozenset(seq[i][:2]) in read_knots(seq[:i],seed_count=core).pairs
    rows=[]
    for e in range(1,m):
        t=2**e
        split=h(t)-2
        first=physical(seq[:split])
        suffix=physical(seq[split:h(2*t)-2])
        end=first+suffix
        for show in ([True,False] if t>=4 else [True]):
            left=reading(t,show)
            right=left[:1 if show else 5]+[h(t),*guards(t),h(2*t)]
            late=reading(2*t,show)
            assert set(late)==(set(left)|set(right))-{h(t)}
            assert min(guards(t))>h(t)
            a,b,c=[exclusions(names,show) for names in [left,right,late]]
            for clauses,names,lost in [(first,left,a),(end,right,b),(end,late,c)]:
                if len(names)<=16:
                    assert knotlab(len(names),show)
                compare(clauses,names,lost,full=len(names)<=16)
            # The later writes alone lack the earlier implication.
            compare(suffix,late,[],full=len(late)<=16)
            compare(suffix,right,b if show else [],full=True)
            compare(suffix+a,late,c if show else [],full=len(late)<=16)
            compare(a+b,late,c,full=len(late)<=16)
            for fixed in (a,b):
                compare(fixed,late,[],full=len(late)<=16)
            # For larger tables both lost signs must still be released in every negative test.
            for clauses in ([a,b,suffix] if show else [a,b,suffix,suffix+a]):
                with Solver(name='glucose4',bootstrap_with=clauses) as sat:
                    assert all(sat.solve(assumptions=[-x for x in w]) for w in c)
            # Check the two signs separately; a single retained clause restores exactly one.
            for i in (0,1):
                for clauses in ([a[i]]+b, a+[b[i]]):
                    with Solver(name='glucose4',bootstrap_with=clauses) as sat:
                        assert sorted(sat.solve(assumptions=[-x for x in w]) for w in c)==[False,True]
            # Omit either physical knot making the old H, then put back its whole reading.
            for dropped in (split-1,split-2):
                damaged=first[:2*dropped]+first[2*dropped+2:]+suffix
                for names,words in ((left,a),(late,c)):
                    with Solver(name='glucose4',bootstrap_with=damaged) as sat:
                        assert all(sat.solve(assumptions=[-x for x in w]) for w in words)
                compare(damaged+a,late,c)
            rows.append(dict(T=t,through=2*t,show_finishing_name=show,
                   old_knots=len(first)//2,later_knots=len(suffix)//2,
                   earlier=left,interval=right,later=late,earlier_width=len(left),
                   interval_width=len(right),later_width=len(late),
                   missing_later=[''.join('1' if x<0 else '0' for x in row) for row in c],
                   all_later_words_tested=len(late)<=16,knotlab_later=len(late)<=16,
                   restored_after_either_output_omission=True,
                   restored_after_full_prefix_removed=show,
                   restored_by_two_relations=True,restored_by_either_one_alone=False))
    return dict(start=core,through=2**m,prefix_checks=len(seq)-1,records=rows)


if __name__=='__main__':
    m=int(sys.argv[1]) if len(sys.argv)>1 else 5
    assert 2<=m<=6
    print(json.dumps([inspect(k,m) for k in (5,6)],indent=2))

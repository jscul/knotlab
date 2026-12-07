"""Verify later member identities and inspect step-seven examples on the whole physical roster."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import gzip
import json
import os
import subprocess
import sys

from bracket_run import B, HERE, ROOT, TAPES, WEIGHTS, load_source, Roster, first_names, marks
from bracket_summary import certified, members
from pysat.solvers import Solver


def record(w,t,n):
    return json.loads(gzip.decompress((B/'cases'/f'w{w}_s{t:02d}_n{n}.json.gz').read_bytes()))


def check_physical(w,t,n):
    sample=record(w,t,n);target=None
    for key,row in sorted(sample['profiles'].items(),key=lambda pair:int(pair[0])):
        for label,witness in sorted(row['witnesses'].items(),key=lambda pair:int(pair[0])):
            if witness['b']==6 and row['steps'][int(label)]==7:
                target=(int(key),int(label),witness['cyclic_witness'])
                break
        if target:break
    if not target:return None
    x,y,ordered=target
    full,origin=load_source(w,t)
    physical=Roster(first_names(full,n))
    clauses=[clause for knot in physical.knots for clause in ([v+1 for v in knot],[-v-1 for v in knot])]
    with Solver(name='g4',bootstrap_with=clauses) as solver:
        allowed=[word for word in product((0,1),repeat=7)
                 if solver.solve(assumptions=[v+1 if b else -v-1 for v,b in zip(ordered,word)])]
    assert len(allowed) in range(1,128)
    assert all(len({u[:i]+u[i+1:] for u in allowed})==64 for i in range(7))
    miss=[v for v in product((0,1),repeat=7) if v not in allowed]
    labels='ABCDEFG'
    cnf=';'.join(' '.join(('~' if bit else '')+letter for bit,letter in zip(word,labels)) for word in miss)
    cmd=[sys.executable,'-B','-m','knotlab','check','--cnf',cnf,'--loops',*labels[:-1],'--contact',labels[-1],'--json']
    canonical=json.loads(subprocess.check_output(cmd,cwd=ROOT,env={**os.environ,'PYTHONPATH':str(ROOT/'tools')},text=True,timeout=45))
    assert canonical['is_knot'] and len(canonical['allowed'])==len(allowed)
    return dict(w=w,t=t,n=n,source=origin['file'],pair=[x,y],bond=6,steps=7,support=ordered,
                allowed=len(allowed),absent=[''.join(map(str,word)) for word in miss],knotlab=True,
                every_six_projection_size=64,depth=sample['profiles'][str(x)]['step_to_selvage'],
                permanently_certified=certified(sample['profiles'][str(x)],6))


def main():
    stable=defaultdict(Counter); near=range(3740,3761)
    for w in WEIGHTS:
        for t in TAPES:
            q={n:record(w,t,n) for n in (64,256,1024)}
            for n,m in ((64,256),(256,1024)):
                for x in marks(t):
                    a,b=q[n]['profiles'][str(x)],q[m]['profiles'][str(x)]
                    for r in range(2,7):
                        if min(q[n]['marked_reader_radius'],q[m]['marked_reader_radius'])<r:continue
                        aa,bb=members(a,x,r),members(b,x,r)
                        for label in ['all',f'w{w}',*(['fine'] if w in near else [])]:
                            s=stable[f'{label}/{n}-{m}/{r}']
                            s['roots']+=1;s['equal']+=aa==bb
                            s['earlier_certified']+=certified(a,r);s['later_certified']+=certified(b,r)
                            s['both_gained_and_lost']+=bool(bb-aa) and bool(aa-bb)
                            s['gained']+=bool(bb-aa);s['lost']+=bool(aa-bb)
                            if certified(a,r):assert aa==bb
    extras=[]
    for n in (64,256,1024):
        found=None
        for w in near:
            for t in sorted(TAPES):
                found=check_physical(w,t,n)
                if found:break
            if found:break
        if found:extras.append(found)
    (HERE/'membership.json').write_text(json.dumps({'successive_memberships':dict(stable),
        'step_seven_SAT_examples':extras,
        'scope':'Supplementary validation on the registered rosters. Select the first fine weight, tape, root and target with bond six and ordinary seven at each larger size. Verify all 128 seven-name words on its whole physical relation. Equal memberships on a history can repeat.'},indent=2)+'\n')


if __name__=='__main__':
    main()

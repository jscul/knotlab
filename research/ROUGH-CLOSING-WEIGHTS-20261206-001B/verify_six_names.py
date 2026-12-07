"""Direct full-roster SAT projection on the observed beyond-step radius-five pairs."""

import gzip
import json
import os
import subprocess
import sys
from itertools import combinations, product
from pathlib import Path

from pysat.solvers import Solver
from panel import HERE, ROOT, Roster, distances, first_names, read_tape


A=ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001A/ROUGH-CLOSING-WEIGHTS-20261206-001A-E001_closing_weights/prefixes'
B=ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001B/ROUGH-CLOSING-WEIGHTS-20261206-001B-E001_bond_balls'


def main():
    hits=[]
    for info in json.loads((B/'index.json').read_text())['cases']:
        if info['names']!=64:
            continue
        result=json.loads(gzip.decompress((B/'cases'/info['file']).read_bytes()))
        if not any(v['bond_outside_step'][5] for v in result['root_profiles']):
            continue
        roster=Roster(first_names(read_tape(A/result['source']['file']),64))
        relation=bytes.fromhex(result['pair_table_hex'])
        pos=0
        with Solver(name='g4',bootstrap_with=[s for t in roster.knots for s in
                    ([v+1 for v in t],[-(v+1) for v in t])]) as solver:
            for x in range(64):
                physical=distances(roster.graph,[x])
                for y in range(x+1,64):
                    b=relation[pos];pos+=1
                    if not (b<=5<physical[y]):
                        continue
                    assert b==5 and physical[y]==6
                    s=next(t for t in result['supports'] if len(t)==6 and x in t and y in t)
                    witnesses=[]
                    for bit in product((0,1),repeat=6):
                        assumptions=[v+1 if value else -(v+1) for v,value in zip(s,bit)]
                        if solver.solve(assumptions=assumptions):
                            witnesses.append(bit)
                    assert 0<len(witnesses)<64
                    for omit in range(6):
                        assert len({t[:omit]+t[omit+1:] for t in witnesses})==32
                    missing=[t for t in product((0,1),repeat=6) if t not in witnesses]
                    labels='ABCDEF'
                    cnf=';'.join(' '.join(('~' if bit else '')+name for bit,name in zip(t,labels)) for t in missing)
                    command=[sys.executable,'-B','-m','knotlab','check','--cnf',cnf,
                             '--loops',*labels[:5],'--contact',labels[5],'--json']
                    checked=json.loads(subprocess.check_output(command,cwd=ROOT,
                                          env={**os.environ,'PYTHONPATH':str(ROOT/'tools')},text=True))
                    assert checked['is_knot'] and len(checked['allowed'])==len(witnesses)
                    hits.append({'weight_hundredths':result['weight_hundredths'],'tape':result['tape'],
                                 'names':64,'pair':[x,y],'bond':b,'steps':physical[y],
                                 'six_name_minimal_support':s,'allowed_six_words':len(witnesses),
                                 'missing_six_words':[''.join(map(str,t)) for t in missing],
                                 'all_six_five_name_projections_free':True,'source':info['file'],
                                 'canonical_check_on_exact_projected_cnf':{'cnf':cnf,'is_knot':checked['is_knot'],
                                                                         'allowed':len(checked['allowed'])}})
    assert len(hits)==8
    (HERE/'six_name_witnesses.json').write_text(json.dumps({'scope':'Supplementary independent literal SAT checks of every registered pair occurrence whose bond distance was at most five and ordinary distance exceeded five on the 64-name panel.','pairs':hits},indent=2)+'\n')


if __name__=='__main__':
    main()
